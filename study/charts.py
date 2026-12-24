"""Draw every chart in the README from the saved results. Run last: python study/charts.py (needs matplotlib)."""
import datetime as dt
import json

import matplotlib
import numpy as np
import pandas as pd
from implied_dates import ROOT, terms

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GREY, INK, SOFT, LINE = "#1f63b8", "#d9822b", "#b6bec8", "#1d2733", "#5b6673", "#e3e7ec"
OUT = ROOT / "charts"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": LINE, "xtick.major.size": 0, "ytick.major.size": 0,
                     "axes.grid.axis": "x", "grid.color": LINE, "grid.linewidth": .8, "axes.axisbelow": True})
load = lambda n: json.loads((ROOT / f"study/{n}.json").read_text())  # noqa: E731
short = lambda s: s.split(" (")[0]  # noqa: E731


def start(title, sub, h=4.6):
    f, a = plt.subplots(figsize=(10, h))
    f.text(.012, 1 - .26 / h, title, fontsize=16, weight=600, va="top")
    f.text(.012, 1 - .62 / h, sub, fontsize=11, color=SOFT, va="top")
    return f, a


def save(f, a, name, h, left=.22, bottom=.62, top=1.05, right=.97):
    f.subplots_adjust(left=left, right=right, top=1 - top / h, bottom=bottom / h)
    f.savefig(OUT / f"{name}.png", dpi=160, facecolor="white")
    plt.close(f)


def main():
    OUT.mkdir(exist_ok=True)
    names = {k: short(v["name"]) for k, v in terms().items()}
    t = pd.read_csv(ROOT / "study/today.csv")

    h = 6.6
    f, a = start("What each bond pays for, if debt counts too", "What the version with debt adds up to for each bond, in bp over risk-free, 21 December 2026", h)
    d = t.sort_values("spread").reset_index(drop=True)
    left = np.zeros(len(d))
    k = load("attack")
    q = k["four"]["builder"]
    for v, c, n in ((q["base"] + q["debt"] * d.bond.map(k["site_debt"]), GREY, "Debt on the site"), (q["share"] * d.tenant_bp, BLUE, "Tenant's credit"), (q["delay"] * d.years_left, ORANGE, "Delay")):
        a.barh(d.index, v, .62, left=left, color=c, label=n, edgecolor="white", linewidth=1.2)
        left += v
    a.scatter(d.spread, d.index, marker="|", s=230, color=INK, linewidth=2.6, label="What the bond pays", zorder=4)
    T = {"COREWEAVE": "CoreWeave", "ORACLE": "Oracle", "AMAZON COM": "Amazon", "ALPHABET": "Google", "META PLATFORMS": "Meta", "NVIDIA": "Nvidia"}
    a.set_yticks(d.index, [f"{names[b]}, {T[x]}" for b, x in zip(d.bond, d.tenant)])
    a.grid(True, axis="x")
    a.legend(loc="lower right", frameon=False)
    save(f, a, "01_what_you_are_paid_for", h, left=.285, bottom=.4)

    h = 4.4
    f, a = start("Delay costs more than in August, but allowing for debt it has not tripled", "Extra yield for each year a site is unfinished, in bp. Leaving debt out makes the rise look bigger than it was.", h)
    o = load("implied_dates")["over_time"]
    x = np.arange(len(o))
    for v, c, off, n in ((load("attack")["delay_with_debt"], ORANGE, -.18, "Allowing for debt"), ([r["cost"] for r in o], GREY, .18, "Ignoring debt")):
        a.bar(x + off, v, .32, color=c, label=n)
        for i, y in enumerate(v):
            a.text(i + off, y + 5, f"{y:.0f}", ha="center", fontsize=12.5)
    a.set_xticks(x, [f"{dt.date.fromisoformat(r['date']):%-d %b}" for r in o], fontsize=12)
    a.set_yticks([])
    a.legend(loc="upper left", frameon=False)
    save(f, a, "02_price_of_delay", h, left=.03, bottom=.4)

    h = 4.4
    f, a = start("Bonds the model called cheap were bad buys", "Return after ranking on each date with that day's prices only, %", h)
    p = load("ranking")["periods"]
    x = np.arange(len(p))
    for k, c, off, n in (("cheap", ORANGE, -.18, "Cheapest third"), ("dear", BLUE, .18, "Dearest third")):
        v = [r[k] for r in p]
        a.bar(x + off, v, .32, color=c, label=n)
        for i, y in enumerate(v):
            a.text(i + off, y + (.08 if y >= 0 else -.08), f"{y:+.1f}", ha="center", va="bottom" if y >= 0 else "top")
    a.axhline(0, color=SOFT, linewidth=1)
    a.set_xticks(x, [f"{dt.date.fromisoformat(r['start']):%-d %b} to {dt.date.fromisoformat(r['end']):%-d %b}" for r in p], fontsize=11.5)
    a.set_yticks([])
    a.set_ylim(-3.6, 1.2)
    a.spines["bottom"].set_visible(False)
    a.legend(loc="lower left", frameon=False)
    save(f, a, "03_cheap_against_dear", h, left=.03, bottom=.4)

    h = 5.2
    f, a = start("The bonds that fell most were the ones nobody had borrowed", "Share lent out by reporting US funds, end of August, against the rise in spread to 21 December", h)
    s = load("lending")
    worst = set(s["worst_four"])
    place = {"PERURIDGE": (9, 5), "SOUTHVALLEY": (9, -8), "EDGED": (9, -3), "GALAXY": (9, -12), "CORZ": (9, 4), "MERIDIAN": (9, -13), "STINGRAY": (9, 4),
             "BLACKPEARL": (9, -6), "CIPHER": (9, -12), "APLD1": (9, 3), "FLASH": (9, -10)}
    for b, l, w in s["august"]:
        a.scatter(l, w, s=90, color=ORANGE if b in worst else BLUE, edgecolor="white", linewidth=1.5, zorder=3)
        a.annotate(names[b], (l, w), xytext=place.get(b, (8, -4)), textcoords="offset points", fontsize=10.5)
    a.axhline(0, color=SOFT, linewidth=1)
    a.grid(True, axis="both")
    a.set_xlabel("Lent out, %")
    a.set_ylabel("Rise in spread, bp")
    a.set_xlim(-1, 41)
    a.set_ylim(-60, 345)
    save(f, a, "04_short_sellers", h, left=.085)

    h = 6.2
    f, a = start("Four bonds used up six months of cushion in seven weeks", "Dot: rise in spread from 31 October to 21 December. Bar: how far it can rise in six months before you lose money. In bp.", h)
    d = pd.read_csv(ROOT / "study/sheet.csv").dropna(subset=["since_october"]).sort_values("since_october").reset_index(drop=True)
    hit = d.since_october > d.cushion
    a.barh(d.index, d.cushion, .5, color=GREY, label="Six-month cushion")
    a.scatter(d.since_october[~hit], d.index[~hit], s=80, color=BLUE, zorder=3, edgecolor="white", label="Rise within the cushion")
    a.scatter(d.since_october[hit], d.index[hit], s=80, color=ORANGE, zorder=3, edgecolor="white", label="Rise beyond the cushion")
    a.axvline(0, color=SOFT, linewidth=1)
    a.set_yticks(d.index, [names[b] for b in d.bond])
    a.grid(True, axis="x")
    a.legend(loc="lower right", frameon=False)
    save(f, a, "05_cushion", h, bottom=.4)

    h = 5.4
    f, a = start("Only Nvidia's landlords could not refinance today", "Rent after costs, divided by interest on a new loan at today's yield. Below 1.0, the rent does not cover it.", h)
    d = pd.read_csv(ROOT / "study/cash.csv").dropna(subset=["cover"]).sort_values("cover", ascending=False).reset_index(drop=True)
    a.barh(d.index, d.cover, .55, color=[ORANGE if c < 1 else BLUE for c in d.cover])
    a.axvline(1, color=INK, linewidth=1.4)
    for i, c in enumerate(d.cover):
        a.text(c + (.05 if c > 1 else -.05), i, f"{c:.2f}x", va="center", ha="left" if c > 1 else "right", color=INK)
    a.set_yticks(d.index, [names[b] for b in d.bond])
    a.set_xticks([])
    save(f, a, "06_refinancing", h, bottom=.25)

    h = 4.9
    f, a = start("The closest trade loses money if nothing changes", "Buy ComputeCo 2 (Oracle), sell ComputeCo 3 (CoreWeave). Points per 100 by June 2027, after costs.", h)
    r = sorted(load("trades")["main"]["scenarios"], key=lambda z: z[1])
    a.barh(range(len(r)), [v for _, v in r], .55, color=[ORANGE if v < 0 else BLUE for _, v in r])
    for i, (_, v) in enumerate(r):
        a.text(v + (.6 if v >= 0 else -.6), i, f"{v:+.1f}", va="center", ha="left" if v >= 0 else "right")
    a.axvline(0, color=SOFT, linewidth=1)
    a.set_yticks(range(len(r)), [n.replace(", the model's tenant difference", "") for n, _ in r], fontsize=10.5)
    a.set_xticks([])
    a.set_xlim(-36, 28)
    save(f, a, "07_trade", h, left=.46, bottom=.25)

    h = 4.3
    f, a = start("Three tenants can leave after about six months. Nvidia must wait past maturity.", "Builder's target finish, the date the price implies, and when the tenant may leave. Some exits are estimates.", h)
    year = lambda s: (lambda q: q.year + (q.timetuple().tm_yday - 1) / 365.25)(dt.date.fromisoformat(s))  # noqa: E731
    r = load("exits")["rows"][::-1]
    for i, x in enumerate(r):
        a.plot([year(x["target"]), max(year(x["leaves"]), year(x["matures"]))], [i, i], color=LINE, linewidth=5, solid_capstyle="round", zorder=1)
    for key, c, mark, n in (("target", GREY, "o", "Builder's target"), ("priced", BLUE, "o", "Date the price implies"), ("leaves", ORANGE, "D", "Tenant may leave"), ("matures", INK, "|", "Bond matures")):
        a.scatter([year(x[key]) for x in r], range(len(r)), s=230 if mark == "|" else 85, marker=mark, color=c, label=n, zorder=3, linewidth=2.6 if mark == "|" else 0)
    a.set_yticks(range(len(r)), [names[x["bond"]] for x in r])
    a.set_xticks(range(2027, 2033))
    a.set_ylim(-.6, len(r) - .4)
    a.grid(True, axis="x")
    a.legend(loc="upper center", bbox_to_anchor=(.42, -.12), ncol=4, frameon=False, handletextpad=.3, columnspacing=1.5)
    save(f, a, "08_when_tenants_can_leave", h, bottom=.95)

    h = 4.6
    g = np.sort(pd.read_csv(ROOT / "study/attack.csv").cost.to_numpy())
    f, a = start(f"{(g > 0).sum()} of {len(g)} versions of the model say lateness costs money", "Cost of a year's delay in every version, smallest to largest, in bp", h)
    a.axhline(0, color=INK, linewidth=1.2)
    a.scatter(range(len(g)), g, s=16, color=[BLUE if v > 0 else ORANGE for v in g], linewidth=0, zorder=3)
    a.axhline(q["delay"], color=SOFT, linewidth=1.2)
    a.text(len(g) - 1, q["delay"] - 24, f"Main version, {q['delay']:.0f}bp", fontsize=11.5, ha="right")
    a.set_xticks([])
    a.grid(True, axis="y")
    save(f, a, "09_every_version", h, left=.06, bottom=.25)

    h = 5
    f, a = start("Credit ratings tell you almost nothing about what these bonds pay", "Average rating against extra yield, in bp, 21 December 2026. The two Nvidia bonds are among the best rated.", h)
    rate = json.loads((ROOT / "data/ratings.json").read_text())
    side = {"APLD2": (9, 4), "MERIDIAN": (9, -9), "PERURIDGE": (9, -4), "STINGRAY": (9, 4), "BLACKPEARL": (9, -8), "APLD4": (9, 3), "APLD1": (9, -5), "CSDC": (9, -3), "FLASH": (9, -11)}
    for b, y, n in zip(t.bond, t.spread, t.tenant):
        z = np.mean(rate[b][0])
        a.scatter(z, y, s=90, color=ORANGE if n == "NVIDIA" else BLUE, edgecolor="white", linewidth=1.5, zorder=3)
        a.annotate(names[b], (z, y), xytext=side.get(b, (9, -4)), textcoords="offset points", fontsize=10.5)
    a.set_xticks([1.5, 2, 2.5, 3], ["BB+ / BB", "BB", "BB / BB-", "BB-"])
    a.set_xlim(1.4, 3.42)
    a.grid(True, axis="y")
    a.set_xlabel("Better rated on the left")
    a.set_ylabel("Extra yield, bp")
    save(f, a, "10_ratings", h, left=.085)

    h = 4.6
    u = load("unseen")
    f, a = start("Counting lateness halved the error on five other bonds", "Extra yield in bp, 21 December 2026. Average miss: 104bp and 110bp with delay, 215bp for the average of other bonds.", h)
    r = list(u["rows"].values())
    x = np.arange(len(r))
    for i, (key, c, n) in enumerate(((None, INK, "What it pays"), ("version 4", BLUE, "Tenant and delay"), ("version 5", ORANGE, "Tenant, delay and debt"), ("average", GREY, "Average of other bonds"))):
        v = [z["pays"] if key is None else z["guess"][key] for z in r]
        a.bar(x + (i - 1.5) * .2, v, .18, color=c, label=n)
        for j, y in zip(x, v):
            a.text(j + (i - 1.5) * .2, y + 10, f"{y:.0f}", ha="center", fontsize=11)
    a.set_xticks(x, [z["name"].replace(" (", "\n(") for z in r], fontsize=12)
    a.set_yticks([])
    a.set_ylim(0, 960)
    a.legend(loc="upper center", ncol=4, frameon=False)
    save(f, a, "11_unseen_bonds", h, left=.03, bottom=.75)

    x = load("late")
    r = load("unseen")["refit_all"]
    full, lean = r["all_three"], r["tenant_delay"]
    bars = [("Main result", full["low"][2], full["high"][2], full["numbers"][2]), ("Resampling whole owners", *x["owner_range"], x["delay"]),
            ("Leaving out any one owner", x["owners"]["delay_low"][1], x["owners"]["delay_high"][1], None), ("Leaving out any one tenant", x["tenants"]["delay_low"][1], x["tenants"]["delay_high"][1], None),
            ("Latest dates anyone gives", None, None, x["dates"]["all five"]["all three"]["delay"]), ("Leaving debt out", lean["low"][2], lean["high"][2], lean["numbers"][2])][::-1]
    h = 4.6
    f, a = start("The cost of delay holds up in these five tests", "Extra yield in bp for each year a site is unfinished, 22 bonds. Dots are estimates, lines are ranges.", h)
    for i, (n, lo, hi, mid) in enumerate(bars):
        c = GREY if n == "Leaving debt out" else BLUE
        if lo is not None:
            a.plot([lo, hi], [i, i], color=c, lw=7, alpha=.45 if mid else 1, solid_capstyle="round")
        if mid is not None:
            a.plot(mid, i, "o", color=c, ms=11)
        a.text((hi or mid) + 9, i, f"{mid:.0f}bp" + (f" ({lo:.0f} to {hi:.0f})" if lo else "") if mid else f"{lo:.0f} to {hi:.0f}bp", va="center", fontsize=11)
    a.set_yticks(range(len(bars)), [b[0] for b in bars])
    a.set_xlim(0, 390)
    a.set_ylim(-.6, len(bars) - .4)
    a.grid(axis="x")
    save(f, a, "12_stress_tests", h, left=.25)

    r = pd.DataFrame(load("edges")["moves_since_august"])
    h = 5.4
    f, a = start("The later the site, the more its spread rose this autumn", "Rise in spread from 31 August to 21 December 2026, in bp, against years left to build on 31 August", h)
    a.scatter(r.yrs, r.move, s=70, color=ORANGE, zorder=3, edgecolor="white")
    b1, b0 = np.polyfit(r.yrs, r.move, 1)
    a.plot([0, r.yrs.max()], [b0, b0 + b1 * r.yrs.max()], color=INK, lw=1.4)
    place = {"PERURIDGE": (-8, 6, "right"), "SOUTHVALLEY": (9, -4, "left"), "EDGED": (-9, -4, "right"), "GALAXY": (0, -18, "center"), "MERIDIAN": (9, -4, "left"), "CIPHER": (9, -5, "left"), "BLACKPEARL": (9, -9, "left"),
             "STINGRAY": (4, 9, "left"), "ELKGROVE": (9, -4, "left"), "APLD3": (9, 1, "left"), "CORZ": (9, -6, "left")}
    for i in r[r.bond.isin(place)].itertuples():
        x, y, side = place[i.bond]
        a.annotate(names[i.bond], (i.yrs, i.move), xytext=(x, y), textcoords="offset points", fontsize=9.5, color=SOFT, ha=side)
    a.axhline(0, color=SOFT, lw=1)
    a.grid(axis="both")
    a.set_xlim(-.05, r.yrs.max() + .35)
    a.set_ylim(-60, 350)
    a.set_xlabel("Years left to build")
    save(f, a, "14_later_rose_more", h, left=.07, bottom=.75)

    d = load("launch")
    r = pd.DataFrame(d["points"])
    h = 5.2
    f, _ = plt.subplots(figsize=(10, h))
    f.clf()
    f.text(.012, 1 - .26 / h, "Buyers got nothing extra for late sites. Then the market started charging", fontsize=16, weight=600, va="top")
    f.text(.012, 1 - .62 / h, "The same 16 bonds. Spread in bp after taking off the tenant's share, against years left to build", fontsize=11, color=SOFT, va="top")
    for k, (x, y, ten, c, n) in enumerate((("yrs", "y", "ten", GREY, "When first sold, October 2025 to June 2026"), ("yrs_now", "y_now", "ten_now", ORANGE, "21 December 2026"))):
        a = f.add_axes([.07 + .48 * k, .7 / h, .43, 1 - 2.05 / h])
        X = np.c_[np.ones(len(r)), r[ten], r[x]]
        b = np.linalg.lstsq(X, r[y], rcond=None)[0]
        a.scatter(r[x], r[y] - b[1] * r[ten], s=60, color=c, edgecolor="white", zorder=3)
        a.plot([0, 2.6], [b[0], b[0] + 2.6 * b[2]], color=INK, lw=1.5)
        a.set_xlim(-.05, 2.65)
        a.set_ylim(0, 820)
        a.grid(axis="both")
        a.set_title(n, loc="left", fontsize=12)
        a.set_xlabel("Years left to build")
    f.savefig(OUT / "15_launch.png", dpi=160, facecolor="white")
    plt.close(f)

    t = load("theory")
    r = sorted((b for b in t["bonds"] if b["years"] > .1), key=lambda b: b["pays"])
    h = 7.2
    f, a = start("What each bond should pay to cover its losses, and what it does pay", "Spread in bp, 21 December 2026. The simulation never looks at the bond's price. Unfinished sites only.", h)
    for i, b in enumerate(r):
        lo, hi = sorted((b["record"], b["covers_losses"]))
        a.plot([lo, max(hi, lo + 6)], [i, i], color=BLUE, lw=8, solid_capstyle="butt")
        a.plot(b["pays"], i, "o", color=ORANGE, ms=10, zorder=3)
    a.plot([], [], color=BLUE, lw=8, label="Covers expected losses: sites slip like developers' record, up to industry average")
    a.plot([], [], "o", color=ORANGE, ms=10, label="Pays")
    long = {b["bond"]: short(b["name"]) for b in load("forecast")["bonds"]}
    a.set_yticks(range(len(r)), [long[b["bond"]] for b in r])
    a.set_xlim(0, 900)
    a.legend(loc="lower center", bbox_to_anchor=(.42, -.15), ncol=2, frameon=False)
    save(f, a, "16_should_pay", h, left=.25, bottom=.95)

    r = pd.DataFrame(load("timeline")["month_ends"])
    h = 4.6
    f, a = start("Slow sites were already costing buyers before the autumn sell-off", "Average return since launch, interest included, sold by June 2026. Quick is under 1.25 years to build. 2 slow bonds to July, 4 to October, 6 now.", h)
    x = np.arange(len(r))
    for v, col, off, n in ((r.quick, BLUE, -.2, "Quick sites"), (r.slow, ORANGE, .2, "Slow sites")):
        a.bar(x + off, v, .38, color=col, label=n)
        for i, z in enumerate(v):
            a.text(i + off, z + (.35 if z >= 0 else -.35), f"{z:+.1f}", ha="center", va="bottom" if z >= 0 else "top", fontsize=9.5)
    a.axhline(0, color=SOFT, lw=1)
    a.set_xticks(x, [f"{dt.date.fromisoformat(d):%-d %b}" for d in r.date])
    a.set_ylim(-12, 11.5)
    a.grid(axis="y")
    a.legend(loc="lower left", frameon=False)
    save(f, a, "17_since_launch", h, left=.06)

    r = sorted((b for b in load("forecast")["bonds"] if b["years_now"] > .1), key=lambda b: b["built"], reverse=True)
    h = 8.2
    f, a = start("What each bond should do by 30 June 2027", "Change in price from 21 December, in points, if nothing else moves. Bars span the two versions of the model.", h)
    for i, b in enumerate(r):
        for k, c, dy in (("on_time", BLUE, .17), ("slips", ORANGE, -.17)):
            lo, hi = (v - b["price_now"] for v in b[k])
            a.plot([lo, max(hi, lo + .12)], [i + dy] * 2, color=c, lw=6, solid_capstyle="butt")
    a.plot([], [], color=BLUE, lw=6, label="Site stays on schedule")
    a.plot([], [], color=ORANGE, lw=6, label="Site slips six months")
    a.axvline(0, color=SOFT, lw=1)
    a.set_yticks(range(len(r)), [f"{short(b['name'])}, due {dt.date.fromisoformat(b['built']):%b %Y}" for b in r])
    a.set_ylim(-.7, len(r) - .3)
    a.grid(axis="x")
    a.legend(loc="lower center", bbox_to_anchor=(.5, -.12), ncol=2, frameon=False)
    save(f, a, "13_forecast", h, left=.31, bottom=.95)

    r, x = pd.read_csv(ROOT / "study/strategy.csv"), load("strategy")
    h = 4.8
    f, a = start("The bonds the simulation liked best kept beating the ones it liked least", "Points gained since 31 March 2026, above riskless bonds with the same payments, before costs. Lists rebuilt every month.", h)
    when = pd.to_datetime([r.date[0], *r.next])
    for col, c, w, n in (("bought", BLUE, 2.6, "Best third"), ("all_bonds", GREY, 2, "All bonds"), ("sold", ORANGE, 2.6, "Worst third")):
        y = np.r_[0, r[col].cumsum()]
        a.plot(when, y, color=c, lw=w, marker="o", ms=5)
        a.annotate(f"{n}  {y[-1]:+.1f}", (when[-1], y[-1]), xytext=(10, 0), textcoords="offset points", va="center", color=INK)
    a.axhline(0, color=SOFT, lw=1)
    a.set_xticks(when, [f"{d:%-d %b}" for d in when])
    a.set_ylim(-9, 7)
    a.grid(axis="y")
    a.grid(False, axis="x")
    save(f, a, "21_simulation_trade", h, left=.05, right=.85)

    rows = [("As built", x["main"]), ("Signal a month old", x["signal_a_month_old"]), ("Bonds kept longer", x["hold"]), ("Slips like developers' record", x["my_slip_records"]["all"]),
            ("Without CoreWeave's landlords", x["without_tenant"]["COREWEAVE"]), ("Without Google's landlords", x["without_tenant"]["ALPHABET"]),
            ("Without Nvidia's landlords", x["without_tenant"]["NVIDIA"]), ("Ignoring refinancing", x["no_refinancing"]["all"])]
    h = 5.4
    f, a = start("After costs, the trade works in every check here but one", "Total points gained over eight months (seven for the month-old signal and without Google)", h)
    for i, (n, v) in enumerate(rows[::-1]):
        a.barh(i + .19, v["gross"], .36, color=GREY)
        a.barh(i - .19, v["net"], .36, color=BLUE)
        a.text(v["gross"] + .15, i + .19, f"{v['gross']:.1f}", va="center", fontsize=9.5)
        a.text(max(v["net"], 0) + .15, i - .19, f"{v['net']:.1f}", va="center", fontsize=9.5)
    a.plot([], [], color=GREY, lw=8, label="Before costs")
    a.plot([], [], color=BLUE, lw=8, label="After costs of 1 point a round trip")
    a.set_xlim(0, 14.4)
    a.set_yticks(range(len(rows)), [n for n, _ in rows[::-1]])
    a.legend(loc="lower right", frameon=False)
    save(f, a, "22_simulation_checks", h, left=.27)


if __name__ == "__main__":
    main()
