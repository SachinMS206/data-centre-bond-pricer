"""Third version: tenant risk plus a data-centre premium read from the other bonds that day.

    yearly loss = tenant default rate * (keep + extra while unfinished)
                  + premium(day) * (1 + tilt while unfinished)

keep, extra and tilt are fitted once, on prices up to 31 August 2026.
The day's premium move comes only from the OTHER bonds, never the one being priced.
Each bond keeps its August mispricing. The rival "peer" rule sees exactly the same
prices: the bond's August spread plus the average move of the other bonds.
"""
import json

import numpy as np
import pandas as pd
from run import CUT, ROOT, TEST, load, need_market
from scipy.optimize import least_squares, minimize_scalar
from select_model import Panel


def rate(row, x, prem):
    t, u, _, _, h, _ = row
    return h * (x[0] * t + x[1] * u) + prem * (t + x[2] * u)


def value(row, k):
    return (row[2] * np.exp(-k)).sum() - row[3]


def fit(p, idx):
    """Three numbers shared by all bonds and dates, plus one premium level per date."""
    d = p.a.loc[idx]
    dates = {k: n for n, k in enumerate(sorted(d.date.unique()))}
    n = [dates[k] for k in d.date]
    w = 1 / np.sqrt(d.groupby("bond").price.transform("size").to_numpy())
    y = d.price.to_numpy()

    def f(z):
        return w * np.array([value(p.rows[i], rate(p.rows[i], z[:3], z[3 + k])) - v for i, k, v in zip(idx, n, y)])
    return least_squares(f, np.r_[0.05, 0.3, 0.5, np.full(len(dates), 0.015)], bounds=(0, 10)).x[:3]


def test(p, x, day, base=CUT, tenant=True, tilt=True):
    a = p.a
    x = np.array([x[0] if tenant else 0, x[1] if tenant else 0, x[2] if tilt else 0])
    m = a[a.date == base].reset_index().merge(a[a.date == day].reset_index(), on="bond")
    peer = {r.bond: (r.spread_y - r.spread_x) / 1e4 for r in m.itertuples()}

    def est(r, dp):
        i, j = r.index_x, r.index_y
        before, after = p.rows[i], p.rows[j]
        s0 = r.spread_x / 1e4
        # change in the average yearly loss over the bond's life, as a spread
        lvl = 0.015
        m0 = p.spread_of(i, value(before, rate(before, x, lvl)))
        m1 = p.spread_of(j, value(after, rate(after, x, lvl + dp)))
        return p.at_spread(j, s0 + m1 - m0)
    rows = []
    for r in m.itertuples():
        others = [q for q in m.itertuples() if q.bond != r.bond]
        dp = minimize_scalar(lambda z: sum(abs(est(q, z) - q.price_y) for q in others), bounds=(-0.02, 0.06), method="bounded").x
        j, s0 = r.index_y, r.spread_x / 1e4
        avg = np.mean([v for k, v in peer.items() if k != r.bond])
        rows.append(dict(date=day, bond=r.bond, price=r.price_y, change=r.spread_y - r.spread_x, premium_move=1e4 * dp, model=est(r, dp) - r.price_y,
                         peer=p.at_spread(j, s0 + avg) - r.price_y, same=p.at_spread(j, s0) - r.price_y,
                         bb=p.at_spread(j, s0 + a.bb[j] - a.bb[r.index_x]) - r.price_y))
    return pd.DataFrame(rows)


def summary(t, cols=("model", "peer", "same", "bb")):
    m = t[list(cols)].abs()
    rng, bonds = np.random.default_rng(3), t.bond.unique()
    by = {b: m[t.bond == b] for b in bonds}
    boot = [pd.concat([by[b] for b in rng.choice(bonds, len(bonds))]).mean() for _ in range(1000)]
    return dict(prices=len(t), bonds=len(bonds), **m.mean().round(3).to_dict(), closer_than_peer=int((m.model < m.peer).sum()),
                beats_all_in_resamples=round(float(np.mean([b.model < b.drop("model").min() for b in boot])), 3))


def main():
    need_market()
    bonds, dfs, a = load(extra=True, new=True)
    p = Panel(a, bonds, dfs)
    x = fit(p, p.a.index[p.a.date <= CUT].to_numpy())
    print("keep, extra, tilt:", x.round(3))
    days = ["2026-09-30", "2026-10-31", TEST]
    t = pd.concat([test(p, x, d) for d in days])
    out = {"numbers": dict(zip(["keep", "extra", "tilt"], x.round(4))), "all": summary(t)}
    for d in days:
        out[d] = summary(t[t.date == d])
    for name, kw in [("without tenant", dict(tenant=False)), ("without unfinished tilt", dict(tilt=False))]:
        out[name] = summary(pd.concat([test(p, x, d, **kw) for d in days]))["model"]
    print(json.dumps(out, indent=1, default=float))
    print(t.round(1).to_string(index=False))
    t.round(3).to_csv(ROOT / "study/sector_test.csv", index=False)
    (ROOT / "study/sector_test.json").write_text(json.dumps(out, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
