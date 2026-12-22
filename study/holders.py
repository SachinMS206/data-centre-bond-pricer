"""Who owns these bonds, and who could be forced to sell? From US funds' SEC filings, latest per fund, August to October 2026."""
import json
import re

import pandas as pd
from implied_dates import ROOT, terms

INDEX = re.compile(r"\bindex\b|ishares|spdr|bloomberg high yield bond|broad high yield|usd high yield corporate|xtrackers|schwab high yield|vanguard total|"
                   r"portfolio high yield|short term high yield", re.I)
HOUSES = {"BlackRock": r"blackrock|ishares|bif |master trust", "State Street": r"spdr|state street|ssga", "Capital Group": r"american high income|american funds|bond fund of america|capital group|income fund of america",
          "Lord Abbett": r"lord abbett", "PIMCO": r"pimco", "Franklin": r"franklin", "Goldman Sachs": r"goldman", "Janus Henderson": r"janus", "Fidelity": r"fidelity|variable insurance products",
          "PGIM": r"pgim|prudential", "New York Life": r"nylim|mainstay|new york life", "Vanguard": r"vanguard", "T. Rowe Price": r"t\. ?rowe", "Invesco": r"invesco", "Nuveen": r"tiaa|nuveen"}


def house(r):
    s = f"{r.registrant} {r.fund}"
    return next((k for k, p in HOUSES.items() if re.search(p, s, re.I)), r.registrant.title())


def main():
    raw, h = terms(), pd.read_csv(ROOT / "data/holders.csv")
    h["house"], h["index"] = h.apply(house, axis=1), (h.registrant + " " + h.fund).str.contains(INDEX)
    n = h.groupby("fund").bond.nunique()
    rows = []
    for b, g in h.groupby("bond"):
        size, top = raw[b]["size"] * 1e6, g.groupby("house").face.sum().sort_values(ascending=False)
        rows.append(dict(bond=b, name=raw[b]["name"], funds=g.fund.nunique(), found_pct=100 * g.face.sum() / size, index_pct_of_found=100 * g.face[g["index"]].sum() / g.face.sum(),
                         top=top.index[0], top_pct_of_found=100 * top.iloc[0] / g.face.sum(), top3_pct_of_found=100 * top.iloc[:3].sum() / g.face.sum()))
    t = pd.DataFrame(rows).sort_values("top3_pct_of_found", ascending=False)
    houses = (h.groupby("house").value.sum() / 1e6).sort_values(ascending=False)
    cw = h[h.bond.map(lambda b: raw[b]["tenant"] == "COREWEAVE")].fund.unique()
    nv = h[h.bond.map(lambda b: raw[b]["tenant"] == "NVIDIA")].fund.unique()
    both = h[h.fund.isin(set(cw) & set(nv))]
    share = h.groupby("fund").value.sum() / h.groupby("fund").net_assets.first() * 100
    out = {"funds": int(h.fund.nunique()), "value_bn": float(h.value.sum() / 1e9), "face_found_pct": float(100 * h.face.sum() / sum(raw[b]["size"] * 1e6 for b in h.bond.unique())),
           "index_share_pct": float(100 * h.value[h["index"]].sum() / h.value.sum()), "top_houses_m": houses.head(8).round(0).to_dict(),
           "funds_with_five_or_more": int((n >= 5).sum()), "their_share_pct": float(100 * h.value[h.fund.map(n) >= 5].sum() / h.value.sum()),
           "nevada_owned_by_coreweave_holders_pct": float(100 * both.value[both.bond.isin(["PERURIDGE", "SOUTHVALLEY"])].sum() / h.value[h.bond.isin(["PERURIDGE", "SOUTHVALLEY"])].sum()),
           "largest_weights_pct": share.sort_values(ascending=False).head(8).round(1).to_dict()}
    t.round(1).to_csv(ROOT / "study/holders.csv", index=False)
    (ROOT / "study/holders.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    print(t.round(0).to_string(index=False))


if __name__ == "__main__":
    main()
