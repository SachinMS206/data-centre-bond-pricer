"""Daily record, from live/prices.csv. The entry lines are fixed on 21 December 2026 and must not be edited.

1. Three pair trades in points, before costs and funding: the draft and the two that were withdrawn.
2. Do bonds the model called cheap beat the ones it called expensive? Ranking: study/today.csv.
3. The two trades fixed on 24 December 2026 (PREREGISTRATION.md), from the first prices dated that day or later, interest included, before costs.
"""
import csv
import datetime as dt
import pathlib

HERE = pathlib.Path(__file__).parent
START = "2026-12-21"
TRADES = {"apld2_v_apld3": ("APLD2", 91.669, 6.75, "APLD3", 91.464, 7.0, 0.93),
          "peru_ridge_v_galaxy_withdrawn": ("PERURIDGE", 81.733, 6.5, "GALAXY", 88.709, 9.875, 0.93),
          "galaxy_v_apld3_withdrawn": ("GALAXY", 88.709, 9.875, "APLD3", 91.464, 7.0, 0.95)}
CHEAP = ["PERURIDGE", "ELKGROVE", "APLD2", "SOUTHVALLEY", "GALAXY"]
DEAR = ["CSDC", "EDGED", "APLD3", "BLACKPEARL", "APLD1"]

ENTRY = "2026-12-24"
COUPON = {"CORZ": 7.75, "APLD1": 9.25, "APLD4": 8.5, "FLASH": 7.25, "CIPHER": 7.125, "APLD2": 6.75, "RAYLAN": 10.25, "SOUTHVALLEY": 5.875, "PERURIDGE": 6.5, "GALAXY": 9.875,
          "YONDR": 6.875, "WULF": 7.75, "SECOSMOS": 8.875, "CSDC": 7.875, "CRWV30": 9.25, "CRWV31A": 9.0}
BUY = ["CORZ", "APLD1", "APLD4", "FLASH", "CIPHER", "APLD2", "RAYLAN"]
SELL = ["SOUTHVALLEY", "PERURIDGE", "GALAXY", "YONDR", "WULF", "SECOSMOS", "CSDC"]
HEDGE = 0.4


def pnl(name, day, p):
    a, a0, ca, b, b0, cb, r = TRADES[name]
    years = (dt.date.fromisoformat(day) - dt.date.fromisoformat(START)).days / 365.25
    return p[a] - a0 - r * (p[b] - b0) + years * (ca - r * cb)


def basket(names, p, p0):
    have = [n for n in names if n in p and n in p0]
    return sum(100 * (p[n] / p0[n] - 1) for n in have) / len(have)


def gain(b, day, days):
    """Percent earned since the first price on or after the entry day. A bond that stops being priced keeps its last price."""
    seen = [d for d in sorted(days) if ENTRY <= d <= day and b in days[d]]
    if not seen:
        return None
    years = (dt.date.fromisoformat(seen[-1]) - dt.date.fromisoformat(seen[0])).days / 365.25
    return 100 * (days[seen[-1]][b] - days[seen[0]][b] + COUPON[b] * years) / days[seen[0]][b]


def new_trades(day, days):
    """Buy the seven the simulation ranks best against the seven it ranks worst, and ComputeCo against 0.4 of CoreWeave's own bonds."""
    ave = lambda names: (lambda x: sum(x) / len(x) if x else None)([g for g in (gain(b, day, days) for b in names) if g is not None])  # noqa: E731
    a, b, c, d = ave(BUY), ave(SELL), gain("APLD1", day, days), ave(["CRWV30", "CRWV31A"])
    return ["" if a is None or b is None else round(a - b, 2), "" if c is None or d is None else round(c - HEDGE * d, 2)]


def main():
    days = {}
    for x in csv.DictReader((HERE / "prices.csv").open()):
        days.setdefault(x["date"], {})[x["bond"]] = float(x["price"])
    with (HERE / "track.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", *TRADES, "cheap_five_pct", "dear_five_pct", "simulation_trade", "computeco_v_coreweave"])
        for d, p in sorted(days.items()):
            row = [round(pnl(n, d, p), 2) if TRADES[n][0] in p and TRADES[n][3] in p else "" for n in TRADES]
            w.writerow([d, *row, round(basket(CHEAP, p, days[START]), 2), round(basket(DEAR, p, days[START]), 2), *new_trades(d, days)])


if __name__ == "__main__":
    main()
