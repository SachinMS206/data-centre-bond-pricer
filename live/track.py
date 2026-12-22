"""Daily profit or loss on the draft Galaxy trade, before costs, from live/prices.csv.

Long 100 face of Galaxy Helios II, short 95 face of APLD ComputeCo 3, from
21 December 2026. Counts price moves and the coupon gap; ignores funding and
borrowing costs. The entry line is fixed and must not be edited.
"""
import csv
import datetime as dt
import pathlib

HERE = pathlib.Path(__file__).parent
ENTRY = dict(date="2026-12-21", GALAXY=88.709, APLD3=91.464, ratio=0.95)
COUPON = dict(GALAXY=9.875, APLD3=7.0)


def pnl(day, galaxy, apld3):
    years = (dt.date.fromisoformat(day) - dt.date.fromisoformat(ENTRY["date"])).days / 365.25
    r = ENTRY["ratio"]
    return galaxy - ENTRY["GALAXY"] - r * (apld3 - ENTRY["APLD3"]) + years * (COUPON["GALAXY"] - r * COUPON["APLD3"])


def main():
    days = {}
    for x in csv.DictReader((HERE / "prices.csv").open()):
        days.setdefault(x["date"], {})[x["bond"]] = float(x["price"])
    with (HERE / "track.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "galaxy", "apld3", "points"])
        for d, p in sorted(days.items()):
            if "GALAXY" in p and "APLD3" in p:
                w.writerow([d, p["GALAXY"], p["APLD3"], round(pnl(d, p["GALAXY"], p["APLD3"]), 2)])


if __name__ == "__main__":
    main()
