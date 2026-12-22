"""Three harder questions: do the latest dates anyone gives change the answer, does it hold when whole owners or
tenants are left out, and is the price of lateness fair given how often sites really open late?"""
import json

import numpy as np
import pandas as pd
from implied_dates import ROOT, TEST, D, panel
from run import load

from tenant_spread.model import Bond, flows, spread

COLS = {"tenant only": ["ten"], "tenant and delay": ["ten", "yrs"], "tenant and debt": ["ten", "owe"], "all three": ["ten", "yrs", "owe"]}
LATE = {"JLL, three months or more late in 2025": .57, "Sightline Climate, delayed in 2025": .26}
RECOVERY = 70                                                    # Moody's, projects that failed during construction


def fit(t, cols):
    X = np.column_stack([np.ones(len(t)), t[cols]]).astype(float)
    b = np.linalg.lstsq(X, t.y.to_numpy(float), rcond=None)[0]
    return b, float(1 - ((t.y - X @ b) ** 2).sum() / ((t.y - t.y.mean()) ** 2).sum())


def guess(b, t, cols):
    return b[0] + t[cols].to_numpy(float) @ b[1:]


def table():
    _, a, raw = panel()
    debt = json.loads((ROOT / "study/attack.json").read_text())["site_debt"]
    t = a[a.date == TEST]
    rows = [dict(bond=r.bond, owner=raw[r.bond]["sponsor"], tenant=r.tenant, ten=r.tenant_bp, yrs=r.years, owe=debt[r.bond], y=r.spread, price=r.price) for r in t.itertuples()]
    new = {k: v for f in ("bonds_unseen", "bonds_missed") for k, v in json.loads((ROOT / f"data/{f}.json").read_text()).items()}
    for k, r in json.loads((ROOT / "study/unseen.json").read_text())["rows"].items():
        rows.append(dict(bond=k, owner=new[k]["sponsor"], tenant=new[k]["tenant"], ten=r["tenant_bp"], yrs=r["years"], owe=r["debt"], y=r["pays"], price=r["price"]))
    return pd.DataFrame(rows), raw | new


def main():
    t, raw = table()
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    df = dfs[TEST]

    def as_bond(k, built=None):
        r = raw[k]
        built = built or next((n for d, n in reversed(r.get("revised", [])) if d <= TEST), r["built"])
        return Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(built))

    # 1. Latest dates anyone gives.
    late = {k: v for k, v in json.loads((ROOT / "data/late_dates.json").read_text()).items() if k != "about"}

    def moved(which):
        s = t.copy()
        for k in which:
            i = s.index[s.bond == k][0]
            s.loc[i, "yrs"] = (D(late[k][0]) - D(TEST)).days / 365.25
            s.loc[i, "y"] = spread(as_bond(k, late[k][0]), D(TEST), df, s.price[i])
        return {m: dict(delay=fit(s, COLS[m])[0][2], fit=fit(s, COLS[m])[1]) for m in ("tenant and delay", "all three")}

    dates = {"dates used": moved([]), **{k: moved([k]) for k in late}, "all five": moved(list(late))}

    # 2. Leave out whole owners, then whole tenants.
    def grouped(by):
        out, costs = {}, []
        for m, c in COLS.items():
            miss = []
            for g in t[by].unique():
                b = fit(t[t[by] != g], c)[0]
                miss += list(np.abs(guess(b, t[t[by] == g], c) - t.y[t[by] == g]))
                if m == "all three":
                    costs.append((g, b[2]))
            out[m] = float(np.mean(miss))
        out["average"] = float(np.mean([abs(x.y - t.y[t[by] != x[by]].mean()) for _, x in t.iterrows()]))
        return dict(groups=int(t[by].nunique()), miss_bp=out, delay_low=min(costs, key=lambda x: x[1]), delay_high=max(costs, key=lambda x: x[1]))

    rng = np.random.default_rng(4)
    owners, draws = t.owner.unique(), []
    while len(draws) < 4000:                                       # resample owners, not bonds: one owner's bonds are not independent
        s = pd.concat([t[t.owner == o] for o in rng.choice(owners, len(owners))])
        if np.linalg.matrix_rank(np.column_stack([np.ones(len(s)), s[COLS["all three"]]]).astype(float)) == 4:
            draws.append(fit(s, COLS["all three"])[0][2])
    b, r2 = fit(t, COLS["all three"])
    flips = np.array([fit(t.assign(yrs=rng.permutation(t.yrs)), COLS["all three"])[0][2] for _ in range(10000)])
    bend = fit(t.assign(sq=t.yrs**2), COLS["all three"] + ["sq"])
    started = fit(t.assign(open=(t.yrs > 0) * 1.0), COLS["all three"] + ["open"])

    # 3. Is the price fair? Points paid for lateness, and the share of late sites that would have to fail to use them up.
    v4 = fit(t, COLS["tenant and delay"])[0]
    fair = {}
    for name, cost in (("with debt", b[2]), ("without debt", v4[2])):
        pts = []
        for x in t[t.yrs > 0].itertuples():
            c, cf, _ = flows(as_bond(x.bond), D(TEST))
            pv = [float((cf * df(c) * np.exp(-(x.y - k) / 1e4 * c)).sum()) for k in (0, cost * x.yrs)]
            pts.append((x.bond, pv[1] - pv[0], x.yrs))
        p = float(np.mean([z[1] for z in pts]))
        need = p / (100 - RECOVERY)
        fair[name] = dict(sites=len(pts), points=p, average_years=float(np.mean([z[2] for z in pts])), failures_needed=need, share_of_late_sites={k: need / v for k, v in LATE.items()})
    out = dict(bonds=len(t), dates=dates, owners=grouped("owner"), tenants=grouped("tenant"), delay=b[2], fit=r2, owner_range=np.percentile(draws, [5, 95]).tolist(),
               shuffled_match=float((flips >= b[2]).mean()), curve=dict(first_year=bend[0][2], squared=bend[0][4], fit=bend[1]), unfinished_flag=dict(per_year=started[0][2], flag=started[0][4], fit=started[1]), fair=fair)
    (ROOT / "study/late.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
