#!/usr/bin/env python3

import argparse
import json
import os
import subprocess
from pathlib import Path

from osm_standard_dark_config import load_simple_yaml


WEB_MERCATOR_LIMIT = 20037508.342789244
TILE_SIZE = 256


def read_manifest(path):
    tiles = []
    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.replace("/", " ").split()
        if len(parts) != 3:
            raise ValueError(f"Invalid tile manifest line: {raw_line}")
        tiles.append(tuple(int(part) for part in parts))
    if not tiles:
        raise ValueError(f"Tile manifest is empty: {path}")
    return tiles


def tile_box(z, x, y):
    tiles_per_axis = 2 ** z
    span = WEB_MERCATOR_LIMIT * 2.0 / tiles_per_axis
    minx = -WEB_MERCATOR_LIMIT + x * span
    maxx = minx + span
    maxy = WEB_MERCATOR_LIMIT - y * span
    miny = maxy - span
    return minx, miny, maxx, maxy


def compile_carto(style_dir, project, xml_path):
    xml_path.parent.mkdir(parents=True, exist_ok=True)
    with xml_path.open("w", encoding="utf-8") as output:
        subprocess.run(["carto", project], cwd=style_dir, stdout=output, check=True)
    print(f"Compiled {style_dir / project} -> {xml_path}")


def load_map(mapnik, xml_path, style_dir):
    map_obj = mapnik.Map(TILE_SIZE, TILE_SIZE)
    try:
        mapnik.load_map(map_obj, str(xml_path), True, str(style_dir))
    except TypeError:
        cwd = Path.cwd()
        try:
            os.chdir(style_dir)
            mapnik.load_map(map_obj, str(xml_path.resolve()), True)
        finally:
            os.chdir(cwd)
    return map_obj


def assert_nonblank(path):
    if path.stat().st_size == 0:
        raise RuntimeError(f"Rendered tile is empty: {path}")

    from PIL import Image

    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        alpha_min, alpha_max = rgba.getextrema()[3]
        if alpha_max == 0:
            raise RuntimeError(f"Rendered tile is fully transparent: {path}")


def render_tiles(mapnik, xml_path, style_dir, tiles, output_root):
    output_root.mkdir(parents=True, exist_ok=True)
    rendered = 0
    for z, x, y in tiles:
        map_obj = load_map(mapnik, xml_path, style_dir)
        map_obj.resize(TILE_SIZE, TILE_SIZE)
        map_obj.zoom_to_box(mapnik.Box2d(*tile_box(z, x, y)))
        image = mapnik.Image(TILE_SIZE, TILE_SIZE)
        mapnik.render(map_obj, image)

        output = output_root / str(z) / str(x) / f"{y}.png"
        output.parent.mkdir(parents=True, exist_ok=True)
        image.save(str(output), "png")
        assert_nonblank(output)
        rendered += 1

    print(f"Rendered {rendered} tiles to {output_root}")


def write_tilejson(output_root, tiles, sample_config_path, name, description):
    zooms = sorted({z for z, _, _ in tiles})
    config = load_simple_yaml(sample_config_path) if sample_config_path else {}
    bounds = config.get("tilejson_bounds") or config.get("comparison_bbox")
    metadata = {
        "tilejson": "3.0.0",
        "name": name,
        "description": description,
        "version": "0.1.0",
        "scheme": "xyz",
        "format": "png",
        "minzoom": min(zooms),
        "maxzoom": max(zooms),
        "tiles": ["{z}/{x}/{y}.png"],
    }
    if bounds:
        metadata["bounds"] = [float(value) for value in bounds]

    path = output_root / "tilejson.json"
    path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}")


def main():
    parser = argparse.ArgumentParser(description="Render XYZ PNG tiles from a CartoCSS/Mapnik style.")
    parser.add_argument("--style-dir", default=".")
    parser.add_argument("--project", default="project.mml")
    parser.add_argument("--tile-manifest", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--xml", required=True)
    parser.add_argument("--sample-config")
    parser.add_argument("--tilejson-name", default="OpenStreetMap Standard Dark")
    parser.add_argument("--tilejson-description", default="Rendered locally.")
    args = parser.parse_args()

    import mapnik

    style_dir = Path(args.style_dir)
    project = args.project
    xml_path = Path(args.xml)
    output_root = Path(args.output_root)
    tiles = read_manifest(args.tile_manifest)

    compile_carto(style_dir, project, xml_path)
    render_tiles(mapnik, xml_path.resolve(), style_dir.resolve(), tiles, output_root)
    write_tilejson(output_root, tiles, args.sample_config, args.tilejson_name, args.tilejson_description)


if __name__ == "__main__":
    main()
