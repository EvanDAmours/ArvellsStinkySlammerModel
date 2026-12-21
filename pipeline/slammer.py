"""The Slammer: the model rebuilt from scratch on 2026-12-21 (owner: "rework everything down from the baseboards").

One formula, three steps, nothing carried over from the engine before it:
  1. Count. A gradient-boosted Poisson model predicts how many tackles (combined, solo or assists) a defender makes in
     his next game, from his own recent games (per game, per snap, his snap share and its trend), his defence's
     recent workload, the opponent's offensive volume and the game's spread and total. It never sees a betting line.
  2. Chance. The count becomes a chance of clearing the line through a negative binomial whose spread is measured on
     the training games, then a calibration per market (config.SLAMMER["cal"]) fitted on the model's own out-of-sample
     calls, because the raw tails are far too confident.
  3. Pick. A line is a pick when the calibrated chance of its side is at least the C bar and the price pays for it;
     the grade is the chance band (config.SLAMMER["bars"]). Overs on combined and solo tackles are never picks: they
     lost in every season tested.
The market's price is used only to decide whether a side pays, never to choose, rank or grade a pick (rule 0).
Evidence: tools/slammer_study.py (walk-forward over 2024, 2025 and 2026 at DraftKings closing prices), MODEL_LOG.md.
"""
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import nbinom

import config as C

KINDS = ("comb", "solo", "ast")
KIND_OF_MARKET = {"player_tackles_assists": "comb", "player_solo_tackles": "solo", "player_assists": "ast"}
STAT = {"comb": "comb", "solo": "solo_off", "ast": "ast_off"}
GROUPS = ["CB", "DL", "LB", "S"]            # fixed codes, so a model and its inputs always agree
STATE = Path("data/cache/slammer.pkl")
FEATS = Path("data/cache/slammer_feats.csv")
FEAT = ["kind_i", "grp_i", "k_l1", "k_l3", "k_l8", "k_l17", "k_sea", "k_ps8", "k_rate_proj", "def_pct_l1", "def_pct_l3",
        "def_pct_l8", "pct_trend", "def_snaps_l3", "games_prior", "games_sea", "gap", "faced_l8", "opp_gen_l8", "fav_by",
        "total", "home"]


def _gi(season, week):
    return season * 100 + week


def _box(pw):
    """Each defender-game with the three counts the books settle on: combined, official solo, official assists."""
    pw = pw.copy()
    if "solo_off" not in pw.columns:
        pw["solo_off"] = pw.solo + pw.get("with_ast", 0)
    pw["ast_off"] = pw.comb - pw.solo_off
    return pw


def history(pw, snaps, sched, vol, upcoming=None):
    """One row per defender-game with features from his earlier games only (every rolling number is shifted one game).
    `upcoming`: rows (season, week, team, opp_team, player_id, player, name_key, group) for games not yet played; they
    come back with the same features and empty counts."""
    pw = _box(pw[pw.get("season_type", pd.Series("REG", index=pw.index)).astype(str) == "REG"])
    keep = ["season", "week", "player_id", "player", "name_key", "team", "group", "comb", "solo_off", "ast_off"]
    pw = pw[[c for c in keep if c in pw.columns]].copy()
    if upcoming is not None and len(upcoming):
        u = upcoming[[c for c in keep if c in upcoming.columns]].copy()
        have = set(zip(pw.player_id, pw.season, pw.week))
        u = u[[k not in have for k in zip(u.player_id, u.season, u.week)]]
        pw = pd.concat([pw, u.assign(_up=True)], ignore_index=True)
    pw["_up"] = pw.get("_up", False)
    pw["_up"] = pw["_up"].fillna(False).astype(bool)
    if snaps is not None and len(snaps):
        sn = snaps.groupby(["season", "week", "team", "name_key"], as_index=False)[["def_snaps", "def_pct"]].max()
        pw = pw.merge(sn, on=["season", "week", "team", "name_key"], how="left")
    else:
        pw["def_snaps"], pw["def_pct"] = np.nan, np.nan
    pw["gi"] = _gi(pw.season, pw.week)
    pw = pw.sort_values(["player_id", "gi"]).reset_index(drop=True)
    g = pw.groupby("player_id")
    for col in ("comb", "solo_off", "ast_off", "def_pct", "def_snaps"):
        sh = g[col].shift(1)
        for n in (1, 3, 8, 17):
            pw[f"{col}_l{n}"] = sh.groupby(pw.player_id).transform(lambda s, n=n: s.rolling(n, min_periods=1).mean())
    snap_sum = g["def_snaps"].shift(1).groupby(pw.player_id).transform(lambda s: s.rolling(8, min_periods=1).sum())
    for col in ("comb", "solo_off", "ast_off"):
        num = g[col].shift(1).groupby(pw.player_id).transform(lambda s: s.rolling(8, min_periods=1).sum())
        pw[f"{col}_ps8"] = num / snap_sum.replace(0, np.nan)
    pw["games_prior"] = g.cumcount()
    gs = pw.groupby(["player_id", "season"])
    for col in ("comb", "solo_off", "ast_off"):
        pw[f"{col}_sea"] = gs[col].shift(1).groupby([pw.player_id, pw.season]).transform(lambda s: s.expanding().mean())
    pw["games_sea"] = gs.cumcount()
    pw["gap"] = pw.gi - g.gi.shift(1)
    # the defence's recent workload and the opponent's recent offensive volume (carries + completions + sacks)
    tv = vol[["season", "week", "team", "opp_team", "gen", "faced"]].copy() if vol is not None and len(vol) else pd.DataFrame(columns=["season", "week", "team", "opp_team", "gen", "faced"])
    gm = _games(sched)
    pw = pw.merge(gm, on=["season", "week", "team"], how="left")
    if len(tv):
        tv["gi"] = _gi(tv.season, tv.week)
        tv = tv.sort_values(["team", "gi"])
        team_rows = gm[["season", "week", "team"]].assign(gi=lambda d: _gi(d.season, d.week))
        t = pd.concat([tv[["team", "gi", "gen", "faced"]], team_rows[["team", "gi"]]], ignore_index=True)
        t = t.sort_values(["team", "gi"]).drop_duplicates(["team", "gi"], keep="first").reset_index(drop=True)
        gt = t.groupby("team")
        t["faced_l8"] = gt.faced.shift(1).groupby(t.team).transform(lambda s: s.rolling(8, min_periods=1).mean())
        t["gen_l8"] = gt.gen.shift(1).groupby(t.team).transform(lambda s: s.rolling(8, min_periods=1).mean())
        pw = pw.merge(t[["team", "gi", "faced_l8"]], on=["team", "gi"], how="left")
        pw = pw.merge(t[["team", "gi", "gen_l8"]].rename(columns={"team": "opp_team", "gen_l8": "opp_gen_l8"}), on=["opp_team", "gi"], how="left")
    else:
        pw["faced_l8"], pw["opp_gen_l8"] = np.nan, np.nan
    pw["pct_trend"] = pw.def_pct_l1 - pw.def_pct_l8
    pw["grp_i"] = pw.group.map({g_: i for i, g_ in enumerate(GROUPS)}).fillna(-1).astype(int)
    return pw


def _games(sched):
    """Each team's game in a week: opponent, points it is favoured by (negative when it is the underdog), total, home."""
    if sched is None or len(sched) == 0:
        return pd.DataFrame(columns=["season", "week", "team", "opp_team", "fav_by", "total", "home"])
    h = pd.DataFrame({"season": sched.season, "week": sched.week, "team": sched.home_team, "opp_team": sched.away_team,
                      "fav_by": sched.spread_line, "total": sched.total_line, "home": 1})
    a = pd.DataFrame({"season": sched.season, "week": sched.week, "team": sched.away_team, "opp_team": sched.home_team,
                      "fav_by": -sched.spread_line, "total": sched.total_line, "home": 0})
    return pd.concat([h, a], ignore_index=True).drop_duplicates(["season", "week", "team"])


def by_kind(H):
    """Three rows per defender-game, one per count, with the count's own history as k_* features."""
    out = []
    for i, k in enumerate(KINDS):
        s = STAT[k]
        d = H.assign(kind=k, kind_i=i, actual=H[s])
        for suf in ("l1", "l3", "l8", "l17", "ps8", "sea"):
            d[f"k_{suf}"] = H[f"{s}_{suf}"]
        d["k_rate_proj"] = d.k_ps8 * H.def_snaps_l3
        out.append(d)
    return pd.concat(out, ignore_index=True)


def training_rows(H, before_gi):
    """Every played defender-game before `before_gi` with at least three earlier games, in all three counts."""
    K = by_kind(H[(~H._up) & (H.gi < before_gi) & (H.games_prior >= C.SLAMMER["min_games"])])
    return K[K.actual.notna()]


def fit(K):
    """The count model and each count's spread (variance over mean), measured on its own training games."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    hp = C.SLAMMER["gbm"]
    m = HistGradientBoostingRegressor(loss="poisson", random_state=0, **hp)
    m.fit(K[FEAT], K.actual)
    mu = m.predict(K[FEAT])
    phi = {}
    starters = (K.def_pct_l3.fillna(0) >= 0.5).values
    for k in KINDS:
        sel = (K.kind == k).values & starters
        if sel.sum() < 50:
            phi[k] = 1.2
            continue
        y, u = K.actual.values[sel], mu[sel]
        phi[k] = float(max(1.01, np.mean((y - u) ** 2 / np.maximum(u, 0.05))))
    return dict(model=m, phi=phi)


def p_over_raw(mu, phi, line):
    """Chance the count beats `line` (x.5 lines; an integer line's push counts as not over) under a negative binomial with
    mean mu and variance phi x mu."""
    mu = np.maximum(np.asarray(mu, float), 0.05)
    n = mu / (phi - 1.0)
    return 1.0 - nbinom.cdf(np.floor(np.asarray(line, float)), n, 1.0 / phi)


def calibrate(p, kind):
    a, b = C.SLAMMER["cal"][kind]
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    z = a + b * np.log(p / (1 - p))
    return 1 / (1 + np.exp(-z))


def predict(state, F):
    """Expected count and calibrated chance of the Over for rows of F (by_kind rows with a `line`)."""
    mu = state["model"].predict(F[FEAT])
    raw = np.array([p_over_raw(m_, state["phi"][k], l_) for m_, k, l_ in zip(mu, F.kind, F.line)], float)
    pc = np.array([calibrate(r, k) for r, k in zip(raw, F.kind)], float)
    return mu, raw, pc


def _dec(a):
    a = pd.to_numeric(a, errors="coerce")
    return np.where(a > 0, 1 + a / 100.0, 1 + 100.0 / -a)


def grade_of(pw):
    bars = C.SLAMMER["bars"]
    return np.where(pw >= bars["A"], "A", np.where(pw >= bars["B"], "B", np.where(pw >= bars["C"], "C", "")))


def save(state, feats):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE, "wb") as f:
        pickle.dump(state, f)
    feats.to_csv(FEATS, index=False)


def load():
    if not STATE.exists() or not FEATS.exists():
        return None, None
    with open(STATE, "rb") as f:
        state = pickle.load(f)
    return state, pd.read_csv(FEATS)


def lined(seasons, books_only=None):
    """One row per game, player and count at the most-posted closing line of the saved odds, with the books' average
    no-vig chance (for the study's comparison only) and DraftKings' own line and prices."""
    from pipeline import odds as O
    from pipeline.sources import norm_name
    rows = []
    for s in seasons:
        for wk in range(1, 23):
            L = O.closing_lines(s, wk)
            if L is None or L.empty:
                continue
            L = L[L.market.isin(KIND_OF_MARKET)].dropna(subset=["over_odds", "under_odds", "line"]).copy()
            L["season"], L["week"] = s, wk
            rows.append(L)
    if not rows:
        return pd.DataFrame(columns=["season", "week", "event_id", "name_key", "kind", "line"])
    L = pd.concat(rows, ignore_index=True)
    L["do"], L["du"] = _dec(L.over_odds), _dec(L.under_odds)
    L["p_nv"] = (1 / L["do"]) / (1 / L["do"] + 1 / L["du"])
    L["name_key"] = L.player.map(norm_name)
    L["kind"] = L.market.map(KIND_OF_MARKET)
    key = ["season", "week", "event_id", "name_key", "kind"]
    n = L.groupby(key + ["line"]).size().rename("n").reset_index().sort_values("n", ascending=False).drop_duplicates(key)
    A = L.merge(n[key + ["line"]], on=key + ["line"])
    A = A.groupby(key + ["line"]).agg(p_mkt=("p_nv", "mean")).reset_index()
    dk = L[L.book == "DraftKings"].drop_duplicates(key)[key + ["line", "do", "du"]].rename(columns={"line": "dk_line", "do": "dk_do", "du": "dk_du"})
    return A.merge(dk, on=key, how="left")


def lined_training(H, L, before_gi):
    """The games that had a line before `before_gi`, in the count the line was on (the population the model bets)."""
    K = by_kind(H[(~H._up) & (H.gi < before_gi) & (H.games_prior >= C.SLAMMER["min_games"])])
    X = L[["season", "week", "name_key", "kind"]].drop_duplicates().merge(K, on=["season", "week", "name_key", "kind"], how="inner")
    return X[X.actual.notna()]


def build_for_week(pw, snaps, sched, vol, P, season, week):
    """Train on the lined games before this week (every played game if the saved lines are too few, as with synthetic
    data) and compute the features of this week's games for the players in P. Returns (state, feats), feats one row per
    player and count."""
    gm = _games(sched)
    gm = gm[(gm.season == season) & (gm.week == week)]
    up = P[["player_id", "player", "name_key", "team", "group"]].drop_duplicates("player_id").merge(gm[["team", "season", "week"]], on="team", how="inner")
    H = history(pw, snaps, sched, vol, upcoming=up)
    K = lined_training(H, lined(range(C.SLAMMER["lines_from"], season + 1)), _gi(season, week))
    trained_on = "lined games"
    if len(K) < C.SLAMMER["min_lined"]:
        K, trained_on = training_rows(H, _gi(season, week)), "every game"
    if len(K) < 1000:
        return None, None
    state = fit(K)
    state.update(trained_on=trained_on, rows=int(len(K)), season=season, week=week)
    U = by_kind(H[H._up | ((H.season == season) & (H.week == week))])
    keep = ["player_id", "player", "name_key", "team", "group", "season", "week", "kind"] + FEAT + ["def_pct_l3", "k_l8"]
    return state, U[[c for c in dict.fromkeys(keep) if c in U.columns]]


def reprice(bets, state, feats):
    """Replace the old engine's call on every priced line with the Slammer's. Rows keep their book, line and prices."""
    if bets is None or len(bets) == 0:
        return bets
    b = bets.copy()
    for c, v in (("tier", "pass"), ("pick", "Pass"), ("stake", np.nan), ("lock", np.nan), ("c_lean", False), ("stack_pick", False), ("lock_eligible", False)):
        b[c] = v
    for c in ("grade", "sleeper_grade", "sleeper", "why", "side"):
        b[c] = pd.Series([None] * len(b), index=b.index, dtype=object) if c not in ("sleeper", "why", "side") or c not in b.columns else b[c].astype(object)
    b["sleeper"] = ""
    if state is None or feats is None or len(feats) == 0:
        b["why"] = "No call: the Slammer has not been trained this week."
        return b
    b["kind"] = b.market.map(KIND_OF_MARKET)
    F = b[["player_id", "kind", "line"]].reset_index().merge(feats.drop(columns=["player", "name_key"], errors="ignore"), on=["player_id", "kind"], how="left")
    ok = F[FEAT].notna().sum(axis=1) >= 8
    F = F[ok & F.line.notna() & (F.games_prior.fillna(0) >= C.SLAMMER["min_games"])]
    if F.empty:
        b["why"] = "No call: not enough games on record."
        return b
    mu, raw, pc = predict(state, F)
    F = F.assign(mu=mu, raw=raw, pc=pc).set_index("index")
    allowed = C.SLAMMER["sides"]
    do, du = _dec(b.loc[F.index, "over_odds"]), _dec(b.loc[F.index, "under_odds"])
    eo, eu = F.pc.values * do - 1, (1 - F.pc.values) * du - 1
    eo = np.where([(k, "Over") in allowed for k in F.kind], eo, -9)
    eu = np.where([(k, "Under") in allowed for k in F.kind], eu, -9)
    side = np.where(eo >= eu, "Over", "Under")
    win = np.where(side == "Over", F.pc.values, 1 - F.pc.values)
    ev = np.where(side == "Over", eo, eu)
    price = np.where(side == "Over", b.loc[F.index, "over_odds"], b.loc[F.index, "under_odds"])
    be = 1 / np.where(side == "Over", do, du)
    gr = grade_of(win)
    pick = (gr != "") & (ev > 0) & ~np.isnan(price.astype(float))
    idx = F.index
    b.loc[idx, "side"] = side
    b.loc[idx, "proj"] = F.mu.values
    b.loc[idx, "proj_model"] = F.mu.values
    b.loc[idx, "model_over"] = F.pc.values
    b.loc[idx, "model_over_own"] = F.pc.values
    b.loc[idx, "p_model"] = win
    b.loc[idx, "p_claim"] = win
    b.loc[idx, "p_low"] = win
    b.loc[idx, "ev"] = ev
    b.loc[idx, "claim_ev"] = ev
    b.loc[idx, "edge_low"] = ev
    b.loc[idx, "lock"] = np.round(100 * win, 1)
    units = C.GRADE_UNITS
    for j, i in enumerate(idx):
        k = F.kind.iloc[j]
        noun = {"comb": "combined tackles", "solo": "solo tackles", "ast": "assists"}[k]
        last8 = F.k_l8.iloc[j]
        snap = F.def_pct_l3.iloc[j]
        txt = (f"{side[j]} {b.at[i, 'line']:g} {noun}: the Slammer expects {F.mu.iloc[j]:.1f}"
               + (f" (last 8 games {last8:.1f}" if pd.notna(last8) else " (")
               + (f", {snap:.0%} of snaps lately)" if pd.notna(snap) else ")")
               + f". Win chance {win[j]:.0%} against {be[j]:.0%} to break even at this price ({ev[j]:+.0%}).")
        if pick[j]:
            b.at[i, "tier"], b.at[i, "pick"], b.at[i, "grade"] = "pick", side[j], gr[j]
            b.at[i, "stake"] = units[gr[j]]
            b.at[i, "lock_eligible"] = gr[j] == "A"
            bar = C.SLAMMER["bars"][gr[j]]
            txt += f" Grade {gr[j]}: a win chance of {bar:.0%} or more."
        elif gr[j] != "" and ev[j] <= 0:
            txt += " The chance is there but this price does not pay for it."
        b.at[i, "why"] = txt
    b["lock_block"] = np.where(b.grade.astype(str) == "A", "", "not an A")
    return b.drop(columns=["kind"])
