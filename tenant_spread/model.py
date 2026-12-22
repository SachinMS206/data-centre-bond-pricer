"""Price a data-centre project bond from three sources of risk.

Expected losses build up at a yearly rate
    rate(t) = keep * tenant_hazard  +  market * BB_spread  +  build * (1 if unfinished)

* tenant: the tenant's default rate, from its own CDS or bonds, times `keep`:
  the share of value bondholders lose when a tenant defaults. It is below 1
  because a tenant in bankruptcy can keep the lease, and a building can be re-let.
* market: what any BB-rated bond pays, scaled.
* build: extra yearly cost while the building is unfinished.

Every promised payment is discounted at risk-free rates and at that rate.
Call options are ignored. Units: years, per 100 of face, rates as decimals.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import numpy as np

RECOVERY = 0.40


@dataclass(frozen=True)
class Bond:
    coupon: float          # percent a year
    maturity: dt.date
    repay: tuple[float, float] = (0.0, 0.0)   # first-year percent of face a year, yearly step
    repay_from: dt.date | None = None
    built: dt.date | None = None


def flows(b: Bond, asof: dt.date) -> tuple[np.ndarray, np.ndarray, float]:
    """Years to each payment, amount per 100 outstanding today, and accrued interest."""
    dates, y, m = [], b.maturity.year, b.maturity.month
    d = b.maturity
    while d > asof:
        dates.append(d)
        y, m = (y, m - 6) if m > 6 else (y - 1, m + 6)
        d = dt.date(y, m, min(b.maturity.day, 28))
    dates.reverse()
    start = b.repay_from or (b.built or b.maturity)
    left, t, cf = 100.0, [], []
    for d in dates:
        pay = 0.0
        if b.repay[0] and d >= start:
            pay = min(left, (b.repay[0] + b.repay[1] * int((d - start).days / 365.25)) / 2)
        if d == b.maturity:
            pay = left
        t.append((d - asof).days / 365.25)
        cf.append(left * b.coupon / 200 + pay)
        left -= pay
    accrued = b.coupon / 2 * (1 - min(1.0, (dates[0] - asof).days / 182.5))
    return np.array(t), np.array(cf), accrued


def hazard(spread_bp: float, recovery: float = RECOVERY) -> float:
    """Yearly default rate implied by a credit spread."""
    return spread_bp / 1e4 / (1 - recovery)


def clean_price(b: Bond, asof: dt.date, df, tenant_bp: float, bb_spread: float, keep: float, market: float,
                build: float) -> float:
    t, cf, acc = flows(b, asof)
    unfinished = max(0.0, (b.built - asof).days / 365.25) if b.built else 0.0
    risk = (keep * hazard(tenant_bp) + market * bb_spread) * t + build * np.minimum(t, unfinished)
    return float((cf * df(t) * np.exp(-risk)).sum() - acc)


def spread(b: Bond, asof: dt.date, df, price: float) -> float:
    """Constant extra yield, in bp, that reprices the bond with its scheduled repayments."""
    t, cf, acc = flows(b, asof)
    lo, hi = -0.05, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (cf * df(t) * np.exp(-mid * t)).sum() - acc > price else (lo, mid)
    return 1e4 * lo


def average_life(b: Bond, asof: dt.date) -> float:
    zero = Bond(0.0, b.maturity, b.repay, b.repay_from, b.built)
    t, cf, _ = flows(zero, asof)
    return float((t * cf).sum() / cf.sum())
