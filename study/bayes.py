"""One estimate instead of two versions: weigh every model by how well it explains the 22 bonds, then draw from all of them.

Eight models: every mix of tenant, delay and debt. Weights come from the BIC, which charges for extra inputs.
Within a model the numbers follow the usual t-distribution for a straight-line fit with a flat prior.
"""
import itertools
import json

import numpy as np
from edges import ols
from implied_dates import ROOT
from late import table

NAMES = {"ten": "tenant", "yrs": "delay", "owe": "debt"}


def weigh(t, mixes, y="y"):
    n, out = len(t), []
    v = t[y].to_numpy(float)
    for m in mixes:
        X = np.column_stack([np.ones(n), *[t[c].to_numpy(float) for c in m]])
        b = ols(X, v)
        left = float(((v - X @ b) ** 2).sum())
        out.append({"mix": m, "b": b, "cov": np.linalg.inv(X.T @ X), "left": left, "free": n - X.shape[1], "bic": n * np.log(left / n) + X.shape[1] * np.log(n)})
    w = np.exp(-.5 * (np.array([o["bic"] for o in out]) - min(o["bic"] for o in out)))
    for o, p in zip(out, w / w.sum()):
        o["p"] = float(p)
    return out


def sample(models, rng, n=40_000):
    """Draws of [base, tenant, delay, debt] and the size of the noise, across all models."""
    full, noise = np.zeros((n, 4)), np.zeros(n)
    pick = rng.choice(len(models), n, p=[m["p"] for m in models])
    for i, m in enumerate(models):
        k = np.flatnonzero(pick == i)
        if len(k):
            s2 = m["left"] / rng.chisquare(m["free"], len(k))
            z = rng.normal(size=(len(k), len(m["b"]))) @ np.linalg.cholesky(m["cov"]).T
            full[np.ix_(k, [0, *[1 + list(NAMES).index(c) for c in m["mix"]]])] = m["b"] + z * np.sqrt(s2)[:, None]
            noise[k] = np.sqrt(s2)
    return full, noise


def main():
    t = table()[0]
    mixes = [m for k in range(4) for m in itertools.combinations(NAMES, k)]
    rng = np.random.default_rng(7)
    models = weigh(t, mixes)
    b, noise = sample(models, rng)
    d = b[:, 2]
    out = {"models": {" + ".join(NAMES[c] for c in m["mix"]) or "average only": m["p"] for m in models},
           "delay": {"middle": float(np.median(d)), "range": np.percentile(d, [5, 95]).tolist(), "above_0": float((d > 0).mean()), "above_100": float((d > 100).mean())},
           "needed": {NAMES[c]: float(sum(m["p"] for m in models if c in m["mix"])) for c in NAMES}, "middle": np.median(b, axis=0).tolist()}
    # Price each bond from the other 21. Does the stated range hold the truth as often as it says?
    rows = []
    for i, x in t.iterrows():
        f, e = sample(weigh(t.drop(i), mixes), rng, 8000)
        g = f @ np.array([1, x.ten, x.yrs, x.owe]) + e * rng.normal(size=len(e))
        lo, mid, hi = np.percentile(g, [10, 50, 90])
        rows.append({"bond": x.bond, "pays": x.y, "low": lo, "middle": mid, "high": hi})
    out["left_out"] = {"miss": float(np.mean([abs(r["pays"] - r["middle"]) for r in rows])), "inside_80_range": int(sum(r["low"] <= r["pays"] <= r["high"] for r in rows)), "of": len(rows), "bonds": rows}
    (ROOT / "study/bayes.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "left_out"}, indent=1, default=float), {k: v for k, v in out["left_out"].items() if k != "bonds"})


if __name__ == "__main__":
    main()
