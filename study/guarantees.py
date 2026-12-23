"""Could each parent pay if all its unfinished sites overran like Barber Lake did? python study/guarantees.py"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    d = json.loads((ROOT / "data/guarantees.json").read_text())
    per_mw = d["overrun"]["paid_m"] / d["overrun"]["mw"]
    out = dict(per_mw_m=per_mw, parents={})
    for name, p in d["parents"].items():
        mw = sum(x["mw"] for x in p["promises"])
        bill = per_mw * mw
        out["parents"][name] = dict(promises=len(p["promises"]), unfinished=sum(x["mw"] > 0 for x in p["promises"]), mw=mw, cash_m=p["cash_m"], bill_m=bill,
                                    share_of_cash=bill / p["cash_m"], share_with_backup=bill / (p["cash_m"] + p.get("backup_m", 0)), breakeven_per_mw_m=p["cash_m"] / mw)
    (ROOT / "study/guarantees.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
