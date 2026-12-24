"""What should lateness cost, from first principles? A simulation of each site that never looks at the bond's price.

Each path draws a finish date, then lets things go wrong in five ways:
1. the tenant defaults, at the rate its own swaps imply, and half the time the lease is lost
2. the building fails before it is finished, at Moody's historical rate for project loans
3. the site is so late that the tenant may leave, and sometimes does and is not replaced
4. the bond comes due before the site is finished
5. the bond comes due and rent will not support a new loan, at one yield for every site
A lost site pays back what its megawatts would sell for, plus any building money not yet spent. Everything is discounted at risk-free rates, so the
result is the extra coupon that covers expected losses and nothing more. Anything the market pays above it is a premium for risk.
"""
import datetime as dt
import itertools
import json

import numpy as np
import pandas as pd
from implied_dates import ROOT, TEST, D
from late import table
from run import load

from tenant_spread.model import Bond, flows

N, YEAR = 20_000, 365.25
BASE = {"value": 10.0, "half_built": .5, "keep_lease": .5, "leave": .5, "yield_vol": .25, "fail": .014, "slips": "industry"}
# Two readings of how late sites run. Industry: Foresight, 9 in 10 data centres late, 34% on average.
# Record: 31 of 79 promises slipped, typically by 62 days (data/promises.json).
SLIPS = {"industry": (.9, .34), "record": (31 / 79, 62 / YEAR / np.log(2))}
LEAVE_AFTER = .74                                                 # years late before the tenant may leave, where the lease is not public (270 days)
TODAY = D(TEST)


def draws(seed=11):
    r = np.random.default_rng(seed)
    return {"slip": r.random(N), "size": r.exponential(size=N), "tenant": r.exponential(size=N), "keep": r.random(N), "fail": r.exponential(size=N), "leave": r.random(N), "yield": r.normal(size=N)}


def fair(x, raw, df, u, extra=0.0, **change):
    """Spread in bp that covers expected losses, and the share of paths that lose money by cause."""
    p = BASE | change
    r = raw[x.bond]
    built = TODAY + dt.timedelta(days=round((x.yrs + extra) * YEAR))
    b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, max(built, D(r["built"])))
    t, cash, _ = flows(b, TODAY)
    bal, left = 100.0, []
    for c in cash:
        left.append(bal)
        bal -= c - bal * b.coupon / 200
    left, last = np.array(left), t[-1]

    chance, much = SLIPS[p["slips"]]
    todo = x.yrs + extra
    late = np.where(u["slip"] < chance, u["size"] * (much / chance * max(x.plan + extra, .5) if p["slips"] == "industry" else much), 0.0) if todo > 0 else np.zeros(N)
    done = todo + late

    never = np.full(N, np.inf)
    hit = {}
    d = u["tenant"] / (x.ten / 1e4 / .6)
    hit["tenant defaults"] = np.where(u["keep"] > p["keep_lease"], d, never)
    f = u["fail"] / max(p["fail"], 1e-9)
    hit["building fails"] = np.where(f < done, f, never)
    limit = todo + x.leave
    hit["tenant leaves"] = np.where((late > x.leave) & (u["leave"] < p["leave"]), limit, never)
    hit["due before finished"] = np.where(done > last, last, never)
    if np.isfinite(x.cover):
        hit["cannot refinance"] = np.where(x.cover * np.exp(-p["yield_vol"] * u["yield"] * np.sqrt(last)) < 1, last, never)
    when = np.minimum.reduce(list(hit.values()))
    cause = np.array(list(hit))[np.argmin(np.array(list(hit.values())), axis=0)]
    lost = when <= last

    # Money not yet spent on building is still there. Work already done sells at a discount until the site is finished.
    built_share = np.clip((x.plan - x.yrs + np.minimum(when, 99)) / np.maximum(x.plan + extra + late, .01), 0, 1)
    share = np.where(when < done, built_share, 1.0)
    sale = p["value"] / x.owe * share * np.where(share < 1, p["half_built"], 1.0) + (1 - share)
    owed = left[np.minimum(np.searchsorted(t, when), len(t) - 1)] / 100
    back = np.minimum(1.0, sale / owed) * owed * 100
    # A failed build recovers no less than Moody's 70% on average.
    back = np.where(cause == "building fails", np.maximum(back, 70 * owed), back)
    alive = (t[None, :] < when[:, None]) | (~lost)[:, None]
    # The coupon that makes the bond worth 100 with these losses, less the coupon that would do it with none.
    # Being repaid early at 100 is then not counted as a loss.
    gap = np.diff(np.r_[0, t])
    due, back = cash - left * b.coupon / 200, back * df(np.minimum(when, last)) * lost
    survive = alive.mean(0)
    # A path that is lost between two payments still earns interest up to that day.
    n = np.minimum(np.searchsorted(t, when), len(t) - 1)
    part = np.where(lost, np.clip(when - np.r_[0, t][n], 0, gap[n]) * left[n] * df(np.minimum(when, last)), 0).mean()
    risky = (100 - (due * df(t) * survive).sum() - back.mean()) / ((left * gap * df(t) * survive).sum() + part)
    safe = (100 - (due * df(t)).sum()) / (left * gap * df(t)).sum()
    return 1e4 * float(risky - safe), {k: float(np.mean(lost & (cause == k))) for k in hit}


def new_loan_yield(day, df):
    """What a new loan costs, in %: the five-year Treasury yield plus the average spread these bonds had been sold at by that day. The same for every site."""
    _, raw = table()
    sold = pd.read_csv(ROOT / "data/launches.csv")
    sold = sold[sold.priced <= day]
    n = np.arange(1, 11) / 2
    treasury = 200 * (1 - df(5.0)) / df(n).sum()
    over = []
    for x in sold.itertuples():
        r = raw[x.bond]
        b = Bond(r["coupon"], D(r["maturity"]), tuple(r["repay"]), D(r["repay_from"]) if r.get("repay_from") else None, D(r["built"]))
        t, cash, _ = flows(b, D(x.priced))
        lo, hi = 0.0, 0.6
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if (cash / (1 + m / 2) ** (2 * t)).sum() > x.price else (lo, m)
        over.append(100 * lo - x.treasury_5y)
    return float(treasury + np.mean(over))


def inputs(day=TEST, df=None):
    t, raw = table()
    df = df or load(extra=True, new=True, clean=True, fixed=True)[1][day]
    # Never the bond's own yield: that would let its price into a model that is meant not to see it.
    cover = pd.read_csv(ROOT / "study/cash.csv").set_index("bond").break_even_rate / new_loan_yield(day, df)
    ex = json.loads((ROOT / "data/exits.json").read_text())["leave"]
    sold = pd.read_csv(ROOT / "data/launches.csv").set_index("bond")
    t["cover"] = [cover.get(b, np.nan) for b in t.bond]
    t["plan"] = [(D(sold.finish_then[b]) - D(sold.priced[b])).days / YEAR if b in sold.index else y for b, y in zip(t.bond, t.yrs)]
    leave = []
    for b, y in zip(t.bond, t.yrs):
        e = ex.get(b, {})
        leave.append((D(e["date"]) - TODAY).days / YEAR - y if "date" in e else e.get("days_after_target", LEAVE_AFTER * YEAR) / YEAR)
    t["leave"] = leave
    t["plan"] = t[["plan", "yrs"]].max(axis=1)
    return t, raw


def main():
    t, raw = inputs()
    df, u = load(extra=True, new=True, clean=True, fixed=True)[1][TEST], draws()

    def cost(rows, **c):
        """Average fair cost of one more year of building, in bp."""
        return float(np.mean([fair(x, raw, df, u, 1.0, **c)[0] - fair(x, raw, df, u, **c)[0] for x in rows]))
    late = [x for x in t.itertuples() if x.yrs > .1]
    rows = []
    for x in t.itertuples():
        s, why = fair(x, raw, df, u)
        rows.append({"bond": x.bond, "years": x.yrs, "pays": x.y, "covers_losses": s, "premium": x.y - s, "chance_of_loss": sum(why.values()), **why})
    r = pd.DataFrame(rows)
    out = {"paths": N, "assumptions": BASE, "cost_of_a_year": cost(late), "changes": {}}
    for k, vals in {"value": (7, 13), "half_built": (.25, .75), "keep_lease": (.75, .25), "leave": (1.0, 0.0), "yield_vol": (.4, .1), "fail": (.042, 0.0), "slips": ("record",)}.items():
        out["changes"][k] = {str(v): cost(late, **{k: v}) for v in vals}
    grid = [cost(late, value=v, half_built=h, keep_lease=k, leave=q, fail=f) for v, h, k, q, f in itertools.product((7, 13), (.25, .75), (.25, .75), (0.0, 1.0), (.014, .042))]
    out["all_32_combinations"] = {"low": min(grid), "high": max(grid), "above_149": float(np.mean(np.array(grid) > 148.8))}
    out["average_pays"], out["average_covers"] = float(r.pays.mean()), float(r.covers_losses.mean())
    out["fit_with_market"] = float(np.corrcoef(r.pays, r.covers_losses)[0, 1])
    out["same_with_tenant_alone"] = float(np.corrcoef(t.y, t.ten)[0, 1])
    z = np.polyfit(r.covers_losses, r.pays, 1)
    out["market_line"] = {"extra": float(z[1]), "per_bp_of_loss": float(z[0])}
    r["record"] = [fair(x, raw, df, u, slips="record")[0] for x in t.itertuples()]
    out["average_covers_record"] = float(r.record.mean())
    out["bonds"] = r.sort_values("premium").to_dict("records")
    (ROOT / "study/theory.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(r.round(2).to_string())
    print(json.dumps({k: v for k, v in out.items() if k != "bonds"}, indent=1, default=float))


if __name__ == "__main__":
    main()
