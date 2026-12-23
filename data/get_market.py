"""Fetch the ICE BofA spreads that versions 2 and 3 use. ICE does not allow them to be republished, so they are not in this repo.

FRED_KEY=your_key python data/get_market.py      (free key: https://fred.stlouisfed.org/docs/api/api_key.html)
"""
import datetime as dt
import json
import os
import pathlib
import urllib.request

import pandas as pd

HERE = pathlib.Path(__file__).parent
SERIES = {"bb_oas": "BAMLH0A1HYBB", "b_oas": "BAMLH0A2HYB", "hy_oas": "BAMLH0A0HYM2"}
FILES = {"market": ["2025-11-30", "2025-12-31", "2026-01-31", "2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31", "2026-06-30", "2026-07-31",
                    "2026-08-31", "2026-12-21"], "autumn_market": ["2026-09-30", "2026-10-30", "2026-10-31"]}


def series(name):
    url = f"https://api.stlouisfed.org/fred/series/observations?series_id={name}&observation_start=2025-11-01&file_type=json&api_key={os.environ['FRED_KEY']}"
    return {o["date"]: float(o["value"]) for o in json.load(urllib.request.urlopen(url, timeout=60))["observations"] if o["value"] != "."}


def on(values, day):
    """Latest value on or before the day."""
    d = dt.date.fromisoformat(day)
    return next(values[str(d - dt.timedelta(k))] for k in range(7) if str(d - dt.timedelta(k)) in values)


if __name__ == "__main__":
    got = {c: series(s) for c, s in SERIES.items()}
    for f, days in FILES.items():
        pd.DataFrame([dict(date=d, **{c: on(v, d) for c, v in got.items()}) for d in days]).to_csv(HERE / f"{f}.csv", index=False)
