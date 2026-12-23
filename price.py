"""Price one data-centre bond from a few numbers.

python price.py --tenant 965 --finish 2027-06-30 --coupon 7 --maturity 2031-06-15 --debt 10.6

tenant: the tenant's five-year credit spread in bp. debt: $m of debt per megawatt; leave it out to use only the simple version.
Uses 21 December 2026 rates and the frozen numbers in DETAILS.md. Research, not a quote.
"""
import argparse
import datetime as dt
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "study")]

from run import load  # noqa: E402

from tenant_spread.model import Bond, flows  # noqa: E402

DAY = "2026-12-21"
SIMPLE, DEBT = (175.5, .2562, 256.9), (-19.7, .293, 148.8, 21.64)


def estimate(tenant, finish, coupon, maturity, debt=None, repay=0.0, slip_months=0):
    """Spread in bp and clean price for each version of the model."""
    asof = dt.date.fromisoformat(DAY)
    built = finish + dt.timedelta(days=round(slip_months * 30.4375))
    years = max(0, (built - asof).days / 365.25)
    df = load(extra=True, new=True, clean=True, fixed=True)[1][DAY]
    t, cash, accrued = flows(Bond(coupon, maturity, (repay, 0.0), None, built), asof)
    spreads = {"tenant and delay": SIMPLE[0] + SIMPLE[1] * tenant + SIMPLE[2] * years}
    if debt is not None:
        spreads["with debt"] = DEBT[0] + DEBT[1] * tenant + DEBT[2] * years + DEBT[3] * debt
    return {k: (s, float((cash * df(t) * np.exp(-s / 1e4 * t)).sum() - accrued)) for k, s in spreads.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tenant", type=float, required=True)
    p.add_argument("--finish", type=dt.date.fromisoformat, required=True)
    p.add_argument("--coupon", type=float, required=True)
    p.add_argument("--maturity", type=dt.date.fromisoformat, required=True)
    p.add_argument("--debt", type=float)
    p.add_argument("--repay", type=float, default=0.0, help="percent of the bond repaid each year once the site is finished")
    a = vars(p.parse_args())
    now, late = estimate(**a), estimate(**a, slip_months=6)
    for k, (s, px) in now.items():
        print(f"{k:17} {s:4.0f}bp   price {px:6.1f}   six months later {late[k][0]:4.0f}bp   price {late[k][1]:6.1f}   ({late[k][1] - px:+.1f})")


if __name__ == "__main__":
    main()
