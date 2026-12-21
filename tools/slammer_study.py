"""The Slammer's evidence: a walk-forward test over every saved closing line of 2024, 2025 and 2026.

For each block of four weeks the count model is trained only on games before the block, then scored on the block's
lines; the calibration of each week is fitted only on earlier weeks' out-of-sample calls. Returns are at DraftKings'
own closing price on DraftKings' own line (no best-of-books shopping). Prints the bands, the calibration to put in
config.SLAMMER["cal"], and writes the scored rows to the folder given.

    python tools/slammer_study.py OUTDIR [--train lined|all]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402
from pipeline import slammer as SL, sources as S  # noqa: E402

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--train", default="lined", choices=["all", "lined"])
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    seasons = [2022, 2023, 2024, 2025, 2026]
    pw, _ = S.load_player_week(seasons)
    f, _, _ = S.choose_tackle_formula(pw, __import__("json").loads(Path("data/known_checks.json").read_text()))
    pw = S.apply_tackle_formula(pw, f)
    H = SL.history(pw, S.load_snaps(seasons), S.load_schedule(seasons), S.load_team_volume(seasons))
    K = SL.by_kind(H[H.games_prior >= C.SLAMMER["min_games"]])
    X = SL.lined([2023, 2024, 2025, 2026]).merge(K, on=["season", "week", "name_key", "kind"], how="inner")
    X = X[X.actual.notna() & (X.line != X.actual.round())].copy()   # pushes out
    X["over"] = (X.actual > X.line).astype(int)
    X["gi"] = SL._gi(X.season, X.week)
    test = sorted(g for g in X.gi.unique() if g >= 202401)
    scored = []
    for i in range(0, len(test), 4):
        blk = test[i:i + 4]
        tr = SL.training_rows(H, blk[0]) if a.train == "all" else SL.lined_training(H, X, blk[0])
        st = SL.fit(tr)
        te = X[X.gi.isin(blk)].copy()
        mu = st["model"].predict(te[SL.FEAT])
        te["mu"] = mu
        te["raw"] = [SL.p_over_raw(m_, st["phi"][k], l_) for m_, k, l_ in zip(mu, te.kind, te.line)]
        scored.append(te)
        print(f"block {blk[0]}-{blk[-1]}: trained on {len(tr)} rows, phi {st['phi']}", flush=True)
    R = pd.concat(scored, ignore_index=True)
    from sklearn.linear_model import LogisticRegression
    lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
    R["pc"] = np.nan
    for g in sorted(R.gi.unique()):
        for k in SL.KINDS:
            t = R[(R.gi < g) & (R.kind == k)]
            m = (R.gi == g) & (R.kind == k)
            if len(t) < 400 or not m.any():
                continue
            lr = LogisticRegression().fit(np.c_[lg(t.raw)], t.over)
            R.loc[m, "pc"] = lr.predict_proba(np.c_[lg(R.loc[m, "raw"])])[:, 1]
    cal = {}
    for k in SL.KINDS:
        t = R[R.kind == k]
        lr = LogisticRegression().fit(np.c_[lg(t.raw)], t.over)
        cal[k] = (round(float(lr.intercept_[0]), 4), round(float(lr.coef_[0][0]), 4))
    print("calibration for config.SLAMMER['cal']:", cal)
    R = R.dropna(subset=["pc"])
    R = R[R.dk_line == R.line].copy()
    eo, eu = R.pc * R.dk_do - 1, (1 - R.pc) * R.dk_du - 1
    eo = np.where([(k, "Over") in C.SLAMMER["sides"] for k in R.kind], eo, -9)
    eu = np.where([(k, "Under") in C.SLAMMER["sides"] for k in R.kind], eu, -9)
    R["side"] = np.where(eo >= eu, "Over", "Under")
    R["ev"] = np.maximum(eo, eu)
    R["pw"] = np.where(R.side == "Over", R.pc, 1 - R.pc)
    R["win"] = np.where(R.side == "Over", R.over == 1, R.over == 0)
    R["pnl"] = np.where(R.win, np.where(R.side == "Over", R.dk_do, R.dk_du) - 1, -1.0)
    R.to_parquet(out / f"slammer_{a.train}.parquet")
    lgl = lambda p, y: -np.mean(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))
    for s, g in R.groupby("season"):
        print(f"{s}: log-loss market {lgl(g.p_mkt, g.over):.4f}, Slammer {lgl(g.pc, g.over):.4f} on {len(g)} lines")
    B = R[R.ev > 0].copy()
    B["band"] = pd.cut(B.pw, [0, 0.56, 0.58, 0.60, 0.62, 0.64, 1], labels=["<56", "56-58", "58-60", "60-62", "62-64", "64+"])
    print(B.groupby(["band", "season"], observed=True).agg(n=("pnl", "size"), hit=("win", "mean"), said=("pw", "mean"), roi=("pnl", "mean")).round(3).unstack().to_string())
    bars = C.SLAMMER["bars"]
    B["grade"] = SL.grade_of(B.pw.values)
    G = B[B.grade != ""]
    print(G.groupby(["grade", "season"]).agg(n=("pnl", "size"), wk=("week", "nunique"), hit=("win", "mean"), said=("pw", "mean"), roi=("pnl", "mean")).round(3).unstack().to_string())
    G = G.assign(units=G.grade.map(C.GRADE_UNITS))
    print("at the grade stakes:", G.groupby("season").apply(lambda g: f"{(g.pnl * g.units).sum():+.1f} units on {g.units.sum():.1f} staked ({(g.pnl * g.units).sum() / g.units.sum():+.1%})", include_groups=False).to_dict())
    print(G.groupby(["season", "kind", "side"]).agg(n=("pnl", "size"), hit=("win", "mean"), roi=("pnl", "mean")).round(3).to_string())


if __name__ == "__main__":
    main()
