#!/usr/bin/env python3

import argparse
import concurrent.futures
import time
import urllib.error
import urllib.request
from pathlib import Path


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


def fetch(url, timeout):
    started = time.monotonic()
    request = urllib.request.Request(url, headers={"User-Agent": "osm-standard-dark-cache-warmer"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read()
        status = response.status
        content_type = response.headers.get("content-type", "")
    elapsed = time.monotonic() - started
    if status != 200:
        raise RuntimeError(f"{url} returned HTTP {status}")
    if not body:
        raise RuntimeError(f"{url} returned an empty body")
    if "image/png" not in content_type:
        raise RuntimeError(f"{url} returned {content_type or 'unknown content type'}")
    return len(body), elapsed


def wait_for_kosmtik(base_url, project, timeout):
    deadline = time.monotonic() + timeout
    url = f"{base_url.rstrip('/')}/{project}/"
    while time.monotonic() < deadline:
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "osm-standard-dark-cache-warmer"})
            with urllib.request.urlopen(request, timeout=5) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(1)
    raise TimeoutError(f"Kosmtik did not become ready at {url} within {timeout:.0f}s")


def tile_url(base_url, project, tile, retina):
    z, x, y = tile
    scale = "@2x" if retina else ""
    return f"{base_url.rstrip('/')}/{project}/tile/{z}/{x}/{y}{scale}.png"


def main():
    parser = argparse.ArgumentParser(description="Warm the local Kosmtik tile cache for a tile manifest.")
    parser.add_argument("--base-url", default="http://127.0.0.1:6789")
    parser.add_argument("--project", default="openstreetmap-carto")
    parser.add_argument("--tile-manifest", default="build/sample-tiles.txt")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--wait-timeout", type=float, default=90)
    parser.add_argument("--no-retina", action="store_true", help="Warm 256px tiles instead of Kosmtik's browser @2x tiles.")
    args = parser.parse_args()

    tiles = read_manifest(args.tile_manifest)
    wait_for_kosmtik(args.base_url, args.project, args.wait_timeout)

    started = time.monotonic()
    urls = [tile_url(args.base_url, args.project, tile, not args.no_retina) for tile in tiles]
    completed = 0
    failures = []

    print(f"Warming {len(urls)} {'@2x ' if not args.no_retina else ''}tiles from {args.base_url.rstrip('/')}/{args.project}/")
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as executor:
        future_to_url = {executor.submit(fetch, url, args.timeout): url for url in urls}
        for future in concurrent.futures.as_completed(future_to_url):
            url = future_to_url[future]
            try:
                size, elapsed = future.result()
                completed += 1
                if completed == 1 or completed == len(urls) or completed % 10 == 0:
                    print(f"{completed}/{len(urls)} warmed ({size} bytes, {elapsed:.1f}s last)")
            except Exception as exc:
                failures.append((url, exc))

    elapsed = time.monotonic() - started
    if failures:
        for url, exc in failures[:10]:
            print(f"FAILED {url}: {exc}")
        remaining = len(failures) - 10
        if remaining > 0:
            print(f"...and {remaining} more failure(s)")
        raise SystemExit(1)

    print(f"Warmed {completed} tiles in {elapsed:.1f}s")


if __name__ == "__main__":
    main()
