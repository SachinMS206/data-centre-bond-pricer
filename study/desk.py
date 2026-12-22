"""The questions a desk asks: recovery, where the losses came from, and the risk of a position. Nothing here is fitted."""
import json

import pandas as pd
from implied_dates import CUT, ROOT, TEST, D, finish, ols, panel
from run import load

from tenant_spread.model import Bond, clean_price

VALUES = (6, 8, 10, 12, 15)          # what a buyer might pay, $m per MW


def bond(raw, k, day):
    x = raw[k]
    return Bond(x["coupon"], D(x["maturity"]), tuple(x["repay"]), D(x["repay_from"]) if x["repay_from"] else None, D(finish(raw, k, day)))


def recovery(raw, t):
    mw = json.loads((ROOT / "data/sites.json").read_text())
    rows = []
    for b, r in t.iterrows():
        d = raw[b]["size"] / mw[b][0]
        rows.append(dict(bond=b, name=raw[b]["name"], tenant=r.tenant, mw=mw[b][0], debt_per_mw=d, price=r.price, breakeven=d * r.price / 100,
                         **{f"at_{v}": min(100.0, 100 * v / d) for v in VALUES}))
    return pd.DataFrame(rows).sort_values("debt_per_mw", ascending=False)


def attribution(a, raw, dfs):
    """Split each bond's price move from 31 August to 21 December into causes, in points and dollars."""
    c0, c1 = (ols(a[a.date == d])[0] for d in (CUT, TEST))
    m = a[a.date == CUT].merge(a[a.date == TEST], on="bond")
    rows = []
    for r in m.itertuples():
        b0, b1 = bond(raw, r.bond, CUT), bond(raw, r.bond, TEST)
        parts = {"base": c1[0] - c0[0], "tenant": c1[1] * r.tenant_bp_y - c0[1] * r.tenant_bp_x, "delay": c1[2] * r.years_y - c0[2] * r.years_x}
        parts["other"] = (r.spread_y - r.spread_x) - sum(parts.values())
        still = clean_price(b1, D(TEST), dfs[TEST], 0, r.spread_x / 1e4, 0, 1, 0)     # same spread, new rates and date
        total = r.price_y - r.price_x
        spread_pts, move = r.price_y - still, r.spread_y - r.spread_x
        size = raw[r.bond]["size"] / 1e5
        rows.append(dict(bond=r.bond, name=raw[r.bond]["name"], total=total, rates_and_time=still - r.price_x,
                         **{k: (v / move * spread_pts if abs(move) > 1 else 0.0) for k, v in parts.items()}, dollars_bn=total * size))
        _ = b0
    return pd.DataFrame(rows).sort_values("total")


def risk(t, raw, dfs, k, face_m):
    b, s = bond(raw, k, TEST), t.spread[k]
    p = lambda x: clean_price(b, D(TEST), dfs[TEST], 0, x / 1e4, 0, 1, 0)  # noqa: E731
    cs = (p(s - 5) - p(s + 5)) / 10
    return dict(face_m=face_m, market_value_m=face_m * t.price[k] / 100, spread01_usd=cs / 100 * face_m * 1e6)


def main():
    _, a, raw = panel()
    _, dfs, _ = load(extra=True, new=True, clean=True)
    t = pd.read_csv(ROOT / "study/today.csv").set_index("bond")
    rec, att = recovery(raw, t), attribution(a, raw, dfs)
    size = att.bond.map(lambda b: raw[b]["size"]) / 1e5
    cols = ["rates_and_time", "base", "tenant", "delay", "other"]
    out = {"loss_bn": float(att.dollars_bn.sum()), "loss_by_cause_bn": {c: float((att[c] * size).sum()) for c in cols}, "bonds": len(att)}
    m = json.loads((ROOT / "study/trades.json").read_text())["main"]
    ratio, still = m["ratio"], dict(map(tuple, m["scenarios"]))["Nothing changes"]
    out["ticket"] = {"APLD2": risk(t, raw, dfs, "APLD2", 10), "APLD3": risk(t, raw, dfs, "APLD3", -10 * ratio)}
    d = rec.set_index("bond").debt_per_mw.APLD3
    cost = 1 + ratio + 0.25 * ratio - m["carry6"]
    pays = lambda v: float(88 - t.price.APLD2 - ratio * (min(100, 100 * v / d) - t.price.APLD3) - cost)  # noqa: E731
    out["pair_if_coreweave_defaults"] = {v: pays(v) for v in (4, 6, 8, 10, 12)}
    out["site_value_where_trade_breaks_even"] = float(d / 100 * (t.price.APLD3 - (cost + t.price.APLD2 - 88) / ratio))
    p_cw, p_or = (t.tenant_bp[b] / 1e4 / 0.6 / 2 for b in ("APLD3", "APLD2"))
    out["six_month_default_chance"] = {"CoreWeave": float(p_cw), "Oracle": float(p_or)}
    out["average_result"] = {v: float(p_cw * pays(v) + p_or * (60 - t.price.APLD2 - ratio * (88 - t.price.APLD3) - cost) + (1 - p_cw - p_or) * still) for v in (4, 6, 8)}
    rec.round(2).to_csv(ROOT / "study/recovery.csv", index=False)
    att.round(3).to_csv(ROOT / "study/attribution.csv", index=False)
    (ROOT / "study/desk.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(rec.drop(columns=["tenant"]).round(1).to_string(index=False))
    print(att.round(1).to_string(index=False))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
