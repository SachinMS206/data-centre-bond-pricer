"""The third version on six bonds it was not designed, fitted or tested on. Rules: PREREGISTRATION.md."""
import json

import pandas as pd
from run import CUT, ROOT, load, need_market
from scipy.optimize import minimize_scalar
from sector_model import rate, summary, value
from select_model import Panel

FROZEN = (0.0435, 0.5141, 0.4145)


def moves(p, day, names, x=FROZEN, base=CUT):
    """Price `names` on `day`; the premium move comes only from bonds outside `names`."""
    a = p.a
    m = a[a.date == base].reset_index().merge(a[a.date == day].reset_index(), on="bond")

    def est(r, dp, lvl=0.015):
        i, j = r.index_x, r.index_y
        m0 = p.spread_of(i, value(p.rows[i], rate(p.rows[i], x, lvl)))
        m1 = p.spread_of(j, value(p.rows[j], rate(p.rows[j], x, lvl + dp)))
        return p.at_spread(j, r.spread_x / 1e4 + m1 - m0)
    known, target = m[~m.bond.isin(names)], m[m.bond.isin(names)]
    dp = minimize_scalar(lambda z: sum(abs(est(q, z) - q.price_y) for q in known.itertuples()), bounds=(-0.02, 0.06), method="bounded").x
    avg = (known.spread_y - known.spread_x).mean() / 1e4
    return pd.DataFrame([dict(date=day, bond=r.bond, price=r.price_y, change=r.spread_y - r.spread_x, premium_move=1e4 * dp,
                              model=est(r, dp) - r.price_y, peer=p.at_spread(r.index_y, r.spread_x / 1e4 + avg) - r.price_y,
                              same=p.at_spread(r.index_y, r.spread_x / 1e4) - r.price_y,
                              bb=p.at_spread(r.index_y, r.spread_x / 1e4 + a.bb[r.index_y] - a.bb[r.index_x]) - r.price_y) for r in target.itertuples()])


def main():
    need_market()
    bonds, dfs, a = load(extra=True, new=True, clean=True)
    names = list(json.loads((ROOT / "data/bonds_clean.json").read_text()))
    p = Panel(a, bonds, dfs)
    t = pd.concat([moves(p, d, names) for d in ("2026-09-30", "2026-10-31")])
    out = {"all": summary(t), **{d: summary(g) for d, g in t.groupby("date")}}
    print(json.dumps(out, indent=1))
    print(t.round(1).to_string(index=False))
    t.round(3).to_csv(ROOT / "study/clean_test.csv", index=False)
    (ROOT / "study/clean_test.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
