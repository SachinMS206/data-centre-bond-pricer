"""Results that need no fitted numbers.

Ceiling: if a bond's whole spread were pay for tenant default, what share would
holders have to lose in that default? Any other risk in the price makes the true
figure lower, so this is the most the market can be charging for.
"""
import json

import pandas as pd
from run import CUT, OWN, ROOT, TEST, load, spread, D  # noqa: F401

from tenant_spread.model import hazard


def table(a):
    names = {k: v["name"] for k, v in json.loads((ROOT / "data/bonds.json").read_text()).items()}
    n = a[a.date == TEST].set_index("bond")
    o = a[a.date == CUT].set_index("bond")
    t = pd.DataFrame({"name": n.index.map(names), "tenant": n.tenant, "price": n.price, "spread": n.spread, "tenant_bp": n.tenant_bp,
                      "ceiling_loss": n.spread / 1e4 / n.tenant_bp.map(hazard), "change": n.spread - o.spread,
                      "tenant_change": n.tenant_bp - o.tenant_bp})
    return t.sort_values(["tenant", "spread"])


def main():
    bonds, _, a = load(fixed=True)
    t = table(a)
    t.round(3).to_csv(ROOT / "study/breakeven.csv")
    print(t.round(2).to_string())
    g = t.dropna(subset=["change"]).groupby("tenant")[["change", "tenant_change"]].mean()
    print(g.round(0))
    # Same tenant, so tenant risk cancels: how stable is each gap?
    p = a.pivot_table(index="date", columns="bond", values="spread")
    rows = []
    for ten, k in t.groupby("tenant"):
        b = list(k.index)
        for i in range(len(b)):
            for j in range(i + 1, len(b)):
                s = (p[b[j]] - p[b[i]]).dropna()
                rows.append((ten, b[i], b[j], len(s), s.get(CUT), s.get(TEST)))
    q = pd.DataFrame(rows, columns=["tenant", "tighter", "wider", "dates", "gap_aug", "gap_dec"])
    q.round(0).to_csv(ROOT / "study/pairs.csv", index=False)
    print(q.round(0).to_string(index=False))


if __name__ == "__main__":
    main()
