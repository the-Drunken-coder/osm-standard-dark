# Upstream Policy

This project is a dark-mode adaptation of OpenStreetMap Standard. The technical
baseline is `openstreetmap-carto`, the CartoCSS and Mapnik style used for the
OpenStreetMap Standard layer.

## Pinned Baseline

- Repository: `https://github.com/openstreetmap-carto/openstreetmap-carto.git`
- Version: `v6.0.0`
- Tag object: `6fd26f7494ead63cd6fe6cb580c82dd39af5bb62`
- Commit: `7d2926a85acd07c0a4051f3d444ebe2b59c0676e`
- License: CC0 Public Domain Dedication, version 1.0. See `LICENSE.txt`.

## Local Adaptation Rule

Content parity is the default. Do not remove layers, SQL queries, tags, labels,
POIs, road classes, landuse classes, buildings, boundaries, or zoom behavior to
make dark mode easier.

Expected local changes are primarily:

- Palette variables and literal colors in `style/*.mss`.
- Road color generation settings in `road-colors.yaml` plus the generated
  `style/road-colors-generated.mss`.
- SVG/PNG symbol and pattern recolors when the palette pass reaches that stage.
- Project docs and local development tooling.

Schema, layer, SQL, or zoom changes should come from upstream unless a local
dark-mode reason is documented in the commit and README or palette plan.

## Refreshing The Upstream Baseline

Use a clean worktree before refreshing:

```sh
git status --short
```

Fetch the upstream tag into a temporary directory:

```sh
tmpdir=$(mktemp -d /tmp/osm-carto.XXXXXX)
git clone --depth 1 --branch v6.0.0 \
  https://github.com/openstreetmap-carto/openstreetmap-carto.git "$tmpdir"
```

Compare upstream files against this repository before copying changes:

```sh
diff -ru "$tmpdir" . \
  --exclude .git \
  --exclude .cache \
  --exclude build \
  --exclude out \
  --exclude data \
  --exclude fonts
```

When updating to a newer upstream version, first import upstream changes with no
dark-mode edits, then reapply and validate the dark palette changes in a
separate commit.

## Comparison Baseline

`make compare-sample` fetches a disposable copy of upstream `v6.0.0` into
`.cache/upstream/openstreetmap-carto-v6.0.0/`. That cache is ignored by Git and
is only used to render a local standard-vs-dark comparison from the same
database.
