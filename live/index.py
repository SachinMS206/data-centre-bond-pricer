"""The lateness index: what the market charges today for one more year of building, in bp, from the day's prices.

Each day: spread = base + a x tenant's spread + b x years to finish + c x debt per megawatt, fitted across the bonds.
The index is b. Tenant spreads and the risk-free curve stay at 21 December 2026, because free daily readings do not exist,
so a general move in rates lands in the base, not the index. A tenant's own bad news can leak in; the tenant column shows that.
"""
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "study")]

from implied_dates import TEST, D  # noqa: E402
from late import table  # noqa: E402
from run import load  # noqa: E402

from tenant_spread.model import Bond, spread  # noqa: E402

FEWEST = 15


def index(day, prices, t, raw, df):
    X, y = [], []
    for x in t.itertuples():
        if x.bond in prices:
            r = raw[x.bond]
            built = D(TEST) + dt.timedelta(days=round(x.yrs * 365.25))
            b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(r["built"]))
            X.append([1, x.ten, max(0, (built - D(day)).days) / 365.25, x.owe])
            y.append(spread(b, D(day), df, prices[x.bond]))
    if len(y) < FEWEST:
        return None
    b = np.linalg.lstsq(np.array(X, float), np.array(y), rcond=None)[0]
    return len(y), round(float(b[2]), 1), round(float(b[1]), 3), round(float(np.mean(y)), 1)


def main():
    days = {}
    for r in csv.DictReader((HERE / "prices.csv").open()):
        days.setdefault(r["date"], {})[r["bond"]] = float(r["price"])
    t, raw = table()
    df = load(extra=True, new=True, clean=True, fixed=True)[1][TEST]
    # Bonds this fund does not hold, or that joined the file later, keep their 21 December price on that day only.
    days[TEST] = dict(zip(t.bond, t.price)) | days.get(TEST, {})
    rows = [(d, *i) for d, p in sorted(days.items()) if (i := index(d, p, t, raw, df))]
    with (HERE / "index.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "bonds", "lateness_index_bp", "tenant_share", "average_spread_bp"])
        w.writerows(rows)
    note = HERE / "latest.md"
    text = note.read_text().split("**Lateness index:**")[0].rstrip()
    last = rows[-1]
    text += f"\n\n**Lateness index:** {last[2]:.0f}bp for each year left to build, from {last[1]} bonds" + (f" ({last[2] - rows[-2][2]:+.0f} on the day, {last[2] - rows[0][2]:+.0f} since {rows[0][0]})" if len(rows) > 1 else "") + ".\n"
    note.write_text(text)
    print(*last)


if __name__ == "__main__":
    main()
