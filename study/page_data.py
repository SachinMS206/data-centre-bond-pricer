"""Write the data block used by docs/index.html, so the page can't drift from the study."""
import json
import re

import pandas as pd
from run import ROOT, TEST

b = json.loads((ROOT / "data/bonds.json").read_text())
t = pd.read_csv(ROOT / "study/breakeven.csv").set_index("bond")
x = json.loads((ROOT / "study/results.json").read_text())
r = json.loads((ROOT / "study/robustness.json").read_text())
c = pd.read_csv(ROOT / "data/curve.csv")
c = c[c.date == TEST]
bonds = [dict(id=k, name=v["name"], tenant={"COREWEAVE": "CoreWeave", "ORACLE": "Oracle", "AMAZON COM": "Amazon", "ALPHABET": "Google",
              "META PLATFORMS": "Meta"}[v["tenant"]], coupon=v["coupon"], maturity=v["maturity"], repay=v["repay"], from_=v["repay_from"],
              built=v["built"], price=round(t.price[k], 2), spread=round(t.spread[k]), ten=round(t.tenant_bp[k]),
              loss=round(t.ceiling_loss[k], 3), chg=None if pd.isna(t.change[k]) else round(t.change[k]), notes=v["notes"], est=v["estimated"],
              src=v["contract"]) for k, v in b.items()]
trade = json.loads((ROOT / "study/trades.json").read_text())["galaxy"]["scenarios"]
data = dict(trade=[(n, round(v, 1)) for n, v in trade], asof=TEST, bonds=bonds, curve=[c.years.tolist(), c.df.tolist()], fit=x["fit"], ranges=r["ranges_90pct"],
            bb=float(pd.read_csv(ROOT / "data/market.csv").set_index("date").bb_oas[TEST]))
p = ROOT / "docs/index.html"
s = re.sub(r"(/\*DATA\*/).*?(/\*END\*/)", lambda m: m[1] + json.dumps(data) + m[2], p.read_text(), flags=re.S)
p.write_text(s)
