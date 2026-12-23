"""Draw the satellite and guarantee charts. python study/satellite_charts.py (needs matplotlib and pillow)."""
import datetime as dt
import json
import sys

import matplotlib.dates as md
from charts import BLUE, GREY, INK, ORANGE, OUT, ROOT, SOFT, load, save, start
from PIL import Image, ImageDraw, ImageFont

DAY = dt.date.fromisoformat
FRAMES = ROOT / "satellite/frames"


def roofs():
    d, rows = load("roofs"), json.loads((ROOT / "data/roofs.json").read_text())["buildings"]
    view = {w["name"]: w for w in d["waiting"]}
    rows = [r for r in rows if "by" in r][::-1]
    h = 5.4
    f, a = start("From roof to opening", "Grey: when the roof went on. Orange: when it should open, going by the finished buildings. Line: the company's date", h)
    for i, r in enumerate(rows):
        b, e = DAY(r["before"]), DAY(r["by"])
        a.barh(i, (e - b).days, left=b, height=.34, color=GREY)
        if "open" in r:
            a.plot(DAY(r["open"]), i, "o", ms=9, color=BLUE)
            a.annotate("opened", (DAY(r["open"]), i), (9, 0), textcoords="offset points", va="center", fontsize=9.5, color=BLUE)
        else:
            if view[r["name"]]["finish"]:
                x, y = map(DAY, view[r["name"]]["finish"])
                a.barh(i, (y - x).days, left=x, height=.34, color=ORANGE)
                units = view[r["name"]].get("finish_by_cooling_units")
                if units:
                    x, y = max(map(DAY, (units[0], d["read_on"]))), DAY(units[1])
                    a.barh(i - .3, (y - x).days, left=x, height=.16, color=SOFT)
                    a.annotate("going by its cooling units", (x, i - .3), (-6, 0), textcoords="offset points", ha="right", va="center", fontsize=9, color=SOFT)
            a.plot([DAY(r["due"])] * 2, [i - .34, i + .34], color=INK, lw=2.4, solid_capstyle="butt")
    a.set_yticks(range(len(rows)), [r["name"] for r in rows])
    a.xaxis.set_major_locator(md.MonthLocator(bymonth=(1, 4, 7, 10)))
    a.xaxis.set_major_formatter(md.DateFormatter("%b %Y"))
    a.set_xlim(DAY("2025-10-15"), DAY("2027-07-25"))
    a.grid(axis="x")
    save(f, a, "18_roofs", h, left=.235)


def guarantees():
    d = load("guarantees")["parents"]
    names = sorted(d, key=lambda k: d[k]["share_of_cash"])
    h = 3.6
    f, a = start("Could the parent pay for its promises?", "Bill if every unfinished site overran like Barber Lake did, as a share of the parent's own cash", h)
    for i, k in enumerate(names):
        v = 100 * d[k]["share_of_cash"]
        a.barh(i, v, height=.5, color=ORANGE if v > 100 else BLUE)
        a.text(v + 2, i, f"{v:.0f}%   (${d[k]['bill_m'] / 1000:.1f}bn bill, {d[k]['unfinished']} unfinished sites)", va="center", fontsize=10.5, bbox=dict(fc="white", ec="none", pad=1.5))
    a.axvline(100, ymax=.88, color=INK, lw=1.4, zorder=0)
    a.text(100, len(names) - .42, "all of its cash", ha="center", va="bottom", fontsize=9.5, color=SOFT)
    a.set_yticks(range(len(names)), names)
    a.set_xlim(0, 200)
    a.set_ylim(-.6, len(names) - .1)
    a.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    a.grid(axis="x")
    save(f, a, "19_guarantees", h, left=.17)


def label(size):
    import matplotlib.font_manager as fm
    return ImageFont.truetype(fm.findfont("DejaVu Sans"), size)


def lake_mariner():
    """The two sister buildings on four dates."""
    days, c = ["2026-04-22", "2026-05-25", "2026-08-05", "2026-10-19", "2026-12-21"], 380
    o = Image.new("RGB", (len(days) * (c + 8) - 8, c + 40), "white")
    d = ImageDraw.Draw(o)
    for i, day in enumerate(days):
        m = Image.open(FRAMES / f"WULF/{day}.jpg").crop((168, 97, 212, 141)).resize((c, c), Image.BICUBIC)
        o.paste(m, (i * (c + 8), 40))
        d.text((i * (c + 8) + 2, 6), f"{DAY(day):%-d %B %Y}", fill=INK, font=label(22))
    o.save(OUT / "20_lake_mariner.jpg", quality=90)


def strips():
    """One row of pictures for each site, refreshed whenever this is run."""
    names = json.loads((ROOT / "data/site_locations.json").read_text())["sites"]
    c = 300
    for site in names:
        fs = sorted((FRAMES / site).glob("*.jpg"))
        fs = [fs[round(i * (len(fs) - 1) / 5)] for i in range(6)]
        o = Image.new("RGB", (6 * (c + 6) - 6, c + 30), "white")
        d = ImageDraw.Draw(o)
        for i, p in enumerate(fs):
            o.paste(Image.open(p).resize((c, c), Image.BICUBIC), (i * (c + 6), 30))
            d.text((i * (c + 6) + 2, 5), f"{DAY(p.stem):%-d %b %Y}", fill=INK, font=label(17))
        o.save(ROOT / f"satellite/{site}.jpg", quality=85)


if __name__ == "__main__":
    if "strips" not in sys.argv:
        roofs()
        guarantees()
        lake_mariner()
    strips()
