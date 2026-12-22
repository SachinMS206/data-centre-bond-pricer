"""Daily record, from live/prices.csv. The entry lines are fixed on 21 December 2026 and must not be edited.

1. Three pair trades in points, before costs and funding: the draft and the two that were withdrawn.
2. Do bonds the model called cheap beat the ones it called expensive? Ranking: study/today.csv.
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


def pnl(name, day, p):
    a, a0, ca, b, b0, cb, r = TRADES[name]
    years = (dt.date.fromisoformat(day) - dt.date.fromisoformat(START)).days / 365.25
    return p[a] - a0 - r * (p[b] - b0) + years * (ca - r * cb)


def basket(names, p, p0):
    have = [n for n in names if n in p and n in p0]
    return sum(100 * (p[n] / p0[n] - 1) for n in have) / len(have)


def main():
    days = {}
    for x in csv.DictReader((HERE / "prices.csv").open()):
        days.setdefault(x["date"], {})[x["bond"]] = float(x["price"])
    with (HERE / "track.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", *TRADES, "cheap_five_pct", "dear_five_pct"])
        for d, p in sorted(days.items()):
            row = [round(pnl(n, d, p), 2) if TRADES[n][0] in p and TRADES[n][3] in p else "" for n in TRADES]
            w.writerow([d, *row, round(basket(CHEAP, p, days[START]), 2), round(basket(DEAR, p, days[START]), 2)])


if __name__ == "__main__":
    main()
