"""Collect free satellite images of the building sites, one clear picture a month.

Images: Copernicus Sentinel-2, 10 metres a pixel, from the public Earth Search catalogue.
A picture is kept only if the site itself is nearly free of cloud, shadow and snow.
Run weekly by .github/workflows/satellite.yml. Needs rasterio, numpy and pillow.
"""
import datetime as dt
import json
import os
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITES = json.loads((ROOT / "data/site_locations.json").read_text())["sites"]
FRAMES = ROOT / "satellite/frames"
SEARCH = "https://earth-search.aws.element84.com/v1/search"
START = "2025-01-01"
BAD = (0, 1, 3, 8, 9, 10, 11)      # no data, faulty, shadow, cloud, cloud, thin cloud, snow
MAX_BAD = 0.03


def search(lat, lon, start, end):
    body = dict(collections=["sentinel-2-l2a"], limit=200, datetime=f"{start}T00:00:00Z/{end}T23:59:59Z",
                intersects=dict(type="Point", coordinates=[lon, lat]), query={"eo:cloud_cover": {"lt": 60}})
    req = urllib.request.Request(SEARCH, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["features"]


def window(url, lat, lon, half, size, bands):
    import rasterio
    from rasterio.warp import transform
    from rasterio.windows import from_bounds
    with rasterio.open(url) as d:
        (x,), (y,) = transform("EPSG:4326", d.crs, [lon], [lat])
        return d.read(bands, window=from_bounds(x - half, y - half, x + half, y + half, d.transform),
                      boundless=True, fill_value=0, out_shape=(len(bands), size, size))


def clearest(items, lat, lon, half):
    """Return (item, share hidden) for the picture with least cloud over the site itself."""
    best = None
    for f in sorted(items, key=lambda f: f["properties"]["eo:cloud_cover"])[:12]:
        scl = window(f["assets"]["scl"]["href"], lat, lon, half, half // 10, [1])[0]
        bad = float(sum((scl == b).mean() for b in BAD))
        if best is None or bad < best[1]:
            best = (f, bad)
        if bad < 0.002:
            break
    return best


def main(today=None):
    import numpy as np
    from PIL import Image
    os.environ.update(AWS_NO_SIGN_REQUEST="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR")
    today = today or dt.date.today()
    for site, s in SITES.items():
        folder = FRAMES / site
        folder.mkdir(parents=True, exist_ok=True)
        have = {p.stem[:7] for p in folder.glob("*.jpg")}
        by_month = {}
        for f in search(s["lat"], s["lon"], START, today):
            by_month.setdefault(f["properties"]["datetime"][:7], []).append(f)
        for month, items in sorted(by_month.items()):
            if month in have:
                continue
            f, bad = clearest(items, s["lat"], s["lon"], s["half"])
            if bad > MAX_BAD:
                continue
            rgb = window(f["assets"]["visual"]["href"], s["lat"], s["lon"], s["half"], s["half"] // 5, [1, 2, 3])
            Image.fromarray(np.moveaxis(rgb, 0, 2)).save(folder / f"{f['properties']['datetime'][:10]}.jpg", quality=92)
        print(site, len(list(folder.glob("*.jpg"))), "clear months")


if __name__ == "__main__":
    main()
