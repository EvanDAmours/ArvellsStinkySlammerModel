"""Alternate solo-tackle lines (the owner, 2026-12-30): the model's own chance for every solo line from 0.5 to 12.5, Under
and Over, for each defender this week, graded 5.0 (a coin flip) to 10.0 (98%+), with the price each rung is worth; the
near-sure legs, one per game; and a record of those legs, graded after the games.

The chance starts from the Baseboard's pieces (`baseboard.p_over_raw` on its expected count and spread), then a
calibration per side fitted on the Baseboard's walk-forward rows (`tools/altline_study.py`, `config.ALTLINES["cal"]`)
on four features: the raw chance, the chance one plays-model miss into a busy game (Unders) or a quiet one (Overs), a
settled role, and the snap share's swing. No price enters a chance or a grade (rule 0): the price only says whether a
rung is worth taking (`fair`), and the book's alternate ladder, where pulled, sits beside it.
"""
import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd
from zoneinfo import ZoneInfo

import config as C
from pipeline import baseboard as BB

LINES = [k + 0.5 for k in range(13)]
TZ = ZoneInfo("America/Edmonton")
RAW_MIN, RAW_MAX = 0.5, 0.9999          # a rung the raw chance gives less than even, or all but certain, is not graded
LEGS = Path("data/alt_legs.csv")         # the near-sure legs, as they stood at each game's kickoff, graded after it
LEG_COLS = ["season", "week", "day", "game", "kickoff", "player", "player_id", "team", "opp", "side", "line", "p", "grade", "mu",
            "role", "parlay", "made_at", "actual", "win"]


def _P():
    return C.ALTLINES


def _lg(p):
    p = np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def raw_chances(F, line, side):
    """The raw chance of the side at `line` and the same chance in a busy game (Under) or a quiet one (Over)."""
    if side == "Under":
        return 1 - BB.p_over_raw(F.mu.values, F.cv2.values, line), 1 - BB.p_over_stress(F, line, +1)
    return BB.p_over_raw(F.mu.values, F.cv2.values, line), BB.p_over_stress(F, line, -1)


def features(raw, stress, role, pct_sd):
    sd = np.minimum(np.nan_to_num(np.asarray(pct_sd, float), nan=0.3), 0.4)
    return np.c_[_lg(raw), _lg(stress), np.asarray(role, bool).astype(float), sd]


def calibrated(raw, stress, role, pct_sd, side, cal=None):
    w = np.asarray((cal or _P()["cal"])[side], float)
    z = w[0] + features(raw, stress, role, pct_sd) @ w[1:]
    return 1 / (1 + np.exp(-z))


def grade(p, role):
    """5.0 a coin flip to 10.0 at 98%+, linear in the chance; capped below 10 while the role is not settled."""
    g = np.clip(5 + 5 * (np.asarray(p, float) - 0.5) / (_P()["ten"] - 0.5), 0, 10)
    g = np.where(np.asarray(role, bool), g, np.minimum(g, _P()["unsettled_cap"]))
    return np.round(g, 1)


def fair(p):
    """The longest American price a chance is worth: any price from here toward even money pays."""
    p = np.clip(np.asarray(p, float), 0.01, 0.9999)
    return np.where(p >= 0.5, -np.round(100 * p / (1 - p)), np.round(100 * (1 - p) / p)).astype(int)


def ladder(F):
    """Every graded rung for every defender in F (the Baseboard's solo rows): player, side, line, chance, grade, fair."""
    F = F[F.kind == "solo"].copy() if "kind" in F.columns else F.copy()
    if F.empty:
        return pd.DataFrame()
    F["role"] = BB.settled_role(F)
    out = []
    for line in LINES:
        for side in ("Under", "Over"):
            raw, stress = raw_chances(F, line, side)
            ok = (raw >= RAW_MIN) & (raw < RAW_MAX)
            if not ok.any():
                continue
            p = calibrated(raw[ok], stress[ok], F.role.values[ok], F.pct_sd.values[ok], side)
            d = F.loc[ok, ["player", "player_id", "team", "group", "mu", "pct_exp", "role"]].copy()
            d["side"], d["line"], d["p"] = side, line, p
            out.append(d)
    if not out:
        return pd.DataFrame()
    L = pd.concat(out, ignore_index=True)
    L = L[L.p >= 0.5].reset_index(drop=True)      # calibrated below even: the other side of the line is the bet
    L["grade"] = grade(L.p.values, L.role.values)
    L["fair"] = fair(L.p.values)
    return L


def day_of(kickoff):
    """The Edmonton date of a kickoff, as YYYY-MM-DD: the slate day a leg belongs to."""
    return pd.Timestamp(kickoff).tz_convert(TZ).strftime("%Y-%m-%d")


def _games(games, season, week, now):
    """This week's games that have not kicked off: team -> (opponent, kickoff UTC, game id)."""
    out = {}
    for g in games or []:
        gid = str(g.get("game_id", ""))
        parts = gid.split("_")
        if len(parts) < 4 or parts[0] != str(season) or int(parts[1]) != int(week):
            continue
        k = pd.to_datetime(g.get("kickoff"), utc=True, errors="coerce")
        if pd.isna(k):
            continue
        for t, o in ((g["home"], g["away"]), (g["away"], g["home"])):
            out[t] = (o, k, gid)
    return out


def board(F, games, season, week, out_status=None, alt_prices=None, now=None):
    """The week's alternate-line board for the site: every defender with a real role (min_share of the snaps expected),
    his rungs, the near-sure legs and the parlay of the day (one Under per game still to kick off)."""
    P = _P()
    now = now or dt.datetime.now(dt.timezone.utc)
    G = _games(games, season, week, now)
    if F is None or len(F) == 0 or not G:
        return dict(players=[], legs=[], parlay=None, settings=dict(ten=P["ten"], cap=P["unsettled_cap"], legs_min=P["leg_min"]))
    F = F[(F.kind == "solo") & F.team.isin(G) & (F.pct_exp >= P["min_share"])].copy()
    out_status = out_status or {}
    F = F[~F.apply(lambda r: str(out_status.get((r.team, r.player), "")).lower() in ("out", "doubtful", "ir", "inactive"), axis=1)] if len(F) else F
    L = ladder(F)
    if L.empty:
        return dict(players=[], legs=[], parlay=None, settings=dict(ten=P["ten"], cap=P["unsettled_cap"], legs_min=P["leg_min"]))
    L["opp"] = L.team.map(lambda t: G[t][0])
    L["kickoff"] = L.team.map(lambda t: G[t][1].isoformat())
    L["game"] = L.team.map(lambda t: G[t][2])
    if alt_prices is not None and len(alt_prices):
        L = L.merge(alt_prices, on=["player", "line"], how="left")
    else:
        L["over_odds"] = np.nan
    players = []
    for (pl, tm), g in L.groupby(["player", "team"], sort=False):
        f = g.iloc[0]
        rungs = [dict(side=r.side, line=float(r.line), p=round(float(r.p), 4), grade=float(r.grade), fair=int(r.fair),
                      dk=None if r.side != "Over" or pd.isna(r.over_odds) else int(r.over_odds)) for r in g.sort_values(["side", "line"]).itertuples()]
        players.append(dict(player=pl, player_id=f.player_id, team=tm, opp=f.opp, group=f.group, kickoff=f.kickoff, game=f.game,
                            mu=round(float(f.mu), 2), share=round(float(f.pct_exp), 2), settled=bool(f.role), rungs=rungs))
    players.sort(key=lambda d: (d["kickoff"], d["team"], -d["mu"]))
    # the near-sure legs: per player, the Under nearest his expected count that still reaches leg_min, settled roles only
    U = L[(L.side == "Under") & L.role & (L.grade >= P["leg_min"]) & (L.line <= L.mu + P["max_cushion"])]
    U = U.sort_values("line").groupby(["player", "team"]).head(1).copy()
    U["cushion"] = U.line - U.mu
    legs = U.sort_values(["kickoff", "cushion"])
    legs["day"] = [day_of(k) for k in legs.kickoff]
    # the parlay of the day: the next slate day (Edmonton) with two or more games still to kick off; one leg per game (the
    # smallest cushion); the surest five
    open_ = legs[pd.to_datetime(legs.kickoff, utc=True) > pd.Timestamp(now)]
    days = open_.groupby("day").game.nunique()
    days = days[days >= 2]
    par = open_[open_.day == days.index.min()] if len(days) else open_.iloc[0:0]
    par = par.sort_values("cushion").groupby("game").head(1).sort_values("p", ascending=False).head(P["parlay_legs"]).sort_values("kickoff")
    pp = float(np.prod(par.p)) if len(par) else None
    rec = lambda d: [dict(player=r.player, player_id=r.player_id, team=r.team, opp=r.opp, kickoff=r.kickoff, day=r.day, game=r.game, side=r.side,
                          line=float(r.line), p=round(float(r.p), 4), grade=float(r.grade), fair=int(r.fair), mu=round(float(r.mu), 2)) for r in d.itertuples()]
    return dict(players=players, legs=rec(legs),
                parlay=None if not len(par) else dict(day=str(days.index.min()), legs=rec(par), p=round(pp, 4), fair=int(fair(pp)) if pp and pp < 0.9999 else None),
                settings=dict(ten=P["ten"], cap=P["unsettled_cap"], legs_min=P["leg_min"], min_share=P["min_share"]))


def log_legs(B, season, week, now=None, path=LEGS):
    """Keep the near-sure legs as they stand: a game not yet kicked off has its rows replaced; one that has kicked off is
    frozen, so the record is what the board said at kickoff."""
    now = pd.Timestamp(now or dt.datetime.now(dt.timezone.utc))
    old = pd.read_csv(path) if Path(path).exists() else pd.DataFrame(columns=LEG_COLS)
    if len(old):
        started = pd.to_datetime(old.kickoff, utc=True, errors="coerce") <= now
        keep = old[~((old.season == season) & (old.week == week)) | started]
    else:
        keep = old
    par = {(d["player"], d["line"]) for d in (B.get("parlay") or {}).get("legs", [])}
    new = [dict(season=season, week=week, day=d["day"], game=d["game"], kickoff=d["kickoff"], player=d["player"], player_id=d["player_id"], team=d["team"],
                opp=d["opp"], side=d["side"], line=d["line"], p=d["p"], grade=d["grade"], mu=d["mu"], role=True,
                parlay=(d["player"], d["line"]) in par, made_at=now.isoformat(timespec="minutes"), actual=np.nan, win=np.nan)
           for d in B.get("legs", []) if pd.Timestamp(d["kickoff"]) > now]
    frozen = set(zip(keep.season, keep.week, keep.player)) if len(keep) else set()
    new = [r for r in new if (r["season"], r["week"], r["player"]) not in frozen]
    # a day's parlay is fixed once its first leg kicks off: its legs keep their place, and no other leg joins it
    wk = old[(old.season == season) & (old.week == week)] if len(old) else old
    locked = set(keep.loc[keep.parlay.astype(bool) & (keep.season == season) & (keep.week == week), "day"]) if len(keep) else set()
    flagged = {k for k, f in zip(zip(wk.day, wk.player, wk.line), wk.parlay.astype(bool)) if f} if len(wk) else set()
    for r in new:
        if r["day"] in locked:
            r["parlay"] = (r["day"], r["player"], r["line"]) in flagged
    out = pd.concat([keep, pd.DataFrame(new, columns=LEG_COLS)], ignore_index=True) if new else keep
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out[LEG_COLS].to_csv(path, index=False)
    return out


def grade_legs(pw, path=LEGS):
    """Fill each logged leg's official solo count from the player-week table once it is there."""
    if not Path(path).exists() or pw is None or len(pw) == 0:
        return None
    L = pd.read_csv(path)
    if L.empty:
        return L
    col = "solo_off" if "solo_off" in pw.columns else "solo"
    act = pw[["season", "week", "player_id", col]].dropna().drop_duplicates(["season", "week", "player_id"]).rename(columns={col: "_a"})
    L = L.merge(act, on=["season", "week", "player_id"], how="left")
    fill = L.actual.isna() & L._a.notna()
    L.loc[fill, "actual"] = L.loc[fill, "_a"]
    L["win"] = np.where(L.actual.isna(), np.nan, np.where(L.side == "Under", L.actual < L.line, L.actual > L.line).astype(float))
    L = L.drop(columns="_a")
    L[LEG_COLS].to_csv(path, index=False)
    return L


def week_parlays(L, season, week):
    """This week's parlays of the day as logged (fixed at each day's first kickoff), with each leg's result once graded."""
    if L is None or len(L) == 0:
        return []
    W = L[(L.season == season) & (L.week == week) & L.parlay.astype(bool)]
    out = []
    for day, g in W.groupby("day"):
        g = g.sort_values("kickoff")
        legs = [dict(player=r.player, player_id=r.player_id, team=r.team, opp=r.opp, kickoff=r.kickoff, day=day, game=r.game, side=r.side,
                     line=float(r.line), p=round(float(r.p), 4), grade=float(r.grade), fair=int(fair(r.p)), mu=round(float(r.mu), 2),
                     actual=None if pd.isna(r.actual) else float(r.actual), win=None if pd.isna(r.win) else bool(r.win)) for r in g.itertuples()]
        pp = float(np.prod(g.p))
        res = "Loss" if any(x["win"] is False for x in legs) else "Win" if all(x["win"] for x in legs) else None
        out.append(dict(day=str(day), legs=legs, p=round(pp, 4), fair=int(fair(pp)) if pp < 0.9999 else None, result=res))
    return out


def record(path=LEGS):
    """The near-sure legs' record: every leg, the parlays of the day, said against hit."""
    if not Path(path).exists():
        return None
    L = pd.read_csv(path)
    L = L[L.win.notna()]
    if L.empty:
        return dict(legs=0)
    pars = L[L.parlay.astype(bool)].groupby(["season", "week", "day"]).agg(won=("win", "min"), p=("p", "prod"), n=("win", "size"))
    pars = pars[pars.n >= 2]
    by = []
    for (s, w), g in L.groupby(["season", "week"]):
        by.append(dict(season=int(s), week=int(w), legs=int(len(g)), won=int(g.win.sum()), said=round(float(g.p.mean()), 4)))
    return dict(legs=int(len(L)), won=int(L.win.sum()), said=round(float(L.p.mean()), 4), hit=round(float(L.win.mean()), 4),
                parlays=int(len(pars)), parlays_won=int(pars.won.sum()) if len(pars) else 0,
                parlays_said=round(float(pars.p.mean()), 4) if len(pars) else None, weeks=by)


def alt_prices(season, week, root=Path("data/odds_alt")):
    """The latest DraftKings alternate solo ladder pulled this week (Over prices only), if any: player, line, over_odds."""
    d = Path(root) / str(season) / f"wk{int(week):02d}"
    files = sorted(d.glob("*.csv")) if d.exists() else []
    if not files:
        return None
    A = pd.read_csv(files[-1])
    A = A[A.market == "player_solo_tackles_alternate"]
    return A.sort_values("pulled_at").drop_duplicates(["player", "line"], keep="last")[["player", "line", "over_odds"]] if len(A) else None


def build(season, week, games, out_status=None):
    """The daily's and every pull's step: build the board from the saved Baseboard state and log its legs. The caller writes
    it to the site (`altlines.json`)."""
    try:
        _, F = BB.load()
    except Exception:  # noqa: BLE001
        F = None
    if F is not None and "week" in F.columns:
        F = F[F.week == week]
    B = board(F, games, season, week, out_status=out_status, alt_prices=alt_prices(season, week))
    L = log_legs(B, season, week) if B["legs"] else (pd.read_csv(LEGS) if LEGS.exists() else None)
    B["parlays"] = week_parlays(L, season, week)      # the days' parlays as fixed at kickoff, with results; B["parlay"] is the next one
    nxt = B.get("parlay")
    if nxt:
        fixed = [x for x in B["parlays"] if x["day"] == nxt["day"]]
        if fixed:
            B["parlay"] = fixed[0]
    B["record"] = record()
    B["generated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    return B
