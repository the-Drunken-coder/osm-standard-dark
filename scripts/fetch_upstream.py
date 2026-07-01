#!/usr/bin/env python3

import argparse
import os
import subprocess
from pathlib import Path


UPSTREAM_URL = "https://github.com/openstreetmap-carto/openstreetmap-carto.git"


def ensure_shared_link(dest, name):
    link = dest / name
    target = Path("../../../") / name
    if link.is_symlink():
        if os.readlink(link) == str(target):
            return
        link.unlink()
    if link.exists():
        return
    link.symlink_to(target)


def main():
    parser = argparse.ArgumentParser(description="Fetch the pinned upstream OpenStreetMap Carto baseline.")
    parser.add_argument("--tag", default="v6.0.0")
    parser.add_argument("--dest", default=".cache/upstream/openstreetmap-carto-v6.0.0")
    args = parser.parse_args()

    dest = Path(args.dest)
    if dest.exists() and (dest / "project.mml").exists():
        print(f"Using cached upstream baseline: {dest}")
    else:
        if dest.exists():
            raise SystemExit(f"Refusing to overwrite partial upstream cache: {dest}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", args.tag, UPSTREAM_URL, str(dest)],
            check=True,
        )

    ensure_shared_link(dest, "data")
    ensure_shared_link(dest, "fonts")
    print(f"Upstream {args.tag} is ready at {dest}")


if __name__ == "__main__":
    main()
