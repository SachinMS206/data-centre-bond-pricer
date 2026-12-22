import importlib.util
import pathlib
import subprocess
import re
import json

import pandas as pd
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_page_matches_model():
    s = (ROOT / "docs/index.html").read_text()
    data = json.loads(re.search(r"/\*DATA\*/(.*?)/\*END\*/", s, re.S)[1])
    js = re.search(r"<script>([\s\S]*)</script>", s)[1] + """
    const {D,price}=pricer;console.log(JSON.stringify(Object.fromEntries(D.bonds.map(b=>[b.id,price(b,{ten:b.ten,bb:D.bb,...D.fit,built:b.built})]))))"""
    got = json.loads(subprocess.run(["node", "-"], input=js, capture_output=True, text=True, check=True).stdout)
    want = pd.read_csv(ROOT / "study/december.csv").set_index("bond").model
    assert len(data["bonds"]) == 12
    for k, v in got.items():
        assert v == pytest.approx(want[k], abs=0.03)


def test_capture_reads_a_holdings_sheet():
    spec = importlib.util.spec_from_file_location("capture", ROOT / "live/capture.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows = [("Fund Name:", "JNK"), ("Ticker Symbol:", "JNK"), ("Holdings:", "As of 21-Dec-2026"),
            ("APLD", "US00202DAA54", 0, 0, 9.25, 1000, 1022.26), ("Other", "US0000000000", 0, 0, 5, 5, 5)]
    d, p = m.parse(rows)
    assert str(d) == "2026-12-21" and p == {"APLD1": 102.226}


def test_trade_numbers_quoted_match_study():
    t = json.loads((ROOT / "study/trades.json").read_text())
    text = (ROOT / "TRADES.md").read_text()
    for k in ("galaxy", "meta"):
        for name, v in t[k]["scenarios"]:
            if k == "galaxy":
                assert f"{v:+.1f} |" in text, name
    assert t["galaxy"]["breakeven_chance_of_loss"] == pytest.approx(0.12, abs=0.005)
    assert t["meta"]["breakeven_approval"] == pytest.approx(0.94, abs=0.005)


def test_track_starts_at_zero():
    spec = importlib.util.spec_from_file_location("track", ROOT / "live/track.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.pnl("2026-12-21", 88.709, 91.464) == 0
    assert m.pnl("2026-12-21", 89.709, 91.464) == pytest.approx(1)
