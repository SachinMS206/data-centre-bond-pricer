"""Could the three numbers have priced a new bond on the day it launched?

Uses the nearest date's fit with the new bond left out. The rival guess is the average spread of the others.
"""
import json

import pandas as pd
from implied_dates import ROOT, D, ols, panel
from run import load

from tenant_spread.model import Bond, spread


def main():
    _, a, raw = panel()
    _, dfs, _ = load(extra=True, new=True, clean=True)
    rows = []
    for x in json.loads((ROOT / "data/new_deals.json").read_text()):
        r = {**raw[x["bond"]], **x} if x["bond"] else x
        day, c = D(x["priced"]), x["coefs"]
        t = a[(a.date == c) & (a.bond != x["bond"])]
        b = Bond(r["coupon"], D(r["maturity"]), tuple(r.get("repay", (0, 0))), None, D(r["built"]))
        actual = spread(b, day, dfs[c], x["issue"])
        z = ols(t)[0]
        ten = a[(a.date == c) & (a.tenant == r["tenant"])].tenant_bp.iloc[0]
        years = (D(r["built"]) - day).days / 365.25
        fair = z[0] + z[1] * ten + z[2] * years
        rows.append(dict(name=x["name"], priced=x["priced"], actual=actual, model=fair, average=t.spread.mean(), bonds=len(t),
                         coupon_model=r["coupon"] + (fair - actual) / 100, coupon=r["coupon"]))
    t = pd.DataFrame(rows)
    out = dict(deals=rows, model_miss=float((t.model - t.actual).abs().mean()), average_miss=float((t.average - t.actual).abs().mean()))
    (ROOT / "study/new_deals.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(t.round(1).to_string(index=False), "\n", out["model_miss"], out["average_miss"])


if __name__ == "__main__":
    main()
