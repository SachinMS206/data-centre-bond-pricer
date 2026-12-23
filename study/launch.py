"""Did buyers get paid for lateness when these bonds were first sold? Launch prices are real sales, not fund valuations."""
import itertools
import json

import numpy as np
import pandas as pd
from edges import ols
from implied_dates import ROOT, TEST, D
from late import COLS, fit, table
from run import load

SPRING = "2026-07-01"                                             # sold before this: October 2025 to June 2026
FILES = ("bonds", "bonds_new", "bonds_clean", "bonds_unseen", "bonds_missed")
STATIC = {"JANE STREET": 304.7, "SOFTBANK": 600.0}                # one reading each; the rest use the nearest month-end


def yield_at(coupon, price, years=5):
    k, lo, hi = np.arange(1, 2 * years + 1), 0.0, .3
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (coupon / 2 / (1 + m / 2) ** k).sum() + 100 / (1 + m / 2) ** (2 * years) > price else (lo, m)
    return 100 * lo


def deals():
    t = pd.read_csv(ROOT / "data/launches.csv")
    raw = {k: v for f in FILES for k, v in json.loads((ROOT / f"data/{f}.json").read_text()).items() if isinstance(v, dict)}
    site = {k: v[0] for k, v in json.loads((ROOT / "data/sites.json").read_text()).items() if k != "about"}
    swaps = pd.concat([pd.read_csv(ROOT / f"data/{f}.csv") for f in ("tenant_cds", "autumn_tenant_cds", "new_tenant_cds")])
    a = load(extra=True, new=True, clean=True, fixed=True)[2]
    coreweave = a[a.tenant == "COREWEAVE"].groupby("date").tenant_bp.first()

    def tenant(b, day):
        n = raw[b]["tenant"]
        if n in STATIC:
            return STATIC[n]
        s = coreweave if n == "COREWEAVE" else swaps[swaps.tenant == n].groupby("date").cds_bp.last()
        return float(s.iloc[int(np.argmin([abs((D(x) - D(day)).days) for x in s.index]))])

    t["coupon"] = [raw[b]["coupon"] for b in t.bond]
    t["y"] = [100 * (yield_at(c, p) - r) for c, p, r in zip(t.coupon, t.price, t.treasury_5y)]
    t["ten"] = [tenant(b, d) for b, d in zip(t.bond, t.priced)]
    t["yrs"] = [(D(e) - D(d)).days / 365.25 for e, d in zip(t.finish_then, t.priced)]
    t["owe"] = [raw[b]["size"] / (site.get(b) or raw[b].get("mw") or np.nan) for b in t.bond]
    t["held"] = [(D(TEST) - D(d)).days / 365.25 for d in t.priced]
    return t


def slope(z, y, cols, n=5000, seed=0):
    """Effect of the last column, how often shuffled values match it, its bootstrap range and its leave-one-out range."""
    rng = np.random.default_rng(seed)
    X, v = np.c_[np.ones(len(z)), z[cols]].astype(float), z[y].to_numpy(float)
    real = ols(X, v)[-1]
    far = np.mean([abs(ols(np.c_[X[:, :-1], rng.permutation(X[:, -1])], v)[-1]) >= abs(real) for _ in range(n)])
    draws = []
    while len(draws) < n:
        i = rng.integers(0, len(z), len(z))
        if len(set(i)) > len(cols) + 3:
            draws.append(ols(X[i], v[i])[-1])
    out = [ols(np.delete(X, i, 0), np.delete(v, i))[-1] for i in range(len(z))]
    return {"effect": real, "range": np.percentile(draws, [5, 95]).tolist(), "shuffle_chance": far, "without_one": [min(out), max(out)]}


def assumed_prices(t, now, prices=(97, 98, 99, 100, 101)):
    """Five launch prices were never published. Does any mix of them change the answer?"""
    s = t[(t.priced < SPRING) & t.bond.isin(now.index)]
    unknown = s.bond[s.price_known == 0].tolist()
    end, order = now.price[s.bond].to_numpy(), np.argsort(s.yrs.to_numpy(), kind="stable")
    X, W, rows = np.c_[np.ones(len(s)), s.ten, s.yrs], np.c_[np.ones(len(s)), s.yrs], []
    for mix in itertools.product(prices, repeat=len(unknown)):
        px = s.bond.map(dict(zip(unknown, mix))).fillna(s.price).to_numpy(float)
        pay = np.array([100 * (yield_at(c, p) - r) for c, p, r in zip(s.coupon, px, s.treasury_5y)])
        gain = (end - px + s.coupon * s.held) / px * 100
        rows.append([ols(X, pay)[-1], ols(W, gain)[-1], gain.to_numpy()[order][-5:].mean()])
    low, high = np.min(rows, axis=0), np.max(rows, axis=0)
    return {"bonds": unknown, "from": min(prices), "to": max(prices), "mixes": len(rows), **{k: [low[i], high[i]] for i, k in enumerate(("launch_pay", "gain_per_year", "slowest_five"))}}


def main():
    t = deals()
    now = table()[0].set_index("bond")
    s = t[(t.priced < SPRING) & t.bond.isin(now.index)].copy()
    for c in ("y", "ten", "yrs", "owe", "price"):
        s[c + "_now"] = now[c][s.bond].to_numpy()
    s["ten_move"] = s.ten_now - s.ten
    s["rise"] = s.y_now - s.y
    s["gain"] = (s.price_now - s.price + s.coupon * s.held) / s.price * 100
    out = {"spring_bonds": len(s), "all_deals": len(t)}
    out["at_launch"] = {k: slope(s, "y", c) for k, c in {"tenant": ["ten", "yrs"], "tenant and market": ["ten", "cdx_hy", "yrs"], "tenant and debt": ["ten", "owe", "yrs"]}.items()}
    out["same_bonds_december"] = {k: slope(s, "y_now", c) for k, c in {"tenant": ["ten_now", "yrs_now"], "tenant and debt": ["ten_now", "owe_now", "yrs_now"]}.items()}
    out["gain_per_year_of_building"] = {k: slope(s, "gain", c) for k, c in {
        "alone": ["yrs"], "tenant": ["ten_move", "yrs"], "tenant and debt": ["ten_move", "owe", "yrs"], "time held": ["held", "yrs"], "launch spread": ["y", "yrs"], "all of them": ["ten_move", "owe", "held", "y", "yrs"]}.items()}
    known = s[s.price_known == 1]
    out["known_prices_only"] = {"bonds": len(known), "at_launch": slope(known, "y", ["ten", "yrs"]), "gain": slope(known, "gain", ["ten_move", "yrs"])}
    out["assumed_prices"] = assumed_prices(t, now)
    no = s[~s.bond.isin(["PERURIDGE", "SOUTHVALLEY"])]
    out["without_nvidia"] = {"at_launch": slope(no, "y", ["ten", "yrs"]), "gain": slope(no, "gain", ["ten_move", "yrs"])}
    q = s.sort_values("yrs")
    out["shortest_five"], out["longest_five"] = ({"bonds": x.bond.tolist(), "years": x.yrs.mean(), "gain": x.gain.mean()} for x in (q.head(5), q.tail(5)))
    # Six-month horizon for everyone is not possible with these data, so compare gains per year held too.
    out["per_year_held"] = {"shortest": float((q.head(5).gain / q.head(5).held).mean()), "longest": float((q.tail(5).gain / q.tail(5).held).mean())}
    out["later_deals"] = t[t.priced >= SPRING][["bond", "priced", "y", "yrs"]].to_dict("records")
    out["tenant_only_rule"] = [float(v) for v in fit(table()[0], COLS["tenant only"])[0]]
    out["points"] = s[["bond", "yrs", "y", "ten", "yrs_now", "y_now", "ten_now", "gain"]].to_dict("records")
    (ROOT / "study/launch.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "points"}, indent=1, default=float))


if __name__ == "__main__":
    main()
