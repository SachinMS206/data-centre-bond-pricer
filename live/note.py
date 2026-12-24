"""Write live/latest.md: a short morning note from the saved prices. Facts only, no opinions."""
import csv
import datetime as dt
import json
import pathlib

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent


def main():
    names = {k: v["name"] for f in ("bonds", "bonds_new", "bonds_clean") for k, v in json.loads((ROOT / f"data/{f}.json").read_text()).items()}
    names |= {"CRWV30": "CoreWeave 9.25% 2030", "CRWV31A": "CoreWeave 9% 2031", "RAYLAN": "Raylan (TeraWulf Kentucky)", "SECOSMOS": "SE Cosmos", "ZENITHARC": "Zenith Arc"}
    days = {}
    for r in csv.DictReader((HERE / "prices.csv").open()):
        days.setdefault(r["date"], {})[r["bond"]] = float(r["price"])
    d = sorted(days)
    now, before, start = days[d[-1]], days[d[-2]] if len(d) > 1 else days[d[-1]], days[d[0]]
    move = sorted(((now[b] - before[b], b) for b in now if b in before), key=lambda z: z[0])
    t = list(csv.DictReader((HERE / "track.csv").open()))[-1]
    line = lambda v, b: f"| {names.get(b, b)} | {now[b]:.1f} | {v:+.2f} | {now[b] - start.get(b, now[b]):+.2f} |"  # noqa: E731
    out = [f"# Prices for {dt.date.fromisoformat(d[-1]):%-d %B %Y}", "", f"Compared with {d[-2] if len(d) > 1 else 'the first day'}, and with {d[0]}.", "",
           *([] if len(d) == 1 else ["| Biggest falls | Price | Day | Since start |", "|---|---|---|---|", *[line(*m) for m in move[:4]], "",
           "| Biggest rises | Price | Day | Since start |", "|---|---|---|---|", *[line(*m) for m in move[::-1][:4]], ""]),
           f"**Draft trade** (Oracle's landlord against CoreWeave's): {float(t['apld2_v_apld3']):+.2f} points since {d[0]}, before costs.", "",
           f"**Cheap five against dear five:** {float(t['cheap_five_pct']):+.2f}% against {float(t['dear_five_pct']):+.2f}%.", "",
           *([f"**The simulation's trade** (seven best against seven worst): {float(t['simulation_trade']):+.2f} points since its first price, before costs.", "",
              f"**ComputeCo against CoreWeave's own bonds:** {float(t['computeco_v_coreweave']):+.2f} points since its first price, before costs.", ""]
             if t["simulation_trade"] and t["computeco_v_coreweave"] else ["**Two new trades** start at the first prices dated 24 December or later.", ""]),
           "Written automatically from one fund's published holdings. Not investment advice."]
    (HERE / "latest.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
