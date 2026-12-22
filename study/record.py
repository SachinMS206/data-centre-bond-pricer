"""Does the price of delay match how often half-built projects have really failed?

Moody's study of project finance bank loans, 1983 to 2015: 1.47%, 1.41% and 1.18% defaulted in years one to three,
and loans that defaulted during construction recovered 70.2%. Those are bank loans on proven technology, and investors
always charge more than average losses, so the gap is not proof that the market is wrong.
"""
import json

from implied_dates import ROOT

RATE, RECOVERY = (0.0147 + 0.0141 + 0.0118) / 3, 0.702


def main():
    t = json.loads((ROOT / "study/implied_dates.json").read_text())["over_time"]
    fail = {x["date"]: x["cost"] / 1e4 / (1 - RECOVERY) for x in t}
    last = fail[t[-1]["date"]]
    out = dict(history_rate=RATE, recovery=RECOVERY, history_cost_bp=1e4 * RATE * (1 - RECOVERY), implied_rate=fail, one_in=1 / last, history_one_in=1 / RATE,
               times=last / RATE, recovery_that_would_match=1 - t[-1]["cost"] / 1e4 / RATE,
               source="https://www.almendron.com/tribuna/wp-content/uploads/2019/03/moodys-project-finance-default-study-1983-2015.pdf")
    (ROOT / "study/record.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
