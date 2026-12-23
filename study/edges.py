"""Nine places an edge could be. Each is a simple test on the data in this repo; most find nothing, and that is reported too."""
import json

import numpy as np
import pandas as pd
from implied_dates import ROOT, TEST, D, finish, panel
from late import COLS, fit, table
from run import load

from tenant_spread.model import Bond, flows, spread

DATES = ["2026-07-31", "2026-08-31", "2026-09-30", "2026-10-31", TEST]
COST = (148.8, 256.9)
ROUND_TRIP = 1.0                                                  # points to buy and sell one bond


def known(raw, bond, day, dates):
    d = finish(raw, bond, day)
    for since, date in dates.get(bond, []):
        if since <= day:
            d = date
    return d


def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def main():
    _, a, raw = panel()
    kd = json.loads((ROOT / "data/known_dates.json").read_text())
    a = a[a.date.isin(DATES)].copy()
    a["known"] = [max(0, (D(known(raw, b, d, kd)) - D(d)).days) / 365.25 for b, d in zip(a.bond, a.date)]
    out = {}

    # 1. Same bonds over time, using only dates known then: do they move when their own time left changes?
    def within(s):
        X = pd.get_dummies(s[["id", "date"]].astype(str), drop_first=True).astype(float).assign(one=1.0, ten=s.tenant_bp, yrs=s.known)
        return ols(X.to_numpy(), s.spread.to_numpy())[-1]
    s = a.assign(id=a.bond)
    rng, names, draws = np.random.default_rng(1), a.bond.unique(), []
    for _ in range(1500):
        draws.append(within(pd.concat([s[s.bond == b].assign(id=f"{b}{i}") for i, b in enumerate(rng.choice(names, len(names)))])))
    across = []
    for d in DATES:
        t = a[a.date == d]
        across.append(ols(np.c_[np.ones(len(t)), t.tenant_bp, t.known], t.spread)[2])
    out["over_time"] = dict(rows=len(s), bonds=len(names), cost=within(s), range=np.percentile(draws, [5, 95]).tolist(), across_bonds=dict(zip(DATES, across)))

    # Did the price of lateness really rise, or did the list of bonds change? Same bonds, first date against last.
    k0 = a.pivot_table(index="bond", columns="date", values="known")
    s0, t0 = (a.pivot_table(index="bond", columns="date", values=c) for c in ("spread", "tenant_bp"))
    out["price_rose"] = {}
    owe = table()[0].set_index("bond").owe
    for d in DATES[:3]:
        z = pd.DataFrame({"move": s0[TEST] - s0[d], "ten": t0[TEST] - t0[d], "owe": owe, "yrs": k0[d]}).dropna()
        for name, other in {"tenant only": ["ten"], "tenant and debt": ["ten", "owe"]}.items():
            X = np.c_[np.ones(len(z)), z[other], z.yrs]
            real, n = ols(X, z.move)[-1], 5000
            far = sum(abs(ols(np.c_[X[:, :-1], rng.permutation(z.yrs)], z.move)[-1]) >= abs(real) for _ in range(n))
            out["price_rose"][f"{d}, {name}"] = {"bonds": len(z), "extra_per_year": real, "shuffle_chance": far / n,
                                                  "without_one_bond": [f(ols(np.delete(X, i, 0), np.delete(z.move.to_numpy(), i))[-1] for i in range(len(z))) for f in (min, max)]}
    z = pd.DataFrame({"move": s0[TEST] - s0["2026-08-31"], "ten": t0[TEST] - t0["2026-08-31"], "owe": owe, "yrs": k0["2026-08-31"], "start": s0["2026-08-31"]}).dropna()
    X = np.c_[np.ones(len(z)), z.ten, z.owe, z.start, z.yrs]
    real = ols(X, z.move)[-1]
    out["price_rose_allowing_for_risk"] = {"extra_per_year": real, "shuffle_chance": sum(abs(ols(np.c_[X[:, :-1], rng.permutation(z.yrs)], z.move)[-1]) >= abs(real) for _ in range(5000)) / 5000,
                                           "without_one_bond": [f(ols(np.delete(X, i, 0), np.delete(z.move.to_numpy(), i))[-1] for i in range(len(z))) for f in (min, max)]}
    z = z.drop(["PERURIDGE", "SOUTHVALLEY"])
    out["price_rose_without_nvidia"] = ols(np.c_[np.ones(len(z)), z.ten, z.owe, z.yrs], z.move)[-1]

    # The cost of delay on each date, with debt counted and only the finish dates known then.
    out["cost_as_known"] = {}
    for d in DATES:
        z = a[a.date == d].assign(owe=lambda v: v.bond.map(owe)).dropna(subset=["owe"])
        out["cost_as_known"][d] = ols(np.c_[np.ones(len(z)), z.tenant_bp, z.owe, z.known], z.spread)[-1]
    z = pd.DataFrame({"move": s0[TEST] - s0["2026-08-31"], "yrs": k0["2026-08-31"]}).dropna()
    out["moves_since_august"] = z.reset_index().to_dict("records")

    # 2. Count only the megawatts still to come.
    t, raw2 = table()
    share = {k: v[0] for k, v in json.loads((ROOT / "data/delivered.json").read_text()).items() if k != "about"}
    u = t.assign(yrs=[y * (1 - share.get(b, 0)) for b, y in zip(t.bond, t.yrs)])

    def left_out(x, c):
        X = np.column_stack([np.ones(len(x)), x[c]]).astype(float)
        r = x.y - X @ ols(X, x.y)
        return float((r / (1 - np.einsum("ij,ji->i", X, np.linalg.pinv(X)))).abs().mean())
    out["undelivered"] = {m: dict(whole_site=[fit(t, c)[0][2], left_out(t, c)], undelivered_only=[fit(u, c)[0][2], left_out(u, c)]) for m, c in COLS.items() if "yrs" in c}

    # 3. A portfolio that owns lateness and nothing else: one year of extra delay, no net tenant risk, no net cash.
    rows = []
    for d, e in zip(DATES, DATES[1:]):
        x, y = a[a.date == d].set_index("bond"), a[a.date == e].set_index("bond")
        b = [k for k in x.index if k in y.index]
        w = np.linalg.pinv(np.c_[np.ones(len(b)), x.tenant_bp[b], x.known[b]].astype(float))[2]
        w = w / np.abs(w).sum() * 2                               # $1 long, $1 short
        years = (D(e) - D(d)).days / 365.25
        gain = (y.price[b] - x.price[b]) / x.price[b] * 100 + np.array([raw[k]["coupon"] for k in b]) * years * 100 / x.price[b]
        rows.append(dict(start=d, end=e, bonds=len(b), gain=float(w @ gain), carry=float(w @ x.spread[b]) / 100))
    out["lateness_portfolio"] = dict(periods=rows, total=sum(r["gain"] for r in rows))

    # 4. What is a perfect slip forecast worth? Three months' notice on every unfinished bond.
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    worth = []
    for x in t[t.yrs > .1].itertuples():
        r = raw2[x.bond]
        bd = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(r["built"]))
        k, cf, _ = flows(bd, D(TEST))
        pv = [float((cf * dfs[TEST](k) * np.exp(-(x.y + c * .25) / 1e4 * k)).sum()) for c in (0, *COST)]
        worth.append([pv[0] - pv[1], pv[0] - pv[2]])
    out["perfect_forecast"] = dict(points=np.mean(worth, axis=0).tolist(), round_trip=ROUND_TRIP)

    # 5 and 6. Do last month's moves, in the tenant or the bond, say anything about next month's?
    p, q = (a.pivot_table(index="bond", columns="date", values=c) for c in ("spread", "tenant_bp"))
    lag = []
    for i in range(1, len(DATES) - 1):
        d = pd.DataFrame(dict(next=p[DATES[i + 1]] - p[DATES[i]], own=p[DATES[i]] - p[DATES[i - 1]], ten=q[DATES[i]] - q[DATES[i - 1]], now=q[DATES[i + 1]] - q[DATES[i]])).dropna()
        lag.append((d - d.mean()).assign(period=i))
    g = pd.concat(lag)

    def signal(cols):
        def effect(z):
            return ols(z[cols].to_numpy(), z.next.to_numpy())[0]
        idx = g.index.unique()
        by = {k: g.loc[[k]] for k in idx}
        got = [effect(pd.concat([by[k] for k in rng.choice(idx, len(idx))])) for _ in range(1500)]
        return dict(effect=float(effect(g)), range=np.percentile(got, [5, 95]).tolist(), rows=len(g))
    out["tenant_leads_bond"], out["bond_momentum"] = signal(["ten", "now"]), signal(["own", "now"])

    # The one that looks alive, attacked: leave bonds and months out, shuffle, then trade it.
    def mom(z):
        return float(ols(z[["own", "now"]].to_numpy(), z.next.to_numpy())[0])
    real, hits = mom(g), 0
    for _ in range(5000):
        z = g.copy()
        z["own"] = z.groupby("period").own.transform(lambda v: rng.permutation(v.to_numpy()))
        hits += abs(mom(z)) >= real
    px = a.pivot_table(index="bond", columns="date", values="price")
    trade = []
    for i in range(1, len(DATES) - 1):
        d = pd.DataFrame(dict(own=p[DATES[i]] - p[DATES[i - 1]], p0=px[DATES[i]], p1=px[DATES[i + 1]])).dropna().sort_values("own")
        n, years = len(d) // 3, (D(DATES[i + 1]) - D(DATES[i])).days / 365.25
        r = (d.p1 + np.array([raw[k]["coupon"] for k in d.index]) * years) / d.p0 * 100 - 100
        trade.append(dict(start=DATES[i], bonds=len(d), gain=float(r.iloc[:n].mean() - r.iloc[-n:].mean()), after_costs=float(r.iloc[:n].mean() - r.iloc[-n:].mean() - 2 * ROUND_TRIP)))
    out["momentum_attack"] = dict(shuffle_chance=hits / 5000, without_one_bond=sorted(mom(g.drop(k)) for k in g.index.unique())[::len(g.index.unique()) - 1],
                                  without_one_month=[mom(g[g.period != i]) for i in g.period.unique()], trade=trade, total=sum(x["gain"] for x in trade), after_costs=sum(x["after_costs"] for x in trade))

    # 7. Is the promised build faster than sites are really built? Unfinished sites count as "at least this long".
    bt = pd.read_csv(ROOT / "data/build_times.csv")

    def powered_by(s, m):
        alive = 1.0
        for x in sorted(s[s.finished == 1].months_so_far.unique()):
            if x <= m:
                alive *= 1 - ((s.months_so_far == x) & (s.finished == 1)).sum() / (s.months_so_far >= x).sum()
        return 1 - alive
    own = bt[bt.built_by_landlord == 1]
    start = {"FLASH": ("2025-12-01", "2026-12-31"), "CIPHER": ("2025-09-18", "2026-09-30"), "RIVERBEND": ("2025-09-01", "2027-09-30")}
    out["build_speed"] = dict(sites=len(bt), finished=int(bt.finished.sum()), landlord_sites=len(own), median=next(m for m in range(1, 80) if powered_by(bt, m) >= .5),
                              landlord_median=next(m for m in range(1, 80) if powered_by(own, m) >= .5), promised={})
    for k, (s0, e0) in start.items():
        m = (D(e0) - D(s0)).days / 30.4375
        out["build_speed"]["promised"][k] = dict(months=m, share_done_all=powered_by(bt, m), share_done_landlord=powered_by(own, m))

    # 8. Bonds the model was never meant for: long-dated, investment grade.
    new = json.loads((ROOT / "data/bonds_new.json").read_text()) | json.loads((ROOT / "data/bonds_clean.json").read_text())
    b4, long = (175.5, .2562, 256.9), {}
    for k, (px, ten) in {"RIVERBEND": (92.11, 90.1), "SALINE": (84.66, 374.1), "SOPAIPILLA": (97.763, 96.5)}.items():
        r = new[k]
        bd = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(r["built"]))
        yrs = (D(r["built"]) - D(TEST)).days / 365.25
        long[k] = dict(price=px, years=yrs, pays=spread(bd, D(TEST), dfs[TEST], px), model=b4[0] + b4[1] * ten + b4[2] * yrs)
    out["long_bonds"] = long

    # 9. Which prices expect less slipping than the developer's record does?
    slip = json.loads((ROOT / "study/slips.json").read_text())
    v5 = fit(t, COLS["all three"])[0]
    gap = []
    for bond, chance in slip["chance_of_slip"].items():
        r = t[t.bond == bond].iloc[0]
        extra = r.y - v5 @ [1, r.ten, r.yrs, r.owe]
        gap.append({"bond": bond, "price_expects_months": extra / v5[2] * 12, "record_expects_months": chance * slip["typical_days"] / 30.4375})
    out["slip_gap"] = sorted(gap, key=lambda x: x["price_expects_months"] - x["record_expects_months"])
    (ROOT / "study/edges.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
