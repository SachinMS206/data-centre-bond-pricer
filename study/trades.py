"""Three trade ideas, with what each earns, what it loses and what would prove it wrong.

P&L is in points per 100 face of the long bond. Bond legs earn coupon minus
SOFR funding. The risk-free curve is held still. Costs are assumptions.
"""
import datetime as dt
import json

import numpy as np
import pandas as pd
from run import D, ROOT, TEST, clean_price, load

from tenant_spread.model import hazard

COST_BOND, COST_CDS = 1.0, 0.10       # points for a round trip
BORROW = 0.25                         # points to borrow a bond for six months


def bond_at(b, day, df, s):
    return clean_price(b, day, df, 0, s / 1e4, 0, 1, 0)


def carry(b, price, df, years):
    """Coupon minus funding the purchase price at the risk-free rate."""
    return b.coupon * years - price * (1 / float(df(years)) - 1)


def annuity(s, years, df):
    """Value today of 1 a year paid until default or `years`, quarterly."""
    t = np.arange(0.25, years + 1e-9, 0.25)
    return float((0.25 * df(t) * np.exp(-hazard(s) * t)).sum())


def cds_gain(old, new, years, df):
    """Gain to a protection buyer when the spread moves from old to new, in points."""
    return (new - old) / 100 * annuity(new, years, df)


def oracle(bonds, dfs, a):
    b, df = bonds["APLD2"], dfs[TEST]
    n = a[(a.bond == "APLD2") & (a.date == TEST)].iloc[0]
    day = D(TEST) + dt.timedelta(182)
    c = carry(b, n.price, df, 0.5) - n.tenant_bp / 1e4 * 50
    cost = COST_BOND + COST_CDS
    rows = []
    for name, db, dc in [("Nothing changes", 0, 0), ("Extra yield closes to 25bp over Oracle", n.tenant_bp + 25 - n.spread, 0),
                         ("Autumn repeats: bond +108bp, Oracle +171bp", 108, 171), ("Oracle recovers: both 100bp lower", -100, -100),
                         ("Building trouble: bond +200bp, Oracle flat", 200, 0), ("Sector falls, Oracle does not: bond +100bp", 100, 0)]:
        g = bond_at(b, day, df, n.spread + db) - n.price
        h = cds_gain(n.tenant_bp, n.tenant_bp + dc, 4.5, df)
        rows.append((name, g + h + c - cost))
    # Oracle defaults in six months: swap pays 60, bond is worth `r`.
    for r in (30, 50, 70):
        rows.append((f"Oracle defaults, bond worth {r}", r - n.price + 60 + c - cost))
    # History: start each month, hold to 21 December.
    h = a[a.bond == "APLD2"].set_index("date")
    hist = []
    for d, r in h.iterrows():
        if d == TEST:
            continue
        y = (D(TEST) - D(d)).days / 365.25
        g = n.price - r.price + carry(b, r.price, dfs[d], y)
        hist.append((d, r.spread, r.tenant_bp, r.spread - r.tenant_bp, g,
                     g - r.tenant_bp / 100 * y + cds_gain(r.tenant_bp, n.tenant_bp, 5 - y, df)))
    hist.append((TEST, n.spread, n.tenant_bp, n.spread - n.tenant_bp, 0, 0))
    # How wide must the gap be before standing still pays for the costs?
    p0 = bond_at(b, D(TEST), df, n.tenant_bp + 150)
    wide = bond_at(b, day, df, n.tenant_bp + 150) - p0 + carry(b, p0, df, 0.5) - n.tenant_bp / 1e4 * 50 - cost
    close = bond_at(b, day, df, n.tenant_bp + 100) - p0 + carry(b, p0, df, 0.5) - n.tenant_bp / 1e4 * 50 - cost
    return dict(at150_price=p0, at150_still=wide, at150_to100=close, net=n.spread - n.tenant_bp, carry6=c, breakeven_recovery=n.price - 60 - c + cost), rows, pd.DataFrame(
        hist, columns=["start", "bond", "oracle", "gap", "bond_only", "with_swap"])


def meta(bonds, dfs, a):
    df, L, S = dfs[TEST], bonds["APLD4"], bonds["CSDC"]
    q = a[a.date == TEST].set_index("bond")
    day = D(TEST) + dt.timedelta(182)
    floor = (989 * 95.607 + 500 * 96.607) / 1489
    dur = lambda b, s: bond_at(b, D(TEST), df, s - 50) - bond_at(b, D(TEST), df, s + 50)  # noqa: E731
    ratio = dur(L, q.spread.APLD4) / dur(S, q.spread.CSDC)
    c = carry(L, q.price.APLD4, df, 0.5) - ratio * carry(S, q.price.CSDC, df, 0.5)
    cost = COST_BOND * (1 + ratio) + BORROW * ratio

    def pl(l, s):
        return bond_at(L, day, df, q.spread.APLD4 + l) - q.price.APLD4 - ratio * (bond_at(S, day, df, q.spread.CSDC + s) - q.price.CSDC) + c - cost
    gap = q.spread.APLD4 - q.spread.CSDC
    win = pl(-gap, 0)
    lose = floor - q.price.APLD4 - ratio * (bond_at(S, day, df, q.spread.CSDC) - q.price.CSDC) + c - cost
    rows = [("Nothing changes", pl(0, 0)), ("Power deal approved, gap closes", win), ("Approved, half the gap closes", pl(-gap / 2, 0)),
            ("Power deal fails, redeemed at 95.9", lose), ("Meta or sector weakens: both +100bp", pl(100, 100))]
    return dict(gap=gap, ratio=ratio, carry6=c, floor=floor, breakeven_approval=-lose / (win - lose)), rows


def galaxy(bonds, dfs, a):
    df, q = dfs[TEST], a[a.date == TEST].set_index("bond")
    L, S, day = bonds["GALAXY"], bonds["APLD3"], D(TEST) + dt.timedelta(182)
    pl0, ps0, sl, ss = q.price.GALAXY, q.price.APLD3, q.spread.GALAXY, q.spread.APLD3
    dur = lambda b, s: bond_at(b, D(TEST), df, s - 50) - bond_at(b, D(TEST), df, s + 50)  # noqa: E731
    ratio = dur(L, sl) / dur(S, ss)
    c = carry(L, pl0, df, 0.5) - ratio * carry(S, ps0, df, 0.5)
    cost = COST_BOND * (1 + ratio) + BORROW * ratio
    gap = sl - ss

    def pl(x, y):
        return bond_at(L, day, df, sl + x) - pl0 - ratio * (bond_at(S, day, df, ss + y) - ps0) + c - cost

    def end(x, y):
        return x - pl0 - ratio * (y - ps0) + c - cost
    rows = [("Nothing changes", pl(0, 0)), ("First halls on time, gap halves", pl(-gap / 2, 0)), ("Gap closes to 150bp", pl(150 - gap, 0)),
            ("Autumn repeats: Galaxy +267bp, other +108bp", pl(267, 108)), ("CoreWeave leaves Galaxy only, worth 50", end(50, ps0)),
            ("CoreWeave defaults: Galaxy 40, other 60", end(40, 60)), ("CoreWeave defaults: both 60", end(60, 60))]
    peer = bond_at(L, D(TEST), df, ss)
    out = {r: (peer - pl0) / (peer - r) for r in (40, 50, 60, 70)}
    h = a[a.bond.isin(["GALAXY", "APLD3"])].pivot(index="date", columns="bond", values="spread").dropna()
    print((h.GALAXY - h.APLD3).round(0).to_dict())
    win, lose = pl(-gap / 2, 0), end(50, ps0)
    return dict(gap=gap, ratio=ratio, carry6=c, price_at_peer_spread=peer, points=peer - pl0, breakeven_chance_of_loss=win / (win - lose)), rows, out


def pair(long, short, cases, price_cases, target):
    """Six-month results for a spread-duration-matched pair, from any of the 23 bonds."""
    from delay_model import everything
    bonds, dfs, _ = load(extra=True, new=True, clean=True)
    a, df = everything().a, dfs[TEST]
    q = a[a.date == TEST].set_index("bond")
    L, S, day = bonds[long], bonds[short], D(TEST) + dt.timedelta(182)
    pl0, ps0, sl, ss = q.price[long], q.price[short], q.spread[long], q.spread[short]
    dur = lambda b, s: bond_at(b, D(TEST), df, s - 50) - bond_at(b, D(TEST), df, s + 50)  # noqa: E731
    ratio = dur(L, sl) / dur(S, ss)
    c = carry(L, pl0, df, 0.5) - ratio * carry(S, ps0, df, 0.5)
    cost = COST_BOND * (1 + ratio) + BORROW * ratio
    rows = [(n, bond_at(L, day, df, sl + x) - pl0 - ratio * (bond_at(S, day, df, ss + y) - ps0) + c - cost) for n, x, y in cases]
    rows += [(n, x - pl0 - ratio * (y - ps0) + c - cost) for n, x, y in price_cases]
    h = a[a.bond.isin([long, short])].pivot_table(index="date", columns="bond", values="spread").dropna()
    return dict(gap=ss - sl, ratio=ratio, carry6=c, long_price=pl0, short_price=ps0, target=target,
                history={d: round(float(v)) for d, v in (h[short] - h[long]).items()}), rows


def main():
    bonds, dfs, a = load(fixed=True)
    res = {}
    g = 109.0
    k, rows = pair("PERURIDGE", "GALAXY",
                   [("Gap widens to 200bp", 0.5 * (g - 200), 0.5 * (200 - g)), ("Gap widens to 250bp, the model's tenant difference", 0.5 * (g - 250), 0.5 * (250 - g)),
                    ("Nothing changes", 0, 0), ("Both 100bp wider", 100, 100), ("Gap closes to zero", g / 2, -g / 2),
                    ("Nevada power trouble: Peru Ridge +200bp", 200, 0)],
                   [("CoreWeave defaults: Peru Ridge 75, Galaxy 45", 75, 45), ("CoreWeave defaults: Peru Ridge 70, Galaxy 60", 70, 60),
                    ("Nevada project fails: Peru Ridge worth 50", 50, 88.709)], 200)
    res["nevada"] = dict(k, scenarios=rows)
    print("NEVADA", k)
    print(*[f"  {n}: {v:+.1f}" for n, v in rows], sep="\n")
    h = 12.4
    k, rows = pair("APLD2", "APLD3",
                   [("Nothing changes", 0, 0), ("Gap returns to October's 75bp", 0.5 * (h - 75), 0.5 * (75 - h)),
                    ("Gap widens to 150bp, the model's tenant difference", 0.5 * (h - 150), 0.5 * (150 - h)),
                    ("Oracle site finishes, its bond tightens 100bp", -100, 0), ("Both 100bp wider", 100, 100), ("Gap reverses to -100bp", 0.5 * (h + 100), -0.5 * (h + 100))],
                   [("CoreWeave defaults: Oracle's landlord 88, CoreWeave's 75", 88, 75), ("CoreWeave defaults: Oracle's landlord 88, CoreWeave's 60", 88, 60),
                    ("Oracle defaults: its landlord 60, CoreWeave's 88", 60, 88)], 150)
    res["main"] = dict(k, scenarios=rows)
    print("MAIN", k)
    print(*[f"  {n}: {v:+.1f}" for n, v in rows], sep="\n")
    k, rows = pair("ELKGROVE", "APLD1", [("Gap returns to August's 82bp", 82 - 163.3, 0), ("Nothing changes", 0, 0)], [], 82)
    res["elk"] = dict(k, scenarios=rows)
    print("ELK", *[f"  {n}: {v:+.1f}" for n, v in rows], sep="\n")
    k, rows, hist = oracle(bonds, dfs, a)
    res["oracle"] = dict(k, scenarios=rows)
    print("ORACLE", {i: round(v, 2) for i, v in k.items()})
    print(*[f"  {n}: {v:+.1f}" for n, v in rows], sep="\n")
    print(hist.round(1).to_string(index=False))
    hist.round(2).to_csv(ROOT / "study/oracle_history.csv", index=False)
    k, rows = meta(bonds, dfs, a)
    res["meta"] = dict(k, scenarios=rows)
    print("META", {i: round(v, 2) for i, v in k.items()})
    print(*[f"  {n}: {v:+.1f}" for n, v in rows], sep="\n")
    k, rows, o = galaxy(bonds, dfs, a)
    print(*[f"  {n}: {v:+.1f}" for n, v in rows], sep="\n")
    res["galaxy"] = dict(k, scenarios=rows, implied_chance_lease_ends=o)
    print("GALAXY", {i: round(v, 2) for i, v in k.items()}, {r: round(v, 2) for r, v in o.items()})
    (ROOT / "study/trades.json").write_text(json.dumps(res, indent=1, default=lambda v: float(v)) + "\n")


if __name__ == "__main__":
    main()
