"""Fourth version: splits the sector premium into a level and a price of delay.

    yearly loss = tenant part (as version three) + level(day) + delay(day) while unfinished

Both daily numbers come from the other bonds, never the one being priced. Designed after
seeing every price in this repo, so these scores show fit, not proof. The proof is live/.
"""
import json

import numpy as np
import pandas as pd
from clean_test import FROZEN
from run import CUT, D, ROOT, TEST, load, need_market, spread
from scipy.optimize import least_squares
from sector_model import summary, value
from select_model import Panel

L0, Q0 = 0.015, FROZEN[2] * 0.015


def everything():
    """All 23 bonds on every test date, including the fund's December prices for the newer ones."""
    bonds, dfs, a = load(extra=True, new=True, clean=True)
    raw = {k: v for f in ("new", "clean") for k, v in json.loads((ROOT / f"data/bonds_{f}.json").read_text()).items()}
    px = pd.read_csv(ROOT / "live/prices.csv")
    px = px[(px.date == TEST) & px.bond.isin(raw)]
    cds = pd.concat([pd.read_csv(ROOT / f"data/{n}tenant_cds.csv") for n in ("", "new_")]).set_index(["date", "tenant"]).cds_bp.to_dict()
    cds[(TEST, "COREWEAVE")] = a[(a.date == TEST) & (a.tenant == "COREWEAVE")].tenant_bp.iloc[0]
    rows = [dict(date=TEST, bond=r.bond, tenant=raw[r.bond]["tenant"], price=r.price, tenant_bp=cds[(TEST, raw[r.bond]["tenant"])],
                 bb=a[a.date == TEST].bb.iloc[0], spread=spread(bonds[r.bond], D(TEST), dfs[TEST], r.price)) for r in px.itertuples()]
    return Panel(pd.concat([a, pd.DataFrame(rows)]), bonds, dfs)


def pairs(p, day):
    return p.a[p.a.date == CUT].reset_index().merge(p.a[p.a.date == day].reset_index(), on="bond")


def est(p, r, dl, dq, x=FROZEN):
    def k(row, lvl, q):
        t, u, _, _, h, _ = row
        return h * (x[0] * t + x[1] * u) + lvl * t + q * u
    i, j = r.index_x, r.index_y
    m0 = p.spread_of(i, value(p.rows[i], k(p.rows[i], L0, Q0)))
    m1 = p.spread_of(j, value(p.rows[j], k(p.rows[j], L0 + dl, Q0 + dq)))
    return p.at_spread(j, r.spread_x / 1e4 + m1 - m0)


def daily(p, others):
    f = lambda z: [est(p, q, *(z / 100)) - q.price_y for q in others]  # noqa: E731
    return least_squares(f, np.array([0.3, 0.3]), loss="soft_l1", bounds=([-3, -3], [10, 40])).x / 100


def main():
    need_market()
    p, out, res = everything(), {}, []
    for d in ("2026-09-30", "2026-10-31", TEST):
        m = pairs(p, d)
        rows = list(m.itertuples())
        for r in rows:
            others = [q for q in rows if q.bond != r.bond]
            dl, dq = daily(p, others)
            avg = np.mean([q.spread_y - q.spread_x for q in others]) / 1e4
            j, s0 = r.index_y, r.spread_x / 1e4
            res.append(dict(date=d, bond=r.bond, unfinished_years=round(float(p.rows[j][1].max()), 2), price=r.price_y, change=r.spread_y - r.spread_x,
                            level_move=1e4 * dl, delay_move=1e4 * dq, model=est(p, r, dl, dq) - r.price_y, peer=p.at_spread(j, s0 + avg) - r.price_y,
                            same=p.at_spread(j, s0) - r.price_y, bb=p.at_spread(j, s0 + p.a.bb[j] - p.a.bb[r.index_x]) - r.price_y))
        out[d] = summary(pd.DataFrame([z for z in res if z["date"] == d]))
    t = pd.DataFrame(res)
    out["all"] = summary(t)
    print(json.dumps(out, indent=1))
    print(t[t.date != "2026-09-30"].round(1).to_string(index=False))
    t.round(3).to_csv(ROOT / "study/delay_test.csv", index=False)
    (ROOT / "study/delay_test.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
