"""Dollar losses on the 17 bonds priced on 21 December 2026 under simple shocks.

Each bond's spread moves by the model's three numbers; its own mispricing stays. Face value is the issue size.
"""
import json

import pandas as pd
from implied_dates import ROOT, TEST, D, finish, terms
from run import load

from tenant_spread.model import Bond, clean_price

SHOCKS = {  # months of slip, price of a year's delay (bp, None = unchanged), change in CoreWeave's spread, change in other tenants'
    "Every unfinished site slips six months": (6, None, 0, 0),
    "Delay is priced as it was in August (80bp)": (0, 80.2, 0, 0),
    "Delay costs twice as much": (0, "double", 0, 0),
    "CoreWeave's spread rises 500bp": (0, None, 500, 0),
    "All of it: six months late, delay doubles, CoreWeave +500bp, others +50bp": (6, "double", 500, 50),
}


def main():
    raw, m = terms(), json.loads((ROOT / "study/today.json").read_text())
    _, dfs, _ = load()
    t = pd.read_csv(ROOT / "study/today.csv").set_index("bond")
    out = {"face_bn": sum(raw[b]["size"] for b in t.index) / 1000, "value_bn": sum(raw[b]["size"] * r.price for b, r in t.iterrows()) / 1e5}
    out["shocks"] = {}
    for name, (slip, cost, cw, other) in SHOCKS.items():
        new = m["cost"] if cost is None else 2 * m["cost"] if cost == "double" else cost
        loss = {}
        for b, r in t.iterrows():
            x = raw[b]
            bond = Bond(x["coupon"], D(x["maturity"]), tuple(x["repay"]), D(x["repay_from"]) if x["repay_from"] else None, D(finish(raw, b, TEST)))
            years = r.years_left + (slip / 12 if r.years_left > 0 else 0)
            move = new * years - m["cost"] * r.years_left + m["share"] * (cw if r.tenant == "COREWEAVE" else other)
            before, after = (clean_price(bond, D(TEST), dfs[TEST], 0, s / 1e4, 0, 1, 0) for s in (r.spread, r.spread + move))
            loss[b] = x["size"] * (after - before) / 1e5
        out["shocks"][name] = dict(total_bn=sum(loss.values()), worst=sorted(loss.items(), key=lambda z: z[1])[:3])
    cw = t[t.tenant == "COREWEAVE"]
    out["coreweave_default_at_60_bn"] = sum(raw[b]["size"] * (60 - r.price) / 1e5 for b, r in cw.iterrows())
    out["coreweave_face_bn"] = sum(raw[b]["size"] for b in cw.index) / 1000
    (ROOT / "study/stress.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
