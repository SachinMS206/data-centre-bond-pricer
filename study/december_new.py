"""Frozen third version on the newer bonds at 21 December 2026. Rules: PREREGISTRATION.md."""
import json

import pandas as pd
from clean_test import moves
from run import D, ROOT, TEST, load, need_market, spread
from sector_model import summary
from select_model import Panel


def main():
    need_market()
    bonds, dfs, a = load(extra=True, new=True, clean=True)
    raw = {k: v for f in ("new", "clean") for k, v in json.loads((ROOT / f"data/bonds_{f}.json").read_text()).items()}
    px = pd.read_csv(ROOT / "live/prices.csv")
    px = px[(px.date == TEST) & px.bond.isin(raw)]
    cds = pd.concat([pd.read_csv(ROOT / f"data/{n}tenant_cds.csv") for n in ("", "new_")]).set_index(["date", "tenant"]).cds_bp.to_dict()
    cds[(TEST, "COREWEAVE")] = a[(a.date == TEST) & (a.tenant == "COREWEAVE")].tenant_bp.iloc[0]
    rows = [dict(date=TEST, bond=r.bond, tenant=raw[r.bond]["tenant"], price=r.price, tenant_bp=cds[(TEST, raw[r.bond]["tenant"])],
                 bb=a[a.date == TEST].bb.iloc[0], spread=spread(bonds[r.bond], D(TEST), dfs[TEST], r.price)) for r in px.itertuples()]
    p = Panel(pd.concat([a, pd.DataFrame(rows)]), bonds, dfs)
    t = moves(p, TEST, list(raw))
    print(json.dumps(summary(t), indent=1))
    print(t.round(1).to_string(index=False))
    t.round(3).to_csv(ROOT / "study/december_new.csv", index=False)
    (ROOT / "study/december_new.json").write_text(json.dumps(summary(t), indent=1) + "\n")


if __name__ == "__main__":
    main()
