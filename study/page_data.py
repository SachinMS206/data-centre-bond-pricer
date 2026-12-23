"""Write the data block used by docs/index.html, so the page can't drift from the study."""
import json
import re

import pandas as pd
from implied_dates import finish, terms
from run import ROOT, TEST

T = {"COREWEAVE": "CoreWeave", "ORACLE": "Oracle", "AMAZON COM": "Amazon", "ALPHABET": "Google", "META PLATFORMS": "Meta", "NVIDIA": "Nvidia",
     "MICROSOFT": "Microsoft"}


def main():
    raw = terms()
    t = pd.read_csv(ROOT / "study/today.csv").set_index("bond")
    m = json.loads((ROOT / "study/today.json").read_text())
    c = pd.concat([pd.read_csv(ROOT / "data/curve.csv"), pd.read_csv(ROOT / "data/long_curve.csv")])
    c = c[c.date == TEST].sort_values("years").drop_duplicates("years")
    load = lambda n: json.loads((ROOT / f"study/{n}.json").read_text())  # noqa: E731
    bonds = [dict(id=k, name=raw[k]["name"], tenant=T[r.tenant], coupon=raw[k]["coupon"], maturity=raw[k]["maturity"], repay=raw[k]["repay"],
                  from_=raw[k]["repay_from"], built=finish(raw, k, TEST), price=round(r.price, 2), spread=round(r.spread), ten=round(r.tenant_bp),
                  years=r.years_left, fair=round(r.fair), cheap=round(r.cheap_bp), size=raw[k]["size"], rawSpread=r.spread, notes=raw[k]["notes"], est=raw[k]["estimated"],
                  src=raw[k]["contract"]) for k, r in t.iterrows()]
    a, k, d, v = load("autumn_test"), load("clean_test")["all"], load("december_new"), load("delay_test")["all"]
    two, new = a["autumn, unseen"], a["new companies, unseen"]
    tests = [["Version 2, ten bonds, autumn", two["model"], min(two["same"], two["bb"])], ["Version 2, five new bonds", new["model"], min(new["same"], new["bb"])],
             ["Version 3, six untouched bonds", k["model"], k["peer"]], ["Version 3, December, five newer bonds", d["model"], d["peer"]],
             ["Version 4, 21 bonds, not a clean test", v["model"], v["peer"]]]
    desk, hold = load("desk"), load("holders")
    own, rec = pd.read_csv(ROOT / "study/holders.csv").head(6), pd.read_csv(ROOT / "study/recovery.csv")
    cov = pd.read_csv(ROOT / "study/cash.csv")
    cov, cov2 = cov.dropna(subset=["cover"]).sort_values("cover"), cov.dropna(subset=["months"]).sort_values("months")
    im = load("implied_dates")
    z = pd.read_csv(ROOT / "study/implied_dates.csv")
    z = z[(z.date == TEST) & (z.guided > TEST)].sort_values("extra_years", ascending=False)
    late = [[raw[r.bond]["name"], T[raw[r.bond]["tenant"]], r.guided, r.implied, round(12 * r.extra_years)] for r in z.itertuples()]
    trade = [(n, round(x, 1)) for n, x in load("trades")["main"]["scenarios"]]
    data = dict(asof=TEST, bonds=bonds, curve=[c.years.tolist(), c.df.tolist()], model=[m["base"], m["share"], m["cost"]], ranges=m["ranges"],
                desk=desk, cash=load("cash"), cover=[[r.name, round(r.cover, 2), round(r.break_even_rate, 1), round(r.yield_pct, 1)] for r in cov.itertuples(index=False)],
                months=[[r.name, round(r.months, 1)] for r in cov2.itertuples(index=False)], holders=hold, own=[[raw[r.bond]["name"], r.top, round(r.top3_pct_of_found), round(r.found_pct)] for r in own.itertuples()],
                sites=[[r.name, round(r.debt_per_mw, 2), r.price] for r in rec.itertuples(index=False)], calendar=json.loads((ROOT / "data/calendar.json").read_text()),
                tests=tests, trade=trade, cost=[[x["date"], x["cost"], x["low"], x["high"], x["explained"]] for x in im["over_time"]],
                late=late, power=[[x["date"], x["power"], x["power_low"], x["power_high"]] for x in load("power")["by_date"]], error=im["typical_error_years"],
                ranking=[[x["start"], x["end"], x["cheap"], x["dear"]] for x in load("ranking")["periods"]], record=load("record"), forecast=[[b["name"], b["built"], b["price_now"], b["on_time"], b["slips"]] for b in sorted(load("forecast")["bonds"], key=lambda b: b["built"]) if b["years_now"] > 0], unseen=load("unseen")["rows"], four=[load("attack")["four"]["builder"][k] for k in ("base", "share", "delay", "debt")], siteDebt=load("attack")["site_debt"],
                delayWithDebt=load("attack")["delay_with_debt"], exits=load("exits")["rows"],
                lent=[[raw[b]["name"], round(l, 1), round(w)] for b, l, w in load("lending")["august"]],
                sheet=json.loads(pd.read_csv(ROOT / "study/sheet.csv").to_json(orient="records")))
    p = ROOT / "docs/index.html"
    p.write_text(re.sub(r"(/\*DATA\*/).*?(/\*END\*/)", lambda z: z[1] + json.dumps(data) + z[2], p.read_text(), flags=re.S))


if __name__ == "__main__":
    main()
