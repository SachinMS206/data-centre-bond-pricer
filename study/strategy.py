"""Can the simulation pick bonds? Buy the bonds that pay most for each bp of loss it expects, sell those that pay least, rebuild every month.

Each month-end the simulation is rerun with only what was known that day: finish dates, tenant swaps, Treasury yields and past sale spreads.
It never sees a bond's price. Returns are above a riskless bond with the same payments, so interest rates do not decide the result.
Costs: 1 point per bond round trip and 0.5% a year to borrow the bonds sold.
"""
import itertools
import json
import sys

import numpy as np
import pandas as pd
import theory
from implied_dates import ROOT, TEST, D
from run import load

from tenant_spread.model import Bond, clean_price, flows, spread

OWN = {"CRWV30": Bond(9.25, D("2030-06-01")), "CRWV31A": Bond(9.0, D("2031-02-01"))}   # CoreWeave's own unsecured bonds
START, COST, BORROW, FLOOR, SHUFFLES = "2026-03-31", 1.0, 0.5, 20.0, 20_000
# Swaps with no history: Nvidia before July 2026 is near its first reading, and the other two are held at the only reading I have.
NO_HISTORY = {"NVIDIA": 75.0, "JANE STREET": 304.7, "SOFTBANK": 600.0}
FAMILY = {"covers": 1, "ratio": -1, "premium": -1, "yrs": 1, "owe": 1, "ten": 1, "spread": 1, "price": 1, "last": -1}


class Market:
    def __init__(self):
        self.df = load(extra=True, new=True, clean=True, fixed=True)[1]
        self.t, self.raw = theory.inputs()
        self.known = json.loads((ROOT / "data/known_dates.json").read_text())
        self.cds = pd.concat([pd.read_csv(ROOT / f"data/{n}tenant_cds.csv") for n in ("", "autumn_", "new_")]).drop_duplicates(["date", "tenant"]).set_index(["date", "tenant"]).cds_bp.to_dict()
        self.rent = pd.read_csv(ROOT / "study/cash.csv").set_index("bond").break_even_rate
        self.u = theory.draws()
        p = pd.read_csv(ROOT / "data/history.csv")
        self.days = sorted(p.date.unique())
        p["spread"] = [spread(self.bond(b, d), D(d), self.df[d], x) for b, d, x in zip(p.bond, p.date, p.price)]
        self.p = p.set_index(["bond", "date"])

    def built(self, b, d):
        """Finish date as it was known on that day."""
        k = self.known.get(b) or [[self.raw[b]["built"]] * 2, *self.raw[b].get("revised", [])]
        seen = [new for day, new in k if day <= d]
        return seen[-1] if seen else k[0][1]

    def bond(self, b, d):
        if b in OWN:
            return OWN[b]
        r = self.raw[b]
        return Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(self.built(b, d)))

    def tenant(self, b, d):
        t = self.raw[b]["tenant"]
        if t == "COREWEAVE":
            return self.p.xs(d, level="date").spread.reindex(list(OWN)).mean()
        return self.cds.get((d, t), NO_HISTORY.get(t, np.nan))

    def forward(self, b, d0, d1):
        """Points gained above a riskless bond with the same payments."""
        p0, p1, s0 = self.p.price[b, d0], self.p.price[b, d1], self.p.spread[b, d0]
        years = (D(d1) - D(d0)).days / 365.25
        same = clean_price(self.bond(b, d0), D(d1), self.df[d1], 0, s0 / 1e4, 0, 1, 0)
        return 100 * (p1 - same) / p0 + s0 / 100 * years

    def signal(self, d, refinance=True, **change):
        """What each bond pays, and what the simulation says covers its losses, on one day."""
        base, loan, rows = self.t.set_index("bond"), theory.new_loan_yield(d, self.df[d]), []
        day, theory.TODAY = theory.TODAY, D(d)
        for b in sorted(self.p.xs(d, level="date").index):
            if b in OWN or b not in base.index:
                continue
            ten, yrs = self.tenant(b, d), max(0, (D(self.built(b, d)) - D(d)).days / 365.25)
            if not np.isfinite(ten):
                continue
            x = base.loc[b].copy()
            x["bond"], x["ten"], x["yrs"], x["plan"] = b, ten, yrs, max(x["plan"], yrs)
            x["cover"] = self.rent.get(b, np.nan) / loan if refinance else np.nan
            raw = self.raw | {b: self.raw[b] | {"built": self.built(b, d)}}
            covers = theory.fair(x, raw, self.df[d], self.u, **change)[0]
            pays = self.p.spread[b, d]
            rows.append(dict(date=d, bond=b, tenant=x["tenant"], owner=x["owner"], yrs=yrs, owe=x["owe"], ten=ten, price=self.p.price[b, d], spread=pays, covers=covers, premium=pays - covers, ratio=pays / max(covers, FLOOR)))
        theory.TODAY = day
        return pd.DataFrame(rows)


def panel(m, **k):
    """Every bond with a price at this month-end and the next, with its signal and what it went on to earn."""
    out = []
    for d0, d1 in zip(m.days[:-1], m.days[1:]):
        if d0 < START:
            continue
        s = m.signal(d0, **k)
        s = s[[(b, d1) in m.p.index for b in s.bond]].copy()
        s["next"], s["gain"] = d1, [m.forward(b, d0, d1) for b in s.bond]
        i = m.days.index(d0)
        s["last"] = [m.forward(b, m.days[i - 1], d0) if (b, m.days[i - 1]) in m.p.index else np.nan for b in s.bond]
        out.append(s)
    return pd.concat(out, ignore_index=True)


def pick(g, key="ratio", low_first=False, share=3):
    g = g.sort_values([key, "bond"], ascending=[low_first, True])
    k = max(2, len(g) // share)
    return {b: 1 / k for b in g.head(k).bond} | {b: -1 / k for b in g.tail(k).bond}


def run(f, key="ratio", low_first=False, share=3, cost=COST, hold=False):
    held, rows = {}, []
    for d, g in f[f[key].notna()].groupby("date"):
        if len(g) < 6:
            continue
        w = pick(g, key, low_first, share)
        if hold and held:                                          # keep a bond until it crosses the middle of the list
            order = g.sort_values([key, "bond"], ascending=[low_first, True]).bond.tolist()
            rank, k = {b: i for i, b in enumerate(order)}, max(2, len(g) // share)
            buy = [b for b, v in held.items() if v > 0 and rank.get(b, 99) < len(order) / 2]
            sell = [b for b, v in held.items() if v < 0 and len(order) / 2 <= rank.get(b, -1)]
            buy += [b for b in order if b not in buy][:max(0, k - len(buy))]
            sell += [b for b in order[::-1] if b not in sell][:max(0, k - len(sell))]
            w = {b: 1 / len(buy) for b in buy} | {b: -1 / len(sell) for b in sell}
        gain, years = g.set_index("bond").gain, (D(g.next.iloc[0]) - D(d)).days / 365.25
        turn = sum(abs(w.get(b, 0) - held.get(b, 0)) for b in {*w, *held})
        rows.append(dict(date=d, next=g.next.iloc[0], bonds=len(g), gross=sum(v * gain[b] for b, v in w.items()), turn=turn, borrow=BORROW * years, all_bonds=gain.mean(),
                         bought=np.mean([gain[b] for b, v in w.items() if v > 0]), sold=np.mean([gain[b] for b, v in w.items() if v < 0]),
                         buy=" ".join(b for b, v in w.items() if v > 0), sell=" ".join(b for b, v in w.items() if v < 0)))
        held = w
    r = pd.DataFrame(rows)
    r.loc[r.index[-1], "turn"] += sum(map(abs, held.values()))     # sell everything at the end
    r["net"] = r.gross - r.turn * cost / 2 - r.borrow
    return r


def sums(r):
    t = lambda x: float(x.mean() / x.std() * len(x) ** .5)  # noqa: E731
    return dict(months=len(r), won=int((r.gross > 0).sum()), gross=float(r.gross.sum()), net=float(r.net.sum()), t_gross=t(r.gross), t_net=t(r.net), worst=float(r.gross.min()))


def luck(f):
    """Give each bond another bond's returns, the same swap every month. Then ask how often the best of all the sorts I tried does as well as this one."""
    r, names = np.random.default_rng(3), sorted(f.bond.unique())
    months = [g.reset_index(drop=True) for _, g in f.groupby("date") if len(g) >= 6]
    mats = {}
    for key, sign in FAMILY.items():
        mats[key] = []
        for g in months:
            w = pd.Series(0.0, index=g.bond)
            q = g[g[key].notna()]
            if len(q) >= 6:
                for b, v in pick(q, key, sign > 0).items():
                    w[b] = v
            mats[key].append(w.to_numpy())
    gains = [g.gain.to_numpy() for g in months]
    real = {k: sum(float(w @ x) for w, x in zip(ws, gains)) for k, ws in mats.items()}
    one, best = 0, 0
    for _ in range(SHUFFLES):
        label = dict(zip(names, r.permutation(len(names))))
        # Within each month, line the bonds up by their random label, so a bond keeps the same stand-in as far as the list allows.
        mixed = [x[np.argsort([label[b] for b in g.bond])] for g, x in zip(months, gains)]
        got = {k: sum(float(w @ x) for w, x in zip(ws, mixed)) for k, ws in mats.items()}
        one += got["ratio"] >= real["ratio"]
        best += max(map(abs, got.values())) >= real["ratio"]
    return {"alone": (one + 1) / (SHUFFLES + 1), "best_of_all_sorts": (best + 1) / (SHUFFLES + 1), "sorts": real}


def launches(m):
    """Buy each new bond at its sale price and sell at the next month-end: points above a riskless bond with the same payments."""
    rows = []
    for x in pd.read_csv(ROOT / "data/launches.csv").itertuples():
        later = [d for d in m.days if d > x.priced and (x.bond, d) in m.p.index]
        if not later or (D(later[0]) - D(x.priced)).days > 60:
            continue
        near = min(m.df, key=lambda d: abs((D(d) - D(x.priced)).days))
        b, d, years = m.bond(x.bond, x.priced), later[0], (D(later[0]) - D(x.priced)).days / 365.25
        s0 = spread(b, D(x.priced), m.df[near], x.price)
        rows.append(100 * (m.p.price[x.bond, d] - clean_price(b, D(d), m.df[d], 0, s0 / 1e4, 0, 1, 0)) / x.price + s0 / 100 * years)
    r = pd.Series(rows)
    return dict(sales=len(r), average=float(r.mean()), won=int((r > 0).sum()), t=float(r.mean() / r.std() * len(r) ** .5))


def repaid_early(m):
    """Yearly return, in %, if a bond is repaid on its first possible date at the contract price. Uses 21 December prices."""
    out = {}
    for b, c in json.loads((ROOT / "data/calls.json").read_text()).items():
        if b == "about" or (b, TEST) not in m.p.index:
            continue
        t, cash, acc = flows(m.bond(b, TEST), D(TEST))
        end, price = (D(c[0][0]) - D(TEST)).days / 365.25, m.p.price[b, TEST]
        k = t < end + .02
        owed = 100 - cash[k].sum() + sum(x * m.raw[b]["coupon"] / 200 for x in _left(cash[k], m.raw[b]["coupon"]))
        lo, hi = -.5, 1.0
        for _ in range(60):
            y = (lo + hi) / 2
            worth = (cash[k] / (1 + y / 2) ** (2 * t[k])).sum() + owed * c[0][1] / 100 / (1 + y / 2) ** (2 * end) - acc
            lo, hi = (y, hi) if worth > price else (lo, y)
        out[b] = 100 * lo
    return out


def _left(cash, coupon):
    """Face still owed before each payment."""
    owed, out = 100.0, []
    for c in cash:
        out.append(owed)
        owed -= c - owed * coupon / 200
    return out


def main():
    m = Market()
    f = panel(m)
    r = run(f)
    f.round(4).to_csv(ROOT / "study/strategy_panel.csv", index=False)
    r.round(4).to_csv(ROOT / "study/strategy.csv", index=False)
    beta = np.polyfit(r.all_bonds, r.gross, 1)
    out = {"about": "Points per 100 on each side, added up over months. Gross is before costs.", "main": sums(r), "from": START, "to": m.days[-1], "luck": luck(f),
           "break_even_cost": float((r.gross.sum() - r.borrow.sum()) / (r.turn.sum() / 2)), "bought": float(r.bought.sum()), "sold": float(r.sold.sum()), "all_bonds": float(r.all_bonds.sum()),
           "against_all_bonds": {"beta": float(beta[0]), "gain_a_month": float(beta[1])},
           "months_bonds_rose": sums(r[r.all_bonds > 0]) if (r.all_bonds > 0).sum() > 1 else None, "months_bonds_fell": sums(r[r.all_bonds <= 0]),
           "half_cost": sums(run(f, cost=.5)), "hold": sums(run(f, hold=True)), "quarters": sums(run(f, share=4)), "halves": sums(run(f, share=2)),
           "without_tenant": {t: sums(run(f[f.tenant != t])) for t in sorted(f.tenant.unique())},
           "without_owner": {t: sums(run(f[f.owner != t])) for t in sorted(f.owner.unique())},
           "without_bond": {b: sums(run(f[f.bond != b])) for b in sorted(f.bond.unique())}}
    old = f[["date", "bond", "ratio"]].assign(date=f.date.map(dict(zip(m.days[:-1], m.days[1:]))))
    aged = f.drop(columns="ratio").merge(old, on=["date", "bond"])
    out["signal_a_month_old"], out["same_months"] = sums(run(aged)), sums(run(f[f.date > START]))
    pairs = f[f.duplicated(["date", "tenant"], keep=False)].sort_values("ratio").groupby(["date", "tenant"]).gain.agg(lambda x: x.iloc[-1] - x.iloc[0]).groupby("date").mean()
    out["same_tenant_only"] = dict(months=len(pairs), won=int((pairs > 0).sum()), gross=float(pairs.sum()))
    flat = panel(m, refinance=False)
    out["no_refinancing"] = {"all": sums(run(flat)), "without_nvidia": sums(run(flat[flat.tenant != "NVIDIA"]))}
    slow = panel(m, slips="record")
    out["my_slip_records"] = {"all": sums(run(slow)), "without_nvidia": sums(run(slow[slow.tenant != "NVIDIA"]))}

    own = pd.DataFrame([dict(date=a, near=m.forward("APLD1", a, b), own=np.mean([m.forward(x, a, b) for x in OWN])) for a, b in zip(m.days[:-1], m.days[1:]) if ("APLD1", a) in m.p.index and ("APLD1", b) in m.p.index])
    out["landlord_v_tenant"] = {str(k): dict(months=len(own), won=int((own.near > k * own.own).sum()), gross=float((own.near - k * own.own).sum()),
                                            t=float((own.near - k * own.own).mean() / (own.near - k * own.own).std() * len(own) ** .5)) for k in (0, .2, .3, .4, .5, .6, .8, 1)}
    out["buy_at_launch"], out["repaid_at_first_date_pct"] = launches(m), repaid_early(m)
    now = json.loads((ROOT / "study/theory.json").read_text())["bonds"]
    now = pd.DataFrame(now).assign(ratio=lambda x: x.pays / x.covers_losses.clip(lower=FLOOR))
    w = pick(now)
    out["today"] = {"date": TEST, "buy": [b for b, v in w.items() if v > 0], "sell": [b for b, v in w.items() if v < 0],
                    "rows": now.sort_values("ratio", ascending=False)[["bond", "pays", "covers_losses", "ratio"]].to_dict("records")}
    if "mixes" in sys.argv:
        got = []
        for v, h, k, q, x in itertools.product((7, 13), (.25, .75), (.25, .75), (0.0, 1.0), (.014, .042)):
            z = panel(m, value=v, half_built=h, keep_lease=k, leave=q, fail=x)
            got.append((sums(run(z)), sums(run(z[z.tenant != "NVIDIA"]))))
        pick2 = lambda i, k: [g[i][k] for g in got]  # noqa: E731
        mix = {n: {k: [float(np.min(pick2(i, k))), float(np.mean(pick2(i, k))), float(np.max(pick2(i, k)))] for k in ("gross", "net")} for i, n in enumerate(("all", "without_nvidia"))}
        (ROOT / "study/strategy_mixes.json").write_text(json.dumps({"about": "Lowest, average and highest over 32 mixes of the simulation's assumptions.", **mix}, indent=1) + "\n")
    (ROOT / "study/strategy.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(r.drop(columns=["buy", "sell"]).round(2).to_string())
    print(json.dumps({k: v for k, v in out.items() if k != "without_bond"}, indent=1, default=float))


if __name__ == "__main__":
    main()
