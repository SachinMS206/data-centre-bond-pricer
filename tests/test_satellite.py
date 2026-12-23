import datetime as dt
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
load = lambda p: json.loads((ROOT / p).read_text())  # noqa: E731


def test_every_reading_points_at_pictures_that_exist():
    for r in load("data/roofs.json")["buildings"]:
        for k in ("before", "by", "units_before", "units_by"):
            if k in r:
                assert (ROOT / f"satellite/frames/{r['site']}/{r[k]}.jpg").exists(), (r["name"], k)
        assert r["before"] < r.get("by", "9999") < r.get("open", r.get("due"))[:10] or "by" not in r


def test_roof_study_is_up_to_date_and_quoted():
    import roofs
    old = load("study/roofs.json")
    roofs.main()
    assert load("study/roofs.json") == old
    text = (ROOT / "DETAILS.md").read_text()
    for d in old["finished"]:
        assert f"{d['quickest']:.1f} to {d['slowest']:.1f} months" in text
    for d in old["no_roof"]:
        day = dt.date.fromisoformat(d["roof_needed_by"])
        assert f"{day.day} {day:%B %Y}" in text
    twin = next(w for w in old["waiting"] if w["name"] == "Lake Mariner CB-5")
    assert twin["view"] == "tight" and twin["finish"] == ["2027-03-01", "2027-04-26"]


def test_guarantee_bill_by_hand():
    import guarantees
    guarantees.main()
    p, text = load("study/guarantees.json")["parents"], (ROOT / "DETAILS.md").read_text()
    assert p["TeraWulf"]["bill_m"] == pytest.approx(359.3 / 207 * (168 + 401))
    assert sum(v["promises"] for v in p.values()) == 8
    for v in p.values():
        assert f"${v['bill_m']:,.0f}m | ${v['cash_m']:,}m | {100 * v['share_of_cash']:.0f}%" in text


def test_measured_roofs_match_the_dates_used():
    import roof_check
    old = load("study/roof_check.json")
    roof_check.main()
    assert load("study/roof_check.json") == old
    used = {r["name"]: [r["before"], r["by"]] for r in load("data/roofs.json")["buildings"] if "by" in r}
    assert sum(c["agree"] for c in old) == 5
    assert [c["name"] for c in old if used[c["name"]] != c["measured"]] == ["Barber Lake"]
