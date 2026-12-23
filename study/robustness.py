"""Does the December result survive? Each check refits on August and earlier data."""
import dataclasses
import datetime as dt
import json

import numpy as np
import pandas as pd
from run import CUT, D, ROOT, TEST, clean_price, fit, load, need_market, predict, spread


def score(bonds, dfs, a, fit_on=None):
    tr, te = a[a.date <= CUT], a[a.date == TEST].set_index("bond")
    x = fit(tr if fit_on is None else fit_on, bonds, dfs)
    last = tr[tr.date == CUT].set_index("bond")
    te = te.loc[last.index]
    s0 = [spread(bonds[b], D(CUT), dfs[CUT], p) for b, p in zip(last.index, predict(x, last.reset_index(), bonds, dfs))]
    s1 = [spread(bonds[b], D(TEST), dfs[TEST], p) for b, p in zip(te.index, predict(x, te.reset_index(), bonds, dfs))]
    dm = np.array(s1) - s0
    bb = 1e4 * (te.bb.iloc[0] - last.bb.iloc[0])
    e = pd.DataFrame({"bond": te.index, "actual": te.spread - last.spread, "model": dm, "rule": bb,
                      "tenant_move": te.tenant_bp - last.tenant_bp}).reset_index(drop=True)
    for c in ("model", "rule"):
        e[c + "_miss"] = [abs(clean_price(bonds[b], D(TEST), dfs[TEST], 0, (last.spread[b] + m) / 1e4, 0, 1, 0) - te.price[b])
                          for b, m in zip(e.bond, e[c])]
    return x, e


def main():
    need_market()
    bonds, dfs, a = load()
    x, e = score(bonds, dfs, a)
    print(e.round(1).to_string(index=False))
    row = lambda n, x, e: dict(case=n, keep=x[0], market=x[1], build=x[2], model=e.model_miss.mean(), rule=e.rule_miss.mean())  # noqa: E731
    out = [row("base", x, e)]
    for b in e.bond:
        x2, e2 = score(bonds, dfs, a[a.bond != b])
        out.append(row(f"without {b}", x2, e2))
    for m in (-6, -3, 3, 6):
        shift = {k: dataclasses.replace(b, built=b.built + dt.timedelta(round(30.4 * m)), repay_from=b.repay_from) if b.built > D(CUT)
                 else b for k, b in bonds.items()}
        out.append(row(f"finish {m:+d} months", *score(shift, dfs, a)))
    flat = {k: dataclasses.replace(b, repay=(0.0, 0.0)) for k, b in bonds.items()}
    out.append(row("no early repayments", *score(flat, dfs, a)))
    x2, e2 = score(bonds, dfs, a, a[a.date == CUT])
    out.append(row("fit on August only", x2, e2))
    o = pd.DataFrame(out)
    o.round(4).to_csv(ROOT / "study/robustness.csv", index=False)
    print(o.round(3).to_string(index=False))
    rng = np.random.default_rng(1)
    tr, names, P, W = a[a.date <= CUT], e.bond.to_numpy(), [], []
    for _ in range(300):
        pick = rng.choice(names, len(names))
        t = pd.concat([tr[tr.bond == b].assign(bond=b) for b in pick])
        z, f = score(bonds, dfs, a, t)
        P.append(z)
        i = rng.integers(0, len(f), len(f))
        W.append((f.rule_miss - f.model_miss).iloc[i].mean())
    P = np.array(P)
    res = {"ranges_90pct": {n: np.percentile(P[:, i], [5, 95]).round(3).tolist() for i, n in enumerate(["keep", "market", "build"])},
           "points_better_than_rule_90pct": np.percentile(W, [5, 95]).round(2).tolist(),
           "share_of_resamples_better": round(float(np.mean(np.array(W) > 0)), 2),
           "bonds_where_model_closer": int((e.model_miss < e.rule_miss).sum()), "bonds": len(e),
           "rank_corr_spread_change": round(float(e.actual.corr(e.model, method="spearman")), 2),
           "rank_corr_spread_change_tenant_only": round(float(e.actual.corr(e.tenant_move, method="spearman")), 2)}
    (ROOT / "study/robustness.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
