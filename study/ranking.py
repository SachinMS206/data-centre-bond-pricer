"""Would the cheap-to-dear ranking have made money? Each ranking uses only that day's prices, never later ones.

The formula itself was found in December, so this is a check for hindsight luck, not a clean test. No trading costs.
"""
import json

import numpy as np
import pandas as pd
from implied_dates import DATES, ROOT, ols, panel


def rank(t, cols=("tenant_bp", "years")):
    out = []
    for n in range(len(t)):
        b = ols(t.drop(t.index[n]), list(cols))[0]
        out.append(t.spread.iloc[n] - b[0] - b[1:] @ t[list(cols)].iloc[n].to_numpy(float))
    return np.array(out)


def main():
    _, a, raw = panel()
    rows = []
    for d0, d1 in zip(DATES, DATES[1:]):
        s = a[a.date == d0].reset_index(drop=True)
        s["cheap"] = rank(s)
        m = s.merge(a[a.date == d1][["bond", "price", "spread"]], on="bond", suffixes=("", "_next"))
        years = (pd.Timestamp(d1) - pd.Timestamp(d0)).days / 365.25
        m["ret"] = 100 * ((m.price_next + m.bond.map(lambda b: raw[b]["coupon"]) * years) / m.price - 1)
        k = len(m) // 3
        o = m.sort_values("cheap", ascending=False)
        rows.append(dict(start=d0, end=d1, bonds=len(m), cheap=o.ret[:k].mean(), dear=o.ret[-k:].mean(), edge=o.ret[:k].mean() - o.ret[-k:].mean(),
                         rank_corr=m.cheap.corr(m.ret, method="spearman"), closing=m.cheap.corr(m.spread_next - m.spread, method="spearman")))
    t = pd.DataFrame(rows)
    out = dict(periods=rows, total_edge=float(t.edge.sum()), periods_won=int((t.edge > 0).sum()))
    (ROOT / "study/ranking.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(t.round(2).to_string(index=False), out["total_edge"])


if __name__ == "__main__":
    main()
