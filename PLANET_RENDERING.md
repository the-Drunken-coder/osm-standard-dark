# Planet Rendering Plan

The GitHub Actions tile workflow is intentionally a sample build. It imports the
District of Columbia extract and renders the configured sample XYZ manifest. It
does not build the planet.

## Why Not Pre-render Every Tile?

Interpreting "all tiles at all zooms" literally means every XYZ coordinate from
z0 through the style max zoom. With `project.mml` currently allowing z0-z22,
that is:

```text
sum(4^z for z=0..22) = 23,456,248,059,221 tiles
```

That is not a CI artifact job or an object-storage upload. Even if each tile
averaged only 1 KB, the output would be tens of petabytes before metadata,
replication, cache headers, retries, logs, and failed renders. Real PNG tiles are
often much larger.

Most real raster map stacks do not pre-render every possible tile. They combine:

- a full planet import,
- low-zoom seeding,
- targeted regional/high-zoom seeding,
- on-demand rendering for cache misses,
- CDN/object-storage caching for hot tiles.

## Current Workflow Scope

`.github/workflows/build-sample-tiles.yml` proves the render pipeline by:

1. downloading the District of Columbia Geofabrik extract,
2. importing it into PostGIS with osm2pgsql,
3. rendering `config/sample-region.yml` `comparison_bbox` / `comparison_zooms`,
4. uploading a raw XYZ directory and packaged tarball artifact.

That is the right job for GitHub Actions: reproducible smoke output and a small
hostable artifact.

## Production Architecture

A planet renderer should be a separate deployment, not a GitHub-hosted artifact
build:

1. Import `planet-latest.osm.pbf` into PostGIS on dedicated storage.
2. Load the same external data, fonts, SQL, and CartoCSS style used locally.
3. Run Mapnik rendering behind a tile server such as `renderd`/`mod_tile`, Tirex,
   or an equivalent worker queue.
4. Store rendered PNGs in a persistent cache.
5. Put a CDN or object-storage-backed tile cache in front of the renderer.
6. Seed only bounded tile manifests:
   - all low zooms globally,
   - selected mid zooms globally if storage permits,
   - high zooms only for target regions or demand-driven hot areas.

## Static Export Strategy

If the hosting target requires static files, export finite manifests:

```text
out/tiles/dark/{z}/{x}/{y}.png
out/tiles/dark/tilejson.json
```

Then package or sync those outputs to the target host. A future R2/TileMux step
can consume the same directory layout. PMTiles remains useful for bounded
regions or realistic zoom ranges, but it does not make a literal z0-z22 planet
PNG export small.

## Next Milestone

The next production-oriented milestone should be:

1. Add a `config/planet-lowzoom.yml` manifest for global low zooms only.
2. Add a self-hosted-runner workflow or deployment script for larger imports.
3. Add an R2-compatible sync target for rendered XYZ output.
4. Add a cache-aware render worker that does not reload the Mapnik style for
   every tile.

GitHub-hosted Actions should remain the validation and sample-artifact path. A
planet build needs dedicated infrastructure.
