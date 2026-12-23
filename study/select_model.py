"""Choose the model form using prices up to 31 August 2026 only.

Five forms, each with a stated reason, scored two ways:
  next month: fit on everything up to a month, then price each bond a month later
              from the new tenant and BB spreads, keeping its last mispricing
  new bond:   fit without a bond, then price it
The form with the lowest average of the two is frozen before any later price is used.
"""
import json

import numpy as np
import pandas as pd
from run import CUT, D, ROOT, load, need_market
from scipy.optimize import least_squares

from tenant_spread.model import flows, hazard

# Each form: function of (tenant hazard, BB spread) -> columns for the finished rate and for the unfinished extra.
FORMS = {
    "A: v1, fixed building cost": lambda h, m: ([h, m, 0], [0, 0, 1]),
    "B: building cost scales with tenant risk": lambda h, m: ([h, m, 0], [0, 0, h]),
    "C: as B, flat premium instead of BB": lambda h, m: ([h, 0.02, 0], [0, 0, h]),
    "D: as B, plus fixed building cost": lambda h, m: ([h, m, 0, 0], [0, 0, h, 1]),
    "E: v1, flat premium instead of BB": lambda h, m: ([h, 0.02, 0], [0, 0, 1]),
}


class Panel:
    """Pre-computes each bond's payments so that a fit is fast."""

    def __init__(self, a, bonds, dfs):
        self.a, self.rows = a.reset_index(drop=True), []
        for r in self.a.itertuples():
            b = bonds[r.bond]
            t, cf, acc = flows(b, D(r.date))
            u = np.minimum(t, max(0.0, (b.built - D(r.date)).days / 365.25))
            self.rows.append((t, u, cf * dfs[r.date](t), acc, hazard(r.tenant_bp), r.bb))

    def price(self, form, x, idx, add=None):
        out = []
        for n, i in enumerate(idx):
            t, u, pv, acc, h, m = self.rows[i]
            full, extra = FORMS[form](h, m)
            k = np.dot(full, x) * t + np.dot(extra, x) * u + (0 if add is None else add[n] * t)
            out.append((pv * np.exp(-k)).sum() - acc)
        return np.array(out)

    def spread_of(self, i, price):
        t, _, pv, acc, _, _ = self.rows[i]
        lo, hi = -0.05, 1.0
        for _ in range(45):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if (pv * np.exp(-mid * t)).sum() - acc > price else (lo, mid)
        return lo

    def at_spread(self, i, s):
        t, _, pv, acc, _, _ = self.rows[i]
        return (pv * np.exp(-s * t)).sum() - acc

    def fit(self, form, idx):
        d = self.a.loc[idx]
        w = 1 / np.sqrt(d.groupby("bond").price.transform("size").to_numpy())
        n = len(FORMS[form](0.0, 0.0)[0])
        x0 = np.array([0.2, 0.8, 0.02 if form[0] in "AE" else 0.2, 0.02])[:n]
        return least_squares(lambda z: w * (self.price(form, z, idx) - d.price.to_numpy()), x0, bounds=(0, 10)).x


def steps(p, dates):
    """(bond, row before, row after) for each pair of consecutive dates."""
    a = p.a
    for d0, d1 in zip(dates, dates[1:]):
        m = a[a.date == d0].reset_index().merge(a[a.date == d1].reset_index(), on="bond")
        for r in m.itertuples():
            yield d0, d1, r.bond, r.index_x, r.index_y


def next_month(p, form, dates, first):
    """Misses for price changes; the model keeps the bond's previous mispricing."""
    out, x, seen = [], None, None
    for d0, d1, b, i, j in steps(p, dates):
        if d0 < first:
            continue
        if form and seen != d0:
            x, seen = p.fit(form, p.a.index[p.a.date <= d0].to_numpy()), d0
        s0, s1 = p.a.spread[i] / 1e4, None
        if form:
            m0, m1 = (p.spread_of(k, p.price(form, x, [k])[0]) for k in (i, j))
            s1 = s0 + m1 - m0
        else:
            s1 = s0
        out.append(dict(start=d0, end=d1, bond=b, miss=p.at_spread(j, s1) - p.a.price[j],
                        bb=p.at_spread(j, s0 + p.a.bb[j] - p.a.bb[i]) - p.a.price[j]))
    return pd.DataFrame(out)


def new_bond(p, form, idx):
    out = []
    for b in p.a.bond[idx].unique():
        k = p.a.index[(p.a.index.isin(idx)) & (p.a.bond == b)].to_numpy()
        rest = np.setdiff1d(idx, k)
        if form:
            q = p.price(form, p.fit(form, rest), k)
        else:
            avg = p.a.loc[rest].groupby("date").spread.mean()
            q = [p.at_spread(i, avg.get(p.a.date[i], p.a.loc[rest].spread.mean()) / 1e4) for i in k]
        out.append(np.abs(q - p.a.price[k].to_numpy()).mean())
    return float(np.mean(out))


def main():
    need_market()
    bonds, dfs, a = load()
    a = a[a.date <= CUT]                       # nothing later is visible here
    p = Panel(a, bonds, dfs)
    dates = sorted(a.date.unique())
    idx = p.a.index.to_numpy()
    first = "2026-03-31"
    rows = []
    base = next_month(p, None, dates, first)
    rows.append(("no change / average spread", base.miss.abs().mean(), new_bond(p, None, idx), 0))
    rows.append(("BB move", base.bb.abs().mean(), np.nan, 0))
    for f in FORMS:
        x = p.fit(f, idx)
        rows.append((f, next_month(p, f, dates, first).miss.abs().mean(), new_bond(p, f, idx), x.round(3).tolist()))
    r = pd.DataFrame(rows, columns=["form", "next_month", "new_bond", "numbers"])
    r["average"] = r[["next_month", "new_bond"]].mean(axis=1)
    print(len(a), "prices,", a.bond.nunique(), "bonds,", len(base), "monthly moves")
    print(r.round(3).to_string(index=False))
    best = r[r.form.isin(FORMS)].sort_values("average").iloc[0]
    print("chosen:", best.form)
    r.round(4).to_csv(ROOT / "study/selection.csv", index=False)
    (ROOT / "study/frozen.json").write_text(json.dumps({"form": best.form, "numbers": p.fit(best.form, idx).tolist(), "fitted_to": CUT,
                                                       "prices": len(a)}, indent=1) + "\n")


if __name__ == "__main__":
    main()
