"""Try to break the headline: a rival explanation (debt per megawatt) and every reasonable version of the model at once."""
import itertools
import json

import numpy as np
import pandas as pd
from audit import to_worst
from desk import bond
from implied_dates import DATES, ROOT, TEST, D, ols, panel
from run import load

from tenant_spread.model import spread


def fit(t, cols, w=None, absolute=False):
    """Least squares, optionally weighted; absolute=True minimises misses instead of squared misses, so outliers count less."""
    X, y = np.c_[np.ones(len(t)), t[list(cols)]].astype(float), t.y.to_numpy(float)
    w = np.ones(len(t)) if w is None else np.asarray(w, float)
    b = None
    for _ in range(60 if absolute else 1):
        k = w if b is None else w / np.maximum(np.abs(y - X @ b), 1.0)
        b = np.linalg.lstsq(X * np.sqrt(k)[:, None], y * np.sqrt(k), rcond=None)[0]
    return b


def main():
    _, a, raw = panel()
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    calls = json.loads((ROOT / "data/calls.json").read_text())
    mw = json.loads((ROOT / "data/sites.json").read_text())
    ends = json.loads((ROOT / "data/exits.json").read_text())["leave"]
    a["debt"] = a.bond.map(lambda b: raw[b]["size"] / mw[b][0] if b in mw else np.nan)
    a["size"], a["coupon"] = a.bond.map(lambda b: raw[b]["size"]), a.bond.map(lambda b: raw[b]["coupon"])
    a["life"] = [(D(raw[b]["maturity"]) - D(d)).days / 365.25 for b, d in zip(a.bond, a.date)]
    a["contract_years"], a["contract_spread"] = a.years, a.spread
    for b in ("PERURIDGE", "SOUTHVALLEY"):
        r = raw[b] | {"built": ends[b]["contract_finish"]}
        for i in a.index[a.bond == b]:
            a.loc[i, "contract_years"] = (D(r["built"]) - D(a.date[i])).days / 365.25
            a.loc[i, "contract_spread"] = spread(bond({b: r}, b, a.date[i]), D(a.date[i]), dfs[a.date[i]], a.price[i])
    t = a[a.date == TEST].reset_index(drop=True)
    t["worst"] = [to_worst(bond(raw, b, TEST), p, dfs[TEST], calls.get(b, [])) for b, p in zip(t.bond, t.price)]

    def loo(s, cols):
        miss = []
        for i in range(len(s)):
            b = ols(s.drop(s.index[i]), cols)[0]
            miss.append(abs(s.spread.iloc[i] - b[0] - b[1:] @ s[cols].iloc[i].to_numpy(float)))
        return float(np.mean(miss))

    race = {}
    for day in DATES:
        s = a[(a.date == day) & a.debt.notna()].reset_index(drop=True)
        k = {}
        for n, c in (("delay", ["tenant_bp", "years"]), ("debt", ["tenant_bp", "debt"]), ("both", ["tenant_bp", "years", "debt"])):
            b, r = ols(s, c)
            k[n] = dict(cost=b[1:].tolist(), fit=r, miss_bp=loo(s, c))
        k["bonds"] = len(s)
        k["overlap"] = float(s.years.corr(s.debt))
        race[day] = k
    # The stronger version: tenant, delay and debt together, with each set of finish dates.
    four, rows = {}, None
    for dates in ("builder", "contract"):
        s = t.assign(years=t.contract_years, spread=t.contract_spread) if dates == "contract" else t
        b, r = ols(s, ["tenant_bp", "years", "debt"])
        four[dates] = dict(base=b[0], share=b[1], delay=b[2], debt=b[3], fit=r, miss_bp=loo(s, ["tenant_bp", "years", "debt"]))
        if dates == "builder":
            rows = {x.bond: x.spread - b @ np.array([1, x.tenant_bp, x.years, x.debt]) for x in s.itertuples()}
    b = four["builder"]
    nv = t[t.bond.isin(["PERURIDGE", "SOUTHVALLEY"])]
    split = {x.bond: dict(pays=x.spread, delay=b["delay"] * x.years, debt=b["debt"] * (x.debt - t.debt.median()), tenant=b["share"] * x.tenant_bp) for x in nv.itertuples()}
    ups = [race[d]["both"]["cost"] for d in DATES]
    rng = np.random.default_rng(3)
    slips = []
    for _ in range(20000):                                        # shuffle finish dates with debt kept in the model
        s = t.assign(years=rng.permutation(t.years))
        slips.append(ols(s, ["tenant_bp", "years", "debt"])[0][2])
    boot = np.array([ols(t.iloc[rng.integers(0, len(t), len(t))], ["tenant_bp", "years", "debt"])[0] for _ in range(4000)])
    both = dict(delay_range=np.percentile(boot[:, 2], [5, 95]).tolist(), debt_range=np.percentile(boot[:, 3], [5, 95]).tolist())
    no_nv = t[t.tenant != "NVIDIA"]
    race["december_without_nvidia"] = {n: dict(cost=ols(no_nv, c)[0][1:].tolist(), fit=ols(no_nv, c)[1], miss_bp=loo(no_nv, c))
                                       for n, c in (("delay", ["tenant_bp", "years"]), ("debt", ["tenant_bp", "debt"]), ("both", ["tenant_bp", "years", "debt"]))}

    samples = {"all": t.index == t.index, "no Nvidia": t.tenant != "NVIDIA", "no CoreWeave": t.tenant != "COREWEAVE", "no finished sites": t.years > 0,
               "firm dates": ~t.bond.map(lambda b: any("completion" in e for e in raw[b]["estimated"]))}
    grid = []
    for dates, (sn, keep), ctl, meas, wt, ab in itertools.product(("builder", "contract"), samples.items(), ("none", "debt", "size", "coupon", "life"), ("maturity", "worst"), (False, True), (False, True)):
        if dates == "contract" and (meas == "worst" or sn == "no Nvidia"):
            continue
        s = t[keep].copy()
        s["x"] = s.contract_years if dates == "contract" else s.years
        s["y"] = s.worst if meas == "worst" else s.contract_spread if dates == "contract" else s.spread
        cols = ["tenant_bp", "x"] + ([] if ctl == "none" else [ctl])
        grid.append(dict(dates=dates, sample=sn, control=ctl, measure=meas, weighted=wt, absolute=ab, cost=fit(s, cols, s["size"] if wt else None, ab)[2]))
    g = pd.DataFrame(grid)
    g.round(1).to_csv(ROOT / "study/attack.csv", index=False)
    pairs = [ols(t.drop([i, j]))[0][2] for i, j in itertools.combinations(range(len(t)), 2)]
    out = dict(race=race, both=both, four=four, unexplained=rows, nevada=split, delay_with_debt=[u[1] for u in ups], debt_price=[u[2] for u in ups], shuffled_share=float(np.mean(np.array(slips) >= b["delay"])), typical_debt=float(t.debt.median()), site_debt=dict(zip(t.bond, t.debt)), average_guess_miss_bp=float(np.mean([abs(t.spread[i] - t.spread.drop(i).mean()) for i in t.index])), versions=len(g), positive=int((g.cost > 0).sum()), above_100=int((g.cost > 100).sum()), median=float(g.cost.median()),
               p10=float(g.cost.quantile(.1)), p90=float(g.cost.quantile(.9)), low=float(g.cost.min()), high=float(g.cost.max()), lowest=g.nsmallest(4, "cost").to_dict("records"),
               by_control=g.groupby("control").cost.median().to_dict(), by_sample=g.groupby("sample").cost.median().to_dict(), by_dates=g.groupby("dates").cost.median().to_dict(),
               any_two_left_out=[float(min(pairs)), float(max(pairs))])
    (ROOT / "study/attack.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    for d, k in race.items():
        print(d, {n: ([round(c, 2) for c in v["cost"]], round(v["fit"], 2), round(v["miss_bp"])) for n, v in k.items() if isinstance(v, dict)}, round(k.get("overlap", 0), 2))
    print(json.dumps({k: v for k, v in out.items() if k != "race"}, indent=1, default=float))


if __name__ == "__main__":
    main()
