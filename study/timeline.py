"""When did the wait start to cost buyers? Returns since launch at each month-end, and what the free wait was worth."""
import json

import numpy as np
import pandas as pd
from edges import ols
from implied_dates import ROOT, TEST, D
from late import table
from launch import SPRING, deals

from tenant_spread.model import Bond, flows


def loss_per_bp(r, day):
    """Points lost for each 1bp of extra spread on a bond sold at par, at a flat 4% risk-free rate."""
    b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(r["built"]))
    t, cash, _ = flows(b, D(day))
    pv = cash * np.exp(-r["coupon"] / 100 * t)
    return float((pv * t).sum() / pv.sum() / 100)


def prices():
    p = pd.concat([pd.read_csv(ROOT / f"data/{f}.csv") for f in ("prices", "autumn_prices", "new_prices", "clean_prices")])
    p = p.groupby(["date", "bond"]).price.median()
    now = table()[0].set_index("bond").price
    return pd.concat([p, pd.Series(now.to_numpy(), index=pd.MultiIndex.from_product([[TEST], now.index]))]).groupby(level=[0, 1]).last()


def main():
    t, p = deals(), prices()
    t = t[t.priced < SPRING].set_index("bond")
    rows = []
    for day in sorted({d for d, _ in p.index}):
        z = t[[b in p[day].index and D(day) > D(s) for b, s in zip(t.index, t.priced)]].copy()
        if len(z) < 7 or day == "2026-10-30":
            continue
        held = np.array([(D(day) - D(s)).days / 365.25 for s in z.priced])
        z["gain"] = (p[day][z.index] - z.price + z.coupon * held) / z.price * 100
        X = np.c_[np.ones(len(z)), held, z.yrs]
        b = ols(X, z.gain)[-1]
        rng = np.random.default_rng(0)
        far = np.mean([abs(ols(np.c_[X[:, :2], rng.permutation(z.yrs)], z.gain)[-1]) >= abs(b) for _ in range(3000)])
        quick = z.yrs < 1.25
        rows.append({"date": day, "bonds": len(z), "points_per_year_of_building": b, "shuffle_chance": far, "quick": z.gain[quick].mean(), "slow": z.gain[~quick].mean(), "quick_bonds": int(quick.sum())})
    # In dollars: each bond's face value x years to build at launch x a yearly charge x points lost per bp.
    raw = table()[1]
    fair = json.loads((ROOT / "study/theory.json").read_text())["cost_of_a_year"]
    owed = {name: float(sum(raw[k]["size"] / 1000 * t.yrs[k] * c * loss_per_bp(raw[k], t.priced[k]) / 100 for k in t.index)) for name, c in {"fair cost": fair, "December price, debt counted": 148.8}.items()}
    out = {"month_ends": rows, "bonds": len(t), "face_bn": sum(raw[k]["size"] for k in t.index) / 1000, "fair_cost": fair, "free_wait_bn": owed}
    (ROOT / "study/timeline.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(pd.DataFrame(rows).round(3).to_string())
    print(json.dumps({k: v for k, v in out.items() if k != 'month_ends'}, indent=1))


if __name__ == "__main__":
    main()
