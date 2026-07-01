#!/usr/bin/env python3

import argparse
import html
import os
from pathlib import Path

from render_tiles import read_manifest


def require_tile(root, tile):
    z, x, y = tile
    path = Path(root) / str(z) / str(x) / f"{y}.png"
    if not path.exists():
        raise FileNotFoundError(path)
    if path.stat().st_size == 0:
        raise RuntimeError(f"Tile is empty: {path}")
    return path


def rel_image(path, output):
    return os.path.relpath(path, output.parent)


def main():
    parser = argparse.ArgumentParser(description="Create a static standard-vs-dark tile comparison page.")
    parser.add_argument("--tile-manifest", required=True)
    parser.add_argument("--standard-root", required=True)
    parser.add_argument("--dark-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    tiles = read_manifest(args.tile_manifest)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for tile in tiles:
        standard = require_tile(args.standard_root, tile)
        dark = require_tile(args.dark_root, tile)
        rows.append((tile, standard, dark))

    zooms = sorted({tile[0] for tile in tiles})
    body = []
    for zoom in zooms:
        body.append(f"<h2>Zoom {zoom}</h2>")
        body.append('<div class="grid">')
        for tile, standard, dark in rows:
            if tile[0] != zoom:
                continue
            z, x, y = tile
            standard_src = html.escape(rel_image(standard, output))
            dark_src = html.escape(rel_image(dark, output))
            label = html.escape(f"{z}/{x}/{y}")
            body.append(
                "<section>"
                f"<h3>{label}</h3>"
                '<div class="pair">'
                f'<figure><figcaption>Standard</figcaption><img src="{standard_src}" alt="Standard tile {label}"></figure>'
                f'<figure><figcaption>Dark</figcaption><img src="{dark_src}" alt="Dark tile {label}"></figure>'
                "</div>"
                "</section>"
            )
        body.append("</div>")

    document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>OpenStreetMap Standard Dark Comparison</title>
  <style>
    :root {{
      color-scheme: dark;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #111417;
      color: #e2e7ea;
    }}
    body {{
      margin: 0;
      padding: 24px;
    }}
    h1, h2, h3 {{
      margin: 0;
      font-weight: 650;
    }}
    h1 {{
      font-size: 26px;
      margin-bottom: 8px;
    }}
    p {{
      margin: 0 0 24px;
      color: #aeb8bf;
      max-width: 900px;
      line-height: 1.5;
    }}
    h2 {{
      margin: 28px 0 12px;
      font-size: 20px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(560px, 1fr));
      gap: 16px;
      align-items: start;
    }}
    section {{
      border: 1px solid #2c343a;
      background: #171b1f;
      border-radius: 6px;
      padding: 12px;
    }}
    h3 {{
      color: #c4cdd3;
      font-size: 14px;
      margin-bottom: 10px;
    }}
    .pair {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }}
    figure {{
      margin: 0;
    }}
    figcaption {{
      color: #8f9aa2;
      font-size: 12px;
      margin-bottom: 4px;
    }}
    img {{
      display: block;
      width: 100%;
      image-rendering: auto;
      background: #0c0f12;
    }}
    @media (max-width: 720px) {{
      body {{
        padding: 14px;
      }}
      .grid, .pair {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
  <h1>OpenStreetMap Standard Dark Comparison</h1>
  <p>Both columns are rendered locally from the same imported sample extract and the same XYZ tile manifest. No tiles are fetched from tile.openstreetmap.org.</p>
  {''.join(body)}
</body>
</html>
"""
    output.write_text(document, encoding="utf-8")
    print(f"Wrote comparison page for {len(rows)} tile pairs to {output}")


if __name__ == "__main__":
    main()
