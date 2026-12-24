import dataclasses
import importlib.util
import pathlib
import subprocess
import re
import json

import numpy as np
import pandas as pd
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def quoted():
    return (ROOT / "README.md").read_text() + (ROOT / "DETAILS.md").read_text()


def test_page_matches_model():
    from implied_dates import finish, terms
    from run import D, load

    from tenant_spread.model import clean_price
    s = (ROOT / "docs/index.html").read_text()
    data = json.loads(re.search(r"/\*DATA\*/(.*?)/\*END\*/", s, re.S)[1])
    js = re.search(r"<script>([\s\S]*)</script>", s)[1] + """
    const {D,price}=pricer,[base,share,cost]=D.model;
    console.log(JSON.stringify(Object.fromEntries(D.bonds.map(b=>[b.id,price(b,{ten:b.ten,base,share,cost,built:b.built})]))))"""
    got = json.loads(subprocess.run(["node", "-"], input=js, capture_output=True, text=True, check=True).stdout)
    bonds, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    raw, day = terms(), data["asof"]
    assert len(got) == 17
    for k, (price, sp) in got.items():
        b = dataclasses.replace(bonds[k], built=D(finish(raw, k, day)))
        assert price == pytest.approx(clean_price(b, D(day), dfs[day], 0, sp / 1e4, 0, 1, 0), abs=0.03)


def test_capture_reads_a_holdings_sheet():
    spec = importlib.util.spec_from_file_location("capture", ROOT / "live/capture.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows = [("Fund Name:", "JNK"), ("Ticker Symbol:", "JNK"), ("Holdings:", "As of 21-Dec-2026"),
            ("APLD", "US00202DAA54", 0, 0, 9.25, 1000, 1022.26), ("Other", "US0000000000", 0, 0, 5, 5, 5)]
    d, p = m.parse(rows)
    assert str(d) == "2026-12-21" and p == {"APLD1": 102.226}


def test_trade_numbers_quoted_match_study():
    t = json.loads((ROOT / "study/trades.json").read_text())["main"]
    text = (ROOT / "TRADES.md").read_text()
    for name, v in t["scenarios"]:
        assert f"{v:+.1f} |" in text, name
    assert t["gap"] == pytest.approx(12, abs=0.5)


def test_frozen_numbers_and_rankings_have_not_moved():
    spec = importlib.util.spec_from_file_location("track", ROOT / "live/track.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.CHEAP == ["PERURIDGE", "ELKGROVE", "APLD2", "SOUTHVALLEY", "GALAXY"] and m.DEAR == ["CSDC", "EDGED", "APLD3", "BLACKPEARL", "APLD1"]
    entry = {"PERURIDGE": 81.733, "GALAXY": 88.709, "APLD3": 91.464, "APLD2": 91.669}
    assert all(m.pnl(n, m.START, entry) == 0 for n in m.TRADES)


def test_readme_formula_matches_study():
    t = json.loads((ROOT / "study/today.json").read_text())
    assert f"{t['base']:.0f}bp + {t['share']:.2f} × the tenant's own spread + {t['cost']:.0f}bp" in quoted()


def test_stress_totals_quoted():
    t = json.loads((ROOT / "study/stress.json").read_text())
    text = quoted()
    assert f"${-t['shocks']['Every unfinished site slips six months']['total_bn']:.1f}bn" in text
    assert f"${-t['coreweave_default_at_60_bn']:.1f}bn" in text


def test_every_priced_bond_has_a_power_entry_with_a_source():
    p = json.loads((ROOT / "data/power.json").read_text())
    for b in pd.read_csv(ROOT / "study/today.csv").bond:
        assert p[b][0] == "live" or len(p[b][0]) == 10
        assert p[b][2].startswith("https://"), b


def test_desk_numbers_quoted():
    d, h = (json.loads((ROOT / f"study/{n}.json").read_text()) for n in ("desk", "holders"))
    text = quoted()
    assert f"lost ${-d['loss_bn']:.1f}bn" in text and f"${-d['loss_by_cause_bn']['delay']:.1f}bn was the price of delay" in text
    assert sum(d["loss_by_cause_bn"].values()) == pytest.approx(d["loss_bn"], abs=0.002)
    assert f"{h['funds']} US funds report ${h['value_bn']:.1f}bn" in text
    assert f"{h['nevada_owned_by_coreweave_holders_pct']:.0f}% of the Nvidia bonds" in text


def test_recovery_is_value_over_debt():
    r = pd.read_csv(ROOT / "study/recovery.csv").set_index("bond")
    assert r.at_10["GALAXY"] == pytest.approx(100 * 10 / (3500 / 260), abs=0.02)
    assert (r.filter(like="at_").max() <= 100).all()


def test_cash_numbers_quoted():
    c, text = json.loads((ROOT / "study/cash.json").read_text()), quoted()
    assert f"${c['due_bn']:.1f}bn, of which ${c['by_quarter_bn']['2031Q2']:.1f}bn" in text
    assert c["below_one"] == ["Fleet Peru Ridge", "Fleet South Valley"] and c["cover_tested"] == 14
    assert sum(c["by_quarter_bn"].values()) == pytest.approx(c["due_bn"], abs=0.01)


def test_average_trade_result_quoted():
    d, text = json.loads((ROOT / "study/desk.json").read_text()), (ROOT / "TRADES.md").read_text()
    assert f"loses {-d['average_result']['6']:.1f} points on average" in text and f"and {-d['average_result']['8']:.1f} at $8m" in text


def test_bad_news_is_quoted_too():
    r, text = json.loads((ROOT / "study/ranking.json").read_text()), quoted()
    assert len(r["periods"]) - r["periods_won"] == 3 and "Cheap lost in three of four periods" in text
    for p in r["periods"]:
        assert f"| {p['cheap']:+.1f}% | {p['dear']:+.1f}% |" in text


def test_early_repayment_never_raises_the_spread():
    from audit import to_worst
    from desk import bond
    from implied_dates import TEST, terms
    from run import load
    _, dfs, _ = load(extra=True, new=True, clean=True)
    raw, calls = terms(), json.loads((ROOT / "data/calls.json").read_text())
    t = pd.read_csv(ROOT / "study/today.csv").set_index("bond")
    for b in ("APLD1", "WULF", "APLD3"):
        x = bond(raw, b, TEST)
        plain, worst = to_worst(x, t.price[b], dfs[TEST], []), to_worst(x, t.price[b], dfs[TEST], calls[b])
        assert plain == pytest.approx(t.spread[b], abs=0.5) and worst <= plain + 1e-6


def test_robustness_table_matches():
    a, text = json.loads((ROOT / "study/audit.json").read_text()), quoted()
    for v in (a["to_worst"][2], a["coreweave_from_swaps"][2], a["weighted_by_size"][2]):
        assert f"| {v:.0f}bp |" in text


def test_run_sheet_cushion_breaks_even_and_quotes_match():
    from desk import bond
    from implied_dates import TEST, terms
    from run import load
    from sheet import six_months
    df, raw = load(extra=True, new=True, clean=True)[1][TEST], terms()
    t, text = pd.read_csv(ROOT / "study/sheet.csv"), quoted()
    for r in t.itertuples():
        assert six_months(bond(raw, r.bond, TEST), r.price, df, r.spread + r.cushion) == pytest.approx(0, abs=0.01), r.bond
    hit = t[t.since_october > t.cushion]
    assert set(hit.bond) == {"PERURIDGE", "SOUTHVALLEY", "APLD2", "ELKGROVE"}
    assert all(f"{r.since_october:.0f}bp" in text and f"{r.cushion:.0f}bp" in text for r in hit.itertuples())


def test_lending_numbers_quoted():
    x, text = json.loads((ROOT / "study/lending.json").read_text()), quoted()
    assert set(x["worst_four"]) == {"PERURIDGE", "SOUTHVALLEY", "EDGED", "GALAXY"} and not any(x["worst_four"].values())
    assert f"${x['worst_four_held_by_big_lenders_m']:.0f}m" in text and f"lent out {x['apld3_lent_pct']:.0f}% of their ComputeCo 3" in text
    assert f"took in ${x['fund_flow_bn']:.1f}bn" in text and f"{x['same_funds']} funds that reported" in text
    trades = (ROOT / "TRADES.md").read_text()
    for r in x["trade_by_cost"]:
        assert f"| {r['6']:+.1f} | {r['8']:+.1f} |" in trades


def test_readme_charts_exist():
    links = set(re.findall(r"!\[[^\]]*\]\((charts/[^)]+)\)", quoted()))
    assert len(links) == 21 and all((ROOT / x).exists() for x in links)


def test_price_quality_quoted():
    x, text = json.loads((ROOT / "study/prices.json").read_text()), quoted()
    lo, hi = x["noise"]["1.0"]
    assert f"{lo:.0f} to {hi:.0f}bp" in text and f"marked {x['error_that_halves_delay']:.1f} points too low" in text
    assert x["levels_median"] == 3 and f"{x['source_gap_abs']:.2f} points from the typical fund" in text


def test_exit_dates_and_contract_result_quoted():
    x, text = json.loads((ROOT / "study/exits.json").read_text()), quoted()
    assert f"a year of delay costs {x['contract_dates'][2]:.0f}bp instead of" in text and f"to {100 * x['contract_dates'][3]:.0f}%" in text
    r = {i["bond"]: i for i in x["rows"]}
    assert r["SOUTHVALLEY"]["after_maturity_days"] == 30 and 330 < r["PERURIDGE"]["after_maturity_days"] < 366
    assert all(r[b]["after_maturity_days"] < 0 and 5 < r[b]["room_months"] < 8 for b in ("GALAXY", "WULF", "EDGED"))
    assert {b: round(v) for b, v in x["days_to_sell_10m"].items()} == {"APLD2": 4, "APLD3": 6, "PERURIDGE": 2}
    o = {i["date"]: i["contract"] for i in x["over_time"]}
    assert "51bp on 31 August" in text and round(o["2026-08-31"]) == 51 and o["2026-12-21"] / o["2026-08-31"] > 3


def test_debt_test_and_versions_quoted():
    x, text = json.loads((ROOT / "study/attack.json").read_text()), quoted()
    b, c = x["four"]["builder"], x["four"]["contract"]
    base = b["base"] + b["debt"] * x["typical_debt"]
    assert f"{base:.0f}bp + {b['share']:.2f} × tenant's spread + {b['delay']:.0f}bp × years late + {b['debt']:.0f}bp × extra debt" in text
    assert f"contract deadlines give {c['delay']:.0f}bp" in text and "{:.0f} to {:.0f}bp".format(*x["both"]["delay_range"]) in text
    assert f"I ran {x['versions']}. Delay costs money in {x['positive']} of them" in text and f"in {x['above_100']}." in text
    assert "123, 79, 98 and 161bp" in text and [round(v) for v in x["delay_with_debt"]] == [123, 79, 98, 161, 149]


def test_ratings_quoted():
    x, text = json.loads((ROOT / "study/rating.json").read_text()), quoted()
    assert f"explain {100 * x['rating']['fit']:.0f}% of the differences" in text and x["corr"] < 0
    assert f"only to {x['full_and_rating']['b'][2]:.0f}bp" in text and f"pay {x['nvidia_spread']:.0f}bp" in text and f"pay {x['others_spread']:.0f}bp" in text


def test_unseen_bonds_use_frozen_numbers_and_failure_is_quoted():
    import unseen
    x, text = json.loads((ROOT / "study/unseen.json").read_text()), quoted()
    b, m = json.loads((ROOT / "study/attack.json").read_text())["four"]["builder"], json.loads((ROOT / "study/today.json").read_text())
    assert unseen.V5 == pytest.approx((b["base"], b["share"], b["delay"], b["debt"]), rel=1e-6)
    assert unseen.V4 == pytest.approx((m["base"], m["share"], m["cost"]), rel=1e-6)
    assert len(x["rows"]) == 5 and "My search had missed two" in text
    f = x["refit_all"]["all_three"]
    assert f"costs {f['numbers'][2]:.0f}bp with debt included (90% range {f['low'][2]:.0f} to {f['high'][2]:.0f}bp)" in text
    assert "**{:.0f}bp** | **{:.0f}bp** | **{:.0f}bp**".format(*(x["miss_bp"][k] for k in ("version 4", "version 5", "average"))) in text


def test_harder_tests_and_fairness_are_quoted():
    x, text = json.loads((ROOT / "study/late.json").read_text()), quoted()
    o, w, f = x["owners"], x["tenants"], x["fair"]
    assert f"costs {x['dates']['all five']['all three']['delay']:.0f}bp, against {x['delay']:.0f}bp" in text
    assert f"any one owner gives {o['delay_low'][1]:.0f} to {o['delay_high'][1]:.0f}bp, and any one tenant {w['delay_low'][1]:.0f} to {w['delay_high'][1]:.0f}bp" in text
    assert f"misses by {o['miss_bp']['all three']:.0f}bp for a new owner and {w['miss_bp']['all three']:.0f}bp for a new tenant" in text
    assert f"takes about {f['with debt']['points']:.1f} points" in text and f"about {100 * f['with debt']['failures_needed']:.0f} in 100" in text
    assert f"{f['without debt']['points']:.1f} points and {100 * f['without debt']['failures_needed']:.0f} failures" in text
    assert f"just {100 * f['with debt']['points'] / 55:.0f} failures in 100" in text
    assert x["shuffled_match"] <= 1.5e-4 and "1 time in 10,000" in text


def test_other_managers_and_satellite_dates_quoted():
    x, text = json.loads((ROOT / "study/second_look.json").read_text()), quoted()
    assert f"hold {x['bonds']} of the 22 bonds" in text and f"typically {x['typical_gap']:.2f} points from mine and never more than {x['largest_gap'][1]:.2f}" in text
    assert f"Using theirs gives {x['other_prices']['all three']:.0f}bp" in text and f"using them gives {x['satellite_dates']['all three']:.0f}bp" in text
    assert max(abs(d) for d in x["date_gap_days"].values()) < 62


def test_forecast_is_quoted_and_frozen():
    x, text = json.loads((ROOT / "study/forecast.json").read_text()), quoted()
    late = sorted(b["slip_costs"] for b in x["bonds"] if b["years_now"] > .1)
    lo, hi = (float(np.median([c[i] for c in late])) for i in (0, 1))
    assert f"typically cost its bond {lo:.1f} to {hi:.1f} points" in text
    assert x["asof"] == "2026-12-21" and x["cost"] == {"low": 148.8, "high": 256.9} and len(x["bonds"]) == 22
    assert all(b["on_time"][0] >= b["slips"][0] for b in x["bonds"])


def test_slips_are_quoted():
    x, text = json.loads((ROOT / "study/slips.json").read_text()), quoted()
    for e in x["events"]:
        assert e["extra"] < 0 and f"{e['model'][0]:.0f} to {e['model'][1]:.0f}bp wider | {-e['extra']:.0f}bp tighter" in text
    b = x["edged_before_news"]
    assert f"widened {b['moved']:.0f}bp in the two months" in text and f"against {b['other_coreweave_sites']:.0f}bp for other CoreWeave sites" in text
    assert (x["slipped"], x["promises"], x["typical_days"]) == (7, 10, 90)
    rules = (ROOT / "PREREGISTRATION.md").read_text()
    assert all(f"| {100 * v:.0f}% |" in rules for v in x["chance_of_slip"].values())


def test_edges_are_quoted():
    x, text = json.loads((ROOT / "study/edges.json").read_text()), quoted()
    r = x["price_rose"]["2026-08-31, tenant and debt"]
    assert f"added about {r['extra_per_year']:.0f}bp between August and December" in text and f"any one bond gives {r['without_one_bond'][0]:.0f} to {r['without_one_bond'][1]:.0f}bp" in text
    assert r["bonds"] == 15 and r["shuffle_chance"] < .001 and f"both Nvidia bonds gives {x['price_rose_without_nvidia']:.0f}bp" in text
    assert f"lost {-x['lateness_portfolio']['total']:.1f} points" in text.lower()
    o = x["over_time"]
    assert f"costs {o['cost']:.0f}bp (90% range {o['range'][0]:.0f} to {o['range'][1]:.0f})" in text
    m = x["momentum_attack"]
    assert f"+{m['total']:.1f} points before, {m['after_costs']:.1f} after" in text and f"{100 * m['shuffle_chance']:.0f}% of the time" in text
    p, b = x["perfect_forecast"]["points"], x["build_speed"]
    assert f"Worth {p[0]:.1f} to {p[1]:.1f} points" in text and f"half took {b['median']} months or longer" in text and f"it was {b['landlord_median']}." in text
    assert (b["sites"], b["landlord_sites"]) == (79, 17)
    gaps = [v["model"] - v["pays"] for v in x["long_bonds"].values()]
    assert f"pay {min(gaps):.0f} to {max(gaps):.0f}bp less" in text
    assert "{:.0f}, {:.0f}, {:.0f}, {:.0f} and {:.0f}bp on the five dates".format(*x["cost_as_known"].values()) in text


def test_one_bond_pricer_uses_frozen_numbers():
    import datetime as dt

    import price
    m, b = json.loads((ROOT / "study/today.json").read_text()), json.loads((ROOT / "study/attack.json").read_text())["four"]["builder"]
    assert price.SIMPLE == pytest.approx((m["base"], m["share"], m["cost"]), rel=1e-3) and price.DEBT == pytest.approx((b["base"], b["share"], b["delay"], b["debt"]), rel=2e-3)
    got = price.estimate(965, dt.date(2027, 6, 30), 7, dt.date(2031, 6, 15), 10.6, 7)
    late = price.estimate(965, dt.date(2027, 6, 30), 7, dt.date(2031, 6, 15), 10.6, 7, slip_months=6)
    assert all(late[k][0] > got[k][0] and late[k][1] < got[k][1] for k in got) and 80 < got["with debt"][1] < 95


def test_launch_result_is_quoted():
    x, text = json.loads((ROOT / "study/launch.json").read_text()), quoted()
    a, d, g = x["at_launch"]["tenant"], x["same_bonds_december"], x["gain_per_year_of_building"]
    assert x["spring_bonds"] == 16 and x["all_deals"] == 23
    assert f"changed the spread by {a['effect']:.0f}bp (90% range {a['range'][0]:.0f} to {a['range'][1]:.0f})" in text
    assert f"paid {d['tenant']['effect']:.0f}bp more for each year left, or {d['tenant and debt']['effect']:.0f}bp with debt counted" in text
    assert f"returned +{x['shortest_five']['gain']:.1f}% by 21 December, and the five slowest {x['longest_five']['gain']:.1f}%" in text
    assert -11 < g["alone"]["effect"] < -10 and f"still cost {-g['all of them']['effect']:.1f} points" in text
    for v in g.values():
        assert f"| {v['effect']:.1f} | {v['range'][0]:.1f} to {v['range'][1]:.1f} |" in text
    r = json.loads((ROOT / "study/edges.json").read_text())["price_rose_allowing_for_risk"]
    assert f"cuts it to {r['extra_per_year']:.0f}bp ({r['without_one_bond'][0]:.0f} to {r['without_one_bond'][1]:.0f}bp leaving out any one bond)" in text


def test_next_sales_rules_are_frozen():
    x, rules = json.loads((ROOT / "study/launch.json").read_text())["tenant_only_rule"], (ROOT / "PREREGISTRATION.md").read_text()
    assert f"{x[0]:.1f}bp + {x[1]:.4f} × the tenant's spread" in rules


def test_first_principles_model_is_quoted():
    x, text = json.loads((ROOT / "study/theory.json").read_text()), quoted()
    g, r = x["all_32_combinations"], x["changes"]
    assert f"should cost about {x['cost_of_a_year']:.0f}bp** if" in text and f"**Only {r['slips']['record']:.0f}bp**" in text
    assert f"{g['low']:.0f} to {g['high']:.0f}bp across 32 mixes" in text
    assert f"a {x['fit_with_market']:.2f} correlation" in text and f"against {x['same_with_tenant_alone']:.2f} for the tenant" in text
    assert f"says {x['average_covers']:.0f}bp covers losses, or {x['average_covers_record']:.0f}bp on my records" in text
    for k, label in (("value", "$7m, or $13m"), ("half_built", "three quarters"), ("leave", "or never"), ("fail", "as often, or never"), ("keep_lease", "or 25%")):
        assert f"{label} | {', '.join(f'{v:.0f}bp' for v in r[k].values())} |" in text, k


def test_simulation_behaves():
    import theory
    from run import load
    t, raw = theory.inputs()
    df, u = load(extra=True, new=True, clean=True, fixed=True)[1][theory.TEST], theory.draws()
    x = next(r for r in t.itertuples() if r.bond == "EDGED")
    base = theory.fair(x, raw, df, u)[0]
    assert theory.fair(x, raw, df, u, 1.0)[0] > base > 0                                  # later costs more
    assert theory.fair(x, raw, df, u, value=100, fail=0)[0] < 5                           # a site worth plenty loses nothing
    assert theory.fair(x, raw, df, u, value=5)[0] > base


def test_blended_estimate_and_crosscheck_quoted():
    b, c, s, text = (json.loads((ROOT / f"study/{n}.json").read_text()) for n in ("bayes", "crosscheck", "scorecard", "bayes"))
    text = quoted()
    d = b["delay"]
    assert f"**{d['middle']:.0f}bp**, with a 90% range of {d['range'][0]:.0f} to {d['range'][1]:.0f}bp and a {100 * d['above_0']:.0f}% chance" in text
    assert f"inside its 80% range {b['left_out']['inside_80_range']} times in {b['left_out']['of']}" in text
    assert c["bonds"] == c["payment_dates_match"] == 22 and c["largest_gap_bp"] < .6
    assert (s["survive"], s["tests"]) == (6, 8) and "Six of the eight" in text


def test_lateness_index_starts_where_the_model_does():
    first = pd.read_csv(ROOT / "live/index.csv").iloc[0]
    want = json.loads((ROOT / "study/bayes.json").read_text())["delay"]["middle"]
    assert first.date == "2026-12-21" and first.bonds == 22 and abs(first.lateness_index_bp - want) < 2


def test_assumed_launch_prices_cannot_change_the_answer():
    x, text = json.loads((ROOT / "study/launch.json").read_text())["assumed_prices"], quoted()
    assert x["mixes"] == 3125 and len(x["bonds"]) == 5
    assert f"between {x['launch_pay'][0]:.0f} and {x['launch_pay'][1]:.0f}bp a year" in text
    assert f"cost {-x['gain_per_year'][1]:.1f} to {-x['gain_per_year'][0]:.1f} points" in text and x["gain_per_year"][1] < -8


def test_simulation_trade_is_quoted():
    x, m, text = json.loads((ROOT / "study/strategy.json").read_text()), json.loads((ROOT / "study/strategy_mixes.json").read_text()), quoted()
    a = x["main"]
    assert a["won"] == a["months"] == 8 and f"+{a['gross']:.1f} points before costs, +{a['net']:.1f} after" in text
    assert f"break even at about {x['break_even_cost']:.1f} points" in text
    assert f"made {x['months_bonds_rose']['gross']:.1f} points in the three months when these bonds rose, and {x['months_bonds_fell']['gross']:.1f} in the five" in text
    for label, v in (("Signal a month old", x["signal_a_month_old"]), ("Without Nvidia's landlords", x["without_tenant"]["NVIDIA"]), ("Without CoreWeave's landlords", x["without_tenant"]["COREWEAVE"]),
                     ("Without Google's landlords", x["without_tenant"]["ALPHABET"]), ("Sites slip like the 79 promises", x["my_slip_records"]["all"])):
        assert f"{label} | {v['won']} of {v['months']} | +{v['gross']:.1f} | +{v['net']:.1f} |" in text, label
    low, mid, high = m["all"]["net"]
    assert f"+{mid:.1f} ({low:.1f} to {high:.1f})" in text
    assert 1 / x["luck"]["best_of_all_sorts"] == pytest.approx(700, abs=60)
    worst = min(x["without_bond"].values(), key=lambda v: v["gross"])
    assert f"worst case | | +{worst['gross']:.1f} | +{worst['net']:.1f} |" in text


def test_simulation_never_sees_a_price():
    """Change every price but CoreWeave's own bonds, which measure a tenant. The expected losses must not move."""
    from strategy import OWN, Market
    m = Market()
    before = m.signal("2026-10-31").covers.to_numpy()
    m.p.loc[~m.p.index.get_level_values("bond").isin(list(OWN)), ["price", "spread"]] *= 1.3
    assert np.array_equal(before, m.signal("2026-10-31").covers.to_numpy())


def test_live_lists_match_the_fixed_ones():
    import sys
    sys.path.insert(0, str(ROOT / "live"))
    import track
    x, rules = json.loads((ROOT / "study/strategy.json").read_text())["today"], (ROOT / "PREREGISTRATION.md").read_text()
    assert set(track.BUY) == set(x["buy"]) and set(track.SELL) == set(x["sell"])
    assert "Core Scientific, APLD ComputeCo, APLD ComputeCo 4, Flash Compute, Cipher Compute, APLD ComputeCo 2, Raylan." in rules
    days = {"2026-12-22": {"CORZ": 50.0}, "2026-12-24": {b: 100.0 for b in track.COUPON}, "2027-06-24": {b: 100.0 + (b in track.BUY) for b in track.COUPON}}
    assert track.new_trades("2026-12-22", days) == ["", ""] and track.new_trades("2026-12-24", days) == [0, 0]
    extra = np.mean([track.COUPON[b] for b in track.BUY]) - np.mean([track.COUPON[b] for b in track.SELL])
    assert track.new_trades("2027-06-24", days)[0] == pytest.approx(1 + extra * 182 / 365.25, abs=.02)
