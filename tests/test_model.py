import datetime as dt
import json
import pathlib

import numpy as np
import pytest

from tenant_spread.model import Bond, average_life, clean_price, flows, spread

D = dt.date(2026, 12, 21)
DF = lambda t: np.exp(-0.04 * np.asarray(t))  # noqa: E731
B = Bond(8.0, dt.date(2031, 12, 21), (4.0, 0.5), None, dt.date(2027, 12, 21))
ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_all_principal_is_repaid():
    _, cf, _ = flows(Bond(0.0, B.maturity, B.repay, None, B.built), D)
    assert cf.sum() == pytest.approx(100) and (cf >= 0).all()


def test_no_risk_reprices_at_risk_free():
    p = clean_price(B, D, DF, 0, 0.02, 0, 0, 0)
    assert spread(B, D, DF, p) == pytest.approx(0, abs=0.01)


def test_tenant_risk_alone_becomes_the_spread():
    # keep 60% of value lost, tenant CDS 300bp, recovery 40%  ->  0.6 * 500 = 300bp
    p = clean_price(B, D, DF, 300, 0.02, 0.6, 0, 0)
    assert spread(B, D, DF, p) == pytest.approx(300, abs=0.05)


def test_each_risk_lowers_the_price_and_building_risk_ends():
    base = clean_price(B, D, DF, 300, 0.02, 0.3, 0.5, 0.02)
    assert clean_price(B, D, DF, 900, 0.02, 0.3, 0.5, 0.02) < base
    assert clean_price(B, D, DF, 300, 0.03, 0.3, 0.5, 0.02) < base
    done = Bond(B.coupon, B.maturity, B.repay, B.built, D)
    assert clean_price(done, D, DF, 300, 0.02, 0.3, 0.5, 0.02) > base


def test_repayments_shorten_the_bond():
    assert average_life(B, D) < average_life(Bond(8.0, B.maturity), D) == pytest.approx(5.0, abs=0.01)


def test_bond_file_is_sourced():
    for k, r in json.loads((ROOT / "data/bonds.json").read_text()).items():
        assert r["contract"].startswith("https://www.sec.gov/") and r["timing"].startswith("http"), k
        assert dt.date.fromisoformat(r["maturity"]) > D
