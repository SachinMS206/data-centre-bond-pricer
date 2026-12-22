"""Two questions from the contracts: how long does the cash last without rent, and can each bond be repaid in 2030 and 2031?

Rent is assumed to rise 3% a year and to leave 90% after site costs, unless data/cash.json says otherwise.
Refinancing cover = rent after costs in the year the bond matures / interest on the debt left, at today's yield on that bond.
"""
import dataclasses
import json

import numpy as np
import pandas as pd
from desk import bond
from implied_dates import ROOT, TEST, D, panel
from run import load

from tenant_spread.model import Bond, flows

GROWTH, MARGIN = 0.03, 0.90


def left_at_maturity(b):
    """Percent of today's face still owed on the last day, after every scheduled repayment."""
    zero = Bond(0.0, b.maturity, b.repay, b.repay_from, b.built)
    t, cf, _ = flows(zero, D(TEST))
    return float(cf[-1])


def ytm(b, price):
    t, cf, acc = flows(b, D(TEST))
    lo, hi = 0.0, 0.6
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (cf / (1 + m / 2) ** (2 * t)).sum() - acc > price else (lo, m)
    return lo


def main():
    _, _, raw = panel()
    load()
    c = json.loads((ROOT / "data/cash.json").read_text())
    t = pd.read_csv(ROOT / "study/today.csv").set_index("bond")
    rows = []
    for k, r in t.iterrows():
        b, size, x = bond(raw, k, TEST), raw[k]["size"], c.get(k, {})
        if "repay" in x:
            b = dataclasses.replace(b, repay=tuple(x["repay"]))
        year = size * (b.coupon + b.repay[0]) / 100                                        # interest plus first-year repayments
        reserve = year / 2 if x.get("reserve_m") == "one payment" else x.get("reserve_m")
        left, y = left_at_maturity(b), ytm(b, r.price)
        row = dict(bond=k, name=raw[k]["name"], tenant=r.tenant, maturity=raw[k]["maturity"], left_m=size * left / 100, yield_pct=100 * y,
                   months=12 * reserve / year if reserve else np.nan, window=(x.get("window") or [np.nan])[0])
        if "rent" in x:
            total, years = x["rent"]
            start = total / sum((1 + GROWTH) ** i for i in range(int(years)))
            age = max(0, (b.maturity - b.built).days / 365.25)
            noi = start * (1 + GROWTH) ** age * x.get("margin", MARGIN)
            row |= dict(break_even_rate=100 * noi / row["left_m"], cover=noi / (row["left_m"] * y))
        rows.append(row)
    o = pd.DataFrame(rows)
    q = pd.PeriodIndex(o.maturity, freq="Q").astype(str)
    out = dict(face_bn=sum(raw[k]["size"] for k in t.index) / 1000, due_bn=o.left_m.sum() / 1000, share_left_pct=100 * o.left_m.sum() / sum(raw[k]["size"] for k in t.index),
               by_quarter_bn={a: float(v) / 1000 for a, v in o.groupby(q).left_m.sum().items()}, months_range=[o.months.min(), o.months.max()],
               months_median=o.months.median(), bonds_with_reserve=int(o.months.notna().sum()), cover_tested=int(o.cover.notna().sum()),
               below_one=o[o.cover < 1].name.tolist(), below_1_2=o[o.cover < 1.2].name.tolist())
    o.sort_values("cover").round(3).to_csv(ROOT / "study/cash.csv", index=False)
    (ROOT / "study/cash.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(o.sort_values("cover").drop(columns=["name"]).round(2).to_string(index=False))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
