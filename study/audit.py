"""Challenges to the headline: early repayment, another measure of CoreWeave's risk, outside spreads, and weighting."""
import json

import numpy as np
import pandas as pd
from desk import bond
from implied_dates import ROOT, TEST, D, ols, panel
from run import load

from tenant_spread.model import flows


def to_worst(b, price, df, calls):
    """Lowest spread over maturity and every early repayment date, using the price on that date."""
    t, cf, acc = flows(b, D(TEST))
    ends = [(None, None)] + [(D(d), p) for d, p in calls]
    best = np.inf
    for day, p in ends:
        if day is None:
            tt, cc = t, cf
        else:
            T = (day - D(TEST)).days / 365.25
            k = t < T - 1e-6
            face, c2 = 100.0, []
            for x in cf[k]:
                interest = face * b.coupon / 200
                face -= x - interest
                c2.append(x)
            last = t[k][-1] if k.any() else 0.0
            tt, cc = np.r_[t[k], T], np.r_[c2, face * p / 100 + face * b.coupon / 100 * (T - last)]
        lo, hi = -0.05, 1.0
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if (cc * df(tt) * np.exp(-m * tt)).sum() - acc > price else (lo, m)
        best = min(best, 1e4 * lo)
    return best


def main():
    _, a, raw = panel()
    _, dfs, _ = load(extra=True, new=True, clean=True)
    t = a[a.date == TEST].reset_index(drop=True)
    calls = json.loads((ROOT / "data/calls.json").read_text())
    base = ols(t)
    out = {"as_reported": [*base[0], base[1]]}
    t["worst"] = [to_worst(bond(raw, b, TEST), p, dfs[TEST], calls.get(b, [])) for b, p in zip(t.bond, t.price)]
    w = ols(t.assign(spread=t.worst))
    out["to_worst"] = [*w[0], w[1]]
    out["moved_by_calls"] = {b: [round(s), round(x)] for b, s, x in zip(t.bond, t.spread, t.worst) if s - x > 1}
    swap = pd.read_csv(ROOT / "data/tenant_cds.csv")
    cw = float(swap[(swap.date == TEST) & (swap.tenant == "COREWEAVE")].cds_bp.iloc[0])
    alt = ols(t.assign(tenant_bp=np.where(t.tenant == "COREWEAVE", cw, t.tenant_bp)))
    out["coreweave_from_swaps"] = [*alt[0], alt[1], cw]
    size = np.sqrt(t.bond.map(lambda b: raw[b]["size"]).to_numpy(float))
    X, y = np.c_[np.ones(len(t)), t.tenant_bp, t.years], t.spread.to_numpy()
    out["weighted_by_size"] = np.linalg.lstsq(X * size[:, None], y * size, rcond=None)[0].tolist()
    out["leave_one_out_cost"] = [float(min(v := [ols(t.drop(i))[0][2] for i in range(len(t))])), float(max(v))]
    x = json.loads((ROOT / "data/outside_check.json").read_text())["spreads"]
    m = t.set_index("bond").spread
    out["outside"] = {b: [v, round(float(m[b]))] for b, v in x.items()}
    d = np.array(list(out["outside"].values()), float)
    out["outside_mean_gap"], out["outside_corr"] = float(np.abs(d[:, 0] - d[:, 1]).mean()), float(np.corrcoef(d.T)[0, 1])
    (ROOT / "study/audit.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
