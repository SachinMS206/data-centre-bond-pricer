"""Who was short, who was selling, and how much the trade depends on its costs.

Funds must report the bonds they have lent out. A bond is usually borrowed to sell it short or to settle a dealer's sale,
so lending is a proxy for shorting. It covers US funds only, and the funds that report differ from month to month.
"""
import json

import numpy as np
import pandas as pd
from implied_dates import ROOT, TEST

KEY = ["registrant", "fund"]


def trade(cost_bond, borrow_year, desk, main):
    """Average result of the ComputeCo pair at two sale values, with different costs."""
    r = main["ratio"]
    was, now = 1 + r + 0.25 * r, cost_bond * (1 + r) + borrow_year / 2 * r
    return {v: desk["average_result"][v] + was - now for v in ("6", "8")}


def main():
    h = pd.read_csv(ROOT / "data/lending.csv")
    long = h[h.side == "Long"]
    m = long.groupby(["date", "bond"]).agg(funds=("fund", "size"), value=("value", "sum"), lent=("on_loan", "sum"))
    m["lent_pct"] = 100 * m.lent / m.value
    m.round(2).to_csv(ROOT / "study/lending.csv")
    spread = pd.read_csv(ROOT / "study/implied_dates.csv").pivot(index="bond", columns="date", values="spread")
    a = m.loc["2026-08"].join((spread[TEST] - spread["2026-08-31"]).rename("widened")).dropna()
    worst = a.sort_values("widened", ascending=False).head(4)
    top = long[long.date == "2026-08"].groupby(KEY).on_loan.sum().nlargest(6).index
    held = long[(long.date == "2026-08") & long.bond.isin(worst.index) & long.set_index(KEY).index.isin(top)]
    # The same funds, June to September: who bought and sold?
    ids = [set(map(tuple, long[long.date == d][KEY].drop_duplicates().values)) for d in ("2026-06", "2026-09")]
    both = ids[0] & ids[1]
    s = long[[t in both for t in map(tuple, long[KEY].values)]]
    p = s[s.date.isin(["2026-06", "2026-09"])].pivot_table(index="bond", columns="date", values="face", aggfunc="sum")
    traded = (100 * (p["2026-09"] / p["2026-06"] - 1)).dropna()
    f = long[long.date == "2026-09"].drop_duplicates(KEY)
    d, t = (json.loads((ROOT / f"study/{n}.json").read_text()) for n in ("desk", "trades"))
    rng, boot = np.random.default_rng(0), []
    while len(boot) < 5000:
        k = a.iloc[rng.integers(0, len(a), len(a))]
        boot.append(k.lent_pct.corr(k.widened, method="spearman"))
    out = dict(
        august=[[b, r.lent_pct, r.widened] for b, r in a.sort_values("lent_pct", ascending=False).iterrows()],
        rank_corr=a.lent_pct.corr(a.widened, method="spearman"), rank_corr_range=np.nanpercentile(boot, [5, 95]).tolist(),
        worst_four={b: r.lent_pct for b, r in worst.iterrows()}, worst_four_held_by_big_lenders_m=float(held.value.sum() / 1e6),
        apld3_lent_pct=a.lent_pct["APLD3"], apld3_lent_m=a.lent["APLD3"] / 1e6, same_funds=len(both), same_fund_change_pct=traded.to_dict(),
        fund_flow_bn=f.flow_3m.sum() / 1e9, funds_reporting=len(f), funds_losing_money_pct=100 * float((f.flow_3m < 0).mean()),
        trade_by_cost=[dict(bond=c, borrow=b, **trade(c, b, d, t["main"])) for c, b in ((1.0, 0.5), (0.5, 0.5), (0.25, 0.5), (0.5, 1.5), (0.5, 5.0))])
    (ROOT / "study/lending.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
