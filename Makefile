COMPOSE ?= docker compose
SAMPLE_CONFIG ?= config/sample-region.yml
SAMPLE_PBF ?= data/district-of-columbia-latest.osm.pbf
TILE_MANIFEST ?= build/sample-tiles.txt
PREVIEW_TILE_MANIFEST ?= build/preview-tiles.txt
UPSTREAM_TAG ?= v6.0.0
UPSTREAM_DIR ?= .cache/upstream/openstreetmap-carto-$(UPSTREAM_TAG)
IMPORT_EXTERNAL_FLAGS ?= --cache --no-update
KOSMTIK_URL ?= http://127.0.0.1:6789
KOSMTIK_PROJECT ?= openstreetmap-carto
KOSMTIK_WARM_JOBS ?= 4
PREVIEW_URL ?= $(KOSMTIK_URL)/$(KOSMTIK_PROJECT)/#14/38.8995/-77.0175

.PHONY: sample-data import-sample dev dev-fast validate-style tile-list preview-tile-list warm-preview-cache clear-preview-cache refresh-preview-cache render-sample upstream-baseline compare-sample clean-outputs

sample-data:
	python3 scripts/download_sample_data.py --config $(SAMPLE_CONFIG)

import-sample: sample-data
	$(COMPOSE) run --rm \
		-e OSM2PGSQL_DATAFILE=$(SAMPLE_PBF) \
		-e EXTERNAL_DATA_SCRIPT_FLAGS="$(IMPORT_EXTERNAL_FLAGS)" \
		import

dev:
	$(COMPOSE) up kosmtik

dev-fast: preview-tile-list
	$(COMPOSE) up -d kosmtik
	python3 scripts/warm_kosmtik_cache.py \
		--base-url $(KOSMTIK_URL) \
		--project $(KOSMTIK_PROJECT) \
		--tile-manifest $(PREVIEW_TILE_MANIFEST) \
		--jobs $(KOSMTIK_WARM_JOBS)
	@echo "Open $(PREVIEW_URL)"

validate-style:
	$(COMPOSE) run --rm --no-deps renderer sh -lc 'mkdir -p build && carto project.mml > build/dark.xml'

tile-list:
	python3 scripts/generate_tile_manifest.py --config $(SAMPLE_CONFIG) --output $(TILE_MANIFEST)

preview-tile-list:
	python3 scripts/generate_tile_manifest.py \
		--config $(SAMPLE_CONFIG) \
		--bbox-key preview_bbox \
		--zooms-key preview_zooms \
		--output $(PREVIEW_TILE_MANIFEST)

warm-preview-cache: preview-tile-list
	python3 scripts/warm_kosmtik_cache.py \
		--base-url $(KOSMTIK_URL) \
		--project $(KOSMTIK_PROJECT) \
		--tile-manifest $(PREVIEW_TILE_MANIFEST) \
		--jobs $(KOSMTIK_WARM_JOBS)

clear-preview-cache:
	rm -rf tmp/openstreetmap-carto

refresh-preview-cache: clear-preview-cache warm-preview-cache

render-sample: tile-list
	$(COMPOSE) run --rm renderer python3 scripts/render_tiles.py \
		--style-dir . \
		--project project.mml \
		--tile-manifest $(TILE_MANIFEST) \
		--output-root out/tiles/dark \
		--xml build/dark.xml \
		--sample-config $(SAMPLE_CONFIG) \
		--tilejson-name "OpenStreetMap Standard Dark" \
		--tilejson-description "Dark adaptation of OpenStreetMap Standard, rendered locally."

upstream-baseline:
	python3 scripts/fetch_upstream.py --tag $(UPSTREAM_TAG) --dest $(UPSTREAM_DIR)

compare-sample: tile-list upstream-baseline
	$(COMPOSE) run --rm renderer python3 scripts/render_tiles.py \
		--style-dir $(UPSTREAM_DIR) \
		--project project.mml \
		--tile-manifest $(TILE_MANIFEST) \
		--output-root out/tiles/standard \
		--xml build/standard.xml \
		--sample-config $(SAMPLE_CONFIG) \
		--tilejson-name "OpenStreetMap Standard" \
		--tilejson-description "Upstream OpenStreetMap Carto $(UPSTREAM_TAG), rendered locally."
	$(COMPOSE) run --rm renderer python3 scripts/render_tiles.py \
		--style-dir . \
		--project project.mml \
		--tile-manifest $(TILE_MANIFEST) \
		--output-root out/tiles/dark \
		--xml build/dark.xml \
		--sample-config $(SAMPLE_CONFIG) \
		--tilejson-name "OpenStreetMap Standard Dark" \
		--tilejson-description "Dark adaptation of OpenStreetMap Standard, rendered locally."
	python3 scripts/build_comparison.py \
		--tile-manifest $(TILE_MANIFEST) \
		--standard-root out/tiles/standard \
		--dark-root out/tiles/dark \
		--output out/compare/index.html

clean-outputs:
	rm -rf build out tmp .thumb.png
