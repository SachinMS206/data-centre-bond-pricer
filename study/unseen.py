"""Five bonds the frozen versions were not fitted on, in two rounds, with the rules fixed first in PREREGISTRATION.md."""
import json

import numpy as np
from implied_dates import ROOT, TEST, D, ols, panel
from run import load

from tenant_spread.model import Bond, flows, spread

V5, V4 = (-19.729998936, 0.293017512, 148.818583178, 21.643639808), (175.502094342, 0.256239761, 256.886366030)


def main():
    raw = {k: v | {"round": i} for i, f in enumerate(("bonds_unseen", "bonds_missed"), 1) for k, v in json.loads((ROOT / f"data/{f}.json").read_text()).items()}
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

        rows[k] = dict(name=r["name"], round=r["round"], pays=s, tenant_bp=ten, years=yrs, debt=debt, price=r["price"], guess=guess, model_price=price(guess["version 5"]))

    def missed(which):
        return {m: float(np.mean([abs(x["pays"] - x["guess"][m]) for x in rows.values() if x["round"] in which])) for m in ("version 5", "version 4", "tenant only", "average")}

    miss = missed((1, 2))
    # Checks on uncertain inputs, not used for the result.
    c = rows["SECOSMOS"]
    alt = dict(cosmos_if_finished=c["guess"]["version 5"] - V5[2] * c["years"], zenith_if_tenant_double=rows["ZENITHARC"]["guess"]["version 5"] + V5[1] * rows["ZENITHARC"]["tenant_bp"])
    y, d = rows["YONDR"], rows["DDC01"]
    alt |= dict(yondr_mid_2028=y["guess"]["version 4"] - V4[2] * 184 / 365.25, ddc_three_months_later=d["guess"]["version 4"] + V4[2] * 92 / 365.25, ddc_end_2027=d["guess"]["version 4"] + V4[2] * 214 / 365.25, ddc_swap_input=d["guess"]["version 4"] + V4[1] * (1194 - d["tenant_bp"]))
    # Refit with every bond, reported only.
    debt = json.loads((ROOT / "study/attack.json").read_text())["site_debt"]
    ten = np.array([*t.tenant_bp, *[x["tenant_bp"] for x in rows.values()]])
    yrs = np.array([*t.years, *[x["years"] for x in rows.values()]])
    owe = np.array([*[debt[k] for k in t.bond], *[x["debt"] for x in rows.values()]])
    Y = np.array([*t.spread, *[x["pays"] for x in rows.values()]])
    one, n = np.ones(len(Y)), len(Y)

    def fitted(*cols):
        X = np.column_stack([one, *cols])
        B = np.linalg.lstsq(X, Y, rcond=None)[0]
        lev = np.einsum("ij,ji->i", X, np.linalg.pinv(X))
        r = np.random.default_rng(0)
        draws = []
        for _ in range(5000):
            i = r.integers(0, n, n)
            if np.linalg.matrix_rank(X[i]) == X.shape[1]:
                draws.append(np.linalg.lstsq(X[i], Y[i], rcond=None)[0])
        res = Y - X @ B
        return dict(numbers=B.tolist(), fit=float(1 - (res**2).sum() / ((Y - Y.mean()) ** 2).sum()), left_out_miss=float(np.abs(res / (1 - lev)).mean()),
                    low=np.percentile(draws, 5, axis=0).tolist(), high=np.percentile(draws, 95, axis=0).tolist())

    refit = dict(bonds=n, average_left_out=float(np.abs((Y - Y.mean()) * n / (n - 1)).mean()), tenant=fitted(ten), tenant_delay=fitted(ten, yrs), tenant_debt=fitted(ten, owe),
                 all_three=fitted(ten, yrs, owe), tenant_matters_more_when_late=fitted(ten, yrs, owe, ten * yrs / 1000))
    out = dict(rows=rows, miss_bp=miss, miss_first_three=missed((1,)), miss_last_two=missed((2,)), winner=min(miss, key=miss.get), alternatives=alt, refit_all=refit)
    (ROOT / "study/unseen.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
