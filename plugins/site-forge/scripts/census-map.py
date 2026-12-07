#!/usr/bin/env python3
"""Project real county outlines (and optional towns) into SVG space for a service-area map.

Geometry: US Census Bureau cartographic boundary counties, 1:500,000, national file
(cb_2023_us_county_500k.zip, clipped to the shoreline). Downloaded once to --cache and read
with pyshp. The plotly FIPS GeoJSON is the 20m set and far too coarse for a small-area map
(the rural county, ST: 32 points). Proven on the seafood build, 2026-09-23.

Usage (miniconda python; pyshp is installed there):
    python3 census-map.py --main 39049,39041,39159 --near 39097,39129 \
        --bbox -83.55,39.70,-82.45,40.45 --towns towns.json --out map.json

    towns.json: {"a rural town": {"lat": 40.10, "lon": -83.11, "min": 21, "mi": 9.7}, ...}
                keys starting with "_" are ignored (notes, the business itself).
    --bbox:     lon0,lat0,lon1,lat1 of the FRAME; geography is never edited, only framed.
    --market:   lat,lon of the business, echoed back projected.

Output JSON: {w, h, market?, counties: [{id, name, main, d}], towns: [{name, x, y, ...}]}
Render counties as <path d>, pins as HTML buttons at x/w, y/h percentages.
"""
from __future__ import annotations

import argparse
import io
import json
import math
import urllib.request
import zipfile
from pathlib import Path

URL = "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_500k.zip"


def fetch(cache: Path) -> Path:
    shp = cache / "cb_2023_us_county_500k.shp"
    if not shp.exists():
        cache.mkdir(parents=True, exist_ok=True)
        data = urllib.request.urlopen(URL, timeout=180).read()
        zipfile.ZipFile(io.BytesIO(data)).extractall(cache)
    return shp


def dp(pts: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    """Douglas-Peucker. A CLOSED ring is split at its farthest point first: the chord from
    a point to itself has zero length, and without the split the ring collapses to two points."""
    if len(pts) < 3:
        return pts
    if pts[0] == pts[-1]:
        far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
        return dp(pts[:far + 1], tol)[:-1] + dp(pts[far:], tol)
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        den = math.hypot(dx, dy) or 1e-9
        best, bi = -1.0, -1
        for i in range(a + 1, b):
            x0, y0 = pts[i]
            d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / den
            if d > best:
                best, bi = d, i
        if best > tol:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--main", required=True, help="comma-separated 5-digit FIPS drawn as the area")
    ap.add_argument("--near", default="", help="comma-separated FIPS drawn lighter for context")
    ap.add_argument("--bbox", required=True, help="lon0,lat0,lon1,lat1 of the frame")
    ap.add_argument("--towns", help="JSON of towns with lat/lon (+ any extra fields)")
    ap.add_argument("--market", help="lat,lon of the business")
    ap.add_argument("--scale", type=float, default=1000.0, help="px per degree of latitude")
    ap.add_argument("--tol", type=float, default=0.35, help="simplification tolerance in px")
    ap.add_argument("--cache", default=str(Path.home() / ".cache" / "census-cb500k"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    import shapefile  # pyshp

    lon0, lat0, lon1, lat1 = (float(v) for v in a.bbox.split(","))
    cos = math.cos(math.radians((lat0 + lat1) / 2))

    def xy(lat: float, lon: float) -> tuple[float, float]:
        return ((lon - lon0) * cos * a.scale, (lat1 - lat) * a.scale)

    main_ids, near_ids = set(a.main.split(",")), set(filter(None, a.near.split(",")))
    sf = shapefile.Reader(str(fetch(Path(a.cache))))
    fields = [f[0] for f in sf.fields[1:]]
    counties = []
    for sr in sf.iterShapeRecords():
        rec = dict(zip(fields, sr.record))
        fid = rec["GEOID"]
        if fid not in main_ids and fid not in near_ids:
            continue
        pts, parts = sr.shape.points, list(sr.shape.parts) + [len(sr.shape.points)]
        d = ""
        for s, e in zip(parts, parts[1:]):
            ring = dp([xy(lat, lon) for lon, lat in pts[s:e]], a.tol)
            if len(ring) >= 4:
                d += "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + "Z"
        counties.append({"id": fid, "name": rec["NAME"], "main": fid in main_ids, "d": d})
    towns = []
    if a.towns:
        for name, t in json.loads(Path(a.towns).read_text()).items():
            if name.startswith("_"):
                continue
            x, y = xy(t["lat"], t["lon"])
            towns.append({**{k: v for k, v in t.items() if k not in ("lat", "lon")},
                          "name": name.split(",")[0], "x": round(x, 1), "y": round(y, 1)})
    w, h = xy(lat0, lon1)
    out = {"w": round(w), "h": round(h), "counties": counties, "towns": towns}
    if a.market:
        mx, my = xy(*(float(v) for v in a.market.split(",")))
        out["market"] = [round(mx, 1), round(my, 1)]
    Path(a.out).write_text(json.dumps(out))
    missing = (main_ids | near_ids) - {c["id"] for c in counties}
    print(f"viewBox 0 0 {w:.0f} {h:.0f}; {len(counties)} counties; {len(towns)} towns"
          + (f"; NOT FOUND: {sorted(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
