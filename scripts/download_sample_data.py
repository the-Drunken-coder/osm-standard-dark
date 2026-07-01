#!/usr/bin/env python3

import argparse
import hashlib
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from osm_standard_dark_config import load_simple_yaml, require_keys


def fetch_text(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode("utf-8").strip()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    except urllib.error.URLError:
        return None


def remote_size(url):
    request = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            length = response.headers.get("Content-Length")
            return int(length) if length else None
    except Exception:
        return None


def parse_md5(text):
    if not text:
        return None
    token = text.split()[0].strip()
    if len(token) == 32 and all(char in "0123456789abcdefABCDEF" for char in token):
        return token.lower()
    return None


def file_md5(path):
    digest = hashlib.md5()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, dest):
    partial = dest.with_suffix(dest.suffix + ".part")
    if partial.exists():
        partial.unlink()

    with urllib.request.urlopen(url) as response, partial.open("wb") as output:
        total = response.headers.get("Content-Length")
        total = int(total) if total else None
        copied = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)
            copied += len(chunk)
            if total:
                percent = copied * 100 / total
                print(f"\rDownloading {dest.name}: {percent:5.1f}%", end="", flush=True)
        if total:
            print()

    os.replace(partial, dest)


def main():
    parser = argparse.ArgumentParser(description="Download the configured sample OSM PBF extract.")
    parser.add_argument("--config", default="config/sample-region.yml")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    config = load_simple_yaml(args.config)
    require_keys(config, ["name", "pbf_url", "pbf_path"])

    url = config["pbf_url"]
    dest = Path(config["pbf_path"])
    dest.parent.mkdir(parents=True, exist_ok=True)

    expected_md5 = parse_md5(fetch_text(url + ".md5"))
    expected_size = remote_size(url)

    print(f"Sample region: {config['name']}")
    print(f"PBF URL: {url}")
    if expected_size:
        print(f"Remote size: {expected_size:,} bytes")
    if expected_md5:
        print(f"Remote MD5: {expected_md5}")

    if dest.exists() and not args.force:
        current_size = dest.stat().st_size
        if expected_md5:
            current_md5 = file_md5(dest)
            if current_md5 == expected_md5:
                print(f"Existing file is current: {dest} ({current_size:,} bytes)")
                return 0
            print(f"Existing file MD5 mismatch: {current_md5}")
        elif expected_size and current_size == expected_size:
            print(f"Existing file size matches remote: {dest} ({current_size:,} bytes)")
            return 0
        else:
            print(f"Existing file will be replaced: {dest}")

    download(url, dest)

    if expected_md5:
        actual_md5 = file_md5(dest)
        if actual_md5 != expected_md5:
            print(f"MD5 mismatch for {dest}: expected {expected_md5}, got {actual_md5}", file=sys.stderr)
            return 1

    print(f"Downloaded {dest} ({dest.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
