"""A second reading of the roof dates by measurement, not by eye. python study/roof_check.py (needs pillow)."""
import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Rough box around each building, in pixels of its pictures: left, top, right, bottom.
BOX = {"Ellendale building 2": (120, 122, 182, 152), "Ellendale building 3": (96, 78, 160, 110), "Lake Mariner CB-4": (171, 102, 194, 142), "Lake Mariner CB-5": (191, 97, 215, 139),
       "Barber Lake": (125, 138, 200, 178), "Harwood building 1": (134, 194, 194, 222), "Harwood building 2": (134, 172, 194, 199), "Abernathy main building": (122, 84, 146, 146)}

COVERED = .9          # share of the final roof that must be white


def light(site, day):
    return np.asarray(Image.open(ROOT / f"satellite/frames/{site}/{day}.jpg").convert("RGB"), float)


def white(a):
    """Bright and without much colour, which is how a new roof looks and bare soil does not."""
    return (a.min(2) > 200) & (a.max(2) - a.min(2) < 45)


def main():
    out = []
    for r in json.loads((ROOT / "data/roofs.json").read_text())["buildings"]:
        if r["name"] not in BOX:
            continue
        x0, y0, x1, y1 = BOX[r["name"]]
        days = [d for d in sorted(p.stem for p in (ROOT / f"satellite/frames/{r['site']}").glob("*.jpg")) if "2025-08" <= d <= "2026-12-23"]
        cut = {d: white(light(r["site"], d))[y0:y1, x0:x1] for d in days}
        roof = np.mean([cut[d] for d in days[-3:]], 0) > .5          # where the roof is in the last three pictures
        share = {d: float(cut[d][roof].mean()) for d in days}
        first = next(d for d in days if share[d] >= COVERED)
        eye = r.get("first_reading", [r["before"], r["by"]])
        out.append(dict(name=r["name"], measured=[days[days.index(first) - 1], first], first_reading=eye, agree=first == eye[1], share={d: round(v, 2) for d, v in share.items()}))
    (ROOT / "study/roof_check.json").write_text(json.dumps(out, indent=1) + "\n")
    for o in out:
        print(o["name"], "| measured", *o["measured"], "| by eye", *o["first_reading"], "| agree" if o["agree"] else "| DIFFERENT")


if __name__ == "__main__":
    main()
