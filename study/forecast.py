"""What each bond should do by 30 June 2027 if its site stays on schedule or slips, fixed before any later price.

python study/forecast.py                      writes study/forecast.json
python study/forecast.py score result.csv     scores it; columns: bond, spread, built, tenant_bp (all as of the judging day)
"""
import datetime as dt
import json
import sys

import numpy as np
import pandas as pd
from implied_dates import ROOT, TEST, D
from late import table
from run import load

from tenant_spread.model import Bond, flows

JUDGE = dt.date(2027, 6, 30)
COST = {"low": 148.8, "high": 256.9}                              # frozen: versions 5 and 4
SHARE = 0.293
SLIP = 184                                                        # days


def slope(x, y):
    x = x - x.mean()
    return float((x * (y - y.mean())).sum() / (x**2).sum())


def judge(change, years, rng, n=4000):
    """Slope of the spread change on the change in years left, and how often shuffled dates do as well."""
    b = slope(years, change)
    return b, float(np.mean([slope(rng.permutation(years), change) >= b for _ in range(n)]))


def score(path):
    r = pd.read_csv(path).set_index("bond")
    f = pd.DataFrame(json.loads((ROOT / "study/forecast.json").read_text())["bonds"]).set_index("bond")
    r = r.join(f[["spread_now", "years_now", "tenant_now"]], how="inner")
    left = np.array([max(0, (D(b) - JUDGE).days) / 365.25 for b in r.built])
    b, p = judge((r.spread - r.spread_now - SHARE * (r.tenant_bp - r.tenant_now)).to_numpy(), left - r.years_now.to_numpy(), np.random.default_rng(0))
    print(f"{len(r)} bonds: {b:.0f}bp a year of delay, shuffled dates match {p:.1%}. {'PASS' if b > 0 and p < .1 else 'Right direction, not proof' if b > 0 else 'FAIL'}")


def main():
    t, raw = table()
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    df, asof = dfs[TEST], D(TEST)
    rows = []
    for x in t.itertuples():
        r = raw[x.bond]
        built = D(next((n for d, n in reversed(r.get("revised", [])) if d <= TEST), r["built"]))

        def price(days, cost):
            new = built + dt.timedelta(days=days)
            left = max(0, (new - JUDGE).days) / 365.25
            b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, new)
            k, cf, acc = flows(b, JUDGE)
            return float((cf * df(k) * np.exp(-(x.y + cost * (left - x.yrs)) / 1e4 * k)).sum() - acc)

        p = {k: (price(0, c), price(SLIP if x.yrs > 0 else 0, c)) for k, c in COST.items()}
        rows.append(dict(bond=x.bond, name=r["name"], built=str(built), due=bool(asof < built <= JUDGE), spread_now=x.y, years_now=x.yrs, tenant_now=x.ten, price_now=x.price,
                         on_time=[p["low"][0], p["high"][0]], slips=[p["low"][1], p["high"][1]], slip_costs=[p["low"][0] - p["low"][1], p["high"][0] - p["high"][1]]))
    f = pd.DataFrame(rows)

    # How often would the test pass if the finding were true? Half the unfinished sites slip three to nine months.
    rng = np.random.default_rng(5)

    def chance(true, noise, n=400):
        got = []
        for _ in range(n):
            late = np.where((f.years_now > 0) & (rng.random(len(f)) < .5), rng.uniform(.25, .75, len(f)), 0)
            y = np.maximum(0, f.years_now + late - (JUDGE - asof).days / 365.25) - f.years_now
            b, p = judge((true * y + rng.normal(0, noise, len(f))).to_numpy(), y.to_numpy(), rng, 300)
            got.append((b > 0, b > 0 and p < .1))
        return np.mean(got, axis=0).tolist()

    out = dict(asof=TEST, judged=str(JUDGE), cost=COST, share=SHARE, bonds=rows,
               chance={f"{n}bp of noise": dict(true_low=chance(COST["low"], n), true_high=chance(COST["high"], n), no_effect=chance(0, n)) for n in (50, 80)})
    (ROOT / "study/forecast.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(f[["bond", "built", "price_now", "on_time", "slips", "slip_costs"]].round(1).to_string())
    print(json.dumps(out["chance"], indent=1))


if __name__ == "__main__":
    score(sys.argv[2]) if sys.argv[1:2] == ["score"] else main()
