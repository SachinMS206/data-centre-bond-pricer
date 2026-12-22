"""When can the tenant leave, and is that what the price of delay is about? Also: how fast could you sell?"""
import datetime as dt
import json

import pandas as pd
from desk import bond
from implied_dates import DATES, ROOT, TEST, D, finish, ols, panel
from run import load

from tenant_spread.model import spread


def main():
    x = json.loads((ROOT / "data/exits.json").read_text())
    _, a, raw = panel()
    im = pd.read_csv(ROOT / "study/implied_dates.csv").query("date == @TEST").set_index("bond")
    rows = []
    for b, v in x["leave"].items():
        target = D(finish(raw, b, TEST))
        out = D(v["date"]) if "date" in v else target + dt.timedelta(v["days_after_target"])
        rows.append(dict(bond=b, name=raw[b]["name"], tenant=raw[b]["tenant"], target=str(target), priced=im.implied[b], leaves=str(out), matures=raw[b]["maturity"], basis=v["basis"],
                         room_months=(out - target).days / 30.4, priced_late_months=12 * im.extra_years[b], after_maturity_days=(out - D(raw[b]["maturity"])).days))
    t = pd.DataFrame(rows)
    # The builder's targets are ahead of the contracts in Nevada. Use the contract dates instead: does the headline survive?
    _, dfs, _ = load(extra=True, new=True, clean=True, fixed=True)
    moved = {b: raw[b] | {"built": x["leave"][b]["contract_finish"]} for b in ("PERURIDGE", "SOUTHVALLEY")}
    over = []
    for day in DATES:
        s = a[a.date == day].reset_index(drop=True)
        alt = s.copy()
        for b, r in moved.items():
            for i in alt.index[alt.bond == b]:
                alt.loc[i, "years"] = (D(r["built"]) - D(day)).days / 365.25
                alt.loc[i, "spread"] = spread(bond({b: r}, b, day), D(day), dfs[day], alt.price[i])
        base, c = ols(s), ols(alt)
        over.append(dict(date=day, builder=base[0][2], contract=c[0][2], builder_fit=base[1], contract_fit=c[1]))
    q = x["trading"]
    daily = q["volume_bn"] / q["outstanding_bn"] / q["days"]
    size = {b: raw[b]["size"] for b in ("APLD2", "APLD3", "PERURIDGE")}
    face = {b: v * (1e-3 if v > 1000 else 1) if v < 1e6 else v / 1e9 for b, v in size.items()}
    out = dict(rows=t.to_dict("records"), headline=[*base[0], base[1]], contract_dates=[*c[0], c[1]], over_time=over, daily_turnover_pct=100 * daily,
               size_bn=face, average_day_m={b: 1e3 * v * daily for b, v in face.items()}, days_to_sell_10m={b: 10 / (1e3 * v * daily * 0.1) for b, v in face.items()})
    (ROOT / "study/exits.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(t.drop(columns=["name", "basis"]).round(1).to_string(index=False))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1, default=float))


if __name__ == "__main__":
    main()
