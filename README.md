# OpenStreetMap Standard Dark

OpenStreetMap Standard Dark is a dark-mode adaptation of the default
OpenStreetMap Standard map. The goal is content parity first: keep the default
OpenStreetMap Standard layer coverage, labels, POIs, roads, landuse, buildings,
boundaries, and zoom behavior, then adapt the cartography to a dark palette.

This repository is based on `openstreetmap-carto` `v6.0.0`, the CartoCSS and
Mapnik style used for the OpenStreetMap Standard layer. It is not a simplified
dark basemap and it does not use raster inversion as the main solution.

## Architecture

- `project.mml`, `style/*.mss`, SQL files, symbols, patterns, and import scripts
  are vendored from `openstreetmap-carto` `v6.0.0`.
- Docker Compose provides PostGIS, osm2pgsql import, Kosmtik preview, and a
  small renderer container.
- The renderer compiles CartoCSS to Mapnik XML and writes raster XYZ PNG tiles
  to `out/tiles/{style}/{z}/{x}/{y}.png`.
- The first sample region is District of Columbia from Geofabrik. It is small
  enough for local iteration but dense enough to cover roads, water, parks,
  museums, buildings, POIs, boundaries, and labels.
- Generated extracts, shapefiles, fonts, build XML, tile output, caches,
  database dumps, MBTiles, and PMTiles are intentionally ignored by Git.

## Requirements

- Docker with Docker Compose.
- `make`.
- Internet access for the sample extract, external data, fonts, Docker images,
  and the cached upstream comparison style.

Expected local footprint for the first milestone:

- Docker images: several GB.
- DC sample PBF: small, currently tens of MB.
- External shapefiles and fonts: roughly 1-2 GB.
- PostGIS data volume: depends on Docker storage, but expect several GB after
  import.
- Sample tiles: small for the default z12-z16 comparison area.

`make import-sample` uses the upstream external-data loader with
`--cache --no-update` by default. The first run still downloads large global
support datasets, but later imports can reuse the ignored cache under `data/`.

## Quick Start

Download the sample extract:

```sh
make sample-data
```

Import the extract into the local Docker PostGIS database:

```sh
make import-sample
```

Validate that the dark style compiles to Mapnik XML:

```sh
make validate-style
```

Preview the dark style in Kosmtik:

```sh
make dev
```

Then open the DC sample preview:
[http://127.0.0.1:6789/openstreetmap-carto/#14/38.8995/-77.0175](http://127.0.0.1:6789/openstreetmap-carto/#14/38.8995/-77.0175).

Only the District of Columbia sample extract is imported into PostGIS for the
first milestone. Global helper shapefiles still provide low-zoom coastlines and
some place labels outside DC, but detailed roads, POIs, buildings, and local
names only render inside the imported sample region.

Kosmtik renders uncached tiles on demand, so the first pan or zoom can be slow.
For visual tuning, start Kosmtik in the background and warm the DC sample cache:

```sh
make dev-fast
```

If Kosmtik is already running, warm or refresh the preview cache:

```sh
make warm-preview-cache
make refresh-preview-cache
```

Use `make refresh-preview-cache` after changing colors when you want to discard
old cached tiles before judging the updated palette. This warms the
`preview_bbox` / `preview_zooms` area in `config/sample-region.yml`, which is a
central DC tuning area through z18. The comparison workflow keeps using
`comparison_bbox` / `comparison_zooms`.

Render sample XYZ PNG tiles:

```sh
make render-sample
```

Build a local standard-vs-dark comparison:

```sh
make compare-sample
```

Open `out/compare/index.html` in a browser. The standard and dark tiles are
rendered locally from the same PostGIS database and the same XYZ tile manifest.
The workflow does not seed from `tile.openstreetmap.org`; the OSMF tile policy
forbids bulk tile downloading.

Remove generated build and tile output:

```sh
make clean-outputs
```

This does not remove Docker volumes or downloaded sample data.

## Command Surface

- `make sample-data` downloads the District of Columbia Geofabrik PBF into
  `data/`.
- `make import-sample` imports that PBF using the upstream osm2pgsql flex setup.
- `make dev` starts Kosmtik at `http://127.0.0.1:6789`.
- `make dev-fast` starts Kosmtik in the background and warms the configured
  preview tile cache.
- `make validate-style` compiles `project.mml` to `build/dark.xml`.
- `make warm-preview-cache` pre-renders the configured preview tiles through
  Kosmtik for faster panning and zooming.
- `make render-sample` renders dark XYZ PNG tiles into `out/tiles/dark/`.
- `make compare-sample` renders upstream standard and this dark style, then
  writes `out/compare/index.html`.
- `make clean-outputs` removes `build/`, `out/`, and transient render files.

## GitHub Actions

The repository has two workflows:

- `CI` validates Python helpers, builds the renderer image, compiles the style,
  and generates the sample tile manifests on pushes and pull requests.
- `Build Sample Tiles` imports the District of Columbia extract only, renders
  `out/tiles/dark/{z}/{x}/{y}.png`, writes TileJSON, and uploads both a raw XYZ
  directory artifact and a gzipped tarball artifact.

`Build Sample Tiles` runs on `main` when rendering inputs change and can also be
started manually from the GitHub Actions tab. Its packaged artifact is the first
hosting handoff: another service can unpack or sync the XYZ directory and serve
it as static raster tiles with the included `tilejson.json`. It is not a planet
build.

## Output Strategy

Milestone one writes raster XYZ PNG tiles:

```text
out/tiles/dark/{z}/{x}/{y}.png
```

The renderer also writes `tilejson.json` next to each rendered tile tree. This
keeps the output easy to serve locally, upload to object storage, or hand to a
later TileMux/R2 workflow.

PMTiles is the next packaging target after the raster render path is stable.
It is not required for the first milestone because the Mapnik render and visual
comparison loop should be proven first.

For planet-scale rendering, do not pre-render every XYZ tile at every zoom in
GitHub Actions. Use a dedicated planet import, on-demand rendering, persistent
tile cache, and bounded seeding strategy. See [PLANET_RENDERING.md](PLANET_RENDERING.md).

## Dark Palette Work

The first dark pass changes colors only. It intentionally avoids pruning layers,
rewriting SQL, changing zoom thresholds, or removing symbols. See
[PALETTE_PLAN.md](PALETTE_PLAN.md) for the adaptation order and visual checks.

## Upstream

This project vendors `openstreetmap-carto` `v6.0.0`. See
[UPSTREAM.md](UPSTREAM.md) for the source, attribution, and update policy.
