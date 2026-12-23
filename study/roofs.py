"""How long after the roof does a data centre open, and which sites look tight? python study/roofs.py"""
import datetime as dt
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = dt.date.fromisoformat
MONTH = 365.25 / 12


def months(a, b):
    return (b - a).days / MONTH


def add(day, n):
    return day + dt.timedelta(days=round(n * MONTH))


def main():
    rows = json.loads((ROOT / "data/roofs.json").read_text())["buildings"]
    done = [dict(name=r["name"], quickest=months(DAY(r["by"]), DAY(r["open"])), slowest=months(DAY(r["before"]), DAY(r["open"]))) for r in rows if "open" in r]
    today = DAY("2026-12-23")
    # A roofed building that is still not open has already taken at least this long.
    still = [dict(name=r["name"], at_least=months(DAY(r["by"]), today)) for r in rows if "by" in r and "open" not in r]
    fast, slow = min(d["quickest"] for d in done), max([d["slowest"] for d in done] + [d["at_least"] for d in still])
    pace = {d["name"]: (d["quickest"], d["slowest"]) for d in done}
    out = dict(read_on=str(today), finished=done, still_waiting=still, quickest=fast, slowest=slow, waiting=[], no_roof=[])
    for r in rows:
        if "open" in r:
            continue
        due = DAY(r["due"])
        if "by" not in r:
            out["no_roof"].append(dict(bond=r["bond"], name=r["name"], due=r["due"], roof_needed_by=str(add(due, -fast)), roof_wanted_by=str(add(due, -slow))))
            continue
        lo, hi = pace.get(r.get("same_design_as"), (fast, slow))
        if months(DAY(r["by"]), today) > max(d["slowest"] for d in done):
            out["waiting"].append(dict(bond=r["bond"], name=r["name"], due=r["due"], finish=None, view="already slower than the finished buildings"))
            continue
        first, last = max(today, add(DAY(r["before"]), lo)), max(today, add(DAY(r["by"]), hi))
        view = "on track" if last <= due else "late" if first > due else "tight"
        twin, units = next((x for x in rows if x["name"] == r.get("same_design_as")), None), None
        if twin:
            # Second clue: how long the twin took from cooling units on the roof to opening.
            units = [str(add(DAY(r["units_before"]), months(DAY(twin["units_by"]), DAY(twin["open"])))),
                     str(add(DAY(r["units_by"]), months(DAY(twin["units_before"]), DAY(twin["open"]))))]
            view = "clues disagree" if view == "late" and DAY(units[0]) <= due else view
        out["waiting"].append(dict(bond=r["bond"], name=r["name"], due=r["due"], allowed=[months(DAY(r["by"]), due), months(DAY(r["before"]), due)], finish=[str(first), str(last)], finish_by_cooling_units=units, view=view))
    (ROOT / "study/roofs.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
