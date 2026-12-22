"""What each bond should pay on 21 December 2026, from three numbers fitted to the others.

    spread = base + share * tenant spread + cost * years until the building is finished
"""
import json

import numpy as np
from delay_model import everything
from run import ROOT, TEST


def main():
    p = everything()
    t = p.a[p.a.date == TEST].copy()
    t["years_left"] = [float(p.rows[i][1].max()) for i in t.index]
    X, y = np.c_[np.ones(len(t)), t.tenant_bp, t.years_left], t.spread.to_numpy()

    def fit(k):
        return np.linalg.lstsq(X[k], y[k], rcond=None)[0]
    b = fit(np.arange(len(t)))
    fair, avg = [], []
    for n in range(len(t)):
        k = np.arange(len(t)) != n
        fair.append(float(X[n] @ fit(k)))
        avg.append(y[k].mean())
    t["fair"], t["cheap_bp"] = fair, y - np.array(fair)
    miss = [abs(p.at_spread(i, f / 1e4) - r) for i, f, r in zip(t.index, fair, t.price)]
    base = [abs(p.at_spread(i, f / 1e4) - r) for i, f, r in zip(t.index, avg, t.price)]
    rng = np.random.default_rng(5)
    boot = []
    while len(boot) < 2000:
        k = rng.integers(0, len(t), len(t))
        if np.linalg.matrix_rank(X[k]) == 3:
            boot.append(fit(k))
    lo, hi = np.percentile(boot, [5, 95], axis=0)
    out = dict(date=TEST, bonds=len(t), base=b[0], share=b[1], cost=b[2], ranges=[[float(u), float(v)] for u, v in zip(lo, hi)],
               explained=1 - ((y - X @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum(), miss_points=float(np.mean(miss)), average_spread_miss=float(np.mean(base)))
    (ROOT / "study/today.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    c = t[["bond", "tenant", "price", "spread", "tenant_bp", "years_left", "fair", "cheap_bp"]].sort_values("cheap_bp", ascending=False)
    c.round(3).to_csv(ROOT / "study/today.csv", index=False)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
