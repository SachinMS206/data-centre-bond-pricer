"""Write the data block used by docs/index.html, so the page can't drift from the study."""
import json
import re

import pandas as pd
from run import ROOT, TEST

T = {"COREWEAVE": "CoreWeave", "ORACLE": "Oracle", "AMAZON COM": "Amazon", "ALPHABET": "Google", "META PLATFORMS": "Meta", "NVIDIA": "Nvidia",
     "MICROSOFT": "Microsoft"}


def main():
    raw = {k: v for f in ("bonds", "bonds_new", "bonds_clean") for k, v in json.loads((ROOT / f"data/{f}.json").read_text()).items()}
    t = pd.read_csv(ROOT / "study/today.csv").set_index("bond")
    m = json.loads((ROOT / "study/today.json").read_text())
    c = pd.concat([pd.read_csv(ROOT / "data/curve.csv"), pd.read_csv(ROOT / "data/long_curve.csv")])
    c = c[c.date == TEST].sort_values("years").drop_duplicates("years")
    load = lambda n: json.loads((ROOT / f"study/{n}.json").read_text())  # noqa: E731
    bonds = [dict(id=k, name=raw[k]["name"], tenant=T[r.tenant], coupon=raw[k]["coupon"], maturity=raw[k]["maturity"], repay=raw[k]["repay"],
                  from_=raw[k]["repay_from"], built=raw[k]["built"], price=round(r.price, 2), spread=round(r.spread), ten=round(r.tenant_bp),
                  years=r.years_left, fair=round(r.fair), cheap=round(r.cheap_bp), notes=raw[k]["notes"], est=raw[k]["estimated"],
                  src=raw[k]["contract"]) for k, r in t.iterrows()]
    a, k, d, v = load("autumn_test"), load("clean_test")["all"], load("december_new"), load("delay_test")["all"]
    two, new = a["autumn, unseen"], a["new companies, unseen"]
    tests = [["Version 2, ten bonds, autumn", two["model"], min(two["same"], two["bb"])], ["Version 2, five new bonds", new["model"], min(new["same"], new["bb"])],
             ["Version 3, six untouched bonds", k["model"], k["peer"]], ["Version 3, December, five newer bonds", d["model"], d["peer"]],
             ["Version 4, 21 bonds, not a clean test", v["model"], v["peer"]]]
    trade = [(n, round(x, 1)) for n, x in load("trades")["nevada"]["scenarios"]]
    data = dict(asof=TEST, bonds=bonds, curve=[c.years.tolist(), c.df.tolist()], model=[m["base"], m["share"], m["cost"]], ranges=m["ranges"],
                tests=tests, trade=trade)
    p = ROOT / "docs/index.html"
    p.write_text(re.sub(r"(/\*DATA\*/).*?(/\*END\*/)", lambda z: z[1] + json.dumps(data) + z[2], p.read_text(), flags=re.S))


if __name__ == "__main__":
    main()
