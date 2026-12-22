"""Score the frozen model on prices it was not chosen or fitted on. Rules: PREREGISTRATION.md."""
import json

import numpy as np
import pandas as pd
from run import CUT, ROOT, TEST, load
from select_model import Panel


def score(p, form, x, dates):
    a, rows = p.a, []
    start = a[a.date == CUT].reset_index().set_index("bond")
    for j in a.index[a.date.isin(dates) & a.bond.isin(start.index)]:
        r = a.loc[j]
        i, s0 = int(start["index"][r.bond]), start.spread[r.bond] / 1e4
        m0, m1 = (p.spread_of(k, p.price(form, x, [k])[0]) for k in (i, j))
        rows.append(dict(date=r.date, bond=r.bond, price=r.price, funds=None, change=1e4 * (r.spread / 1e4 - s0), model_change=1e4 * (m1 - m0),
                         model=p.at_spread(j, s0 + m1 - m0) - r.price, same=p.at_spread(j, s0) - r.price,
                         bb=p.at_spread(j, s0 + r.bb - a.bb[i]) - r.price))
    return pd.DataFrame(rows)


def summary(t):
    miss = t[["model", "same", "bb"]].abs()
    rng, bonds = np.random.default_rng(7), t.bond.unique()
    by = {b: miss[t.bond == b] for b in bonds}
    wins = [(lambda m: m.model < min(m.same, m.bb))(pd.concat([by[b] for b in rng.choice(bonds, len(bonds))]).mean()) for _ in range(2000)]
    return dict(prices=len(t), bonds=len(bonds), **miss.mean().round(3).to_dict(), closer_than_same=int((miss.model < miss.same).sum()),
                closer_than_bb=int((miss.model < miss.bb).sum()), wins_in_resamples=round(float(np.mean(wins)), 3),
                rank_corr=round(float(t.change.corr(t.model_change, method="spearman")), 2))


def main():
    f = json.loads((ROOT / "study/frozen.json").read_text())
    bonds, dfs, a = load(extra=True)
    p, x = Panel(a, bonds, dfs), np.array(f["numbers"])
    autumn = sorted(d for d in a.date.unique() if CUT < d < TEST)
    out = {}
    for name, dates in [("autumn, unseen", autumn), ("21 December, already seen", [TEST])]:
        t = score(p, f["form"], x, dates)
        out[name] = summary(t)
        print(name, json.dumps(out[name]))
        print(t.drop(columns="funds").round(1).to_string(index=False))
        t.round(3).to_csv(ROOT / f"study/{'autumn' if dates != [TEST] else 'december_v2'}_test.csv", index=False)
    (ROOT / "study/autumn_test.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
