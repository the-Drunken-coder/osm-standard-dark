#!/usr/bin/env python3

import ast
from pathlib import Path


def load_simple_yaml(path):
    """Load the small sample-region YAML format without external packages."""
    result = {}
    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if ":" not in line:
            raise ValueError(f"Unsupported config line: {raw_line}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            result[key] = ast.literal_eval(value)
        elif value.lower() in {"true", "false"}:
            result[key] = value.lower() == "true"
        elif value == "":
            result[key] = ""
        else:
            result[key] = value
    return result


def require_keys(config, keys):
    missing = [key for key in keys if key not in config]
    if missing:
        raise KeyError(f"Missing required config key(s): {', '.join(missing)}")
