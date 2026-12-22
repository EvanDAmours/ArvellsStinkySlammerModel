"""The Baseboard's evidence: a walk-forward test over every saved closing line of 2023 to 2026.

Each week's plays model and position rates are fitted only on games before it; each week's calibration only on earlier
weeks' out-of-sample calls (2023 is the burn-in and the season the settings were chosen on). Returns are at
DraftKings' own closing price on DraftKings' own line. Writes the scored rows to OUTDIR and prints the comparison with
the book and, where its scored rows are given, the Slammer.

    python tools/baseboard_study.py OUTDIR [--data DIR] [--slammer FILE]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402
from pipeline import baseboard as BB  # noqa: E402

lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
ll = lambda p, y: float(-np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1))))


def load(data):
    if data:
        d = Path(data)
        return (pd.read_parquet(d / "pw.parquet"), pd.read_parquet(d / "snaps.parquet"), pd.read_parquet(d / "sched.parquet"),
                pd.read_parquet(d / "vol.parquet"), pd.read_parquet(d / "lined.parquet"))
    from pipeline import sources as S, slammer as SL
    seasons = [2022, 2023, 2024, 2025, 2026]
    pw, _ = S.load_player_week(seasons)
    f, _, _ = S.choose_tackle_formula(pw, json.loads(Path("data/known_checks.json").read_text()))
    pw = S.apply_tackle_formula(pw, f)
    return pw, S.load_snaps(seasons), S.load_schedule(seasons), S.load_team_volume(seasons), SL.lined([2023, 2024, 2025, 2026])


def score(pw, sn, sc, vol, L, first=202301):
    """Every lined row from `first` on with the Baseboard's raw chance, its stress chances and its pieces."""
    T = BB.team_table(vol, sc)
    G = BB.player_state(BB.player_games(pw, sn), T)
    K = BB.by_kind(G[(G.games_prior >= C.BASEBOARD["min_games"]) & G.faced.notna()])
    K = K.merge(T[["season", "week", "team"] + [c for c in BB.PLAY_X if c not in ("fav_by", "total", "home")]], on=["season", "week", "team"], how="left")
    X = L.merge(K, on=["season", "week", "name_key", "kind"], how="inner")
    X = X[X.actual.notna() & (X.line != X.actual.round())].copy()
    X["over"] = (X.actual > X.line).astype(int)
    X["gi"] = BB._gi(X.season, X.week)
    out = []
    for g in sorted(x for x in X.gi.unique() if x >= first):
        pm, rates = BB.fit_plays(T, g), BB.group_rates(G, g)
        te = BB.expected(X[X.gi == g], pm, rates)
        te = te[te.rate_plays > 0].copy()
        te["plays_sd"] = pm["sd"]
        te["raw"] = BB.p_over_raw(te.mu, te.cv2, te.line)
        te["raw_busy"] = BB.p_over_stress(te, te.line.values, +1)
        te["raw_quiet"] = BB.p_over_stress(te, te.line.values, -1)
        out.append(te)
    return pd.concat(out, ignore_index=True), T


def walk_calibrate(R, burn=202401, min_rows=400):
    """Each week's calibration fitted on earlier weeks only; returns R with pc, busy and quiet, and the full-sample fit."""
    from sklearn.linear_model import LogisticRegression
    for c in ("pc", "busy", "quiet"):
        R[c] = np.nan
    for g in sorted(R.gi.unique()):
        if g < burn:
            continue
        for k in BB.KINDS:
            t = R[(R.gi < g) & (R.kind == k)]
            m = (R.gi == g) & (R.kind == k)
            if len(t) < min_rows or not m.any():
                continue
            lr = LogisticRegression().fit(np.c_[lg(t.raw)], t.over)
            for c, src in (("pc", "raw"), ("busy", "raw_busy"), ("quiet", "raw_quiet")):
                R.loc[m, c] = lr.predict_proba(np.c_[lg(R.loc[m, src])])[:, 1]
    cal = {}
    for k in BB.KINDS:
        t = R[R.kind == k]
        lr = LogisticRegression().fit(np.c_[lg(t.raw)], t.over)
        cal[k] = (round(float(lr.intercept_[0]), 4), round(float(lr.coef_[0][0]), 4))
    return R, cal


def picks(R, sides=None, slammer=None):
    """The side each line would be bet on at DraftKings' closing price, with its win chance, stress chance, grade and result."""
    sides = sides or C.BASEBOARD["sides"]
    R = R.dropna(subset=["pc"])
    R = R[R.dk_line == R.line].copy()
    if slammer is not None:
        R = R.merge(slammer, on=["season", "week", "name_key", "kind", "line"], how="left")
    else:
        R["pc_sl"] = np.nan
    eo, eu = R.pc * R.dk_do - 1, (1 - R.pc) * R.dk_du - 1
    eo = np.where([(k, "Over") in sides for k in R.kind], eo, -9)
    eu = np.where([(k, "Under") in sides for k in R.kind], eu, -9)
    R["side"] = np.where(eo >= eu, "Over", "Under")
    R["ev"] = np.maximum(eo, eu)
    R["pw"] = np.where(R.side == "Over", R.pc, 1 - R.pc)
    R["stress"] = np.where(R.side == "Over", R.quiet, 1 - R.busy)
    R["role"] = BB.settled_role(R)
    R["second"] = np.where(R.side == "Over", R.pc_sl, 1 - R.pc_sl)
    R["grade"] = BB.grade(R.pw.values, R.second.values, R.role)
    R["win"] = np.where(R.side == "Over", R.over == 1, R.over == 0)
    R["pnl"] = np.where(R.win, np.where(R.side == "Over", R.dk_do, R.dk_du) - 1, -1.0)
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--data")
    ap.add_argument("--slammer")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    R, T = score(*load(a.data))
    R, cal = walk_calibrate(R)
    print("calibration for config.BASEBOARD['cal']:", cal)
    R.to_parquet(out / "baseboard_scored.parquet")
    S = R.dropna(subset=["pc"])
    for s, g in S.groupby("season"):
        print(f"{s}: log-loss book {ll(g.p_mkt, g.over):.4f}, Baseboard {ll(g.pc, g.over):.4f} on {len(g)} lines")
    sl = None
    if a.slammer:
        sl = pd.read_parquet(a.slammer)[["season", "week", "name_key", "kind", "line", "pc"]].rename(columns={"pc": "pc_sl"})
        J = S.merge(sl, on=["season", "week", "name_key", "kind", "line"])
        for s, g in J.groupby("season"):
            print(f"  same lines {s}: book {ll(g.p_mkt, g.over):.4f}, Baseboard {ll(g.pc, g.over):.4f}, Slammer {ll(g.pc_sl, g.over):.4f} on {len(g)}")
    B = picks(R, slammer=sl)
    B.to_parquet(out / "baseboard_bets.parquet")
    bet = B[(B.grade != "") & (B.ev > 0)]
    bet = bet.assign(stake=bet.grade.map(C.GRADE_UNITS))
    print(bet.groupby(["grade", "season"]).agg(n=("win", "size"), hit=("win", "mean"), said=("pw", "mean"), roi=("pnl", "mean")).round(3).unstack())
    for s, g in bet.groupby("season"):
        print(f"{s} at the grade stakes: {float((g.pnl * g.stake).sum()):+.1f} units on {float(g.stake.sum()):.1f} ({float((g.pnl * g.stake).sum() / g.stake.sum()):+.1%})")


if __name__ == "__main__":
    main()
