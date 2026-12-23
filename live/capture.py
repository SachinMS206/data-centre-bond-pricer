"""Save today's prices for the bonds from the JNK fund's public holdings file.

Price is market value over face value. Checked against fund filings for
31 March 2026: the gap did not grow with accrued interest, so it is clean.
"""
import csv
import datetime as dt
import io
import pathlib
import urllib.request

URL = ("https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/"
       "holdings-daily-us-en-jnk.xlsx")
CUSIPS = {"00202DAA5": "APLD1", "03772CAA1": "APLD2", "03790NAA5": "APLD3", "03772LAA1": "APLD4", "17253NAA5": "CIPHER",
          "09216NAA8": "BLACKPEARL", "86083AAA4": "STINGRAY", "982911AA7": "WULF", "33853QAA9": "FLASH", "21874LAA0": "CORZ",
          "36322DAA4": "GALAXY", "126315AA8": "CSDC", "78488XAA2": "SOUTHVALLEY", "69393LAA1": "PERURIDGE",
          "58990CAA1": "MERIDIAN", "28734DAA3": "ELKGROVE", "74751QAA6": "ODYSSEY", "28002AAA4": "EDGED", "75463RAA0": "RAYLAN",
          "78438PAA0": "SECOSMOS", "98935UAA5": "ZENITHARC", "23317XAA5": "DDC01", "985925AA4": "YONDR", "21873SAB4": "CRWV30", "21873SAC2": "CRWV31A"}
OUT = pathlib.Path(__file__).with_name("prices.csv")


def parse(rows):
    """Return (date, {bond: price}). ISIN is column 2, face value column 6, market value column 7."""
    rows = [list(r) for r in rows]
    date = dt.datetime.strptime(str(rows[2][1]).replace("As of ", "").strip(), "%d-%b-%Y").date()
    out = {}
    for r in rows:
        b = CUSIPS.get(str(r[1] or "")[2:11]) if len(r) > 6 else None
        if b and r[5]:
            out[b] = round(100 * float(r[6]) / float(r[5]), 3)
    return date, out


def main():
    import openpyxl
    raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    date, px = parse(openpyxl.load_workbook(io.BytesIO(raw)).active.iter_rows(values_only=True))
    if len(px) < 8:
        raise SystemExit(f"only {len(px)} bonds found; the file may have changed")
    old = list(csv.DictReader(OUT.open())) if OUT.exists() else []
    have = {(r["date"], r["bond"]) for r in old}
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, ["date", "bond", "price"])
        w.writeheader()
        w.writerows(old + [dict(date=date, bond=b, price=p) for b, p in sorted(px.items()) if (str(date), b) not in have])
    print("saved", date, len(px))


if __name__ == "__main__":
    main()
