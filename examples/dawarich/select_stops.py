"""Extract five reviewed Dawarich GeoJSON points into a local GPS CSV."""
import argparse
import csv
import json
from pathlib import Path


def select_stops(data, picks):
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise ValueError("Expected a GeoJSON FeatureCollection.")
    features = data.get("features")
    if not isinstance(features, list) or not features:
        raise ValueError("The export needs a non-empty features array.")
    if len(set(picks)) != len(picks):
        raise ValueError("Choose different feature numbers.")
    rows = []
    for position, pick in enumerate(picks, 1):
        if not 1 <= pick <= len(features):
            raise ValueError(f"Choose feature numbers from 1 to {len(features)}.")
        feature = features[pick - 1]
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            raise ValueError(f"Item {pick} is not a GeoJSON feature.")
        geometry = feature.get("geometry")
        if not isinstance(geometry, dict) or geometry.get("type") != "Point":
            raise ValueError(f"Feature {pick} needs a Point geometry.")
        coords = geometry.get("coordinates")
        if not isinstance(coords, list) or len(coords) != 2:
            raise ValueError(f"Feature {pick} needs a longitude and latitude.")
        lon, lat = coords
        if any(type(n) not in (int, float) or not -limit <= n <= limit
               for n, limit in ((lon, 180), (lat, 90))):
            raise ValueError(f"Check the coordinates of feature {pick}.")
        rows.append((f"stop_{position}", lat, lon))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="Unzipped JSON export")
    parser.add_argument("--pick", nargs=5, required=True, type=int, metavar="N",
                        help="Five feature numbers, counting from 1")
    parser.add_argument("--out", type=Path, required=True, help="New CSV file")
    args = parser.parse_args()
    try:
        data = json.loads(args.export.read_text(encoding="utf-8-sig"))
        rows = select_stops(data, args.pick)
        with args.out.open("x", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(("file_id", "latitude", "longitude"))
            writer.writerows(rows)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
