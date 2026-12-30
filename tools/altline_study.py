"""The alternate-line ladder's evidence: how often a defender stays under (or goes over) every solo line, k.5, not just
the book's one line, and a calibration of the Baseboard's chance for each rung.

Reads the scored rows `tools/baseboard_study.py` writes (one row per lined player-game with the Baseboard's pieces and
the actual count). For every solo line from 0.5 to 12.5 it builds the Under and the Over with four features: the raw
chance (`baseboard.p_over_raw`), the chance in a busy game for an Under or a quiet one for an Over (plays one plays-model
miss away), a settled role, and the snap share's swing. A logistic regression per side is fitted walk-forward by
season (train on every earlier season, test on the next) and scored by band; the last fit, on every season, is the one
printed for `config.ALTLINES["cal"]`.

    python tools/altline_study.py SCORED_PARQUET
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import altlines as AL  # noqa: E402
from pipeline import baseboard as BB  # noqa: E402


def rungs(R):
    """Every Under k.5 and Over k.5 of each lined solo player-game, with the four features and the result."""
    R = R[R.kind == "solo"].drop_duplicates(["season", "week", "name_key"]).copy()
    R["role"] = BB.settled_role(R)
    out = []
    for line in AL.LINES:
        for side in ("Under", "Over"):
            raw, stress = AL.raw_chances(R, line, side)
            win = (R.actual < line) if side == "Under" else (R.actual > line)
            out.append(pd.DataFrame(dict(season=R.season.values, week=R.week.values, name_key=R.name_key.values, side=side, line=line,
                                         raw=raw, stress=stress, role=R.role, pct_sd=R.pct_sd.values, win=win.values.astype(int))))
    A = pd.concat(out, ignore_index=True)
    return A[(A.raw >= AL.RAW_MIN) & (A.raw < AL.RAW_MAX)].copy()


def fit(d):
    m = LogisticRegression(C=10, max_iter=2000).fit(AL.features(d.raw.values, d.stress.values, d.role.values, d.pct_sd.values), d.win)
    return [round(float(m.intercept_[0]), 4)] + [round(float(c), 4) for c in m.coef_[0]]


def main():
    A = rungs(pd.read_parquet(sys.argv[1]))
    seasons = sorted(A.season.unique())
    bins = [0.5, 0.7, 0.8, 0.85, 0.9, 0.93, 0.95, 0.97, 0.98, 1.0]
    for s in seasons[1:]:
        for side in ("Under", "Over"):
            tr, te = A[(A.season < s) & (A.side == side)], A[(A.season == s) & (A.side == side)].copy()
            te["p"] = AL.calibrated(te.raw.values, te.stress.values, te.role.values, te.pct_sd.values, side, cal={side: fit(tr)})
            te["grade"] = AL.grade(te.p.values, te.role.values)
            tb = te.groupby(pd.cut(te.p, bins), observed=True).agg(n=("win", "size"), said=("p", "mean"), hit=("win", "mean")).round(3)
            top = te[te.grade >= 9.8]
            print(f"\n{s} {side} (trained on {seasons[0]}-{s - 1}): {len(te)} rungs; grade 9.8+: {len(top)} said {top.p.mean():.3f} hit {top.win.mean():.3f}")
            print(tb.to_string())
    print("\nconfig.ALTLINES['cal'] (every season):", {side: fit(A[A.side == side]) for side in ("Under", "Over")})


if __name__ == "__main__":
    main()
