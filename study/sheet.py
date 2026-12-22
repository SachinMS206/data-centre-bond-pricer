"""The desk's run sheet: yield, risk, carry and cushion for each bond on 21 December 2026.

yield_worst: lowest yield to maturity or to any early repayment date with a known price.
cs01: dollars lost on $10m face if the spread rises 1bp.
carry: six months of coupon, price drift and repayments, minus funding at the risk-free rate. Spread unchanged.
since_october: change in spread from 31 October.
cushion: how far the spread can rise in six months before the holder is behind. No default, no trading costs.
"""
import datetime as dt
import json

import numpy as np
import pandas as pd
from audit import to_worst
from desk import bond
from implied_dates import ROOT, TEST, D, terms
from run import load
from scipy.optimize import brentq
from trades import bond_at, carry

from tenant_spread.model import flows

DAYS = 182


def repaid(b):
    """Face repaid per 100 before the horizon."""
    t, cf, _ = flows(b, D(TEST))
    left = 100.0
    for x in cf[t <= DAYS / 365.25]:
        left -= x - left * b.coupon / 200
    return 100 - left


def six_months(b, p, df, s):
    q = repaid(b)
    return q + (1 - q / 100) * bond_at(b, D(TEST) + dt.timedelta(DAYS), df, s) - p + carry(b, p, df, DAYS / 365.25)


def main():
    raw, m = terms(), json.loads((ROOT / "study/today.json").read_text())
    df = load(extra=True, new=True, clean=True)[1][TEST]
    calls = json.loads((ROOT / "data/calls.json").read_text())
    rows = []
    for k, r in pd.read_csv(ROOT / "study/today.csv").set_index("bond").iterrows():
        b = bond(raw, k, TEST)
        c = [(d, p) for d, p in calls.get(k, [])]
        # With a flat curve at zero, to_worst returns the continuously compounded yield.
        y = to_worst(b, r.price, lambda t: np.ones_like(np.asarray(t, float)), c) / 1e4
        cs = 1e5 * (bond_at(b, D(TEST), df, r.spread - .5) - bond_at(b, D(TEST), df, r.spread + .5))
        g = six_months(b, r.price, df, r.spread)
        cushion = brentq(lambda x: six_months(b, r.price, df, r.spread + x), -500, 3000)
        rows.append(dict(bond=k, name=raw[k]["name"], tenant=r.tenant, price=r.price, yield_worst=200 * (np.exp(y / 2) - 1), spread=r.spread, cs01=cs,
                         carry=g, cushion=cushion, delay_100bp=-cs * 100 * r.years_left, slip_six_months=-cs * m["cost"] / 2 * (r.years_left > 0)))
    t = pd.DataFrame(rows).sort_values("cushion", ascending=False)
    h = pd.read_csv(ROOT / "study/implied_dates.csv").pivot(index="bond", columns="date", values="spread")
    t["since_october"] = t.bond.map(h[TEST] - h["2026-10-31"])
    t.round(3).to_csv(ROOT / "study/sheet.csv", index=False)
    print(t.drop(columns=["name"]).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
