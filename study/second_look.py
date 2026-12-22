"""Do other fund managers' prices and satellite-based finish dates give the same answer?"""
import json

import numpy as np
import pandas as pd
from implied_dates import ROOT, TEST, D
from late import COLS, fit, table
from run import load

from tenant_spread.model import Bond, spread


def main():
    t, raw = table()
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    p = pd.read_csv(ROOT / "data/second_prices.csv")
    sat = {k: v for k, v in json.loads((ROOT / "data/satellite_dates.json").read_text()).items() if k != "about"}
    other = p.groupby("bond").price.mean()

    def refit(prices, dates):
        s = t.copy()
        for i, x in s.iterrows():
            r = raw[x.bond]
            if not (prices and x.bond in other.index) and not (dates and x.bond in sat):
                continue
            built = sat[x.bond][0] if dates and x.bond in sat else next((n for d, n in reversed(r.get("revised", [])) if d <= TEST), r["built"])
            if dates and x.bond in sat:
                s.loc[i, "yrs"] = (D(built) - D(TEST)).days / 365.25
            b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(built))
            s.loc[i, "y"] = spread(b, D(TEST), dfs[TEST], other[x.bond] if prices and x.bond in other.index else x.price)
        return {m: fit(s, COLS[m])[0][2] for m in ("tenant and delay", "all three")}

    ours = t.set_index("bond").price
    gap = (other - ours[other.index]).abs()
    days = {k: (D(v[0]) - D(raw[k]["built"])).days for k, v in sat.items()}
    out = dict(bonds=len(other), managers=int(p.manager.nunique()), typical_gap=float(gap.median()), largest_gap=[gap.idxmax(), float(gap.max())],
               average_signed_gap=float((other - ours[other.index]).mean()), gaps=gap.round(3).to_dict(), date_gap_days=days, typical_date_gap=float(np.median(np.abs(list(days.values())))),
               ours=refit(False, False), other_prices=refit(True, False), satellite_dates=refit(False, True), both=refit(True, True))
    (ROOT / "study/second_look.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
