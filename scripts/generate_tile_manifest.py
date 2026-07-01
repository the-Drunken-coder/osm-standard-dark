#!/usr/bin/env python3

import argparse
import math
from pathlib import Path

from osm_standard_dark_config import load_simple_yaml, require_keys


def xtile(lon, zoom):
    return int((lon + 180.0) / 360.0 * (2 ** zoom))


def ytile(lat, zoom):
    lat_rad = math.radians(lat)
    value = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0
    return int(value * (2 ** zoom))


def tile_ranges(bbox, zoom):
    west, south, east, north = bbox
    x1, x2 = sorted((xtile(west, zoom), xtile(east, zoom)))
    y1, y2 = sorted((ytile(north, zoom), ytile(south, zoom)))
    return x1, x2, y1, y2


def main():
    parser = argparse.ArgumentParser(description="Generate an XYZ tile manifest from sample config.")
    parser.add_argument("--config", default="config/sample-region.yml")
    parser.add_argument("--output", default="build/sample-tiles.txt")
    parser.add_argument("--bbox-key", default="comparison_bbox")
    parser.add_argument("--zooms-key", default="comparison_zooms")
    args = parser.parse_args()

    config = load_simple_yaml(args.config)
    require_keys(config, [args.bbox_key, args.zooms_key])

    bbox = [float(value) for value in config[args.bbox_key]]
    zooms = [int(value) for value in config[args.zooms_key]]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for zoom in zooms:
        x1, x2, y1, y2 = tile_ranges(bbox, zoom)
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                rows.append((zoom, x, y))

    with output.open("w", encoding="utf-8") as handle:
        handle.write("# z x y\n")
        for zoom, x, y in rows:
            handle.write(f"{zoom} {x} {y}\n")

    print(f"Wrote {len(rows)} XYZ tiles to {output}")
    for zoom in zooms:
        count = sum(1 for row in rows if row[0] == zoom)
        print(f"z{zoom}: {count} tiles")


if __name__ == "__main__":
    main()
