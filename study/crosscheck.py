"""Does the pricing code agree with QuantLib, a library banks use? Needs `pip install QuantLib`."""
import json

import numpy as np
import QuantLib as ql
from implied_dates import ROOT, TEST, D
from late import table
from run import load

from tenant_spread.model import Bond, flows, spread


def main():
    t, raw = table()
    df = load(extra=True, new=True, clean=True, fixed=True)[1][TEST]
    q = lambda d: ql.Date(d.day, d.month, d.year)  # noqa: E731
    today, count = D(TEST), ql.Actual365Fixed()
    ql.Settings.instance().evaluationDate = q(today)
    # The same discount factors, handed over as a daily curve.
    dates = [q(today) + i for i in range(0, 365 * 25, 7)]
    curve = ql.DiscountCurve(dates, [float(df((d - q(today)) / 365.25)) for d in dates], count, ql.NullCalendar())
    rows = []
    for x in t.itertuples():
        r = raw[x.bond]
        b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(r["built"]))
        years, cash, acc = flows(b, today)
        legs = [ql.SimpleCashFlow(float(c), q(today) + round(float(y) * 365.25)) for y, c in zip(years, cash)]
        mine = spread(b, today, df, x.price)
        theirs = 1e4 * ql.CashFlows.zSpread(legs, x.price + acc, curve, count, ql.Continuous, ql.Annual, True, q(today), q(today), 1e-10, 200, 0.03)
        # Payment dates and amounts for a plain bond, built by QuantLib from the terms alone.
        plain = ql.FixedRateBond(0, 100.0, ql.Schedule(q(today) - ql.Period(1, ql.Years), q(b.maturity), ql.Period(6, ql.Months), ql.NullCalendar(), ql.Unadjusted, ql.Unadjusted, ql.DateGeneration.Backward, False), [b.coupon / 100], ql.Thirty360(ql.Thirty360.USA))
        owed = [(c.date() - q(today)) / 365.25 for c in plain.cashflows() if c.date() > q(today)][:-1]
        rows.append({"bond": x.bond, "mine": mine, "quantlib": theirs, "gap": mine - theirs, "payments_match": len(owed) == len(years) and max(abs(np.array(owed) - years)) < 4 / 365})
    out = {"bonds": len(rows), "largest_gap_bp": max(abs(r["gap"]) for r in rows), "payment_dates_match": sum(r["payments_match"] for r in rows), "rows": rows}
    (ROOT / "study/crosscheck.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print({k: v for k, v in out.items() if k != "rows"}, [r["bond"] for r in rows if not r["payments_match"]])


if __name__ == "__main__":
    main()
