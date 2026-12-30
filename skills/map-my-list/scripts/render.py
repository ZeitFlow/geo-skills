#!/usr/bin/env python3
"""Make a self-contained HTML point map and a GeoJSON file, without network access."""
import argparse
import json
import math
import re
from html import escape
from pathlib import Path
from string import Template

ASSETS = Path(__file__).resolve().parents[1] / "assets"
CREDIT = "© OpenStreetMap contributors"
OSM = "https://www.openstreetmap.org/copyright"
SHARE = ("https://chibigeo.com/agents/?utm_source=shared_map&utm_medium=referral"
         "&utm_campaign=geo_agents_referral_2701&utm_content=make_yours")
STATUS = {"matched": "Mapped", "ambiguous": "Review", "not_found": "No match",
          "error": "Lookup failed", "pending": "Pending"}
W, H = 800, 432


def read_places(path):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty JSON list.")
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Row {i} must be an object.")
        label = row.get("label")
        if not isinstance(label, str) or not label.strip() or len(label) > 512:
            raise ValueError(f"Row {i} needs a label of 1–512 characters.")
        if re.search(r"ck_[a-zA-Z0-9_-]{8,}|\bbearer\s+\S+", label, re.I):
            raise ValueError(f"Row {i} may contain credentials. Remove them first.")
        status = row.get("status")
        if not isinstance(status, str) or status not in STATUS:
            raise ValueError(f"Invalid status in row {i}.")
        geometry = None
        if status == "matched":
            lon, lat = row.get("longitude"), row.get("latitude")
            for number, limit in [(lon, 180), (lat, 90)]:
                if type(number) not in (int, float) or not -limit <= number <= limit:
                    raise ValueError(f"Invalid or missing coordinates in row {i}.")
            geometry = {"type": "Point", "coordinates": [lon, lat]}
        elif any(row.get(k) is not None for k in ("latitude", "longitude")):
            raise ValueError(f"Remove unconfirmed coordinates in row {i}.")
        yield {"type": "Feature", "id": i, "geometry": geometry,
               "properties": {"label": label.strip(), "status": status}}


def viewport(points):
    # Cut the longitudes at the largest empty arc so Fiji and Samoa stay close.
    lons = sorted(lon for _, (lon, lat) in points)
    west = max(zip(lons, lons[1:] + [lons[0] + 360]), key=lambda p: p[1] - p[0])[1]
    west = (west + 180) % 360 - 180
    unwrapped = [(i, (lon + 360 if lon < west - 1e-9 else lon, lat))
                 for i, (lon, lat) in points]
    east = max(x for _, (x, y) in unwrapped)
    lats = [y for _, (x, y) in unwrapped]
    mid = (max(lats) + min(lats)) / 2
    aspect = max(0.1, math.cos(math.radians(mid)))
    # Fit walkable clusters while retaining a readable grid for a single point.
    min_span = 0.002
    scale = min((W - 124) / max((east - west) * aspect, min_span),
                (H - 100) / max(max(lats) - min(lats), min_span))
    sx = max(scale * aspect, (W - 124) / 360)
    cx = (west + east) / 2
    return unwrapped, cx, mid, sx, scale


def draw_map(points):
    if not points:
        return '<p class="empty">No confirmed locations yet. See the table for details.</p>'
    pins, cx, cy, sx, sy = viewport(points)
    x = lambda lon: W / 2 + (lon - cx) * sx
    y = lambda lat: H / 2 - (lat - cy) * sy
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="map-title">',
             '<title id="map-title">Numbered places, north up. Details in the table.</title>']
    # Use a coordinate grid for local views beyond the resolution of the coastlines.
    local = W / sx < 4
    if not local:
        for layer in ("land", "borders"):
            shapes = json.loads((ASSETS / f"{layer}.json").read_text(encoding="utf-8"))
            for shape in shapes:
                rings = shape if layer == "land" else [shape]
                lng, lat = zip(*rings[0])
                if y(max(lat)) > H or y(min(lat)) < 0:
                    continue
                for offset in (-360, 0, 360, 720):
                    if x(max(lng) + offset) < 0 or x(min(lng) + offset) > W:
                        continue
                    close = "Z" if layer == "land" else ""
                    path = "".join("M" + " ".join(f"{x(a+offset):.1f},{y(b):.1f}"
                                                   for a, b in ring) + close for ring in rings)
                    parts.append(f'<path class="{layer}" fill-rule="evenodd" d="{path}"/>')
    for axis, size, center, scale in [('x', W, cx, sx), ('y', H, cy, -sy)]:
        for position in range(72, size - 40, 128 if axis == 'x' else 88):
            value = center + (position - size / 2) / scale
            if axis == 'x':
                value = (value + 180) % 360 - 180
                line, tx, ty = f"M{position} 0v{H}", position + 5, H - 12
            else:
                if abs(value) > 90:
                    continue
                line, tx, ty = f"M0 {position}h{W}", 7, position - 6
            label = f"{value:.4f}" if local else f"{value:.1f}"
            parts.append(f'<path class="grid" d="{line}"/><text x="{tx}" y="{ty}">{label}°</text>')
    parts.append('<text x="20" y="25">↑ N</text>')
    for i, (lon, lat) in pins:
        parts.append(f'<g id="pin-{i}" transform="translate({x(lon):.2f} {y(lat):.2f})">'
                     f'<circle r="19"/><text y="6">{i}</text></g>')
    parts.append('</svg>')
    return "".join(parts)


def render(features, share):
    pins, rows = [], []
    for f in features:
        i, props = f["id"], f["properties"]
        label, status = escape(props["label"]), props["status"]
        if f["geometry"]:
            lon, lat = f["geometry"]["coordinates"]
            pins.append((i, (lon, lat)))
            label = f'<button type="button" data-pin="{i}" aria-pressed="false">{label}</button>'
            coords = f"{lat:.6f}, {lon:.6f}"
        else:
            coords = "—"
        rows.append(f'<tr><td>{i}</td><th scope="row">{label}</th>'
                    f'<td>{STATUS[status]}</td><td>{coords}</td></tr>')
    link = f'<a class="make" href="{escape(SHARE)}">Make your own map with ChibiGeo ↗</a>'
    template = Template((ASSETS / "map.html").read_text(encoding="utf-8"))
    return template.substitute(count=len(pins), total=len(features), chart=draw_map(pins),
                               rows="".join(rows), credit=CREDIT, osm=OSM, share=link if share else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory for these files")
    parser.add_argument("--no-share-link", action="store_true", help="Omit the ChibiGeo template link")
    args = parser.parse_args()
    try:
        features = list(read_places(args.input))
        page = render(features, not args.no_share_link)
        geo = {"type": "FeatureCollection", "attribution": CREDIT, "attribution_url": OSM,
               "features": features}
        args.out.mkdir(parents=True, exist_ok=False)
        (args.out / "index.html").write_text(page, encoding="utf-8")
        (args.out / "places.geojson").write_text(json.dumps(geo, ensure_ascii=False, indent=2)
                                                  + "\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
