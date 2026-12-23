"""Temporary: wide before/after images to find each site exactly."""
import json, pathlib, urllib.request, urllib.parse, os
os.environ.update(AWS_NO_SIGN_REQUEST="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR")
import numpy as np, rasterio
from rasterio.warp import transform
from rasterio.windows import from_bounds
from PIL import Image
S = {"CIPHER": (32.397, -100.895), "BLACKPEARL": (31.690, -103.069), "STINGRAY": (32.319, -102.546), "WULF": (43.3506, -78.6146),
     "FLASH": (33.84, -101.84), "GALAXY": (33.7814, -100.8791), "APLD3": (46.010, -98.51), "APLD2": (46.9658, -96.8559),
     "APLD4": (31.3886, -92.6916), "CSDC": (32.96, -82.80), "RAYLAN": (37.90, -86.75)}
A = {"STINGRAY": "Southwest 9001, Andrews, Texas", "CSDC": "2015 George J Lyons Parkway, Sandersville, Georgia", "BLACKPEARL": "11786 County Road 209, Wink, Texas",
     "CIPHER": "951 County Road 204, Colorado City, Texas", "APLD3": "9685 87th Avenue SE, Ellendale, North Dakota", "RAYLAN": "Hawesville smelter, Kentucky"}
out = pathlib.Path("scout/out"); out.mkdir(exist_ok=True, parents=True)
def get(u, body=None):
    r = urllib.request.Request(u, json.dumps(body).encode() if body else None, {"Content-Type": "application/json", "User-Agent": "data-centre-bond-pricer"})
    return json.load(urllib.request.urlopen(r, timeout=60))
def items(lat, lon, span):
    b = dict(collections=["sentinel-2-l2a"], intersects=dict(type="Point", coordinates=[lon, lat]), datetime=span, limit=100, query={"eo:cloud_cover": {"lt": 10}})
    return sorted(get("https://earth-search.aws.element84.com/v1/search", b)["features"], key=lambda f: f["properties"]["datetime"])
def crop(f, lat, lon, half=6000):
    with rasterio.open(f["assets"]["visual"]["href"]) as d:
        x, y = transform("EPSG:4326", d.crs, [lon], [lat]); x, y = x[0], y[0]
        return np.moveaxis(d.read(window=from_bounds(x-half, y-half, x+half, y+half, d.transform), boundless=True, out_shape=(3, 1200, 1200)), 0, 2), str(d.crs), x, y
log = {}
for k, (lat, lon) in S.items():
    try:
        if k in A:
            q = get("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(dict(q=A[k], format="json", limit=3)))
            log[k + "_osm"] = [(r["lat"], r["lon"], r["display_name"]) for r in q]
        a = items(lat, lon, "2025-04-01T00:00:00Z/2025-08-31T00:00:00Z"); b = items(lat, lon, "2026-09-01T00:00:00Z/2026-12-23T23:59:59Z")
        fa, fb = a[-1], b[-1]
        ia, crs, x, y = crop(fa, lat, lon); ib, *_ = crop(fb, lat, lon)
        Image.fromarray(np.hstack([ia, ib])).save(out / f"{k}.jpg", quality=82)
        log[k] = dict(before=fa["properties"]["datetime"], after=fb["properties"]["datetime"], crs=crs, x=x, y=y, passes=len(b))
    except Exception as e:
        log[k] = repr(e)
(out / "log.json").write_text(json.dumps(log, indent=1)); print(json.dumps(log, indent=1))
