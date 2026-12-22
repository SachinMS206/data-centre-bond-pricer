"""Three bonds no version had priced, with the rules fixed first in PREREGISTRATION.md."""
import json

import numpy as np
from implied_dates import ROOT, TEST, D, ols, panel
from run import load

from tenant_spread.model import Bond, flows, spread

V5, V4 = (-19.729998936, 0.293017512, 148.818583178, 21.643639808), (175.502094342, 0.256239761, 256.886366030)


def main():
    raw = json.loads((ROOT / "data/bonds_unseen.json").read_text())
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    _, a, _ = panel()
    t = a[a.date == TEST].reset_index(drop=True)
    alone, average = ols(t, ["tenant_bp"])[0], t.spread.mean()
    rows = {}
    for k, r in raw.items():
        b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), None, D(r["built"]))
        s = spread(b, D(TEST), dfs[TEST], r["price"])
        if "tenant_yield" in r:
            y, day, life = r["tenant_yield"]
            ten = 100 * y - 1e4 * float(2 * (dfs[day](np.array([life]))[0] ** (-1 / (2 * life)) - 1))
        else:
            ten = r["tenant_bp"]
        yrs, debt = (D(r["built"]) - D(TEST)).days / 365.25, r["size"] / r["mw"]
        guess = {"version 5": V5[0] + V5[1] * ten + V5[2] * yrs + V5[3] * debt, "version 4": V4[0] + V4[1] * ten + V4[2] * yrs, "tenant only": alone[0] + alone[1] * ten, "average": average}

        def price(sp, b=b):
            c, cf, acc = flows(b, D(TEST))
            return float((cf * dfs[TEST](c) * np.exp(-sp / 1e4 * c)).sum() - acc)

        rows[k] = dict(name=r["name"], pays=s, tenant_bp=ten, years=yrs, debt=debt, price=r["price"], guess=guess, model_price=price(guess["version 5"]))
    miss = {m: float(np.mean([abs(x["pays"] - x["guess"][m]) for x in rows.values()])) for m in ("version 5", "version 4", "tenant only", "average")}
    # Checks on uncertain inputs, not used for the result.
    c = rows["SECOSMOS"]
    alt = dict(cosmos_if_finished=c["guess"]["version 5"] - V5[2] * c["years"], zenith_if_tenant_double=rows["ZENITHARC"]["guess"]["version 5"] + V5[1] * rows["ZENITHARC"]["tenant_bp"])
    # Refit with all 20, reported only.
    debt = json.loads((ROOT / "study/attack.json").read_text())["site_debt"]
    X = [[1, x.tenant_bp, x.years, debt[x.bond]] for x in t.itertuples()] + [[1, x["tenant_bp"], x["years"], x["debt"]] for x in rows.values()]
    Y = np.array([*t.spread, *[x["pays"] for x in rows.values()]])
    B = np.linalg.lstsq(np.array(X), Y, rcond=None)[0]
    fit = 1 - ((Y - np.array(X) @ B) ** 2).sum() / ((Y - Y.mean()) ** 2).sum()
    out = dict(rows=rows, miss_bp=miss, winner=min(miss, key=miss.get), alternatives=alt, refit_20=dict(numbers=B.tolist(), fit=float(fit)))
    (ROOT / "study/unseen.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
