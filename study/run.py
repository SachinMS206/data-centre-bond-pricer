"""Fit on prices up to 31 August 2026, then predict 21 December 2026.

The model's form and its inputs were fixed before the December errors were
looked at. Nothing here is tuned to December.
"""
from collections import defaultdict
import datetime as dt
import json
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tenant_spread.model import Bond, average_life, clean_price, spread  # noqa: E402

CUT, TEST = "2026-08-31", "2026-12-21"
D = dt.date.fromisoformat
OWN = {"CRWV30": Bond(9.25, D("2030-06-01")), "CRWV31A": Bond(9.0, D("2031-02-01"))}


def load(extra=False, new=False, clean=False, fixed=False):
    """extra=True adds the September to November test prices; new=True adds the five later bonds;
    clean=True adds the six clean-test bonds; fixed=True applies the audit's corrections (the frozen tests must not)."""
    def table(name):
        t = pd.read_csv(ROOT / f"data/{name}.csv")
        parts = [t] + ([pd.read_csv(ROOT / f"data/autumn_{name}.csv")] if extra else [])
        if new and name in ("prices", "tenant_cds"):
            parts.append(pd.read_csv(ROOT / f"data/new_{name}.csv"))
        if new and name == "curve":
            parts.append(pd.read_csv(ROOT / "data/long_curve.csv"))
        if clean and name == "prices":
            parts.append(pd.read_csv(ROOT / "data/clean_prices.csv"))
        return pd.concat(parts).drop_duplicates()
    raw = json.loads((ROOT / "data/bonds.json").read_text())
    if new:
        raw.update(json.loads((ROOT / "data/bonds_new.json").read_text()))
    if clean:
        raw.update(json.loads((ROOT / "data/bonds_clean.json").read_text()))
    if fixed:
        for k, v in json.loads((ROOT / "data/corrections.json").read_text()).items():
            if k in raw:
                raw[k].update({x: y for x, y in v.items() if x != "why"})
    bonds = {k: Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r["repay_from"] else None,
                     D(r["built"])) for k, r in raw.items()}
    p = table("prices")
    curve = table("curve")
    dfs = {}
    for d, g in curve.sort_values("years").groupby("date"):
        x, y = np.r_[0, g.years], np.r_[0, np.log(g.df)]
        dfs[d] = lambda t, x=x, y=y: np.exp(np.interp(t, x, y))
    have = (ROOT / "data/market.csv").exists()                      # not published: see data/get_market.py
    bb = table("market").set_index("date").bb_oas / 100 if have else defaultdict(lambda: float("nan"))
    cds = table("tenant_cds").set_index(["date", "tenant"]).cds_bp.to_dict()
    # CoreWeave's swaps can only be read from October 2026, so its own bonds are used throughout.
    own = p[p.bond.isin(OWN)]
    own = own.assign(s=[spread(OWN[b], D(d), dfs[d], x) for d, b, x in zip(own.date, own.bond, own.price)])
    for d, s in own.groupby("date").s.mean().items():
        cds[(d, "COREWEAVE")] = s
    rows = []
    for r in p.itertuples():
        if r.bond in raw and (r.date, raw[r.bond]["tenant"]) in cds:
            rows.append(dict(date=r.date, bond=r.bond, tenant=raw[r.bond]["tenant"], price=r.price,
                             tenant_bp=cds[(r.date, raw[r.bond]["tenant"])], bb=bb[r.date],
                             spread=spread(bonds[r.bond], D(r.date), dfs[r.date], r.price)))
    return bonds, dfs, pd.DataFrame(rows)


def need_market():
    """Stop early in the scripts for versions 2 and 3, which use the BB index."""
    if not (ROOT / "data/market.csv").exists():
        print("Skipped: needs the BB index spread. Run data/get_market.py with your own FRED key. Saved results are unchanged.")
        sys.exit(0)


def predict(x, d, bonds, dfs):
    return np.array([clean_price(bonds[r.bond], D(r.date), dfs[r.date], r.tenant_bp, r.bb, *x) for r in d.itertuples()])


def fit(d, bonds, dfs, use=(1, 1, 1)):
    use = np.array(use, bool)

    def full(z):
        x = np.zeros(3)
        x[use] = z
        return x
    w = 1 / np.sqrt(d.groupby("bond").price.transform("size").to_numpy())   # each bond counts once
    r = least_squares(lambda z: w * (predict(full(z), d, bonds, dfs) - d.price), np.array([0.3, 1.0, 0.01])[use], bounds=(0, 10))
    return full(r.x)


def main():
    need_market()
    bonds, dfs, a = load()
    tr, te = a[a.date <= CUT], a[a.date == TEST].copy()
    out = {"train_rows": len(tr), "train_bonds": int(tr.bond.nunique())}
    x = fit(tr, bonds, dfs)
    out["fit"] = dict(zip(["keep", "market", "build"], x.round(4)))
    te["model"] = predict(x, te, bonds, dfs)
    te["tenant_only"] = predict(fit(tr, bonds, dfs, (1, 0, 0)), te, bonds, dfs)
    te["market_only"] = predict(fit(tr, bonds, dfs, (0, 1, 0)), te, bonds, dfs)
    te["no_build"] = predict(fit(tr, bonds, dfs, (1, 1, 0)), te, bonds, dfs)
    last = tr[tr.date == CUT].set_index("bond")
    move = 1e4 * (te.bb.iloc[0] - last.bb.iloc[0])

    def at(b, s):
        return clean_price(bonds[b], D(TEST), dfs[TEST], 0, s / 1e4, 0, 1, 0)
    te["same_spread"] = [at(b, last.spread[b]) if b in last.index else np.nan for b in te.bond]
    te["spread_plus_BB_move"] = [at(b, last.spread[b] + move) if b in last.index else np.nan for b in te.bond]
    # The model used for changes only: keep each bond's August mispricing.
    gap = dict(zip(last.index, last.spread - [spread(bonds[r.Index], D(CUT), dfs[CUT], p) for r, p in
                                               zip(last.itertuples(), predict(x, last.reset_index(), bonds, dfs))]))
    te["model_spread"] = [spread(bonds[b], D(TEST), dfs[TEST], p) for b, p in zip(te.bond, te.model)]
    te["model_plus_gap"] = [at(b, s + gap[b]) if b in gap else np.nan for b, s in zip(te.bond, te.model_spread)]
    cols = ["model", "model_plus_gap", "tenant_only", "market_only", "no_build", "same_spread", "spread_plus_BB_move"]
    old = te[te.bond.isin(last.index)]
    out["december_miss_old_bonds"] = {c: round(float((old[c] - old.price).abs().mean()), 2) for c in cols}
    new = te[~te.bond.isin(last.index)]
    out["december_miss_new_bonds"] = {c: round(float((new[c] - new.price).abs().mean()), 2) for c in cols if new[c].notna().all()}
    # Leave one bond out, on August data only.
    aug = tr[tr.date == CUT]
    lo = {b: float(predict(fit(tr[tr.bond != b], bonds, dfs), aug[aug.bond == b], bonds, dfs)[0] - aug.price[aug.bond == b].iloc[0])
          for b in aug.bond}
    out["august_leave_one_out"] = {"model": round(np.mean(np.abs(list(lo.values()))), 2)}
    avg = []
    for b in aug.bond:
        s = aug.spread[aug.bond != b].mean() / 1e4
        avg.append(abs(clean_price(bonds[b], D(CUT), dfs[CUT], 0, s, 0, 1, 0) - aug.price[aug.bond == b].iloc[0]))
    out["august_leave_one_out"]["average_spread"] = round(float(np.mean(avg)), 2)
    te["life"] = [average_life(bonds[b], D(TEST)) for b in te.bond]
    te.round(3).to_csv(ROOT / "study/december.csv", index=False)
    (ROOT / "study/results.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))
    print(te.drop(columns=["date", "bb"]).round(1).to_string(index=False))
    print(aug[["bond", "tenant_bp", "spread"]].assign(loo=aug.bond.map(lo)).round(1).to_string(index=False))


if __name__ == "__main__":
    main()
