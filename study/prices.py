"""How good are the prices? Funds compared with each other, the December source compared with the rest, and price errors put through the model.

Funds buy prices from a few suppliers, so close agreement shows the data is clean. It does not show a bond would trade there.
"""
import json

import numpy as np
import pandas as pd
from desk import bond
from implied_dates import ROOT, TEST, D, ols, panel
from run import load

from tenant_spread.model import spread

SOURCE = "SPDR.*Bloomberg High Yield|SPDR.*High Yield Bond"


def main():
    h = pd.read_csv(ROOT / "data/lending.csv")
    h = h[(h.side == "Long") & (h.face >= 2e5)].copy()
    h["px"] = 100 * h.value / h.face
    s = h[h.date == "2026-09"]
    g = s.groupby("bond").px.agg(funds="size", width=lambda x: x.quantile(.9) - x.quantile(.1),
                                 levels=lambda x: int((x.round(2).value_counts() >= 5).sum()),
                                 two_most_common=lambda x: x.round(2).value_counts(normalize=True).iloc[:2].sum())
    same = h[h.fund.str.contains(SOURCE, case=False, na=False)].copy()
    same["gap"] = same.px - same.set_index(["date", "bond"]).index.map(h.groupby(["date", "bond"]).px.median())
    _, a, raw = panel()
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    t = a[a.date == TEST].reset_index(drop=True)
    bonds, rng, noise = [bond(raw, b, TEST) for b in t.bond], np.random.default_rng(0), {}
    day = D(TEST)
    slope = np.array([spread(b, day, dfs[TEST], p - .5) - spread(b, day, dfs[TEST], p + .5) for b, p in zip(bonds, t.price)])
    for e in (0.25, 1.0, 2.0):
        c = [ols(t.assign(spread=t.spread + slope * rng.normal(0, e, len(t))))[0][2] for _ in range(2000)]
        noise[str(e)] = np.percentile(c, [5, 95]).tolist()
    # The harshest case: every unfinished bond is really worth more than marked. What error halves the cost of delay?
    late = t.years > 0
    cost = ols(t)[0][2]
    grid = np.arange(0, 15, .05)
    halved = next((x for x in grid if ols(t.assign(spread=t.spread - slope * x * t.years / t.years[late].mean()))[0][2] < cost / 2), None)
    out = dict(funds_median=float(g.funds.median()), width_median=float(g.width.median()), width_max=float(g.width.max()), levels_median=float(g.levels.median()),
               two_most_common=float(g.two_most_common.median()), source_rows=len(same), source_gap_abs=float(same.gap.abs().mean()), source_gap_max=float(same.gap.abs().max()),
               source_funds=sorted(same.fund.unique()), noise=noise, error_that_halves_delay=None if halved is None else float(halved), slope_median=float(np.median(slope)))
    (ROOT / "study/prices.json").write_text(json.dumps(out, indent=1) + "\n")
    print(g.round(2).to_string())
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
