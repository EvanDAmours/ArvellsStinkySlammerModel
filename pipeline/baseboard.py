"""The Baseboard: the model rebuilt from the ground up on 2026-12-22 (owner: "go back to the baseboards", after the
Slammer's first game). Every number in it is a piece you can point at:

    expected tackles = plays the defence will face  x  share of those plays he is on the field for  x  his tackle rate per play on the field

  1. Plays faced. The defence's own recent workload, the opponent offence's recent volume, the defence's own offence
     (a team that keeps the ball keeps its defence off the field), the spread and the total, in one small linear
     model refitted every week. Its miss on a typical game (about 7 plays) is part of every chance.
  2. On the field. His snap share, recent games weighted most.
  3. Rate. His tackles per play on the field over his recent games, games with no tackle included, pulled toward his
     position's rate in proportion to how few plays he has on record.
  4. Chance. The three pieces' own uncertainties (the plays' miss, the rate's sample, the snap share's swings) and a
     measured extra spread per market make one negative binomial; a calibration per market fitted on the model's
     own out-of-sample calls makes the chance honest.
  5. Grade. A needs three things at once: the win chance at the A bar, a settled role (enough games, a steady snap
     share, on the field for most of his defence's plays last game) and a second opinion that agrees, the Slammer's
     count model (pipeline/slammer.py) giving the same side the same chance or more. Two different methods agreeing
     on a starter whose job is not moving: in the test these hit 69%, 73% and 76% (2024 to 2026), where the chance
     alone topped out near 65%. Then B and C by the chance. The busy-game chance (plays faced at the high end of the
     plays model's usual miss) is shown with every call; it did not sort winners from losers in the test, so it
     does not grade.
The betting line and price are never inputs: the price only decides whether a side pays (rule 0).
Evidence: tools/baseboard_study.py, MODEL_LOG.md.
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
GROUPS = ["CB", "DL", "LB", "S"]
STATE = Path("data/cache/baseboard.pkl")
FEATS = Path("data/cache/baseboard_feats.csv")
NOUN = {"comb": "combined tackles", "solo": "solo tackles", "ast": "assists"}


def _gi(season, week):
    return np.asarray(season) * 100 + np.asarray(week)


def _P():
    return C.BASEBOARD


# ------------------------------------------------------------------ the games
def _team_games(sched):
    """Each team's game: opponent, points it is favoured by (negative as the underdog), total, home."""
    if sched is None or len(sched) == 0:
        return pd.DataFrame(columns=["season", "week", "team", "opp_team", "fav_by", "total", "home"])
    h = pd.DataFrame({"season": sched.season, "week": sched.week, "team": sched.home_team, "opp_team": sched.away_team,
                      "fav_by": sched.spread_line, "total": sched.total_line, "home": 1})
    a = pd.DataFrame({"season": sched.season, "week": sched.week, "team": sched.away_team, "opp_team": sched.home_team,
                      "fav_by": -sched.spread_line, "total": sched.total_line, "home": 0})
    return pd.concat([h, a], ignore_index=True).drop_duplicates(["season", "week", "team"])


def _ew(values, keys, gi, half_life, season_keep, seasons):
    """Exponentially weighted mean of earlier rows within each key (the row itself excluded): weight halves every
    `half_life` rows and is multiplied by `season_keep` at each new season. Missing values carry no weight."""
    d = 0.5 ** (1.0 / half_life)
    out = np.full(len(values), np.nan)
    num = np.zeros(len(values))
    den = np.zeros(len(values))
    order = np.lexsort((gi, keys))
    last_key, s_num, s_den, last_season = None, 0.0, 0.0, None
    for i in order:
        k, v, s = keys[i], values[i], seasons[i]
        if k != last_key:
            s_num = s_den = 0.0
            last_key, last_season = k, s
        elif s != last_season:
            s_num *= season_keep
            s_den *= season_keep
            last_season = s
        num[i], den[i] = s_num, s_den
        out[i] = s_num / s_den if s_den > 0 else np.nan
        if not np.isnan(v):
            s_num = s_num * d + v
            s_den = s_den * d + 1.0
    return out, den


def team_table(vol, sched, upcoming=None):
    """One row per team-game: plays its defence faced (carries + completions + sacks against it, NaN for a game not yet
    played) and the inputs of the plays model, from earlier games only."""
    P = _P()
    gm = _team_games(sched)
    if upcoming is not None and len(upcoming):
        gm = pd.concat([gm, upcoming[[c for c in gm.columns if c in upcoming.columns]]], ignore_index=True).drop_duplicates(["season", "week", "team"])
    v = vol[["season", "week", "team", "gen", "faced"]] if vol is not None and len(vol) else pd.DataFrame(columns=["season", "week", "team", "gen", "faced"])
    T = gm.merge(v, on=["season", "week", "team"], how="left")
    T["gi"] = _gi(T.season, T.week)
    T = T.sort_values(["team", "gi"]).reset_index(drop=True)
    keys, gi, sea = T.team.values, T.gi.values, T.season.values
    T["def_faced_ew"], _ = _ew(T.faced.astype(float).values, keys, gi, P["team_hl"], P["team_season_keep"], sea)
    T["off_gen_ew"], _ = _ew(T.gen.astype(float).values, keys, gi, P["team_hl"], P["team_season_keep"], sea)
    opp = T[["team", "gi", "def_faced_ew", "off_gen_ew"]].rename(columns={"team": "opp_team", "def_faced_ew": "opp_def_faced_ew", "off_gen_ew": "opp_off_gen_ew"})
    T = T.merge(opp, on=["opp_team", "gi"], how="left")
    return T


PLAY_X = ["def_faced_ew", "opp_off_gen_ew", "off_gen_ew", "opp_def_faced_ew", "fav_by", "total", "home"]


def fit_plays(T, before_gi):
    """Least squares for plays faced on the team-games before `before_gi` (the last four seasons). Returns the
    coefficients, the league means used to fill a missing input, and the typical miss."""
    t = T[(T.gi < before_gi) & (T.gi >= before_gi - 400) & T.faced.notna()].copy()
    means = {c: float(t[c].mean()) for c in PLAY_X}
    X = np.c_[np.ones(len(t)), t[PLAY_X].fillna(means).values]
    beta, *_ = np.linalg.lstsq(X, t.faced.values.astype(float), rcond=None)
    sd = float(np.std(t.faced.values - X @ beta))
    return dict(beta=beta.tolist(), means=means, sd=sd, n=int(len(t)))


def plays_expected(T, pm):
    X = np.c_[np.ones(len(T)), T[PLAY_X].fillna(pm["means"]).values]
    return X @ np.asarray(pm["beta"])


# ------------------------------------------------------------------ the players
def player_games(pw, snaps, upcoming=None):
    """One row per defender-game he was on the field for (snap counts), with his three counts (zero when he made no
    tackle and so has no stat row), his snap share and his team. Games with a stat row and no snap row are kept with
    the snap share missing. `upcoming`: (season, week, team, player_id, player, name_key, group) for games not played."""
    pw = pw[pw.get("season_type", pd.Series("REG", index=pw.index)).astype(str) == "REG"].copy()
    if "solo_off" not in pw.columns:
        pw["solo_off"] = pw.solo + pw.get("with_ast", 0)
    pw["ast_off"] = pw.comb - pw.solo_off
    ident = pw.sort_values(["season", "week"]).drop_duplicates(["name_key", "team", "season"], keep="last")[["name_key", "team", "season", "player_id", "player", "group"]]
    ident_any = pw.sort_values(["season", "week"]).drop_duplicates(["name_key"], keep="last")[["name_key", "player_id", "player", "group"]]
    cnt = pw[["season", "week", "team", "name_key", "player_id", "player", "group", "comb", "solo_off", "ast_off"]]
    if snaps is not None and len(snaps):
        sn = snaps[snaps.def_snaps.fillna(0) > 0].groupby(["season", "week", "team", "name_key"], as_index=False)[["def_snaps", "def_pct"]].max()
        G = sn.merge(cnt, on=["season", "week", "team", "name_key"], how="outer")
    else:
        G = cnt.assign(def_snaps=np.nan, def_pct=np.nan)
    miss = G.player_id.isna()
    if miss.any():
        f = G.loc[miss, ["name_key", "team", "season"]].merge(ident, on=["name_key", "team", "season"], how="left")
        g2 = G.loc[miss, ["name_key"]].merge(ident_any, on="name_key", how="left")
        for c in ("player_id", "player", "group"):
            G.loc[miss, c] = f[c].fillna(g2[c]).values
    G = G[G.player_id.notna()].copy()
    for c in ("comb", "solo_off", "ast_off"):
        G[c] = G[c].fillna(0.0)
    G["_up"] = False
    if upcoming is not None and len(upcoming):
        u = upcoming[["season", "week", "team", "player_id", "player", "name_key", "group"]].copy()
        have = set(zip(G.player_id, G.season, G.week))
        u = u[[k not in have for k in zip(u.player_id, u.season, u.week)]]
        for c in ("comb", "solo_off", "ast_off", "def_snaps", "def_pct"):
            u[c] = np.nan
        G = pd.concat([G, u.assign(_up=True)], ignore_index=True)
    G["gi"] = _gi(G.season, G.week)
    return G.drop_duplicates(["player_id", "season", "week"]).sort_values(["player_id", "gi"]).reset_index(drop=True)


def player_state(G, T):
    """Each player-game with what was known before it: plays faced in it (actual, for history), his weighted snap share,
    its swings, and for each count the weighted tackles and weighted plays on the field behind his rate."""
    P = _P()
    G = G.merge(T[["season", "week", "team", "opp_team", "faced", "fav_by", "total", "home"]], on=["season", "week", "team"], how="left")
    G = G.sort_values(["player_id", "gi"]).reset_index(drop=True)
    keys, gi, sea = G.player_id.astype(str).values, G.gi.values, G.season.values
    pct = G.def_pct.astype(float).values
    G["pct_ew"], G["pct_n"] = _ew(pct, keys, gi, P["pct_hl"], P["pct_season_keep"], sea)
    sq, _ = _ew(pct ** 2, keys, gi, P["pct_hl"], P["pct_season_keep"], sea)
    G["pct_sd"] = np.sqrt(np.maximum(sq - G.pct_ew.values ** 2, 0))
    G["pct_l1"] = G.groupby("player_id").def_pct.shift(1)
    on = (G.faced.astype(float) * G.def_pct.astype(float)).values            # plays he was on the field for
    played = ~np.isnan(on) & (~G._up.values)
    d = 0.5 ** (1.0 / P["rate_hl"])
    for k, s in STAT.items():
        y = G[s].astype(float).values
        sc, so = np.zeros(len(G)), np.zeros(len(G))
        order = np.lexsort((gi, keys))
        last_key, a, b, last_season = None, 0.0, 0.0, None
        for i in order:
            kk = keys[i]
            if kk != last_key:
                a = b = 0.0
                last_key, last_season = kk, sea[i]
            elif sea[i] != last_season:
                a *= P["rate_season_keep"]
                b *= P["rate_season_keep"]
                last_season = sea[i]
            sc[i], so[i] = a, b
            if played[i]:
                a = a * d + y[i]
                b = b * d + on[i]
        G[f"{k}_sc"], G[f"{k}_so"] = sc, so
    G["games_prior"] = G.groupby("player_id").cumcount()
    G["games_sea"] = G.groupby(["player_id", "season"]).cumcount()
    return G


def group_rates(G, before_gi):
    """Each position's tackles per play on the field, by count, over the last two seasons of regulars before `before_gi`."""
    g = G[(G.gi < before_gi) & (G.gi >= before_gi - 200) & (~G._up) & (G.def_pct >= 0.5) & G.faced.notna()]
    on = g.faced * g.def_pct
    out = {}
    for k, s in STAT.items():
        r = g[s].groupby(g.group).sum() / on.groupby(g.group).sum()
        out[k] = {grp: float(r.get(grp, np.nan)) for grp in GROUPS}
        allr = float(g[s].sum() / on.sum()) if on.sum() > 0 else 0.05
        out[k] = {grp: (v if np.isfinite(v) else allr) for grp, v in out[k].items()}
    return out


def expected(R, pm, rates, kind_col="kind"):
    """The expected count and its spread for rows of player_state (one row per player-game and count). Adds
    plays_exp, pct_exp, rate, mu and cv2 (the squared coefficient of variation of the expected count)."""
    P = _P()
    R = R.copy()
    R["plays_exp"] = plays_expected(R, pm)
    pe = R.pct_ew.where(R.pct_ew.notna(), R.pct_l1)
    R["pct_exp"] = pe.clip(0.02, 1.0)
    m = P["prior_plays"]
    prior = np.array([rates[k].get(g, np.nan) for k, g in zip(R[kind_col], R.group)], float)
    prior = np.where(np.isfinite(prior), prior, 0.05)
    kc = R[kind_col].values
    sc = np.select([kc == k for k in KINDS], [R[f"{k}_sc"].values for k in KINDS], np.nan).astype(float)
    so = np.select([kc == k for k in KINDS], [R[f"{k}_so"].values for k in KINDS], np.nan).astype(float)
    shape = sc + m * prior
    R["rate"] = shape / (so + m)
    R["rate_plays"] = so
    R["mu"] = R.plays_exp * R.pct_exp * R.rate
    cvF2 = (pm["sd"] / np.maximum(R.plays_exp, 20)) ** 2
    cvr2 = 1.0 / np.maximum(shape, 0.5)
    cvp2 = (np.maximum(R.pct_sd.fillna(0.15), P["pct_sd_floor"]) / R.pct_exp) ** 2
    extra = np.array([P["extra_cv2"][k] for k in R[kind_col]], float)
    R["cv2"] = (1 + cvF2) * (1 + cvr2) * (1 + np.minimum(cvp2, 1.0)) * (1 + extra) - 1
    return R


def p_over_raw(mu, cv2, line):
    """Chance the count beats `line` under a negative binomial with mean mu and variance mu + cv2 x mu^2."""
    mu = np.maximum(np.asarray(mu, float), 0.05)
    n = 1.0 / np.maximum(np.asarray(cv2, float), 1e-3)
    return 1.0 - nbinom.cdf(np.floor(np.asarray(line, float)), n, n / (n + mu))


def p_over_stress(R, line, busy):
    """The same chance with the plays faced moved by the plays model's typical miss: busy=+1 a busy game, -1 a quiet one."""
    plays = np.maximum(R.plays_exp.values + busy * R.plays_sd.values, 20)
    mu = plays * R.pct_exp.values * R.rate.values
    return p_over_raw(mu, R.cv2.values, line)


def calibrate(p, kind, cal):
    a, b = cal[kind]
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    z = a + b * np.log(p / (1 - p))
    return 1 / (1 + np.exp(-z))


def by_kind(G):
    out = []
    for i, k in enumerate(KINDS):
        out.append(G.assign(kind=k, actual=G[STAT[k]]))
    return pd.concat(out, ignore_index=True)


def settled_role(R):
    """A role steady enough to back hard: enough games and a snap share that has not swung."""
    P = _P()["a_role"]
    return ((R.games_prior >= P["games"]) & (R.pct_exp >= P["pct"]) & (R.pct_sd.fillna(1) <= P["pct_sd"])
            & (R.pct_l1.fillna(0) >= P["pct"])).values


def grade(win, second_win, role_ok):
    """A: the chance at the A bar, a settled role and the second opinion (the Slammer's chance of the same side) at
    its bar. B and C by the chance alone."""
    bars = _P()["bars"]
    second = np.nan_to_num(np.asarray(second_win, float), nan=0.0)
    a = (np.asarray(win) >= bars["A"]) & (second >= _P()["second_min"]) & np.asarray(role_ok, bool)
    c_bar = 9.0 if _P().get("c_off") else bars["C"]      # C off since 2026-12-30: the 58% to 60% band is not a pick
    return np.where(a, "A", np.where(win >= bars["B"], "B", np.where(win >= c_bar, "C", "")))


# ------------------------------------------------------------------ the week
def build_for_week(pw, snaps, sched, vol, P, season, week):
    """Fit the plays model and the position rates on everything before this week and compute this week's rows for the
    players in P. Returns (state, feats): feats one row per player and count, with every piece of the expected count."""
    gm = _team_games(sched)
    gm = gm[(gm.season == season) & (gm.week == week)]
    up = P[["player_id", "player", "name_key", "team", "group"]].drop_duplicates("player_id").merge(gm[["team", "season", "week"]], on="team", how="inner")
    T = team_table(vol, sched, upcoming=gm)
    G = player_state(player_games(pw, snaps, upcoming=up), T)
    gi = int(_gi(season, week))
    if (T.faced.notna() & (T.gi < gi)).sum() < 100:
        return None, None
    pm = fit_plays(T, gi)
    rates = group_rates(G, gi)
    U = by_kind(G[G._up | ((G.season == season) & (G.week == week))])
    U = U.merge(T[["season", "week", "team"] + [c for c in PLAY_X if c not in ("fav_by", "total", "home")]], on=["season", "week", "team"], how="left")
    U = expected(U, pm, rates)
    U["plays_sd"] = pm["sd"]
    state = dict(plays=pm, rates=rates, season=season, week=week, cal=_P()["cal"])
    keep = ["player_id", "player", "name_key", "team", "group", "season", "week", "kind", "games_prior", "games_sea", "plays_exp",
            "plays_sd", "pct_exp", "pct_sd", "pct_l1", "rate", "rate_plays", "mu", "cv2", "opp_team", "fav_by", "total"]
    return state, U[[c for c in keep if c in U.columns]]


def save(state, feats):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_bytes(pickle.dumps(state))
    feats.to_csv(FEATS, index=False)


def load():
    if not STATE.exists() or not FEATS.exists():
        return None, None
    return pickle.loads(STATE.read_bytes()), pd.read_csv(FEATS)


def _dec(a):
    a = np.asarray(a, float)
    return np.where(a > 0, 1 + a / 100.0, 1 + 100.0 / -a)


def reprice(bets, state, feats):
    """The Baseboard's call on every priced line. Rows keep their book, line and prices."""
    if bets is None or len(bets) == 0:
        return bets
    orig_index = bets.index
    out = _reprice(bets.reset_index(drop=True), state, feats)      # positions, not labels: the board's index can repeat
    out.index = orig_index
    return out


def _reprice(b, state, feats):
    b = b.copy()
    for c, v in (("tier", "pass"), ("pick", "Pass"), ("stake", np.nan), ("lock", np.nan), ("c_lean", False), ("stack_pick", False), ("lock_eligible", False)):
        b[c] = v
    for c in ("grade", "sleeper_grade", "sleeper", "why", "side"):
        b[c] = pd.Series([None] * len(b), index=b.index, dtype=object)
    b["sleeper"] = ""
    if state is None or feats is None or len(feats) == 0:
        b["why"] = "No call: the Baseboard has not been run this week."
        b["lock_block"] = "not an A"
        return b
    P = _P()
    b["kind"] = b.market.map(KIND_OF_MARKET)
    F = b[["player_id", "kind", "line"]].reset_index().merge(feats.drop(columns=["player", "name_key"], errors="ignore").drop_duplicates(["player_id", "kind"]), on=["player_id", "kind"], how="left")
    F = F[F.line.notna() & F.mu.notna() & (F.games_prior.fillna(0) >= P["min_games"]) & (F.rate_plays.fillna(0) > 0)]
    if F.empty:
        b["why"] = "No call: not enough games on record."
        b["lock_block"] = "not an A"
        return b
    cal = state.get("cal") or P["cal"]
    raw = p_over_raw(F.mu.values, F.cv2.values, F.line.values)
    pc = np.array([calibrate(r, k, cal) for r, k in zip(raw, F.kind)], float)
    busy = np.array([calibrate(r, k, cal) for r, k in zip(p_over_stress(F, F.line.values, +1), F.kind)], float)
    quiet = np.array([calibrate(r, k, cal) for r, k in zip(p_over_stress(F, F.line.values, -1), F.kind)], float)
    F = F.assign(raw=raw, pc=pc, busy=busy, quiet=quiet).set_index("index")
    allowed = P["sides"]
    do, du = _dec(b.loc[F.index, "over_odds"]), _dec(b.loc[F.index, "under_odds"])
    eo, eu = F.pc.values * do - 1, (1 - F.pc.values) * du - 1
    eo = np.where([(k, "Over") in allowed for k in F.kind], eo, -9)
    eu = np.where([(k, "Under") in allowed for k in F.kind], eu, -9)
    side = np.where(eo >= eu, "Over", "Under")
    win = np.where(side == "Over", F.pc.values, 1 - F.pc.values)
    stress = np.where(side == "Over", F.quiet.values, 1 - F.busy.values)
    ev = np.where(side == "Over", eo, eu)
    price = np.where(side == "Over", b.loc[F.index, "over_odds"], b.loc[F.index, "under_odds"]).astype(float)
    be = 1 / np.where(side == "Over", do, du)
    role = settled_role(F)
    sl_over = pd.to_numeric(b.loc[F.index, "sl_over"], errors="coerce").values if "sl_over" in b.columns else np.full(len(F), np.nan)
    second = np.where(side == "Over", sl_over, 1 - sl_over)
    gr = grade(win, second, role)
    pick = (gr != "") & (ev > 0) & ~np.isnan(price)
    idx = F.index
    rest = b.index.difference(idx)            # lines the Baseboard has no call on: no chance shown, the old engine's own count (no book in it)
    b.loc[rest, ["model_over", "model_over_own", "p_model", "p_claim", "p_low", "ev", "claim_ev", "edge_low"]] = np.nan
    if "proj_model" in b.columns:
        b.loc[rest, "proj"] = b.loc[rest, "proj_model"]
    b.loc[rest, "why"] = "No call: the Baseboard needs three earlier games with snap counts."
    for c, v in (("side", side), ("proj", F.mu.values), ("proj_model", F.mu.values), ("model_over", F.pc.values),
                 ("model_over_own", F.pc.values), ("phi", F.cv2.values), ("p_model", win), ("p_claim", win), ("p_low", win), ("ev", ev),
                 ("claim_ev", ev), ("edge_low", ev), ("lock", np.round(100 * win, 1))):
        b.loc[idx, c] = v
    units = C.GRADE_UNITS
    bars = P["bars"]
    for j, i in enumerate(idx):
        k = F.kind.iloc[j]
        txt = (f"{side[j]} {b.at[i, 'line']:g} {NOUN[k]}: the Baseboard expects {F.mu.iloc[j]:.1f} = "
               f"{F.plays_exp.iloc[j]:.0f} plays for his defence x {F.pct_exp.iloc[j]:.0%} of them on the field x "
               f"{F.rate.iloc[j]:.3f} per play. Win chance {win[j]:.0%} against {be[j]:.0%} to break even at this price "
               f"({ev[j]:+.0%}); {stress[j]:.0%} if his defence has a {'quiet' if side[j] == 'Over' else 'busy'} game "
               f"({F.plays_exp.iloc[j] + (-1 if side[j] == 'Over' else 1) * F.plays_sd.iloc[j]:.0f} plays).")
        sec = "" if np.isnan(second[j]) else f" Second opinion (the Slammer): {second[j]:.0%}."
        txt += sec
        if pick[j]:
            b.at[i, "tier"], b.at[i, "pick"], b.at[i, "grade"] = "pick", side[j], gr[j]
            b.at[i, "stake"] = units[gr[j]]
            b.at[i, "lock_eligible"] = gr[j] == "A"
            if gr[j] == "A":
                txt += (f" Grade A: a win chance of {bars['A']:.0%} or more, a settled role, and the second opinion at "
                        f"{P['second_min']:.0%} or more.")
            else:
                txt += f" Grade {gr[j]}: a win chance of {bars[gr[j]]:.0%} or more."
                if win[j] >= bars["A"]:
                    why_not = [w_ for w_, bad in (("his role is not settled", not role[j]),
                                                  ("the second opinion does not agree", np.isnan(second[j]) or second[j] < P["second_min"])) if bad]
                    txt += " Not an A: " + " and ".join(why_not) + "."
        elif gr[j] != "" and ev[j] <= 0:
            txt += " The chance is there but this price does not pay for it."
        elif P.get("c_off") and bars["C"] <= win[j] < bars["B"]:
            txt += (f" Not a pick: {bars['C']:.0%} to {bars['B']:.0%} was grade C, not bet since 2026-12-30 (the weakest band in "
                    f"every test season, and 12-18 in week 16).")

        b.at[i, "why"] = txt
    b["lock_block"] = np.where(b.grade.astype(str) == "A", "", "not an A")
    b["model_name"] = "baseboard"
    return b.drop(columns=["kind"])
