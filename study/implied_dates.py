"""What finish date is each bond's price expecting, and what has a year of delay cost over time?

Fit spread = base + share * tenant spread + cost * years unfinished on the other bonds, then solve for
the years that make this bond fair. Everything the three numbers miss is read as lateness, so this is a
screen for where to look, not a forecast.
"""
import datetime as dt
import json

import numpy as np
import pandas as pd
from delay_model import everything
from run import ROOT, TEST, D, load
from sector_model import CUT  # noqa: F401

from tenant_spread.model import Bond, flows

DATES = ["2026-07-31", "2026-08-31", "2026-09-30", "2026-10-31", TEST]
TEXAS = ["GALAXY", "FLASH", "STINGRAY", "BLACKPEARL", "CIPHER"]
COLS = ["tenant_bp", "years"]


def terms():
    """Bond terms with the audit's corrections applied."""
    raw = {k: v for f in ("bonds", "bonds_new", "bonds_clean") for k, v in json.loads((ROOT / f"data/{f}.json").read_text()).items()}
    for k, v in json.loads((ROOT / "data/corrections.json").read_text()).items():
        if k != "about":
            raw[k].update({x: y for x, y in v.items() if x != "why"})
    return raw


def corrected(p, raw):
    """Rebuild payments and spreads for the corrected bonds, and bonds whose finish date was later revised."""
    fixes = [k for k in json.loads((ROOT / "data/corrections.json").read_text()) if k != "about"] + [k for k in raw if "revised" in raw[k]]
    _, dfs, _ = load(extra=True, new=True, clean=True)
    for i in p.a.index[p.a.bond.isin(fixes)]:
        r = p.a.loc[i]
        x = raw[r.bond]
        b = Bond(x["coupon"], D(x["maturity"]), tuple(x["repay"]), D(x["repay_from"]) if x["repay_from"] else None, D(finish(raw, r.bond, r.date)))
        t, cf, acc = flows(b, D(r.date))
        u = np.minimum(t, max(0.0, (b.built - D(r.date)).days / 365.25))
        p.rows[i] = (t, u, cf * dfs[r.date](t), acc, *p.rows[i][4:])
        p.a.loc[i, "spread"] = 1e4 * p.spread_of(i, r.price)
    return p


def finish(raw, bond, day):
    """Finish date as known on `day`: later announcements replace the original guidance."""
    d = raw[bond]["built"]
    for known, new in raw[bond].get("revised", []):
        if known <= day:
            d = new
    return d


def panel():
    raw = terms()
    p = corrected(everything(), raw)
    a = p.a.copy()
    a["life"] = [float(r[0].max()) for r in p.rows]
    a["finish"] = [finish(raw, b, d) for b, d in zip(a.bond, a.date)]
    a["years"] = [min(t, max(0.0, (D(f) - D(d)).days / 365.25)) for t, f, d in zip(a.life, a.finish, a.date)]
    return p, a[a.life < 12], raw                     # the 2042 to 2049 bonds need long-dated tenant risk


def ols(t, cols=COLS):
    X, y = np.c_[np.ones(len(t)), t[cols]], t.spread.to_numpy()
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return b, float(1 - ((y - X @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def ranges(t, n=2000, seed=5):
    rng, out = np.random.default_rng(seed), []
    while len(out) < n:
        k = t.iloc[rng.integers(0, len(t), len(t))]
        if k.years.nunique() > 2 and k.tenant_bp.nunique() > 1:
            out.append(ols(k)[0])
    return np.percentile(out, [5, 95], axis=0)


def main():
    p, a, raw = panel()
    out = {"over_time": []}
    for d in DATES:
        t = a[a.date == d]
        (b, r2), (lo, hi) = ols(t), ranges(t)
        out["over_time"].append(dict(date=d, bonds=len(t), base=b[0], share=b[1], cost=b[2], low=lo[2], high=hi[2], explained=r2))
    t = a[a.date == TEST].reset_index(drop=True)
    full = ols(t)[0][2]
    rng = np.random.default_rng(2)
    shuffled = np.array([ols(t.assign(years=rng.permutation(t.years)))[0][2] for _ in range(5000)])
    unsure = t.bond.map(lambda b: any("date" in e for e in raw[b]["estimated"]))
    wobble = [ols(t.assign(years=np.where(t.years > 0, np.maximum(0, t.years + rng.normal(0, 0.25, len(t))), 0)))[0][2] for _ in range(3000)]
    t["size"], t["coupon"], t["texas"] = t.bond.map(lambda b: raw[b]["size"]), t.bond.map(lambda b: raw[b]["coupon"]), t.bond.isin(TEXAS) * 1.0
    power = t.assign(years=[{"PERURIDGE": 3.0, "SOUTHVALLEY": 2.0}.get(b, y) for b, y in zip(t.bond, t.years)])
    out["checks"] = {"shuffled_dates_match": float((shuffled >= full).mean()), "confirmed_dates_only": [int((~unsure).sum()), ols(t[~unsure])[0][2]],
                     "dates_wrong_by_3_months": np.percentile(wobble, [5, 95]).tolist(), "without_coreweave": ols(t[t.tenant != "COREWEAVE"])[0][2],
                     "without_nvidia": ols(t[t.tenant != "NVIDIA"])[0][2], "tenant_only_explains": ols(t, ["tenant_bp"])[1],
                     "delay_only_explains": ols(t, ["years"])[1], "with_grid_power_dates": list((ols(power)[0][2], ols(power)[1])),
                     **{f"adding_{c}": ols(t, [*COLS, c])[0][2] for c in ("size", "coupon", "life", "texas")}}
    rows = []
    for d in DATES[1:]:
        s = a[a.date == d].reset_index(drop=True)
        for n in range(len(s)):
            b = ols(s.drop(n))[0]
            gap = s.spread[n] - b[0] - b[1] * s.tenant_bp[n] - b[2] * s.years[n]
            extra = gap / b[2]
            total = max(0.0, s.years[n] + extra)
            rows.append(dict(date=d, bond=s.bond[n], guided=s.finish[n], spread=s.spread[n], gap_bp=gap, extra_years=extra,
                             implied=str(D(d) + dt.timedelta(round(365.25 * total)))[:10]))
    r = pd.DataFrame(rows)
    out["typical_error_years"] = float(np.sqrt((r[r.date == TEST].extra_years ** 2).mean()))
    r.round(3).to_csv(ROOT / "study/implied_dates.csv", index=False)
    (ROOT / "study/implied_dates.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))
    print(r.pivot(index="bond", columns="date", values="extra_years").round(2).to_string())


if __name__ == "__main__":
    main()
