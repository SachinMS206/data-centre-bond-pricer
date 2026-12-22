"""Is it just the credit rating? Ratings alone, and ratings added to the full model."""
import json

import numpy as np
from implied_dates import ROOT, TEST, ols, panel


def loo(s, cols):
    out = []
    for i in s.index:
        b = ols(s.drop(i), cols)[0]
        out.append(abs(s.spread[i] - b[0] - b[1:] @ s.loc[i, cols].to_numpy(float)))
    return float(np.mean(out))


def main():
    _, a, _ = panel()
    r = json.loads((ROOT / "data/ratings.json").read_text())
    debt = json.loads((ROOT / "study/attack.json").read_text())["site_debt"]
    t = a[a.date == TEST].reset_index(drop=True)
    t["rating"], t["debt"] = t.bond.map(lambda b: np.mean(r[b][0])), t.bond.map(debt)
    full = ["tenant_bp", "years", "debt"]
    res = {n: dict(b=ols(t, c)[0].tolist(), fit=ols(t, c)[1], miss_bp=loo(t, c)) for n, c in (("rating", ["rating"]), ("full", full), ("full_and_rating", [*full, "rating"]))}
    nv = t.tenant == "NVIDIA"
    out = dict(res, corr=float(t.rating.corr(t.spread)), nvidia_rating=float(t.rating[nv].mean()), others_rating=float(t.rating[~nv].mean()),
               nvidia_spread=float(t.spread[nv].mean()), others_spread=float(t.spread[~nv].mean()), better_rated_than_nvidia=int((t.rating < t.rating[nv].max()).sum()))
    (ROOT / "study/rating.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    print(t.sort_values("rating")[["bond", "rating", "spread"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
