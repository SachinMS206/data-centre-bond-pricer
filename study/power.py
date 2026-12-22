"""Is the market charging for missing power, separately from an unfinished building?

spread = base + share * tenant + building * years unfinished + power * years until full power
Power dates and sources: data/power.json (collected after the model's misses were known).
"""
import json

import numpy as np
from implied_dates import DATES, ROOT, TEST, D, ols, panel

COLS = ["tenant_bp", "years", "power"]


def with_power():
    _, a, raw = panel()
    P = json.loads((ROOT / "data/power.json").read_text())

    def wait(b, d, life):
        v = P[b][0]
        if v == "unknown":
            return np.nan
        if b == "EDGED" and d < "2026-11-25":
            v = "2027-12-31"
        return 0.0 if v == "live" else min(life, max(0.0, (D(v) - D(d)).days / 365.25))
    a["power"] = [wait(b, d, x) for b, d, x in zip(a.bond, a.date, a.life)]
    return a.dropna(subset=["power"]), raw


def main():
    a, _ = with_power()
    out = {"by_date": []}
    for d in DATES:
        t = a[a.date == d].reset_index(drop=True)
        b, r = ols(t, COLS)
        rng, boot = np.random.default_rng(3), []
        while len(boot) < 2000:
            k = t.iloc[rng.integers(0, len(t), len(t))]
            if np.linalg.matrix_rank(np.c_[np.ones(len(k)), k[COLS]]) == 4:
                boot.append(ols(k, COLS)[0][3])
        lo, hi = np.percentile(boot, [5, 95])
        out["by_date"].append(dict(date=d, bonds=len(t), building=b[2], power=b[3], power_low=lo, power_high=hi, explained=r,
                                   without_power=ols(t, COLS[:2])[1]))
    t = a[a.date == TEST].reset_index(drop=True)
    rng, full = np.random.default_rng(4), ols(t, COLS)[0][3]
    out["shuffled_power_matches"] = float(np.mean([ols(t.assign(power=rng.permutation(t.power)), COLS)[0][3] >= full for _ in range(5000)]))
    k = t[t.tenant != "NVIDIA"]
    out["without_nvidia"] = dict(power=ols(k, COLS)[0][3], building=ols(k, COLS)[0][2], explained=ols(k, COLS)[1])
    out["leave_one_out_power"] = [float(min(v)), float(max(v))] if (v := [ols(t.drop(n), COLS)[0][3] for n in range(len(t))]) else []
    (ROOT / "study/power.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
