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
LEGS = Path("data/alt_value_legs.csv")   # the value legs and tickets, as they stood at each game's kickoff, graded after it
LEG_COLS = ["season", "week", "day", "game", "kickoff", "player", "player_id", "team", "opp", "side", "line", "p", "grade", "mu",
            "price", "src", "edge", "band", "ticket", "made_at", "actual", "win"]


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


def _dec(a):
    a = np.asarray(a, float)
    return np.where(a > 0, 1 + a / 100.0, 1 + 100.0 / -a)


def _american(dec):
    dec = np.asarray(dec, float)
    return np.where(dec >= 2, np.round((dec - 1) * 100), -np.round(100 / (dec - 1))).astype(int)


def under_prices(L, alt=None, book=None):
    """The price of each Under rung: a book's own Under where one posts that line (the best of them), else the complement
    of DraftKings' alternate Over with the margin a book adds (`under_margin`), marked as an estimate."""
    from pipeline.sources import norm_name
    P = _P()
    L = L.copy()
    L["price"], L["src"] = np.nan, None
    L["_nk"] = L.player.map(norm_name)               # "Jessie Bates III" at the book, "Jessie Bates" in the stats
    key = lambda d: d.assign(_nk=d.player.map(norm_name)).drop(columns="player").drop_duplicates(["_nk", "line"])
    if alt is not None and len(alt):
        L = L.merge(key(alt).rename(columns={"over_odds": "dk_over"}), on=["_nk", "line"], how="left")
        imp = 1 / _dec(L.dk_over.values) if L.dk_over.notna().any() else np.full(len(L), np.nan)
        q = 1 - imp + P["under_margin"]
        ok = (L.side == "Under") & L.dk_over.notna() & (q > 0.05) & (q < 0.995)
        L.loc[ok, "price"] = _american(1 / q[ok.values])
        L.loc[ok, "src"] = "DraftKings ladder (est.)"
    else:
        L["dk_over"] = np.nan
    if book is not None and len(book):
        L = L.merge(key(book).rename(columns={"under_odds": "_bk", "book": "_bkn"}), on=["_nk", "line"], how="left")
        real = (L.side == "Under") & L._bk.notna()
        L.loc[real, "price"] = L.loc[real, "_bk"]
        L.loc[real, "src"] = L.loc[real, "_bkn"]
        L = L.drop(columns=["_bk", "_bkn"])
    L["edge"] = np.where(L.price.notna(), L.p * _dec(L.price.fillna(-110).values) - 1, np.nan)
    return L.drop(columns="_nk")


def board(F, games, season, week, out_status=None, alt_prices=None, book_prices=None, now=None):
    """The week's alternate-line board for the site: every defender with a real role (min_share of the snaps expected), his
    rungs with their prices; the value legs (an Under the model makes worth edge_min more than its price, settled roles);
    and the next slate day's tickets, one leg a game, chosen by edge (`config.ALTLINES["tickets"]`)."""
    P = _P()
    now = now or dt.datetime.now(dt.timezone.utc)
    G = _games(games, season, week, now)
    empty = dict(players=[], legs=[], tickets=[], priced=False, settings=_settings())
    if F is None or len(F) == 0 or not G:
        return empty
    F = F[(F.kind == "solo") & F.team.isin(G) & (F.pct_exp >= P["min_share"])].copy()
    out_status = out_status or {}
    F = F[~F.apply(lambda r: str(out_status.get((r.team, r.player), "")).lower() in ("out", "doubtful", "ir", "inactive"), axis=1)] if len(F) else F
    L = ladder(F)
    if L.empty:
        return empty
    L["opp"] = L.team.map(lambda t: G[t][0])
    L["kickoff"] = L.team.map(lambda t: G[t][1].isoformat())
    L["game"] = L.team.map(lambda t: G[t][2])
    L["day"] = [day_of(k) for k in L.kickoff]
    L = under_prices(L, alt_prices, book_prices)
    players = []
    for (pl, tm), g in L.groupby(["player", "team"], sort=False):
        f = g.iloc[0]
        rungs = [dict(side=r.side, line=float(r.line), p=round(float(r.p), 4), grade=float(r.grade), fair=int(r.fair),
                      price=None if pd.isna(r.price) else int(r.price), src=r.src if isinstance(r.src, str) else None,
                      edge=None if pd.isna(r.edge) else round(float(r.edge), 4),
                      dk=None if r.side != "Over" or pd.isna(r.dk_over) else int(r.dk_over)) for r in g.sort_values(["side", "line"]).itertuples()]
        players.append(dict(player=pl, player_id=f.player_id, team=tm, opp=f.opp, group=f.group, kickoff=f.kickoff, game=f.game,
                            mu=round(float(f.mu), 2), share=round(float(f.pct_exp), 2), settled=bool(f.role), rungs=rungs))
    players.sort(key=lambda d: (d["kickoff"], d["team"], -d["mu"]))
    # the value legs: per player and ticket band, the Under with the largest edge, settled roles only
    V = L[(L.side == "Under") & L.role & L.price.notna() & (L.edge >= P["edge_min"])].copy()
    V["band"] = None
    for name, t in P["tickets"].items():
        V.loc[(V.price <= t["hi"]) & (V.price > t["lo"]), "band"] = name
    V = V[V.band.notna()].sort_values("edge", ascending=False).drop_duplicates(["player", "team", "band"])
    legs = V.sort_values(["kickoff", "edge"], ascending=[True, False])
    # the tickets: the next slate day (Edmonton) with two or more games still to kick off; per band, one leg a game, the
    # largest edges, exactly as many legs as the band's ticket takes
    open_ = legs[pd.to_datetime(legs.kickoff, utc=True) > pd.Timestamp(now)]
    allg = L[pd.to_datetime(L.kickoff, utc=True) > pd.Timestamp(now)].groupby("day").game.nunique()
    days = sorted(allg[allg >= 2].index)
    tickets = []
    if days:
        d0 = days[0]
        for name, t in P["tickets"].items():
            x = open_[(open_.day == d0) & (open_.band == name)].sort_values("edge", ascending=False).drop_duplicates("game").head(t["legs"])
            if len(x) == t["legs"]:
                tickets.append(_ticket(name, t, d0, x.sort_values("kickoff")))
    return dict(players=players, legs=_recs(legs), tickets=tickets, priced=bool(L.price.notna().any()), settings=_settings())


def _settings():
    P = _P()
    return dict(ten=P["ten"], cap=P["unsettled_cap"], min_share=P["min_share"], edge_min=P["edge_min"], margin=P["under_margin"],
                tickets={k: dict(v) for k, v in P["tickets"].items()})


def _recs(d):
    return [dict(player=r.player, player_id=r.player_id, team=r.team, opp=r.opp, kickoff=r.kickoff, day=r.day, game=r.game, side=r.side,
                 line=float(r.line), p=round(float(r.p), 4), grade=float(r.grade), fair=int(fair(r.p)), mu=round(float(r.mu), 2),
                 price=int(r.price), src=r.src if isinstance(r.src, str) else None, edge=round(float(r.edge), 4), band=r.band) for r in d.itertuples()]


def _ticket(name, t, day, x):
    dec = float(np.prod(_dec(x.price.values)))
    pp = float(np.prod(x.p))
    return dict(kind=name, title=t["title"], day=str(day), legs=_recs(x), p=round(pp, 4), price=int(_american(dec)), dec=round(dec, 4),
                ev=round(pp * dec - 1, 4), fair=int(fair(pp)))


def log_legs(B, season, week, now=None, path=LEGS):
    """Keep the value legs as they stand: a game not yet kicked off has its rows replaced; one that has kicked off is
    frozen, so the record is what the board said, at its price, at kickoff. A day's tickets are fixed at its first kickoff."""
    now = pd.Timestamp(now or dt.datetime.now(dt.timezone.utc))
    old = pd.read_csv(path) if Path(path).exists() else pd.DataFrame(columns=LEG_COLS)
    if len(old) and "ticket" not in old.columns:
        old = pd.DataFrame(columns=LEG_COLS)
    if len(old):
        old["ticket"] = old.ticket.fillna("").astype(str)
        this = (old.season == season) & (old.week == week)
        started = pd.to_datetime(old.kickoff, utc=True, errors="coerce") <= now
        locked = set(zip(old.day[this & started & (old.ticket != "")], old.ticket[this & started & (old.ticket != "")]))
        fixed = pd.Series([(d, t) in locked for d, t in zip(old.day, old.ticket)], index=old.index)
        keep = old[~this | started | fixed]          # a fixed ticket keeps every leg, its later games too
    else:
        locked, keep = set(), old
    on = {(d["player"], d["line"]): x["kind"] for x in B.get("tickets", []) for d in x["legs"]}
    new = [dict(season=season, week=week, day=d["day"], game=d["game"], kickoff=d["kickoff"], player=d["player"], player_id=d["player_id"], team=d["team"],
                opp=d["opp"], side=d["side"], line=d["line"], p=d["p"], grade=d["grade"], mu=d["mu"], price=d["price"], src=d["src"], edge=d["edge"],
                band=d["band"], ticket=on.get((d["player"], d["line"]), ""), made_at=now.isoformat(timespec="minutes"), actual=np.nan, win=np.nan)
           for d in B.get("legs", []) if pd.Timestamp(d["kickoff"]) > now]
    for r in new:
        if (r["day"], r["ticket"]) in locked:        # that day's ticket of this kind was fixed at its first kickoff
            r["ticket"] = ""
    frozen = set(zip(keep.season, keep.week, keep.player, keep.band)) if len(keep) else set()
    new = [r for r in new if (r["season"], r["week"], r["player"], r["band"]) not in frozen]
    out = pd.concat([keep, pd.DataFrame(new, columns=LEG_COLS)], ignore_index=True) if new else keep
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out[LEG_COLS].to_csv(path, index=False)
    return out


def grade_legs(pw, path=LEGS):
    """Fill each logged leg's official solo count from the player-week table once it is there."""
    if not Path(path).exists() or pw is None or len(pw) == 0:
        return None
    L = pd.read_csv(path)
    if L.empty or "ticket" not in L.columns:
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


def week_tickets(L, season, week):
    """This week's tickets as logged (fixed at each day's first kickoff), with each leg's result once graded."""
    if L is None or len(L) == 0 or "ticket" not in L.columns:
        return []
    W = L[(L.season == season) & (L.week == week) & (L.ticket.fillna("").astype(str) != "")]
    out = []
    T = _P()["tickets"]
    for (day, kind), g in W.groupby(["day", "ticket"]):
        g = g.sort_values("kickoff")
        t = _ticket(kind, T.get(kind, dict(title=kind)), day, g)
        for leg, r in zip(t["legs"], g.itertuples()):
            leg.update(actual=None if pd.isna(r.actual) else float(r.actual), win=None if pd.isna(r.win) else bool(r.win))
        t["result"] = "Loss" if any(x["win"] is False for x in t["legs"]) else "Win" if all(x["win"] for x in t["legs"]) else None
        out.append(t)
    return out


def record(path=LEGS):
    """The value legs' and tickets' record: said against hit, and the return at the logged price, 1 unit a bet."""
    if not Path(path).exists():
        return None
    L = pd.read_csv(path)
    if "ticket" not in L.columns:
        return dict(legs=0)
    L = L[L.win.notna()]
    if L.empty:
        return dict(legs=0)
    ret = np.where(L.win == 1, _dec(L.price.values) - 1, -1.0)
    out = dict(legs=int(len(L)), won=int(L.win.sum()), said=round(float(L.p.mean()), 4), hit=round(float(L.win.mean()), 4),
               units=round(float(ret.sum()), 2), tickets={})
    T = L[L.ticket.fillna("").astype(str) != ""]
    for kind, g in T.groupby("ticket"):
        k = g.groupby(["season", "week", "day"]).agg(won=("win", "min"), p=("p", "prod"), dec=("price", lambda a: float(np.prod(_dec(a.values)))))
        u = np.where(k.won == 1, k.dec - 1, -1.0)
        out["tickets"][kind] = dict(n=int(len(k)), won=int(k.won.sum()), said=round(float(k.p.mean()), 4), units=round(float(u.sum()), 2))
    return out


def alt_prices(season, week, root=Path("data/odds_alt")):
    """The latest DraftKings alternate solo ladder pulled this week (Over prices only), if any: player, line, over_odds."""
    d = Path(root) / str(season) / f"wk{int(week):02d}"
    files = sorted(d.glob("*.csv")) if d.exists() else []
    if not files:
        return None
    A = pd.concat([pd.read_csv(f) for f in files[-6:]], ignore_index=True)
    A = A[A.market == "player_solo_tackles_alternate"]
    if "commence_time" in A.columns:
        A = A[pd.to_datetime(A.commence_time, utc=True, errors="coerce") > pd.Timestamp.now(tz="UTC")]
    return A.sort_values("pulled_at").drop_duplicates(["player", "line"], keep="last")[["player", "line", "over_odds"]] if len(A) else None


def book_prices(season, week):
    """Each solo line's best Under price this week among the books on the regular pull: player, line, under_odds, book."""
    try:
        from pipeline import odds as O
        S = O.upcoming_only(O.latest_lines(season, week))
    except Exception:  # noqa: BLE001
        return None
    if S is None or len(S) == 0:
        return None
    S = S[(S.market == "player_solo_tackles") & S.under_odds.notna()]
    if S.empty:
        return None
    S = S.assign(_d=_dec(S.under_odds.values)).sort_values("_d", ascending=False).drop_duplicates(["player", "line"])
    return S[["player", "line", "under_odds", "book"]]


def build(season, week, games, out_status=None):
    """The daily's and every pull's step: build the board from the saved Baseboard state and the week's prices, and log its
    legs. The caller writes it to the site (`altlines.json`)."""
    try:
        _, F = BB.load()
    except Exception:  # noqa: BLE001
        F = None
    if F is not None and "week" in F.columns:
        F = F[F.week == week]
    B = board(F, games, season, week, out_status=out_status, alt_prices=alt_prices(season, week), book_prices=book_prices(season, week))
    L = log_legs(B, season, week) if B["legs"] else (pd.read_csv(LEGS) if LEGS.exists() else None)
    fixed = week_tickets(L, season, week)            # the days' tickets as fixed at kickoff, with results
    days = {t["day"] for t in B["tickets"]}
    B["tickets"] = [t for t in fixed if t["day"] in days and any(x["kind"] == t["kind"] for x in B["tickets"])] or B["tickets"]
    B["past"] = [t for t in fixed if t["day"] not in days]
    B["record"] = record()
    B["generated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    return B
