"""Did bonds fall when their sites slipped, and which sites should slip next?"""
import json

import numpy as np
from implied_dates import ROOT, panel

COST = (148.8, 256.9)                                             # frozen costs of a year of delay
WEIGHT = 3                                                        # the outside record counts as three promises


def main():
    d = json.loads((ROOT / "data/promises.json").read_text())
    _, a, raw = panel()
    get = {c: a.pivot_table(index="bond", columns="date", values=c) for c in ("spread", "tenant_bp", "years")}
    events = []
    for bond, start, end, slip, what in d["events"]:
        move, tenant = ((get[c][end] - get[c][start]).dropna() for c in ("spread", "tenant_bp"))
        rest = [b for b in move.index if b != bond]
        # What the other bonds' moves say this one should have done, given its tenant and years left.
        X = np.c_[np.ones(len(rest)), tenant[rest], get["years"][start][rest]]
        b = np.linalg.lstsq(X, move[rest], rcond=None)[0]
        events.append(dict(bond=bond, what=what, moved=move[bond], extra=move[bond] - b @ [1, tenant[bond], get["years"][start][bond]], model=[c * slip for c in COST]))

    before = get["spread"].loc["EDGED", "2026-10-31"] - get["spread"].loc["EDGED", "2026-08-31"]
    others = (get["spread"]["2026-10-31"] - get["spread"]["2026-08-31"]).dropna().drop("EDGED")
    others = others[[raw[b]["tenant"] == "COREWEAVE" for b in others.index]]

    base = d["outside"]["slipped"] / d["outside"]["promises"]
    late = [r[4] for r in d["record"] if r[4] >= 30]
    chance = {}
    for bond, who in d["developer"].items():
        own = [r[4] >= 30 for r in d["record"] if who and r[0] == who]
        chance[bond] = (sum(own) + WEIGHT * base) / (len(own) + WEIGHT)
    out = dict(events=events, edged_before_news=dict(moved=before, other_coreweave_sites=float(others.mean())), promises=len(d["record"]), slipped=len(late), typical_days=float(np.median(late)),
               outside_rate=base, chance_of_slip=dict(sorted(chance.items(), key=lambda x: -x[1])), expected=sum(chance.values()))
    (ROOT / "study/slips.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
