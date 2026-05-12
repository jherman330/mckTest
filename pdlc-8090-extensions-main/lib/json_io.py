#!/usr/bin/env python3
"""Shared atomic JSON I/O used by merge_hooks and plugin_manifest."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path


def load_json(path: Path, default: dict | None = None) -> dict:
    """Read and parse JSON from *path*.

    Returns a deep copy of *default* (or ``{}``) when the file is missing
    or contains invalid JSON.  A warning is printed to stderr on decode
    failure.
    """
    if not path.exists():
        return copy.deepcopy(default) if default is not None else {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(
            f"Warning: could not read {path}: {exc}",
            file=sys.stderr,
        )
        return copy.deepcopy(default) if default is not None else {}


def save_json(path: Path, data: dict) -> None:
    """Atomically write *data* as JSON to *path* via a temp file rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    try:
        tmp.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        tmp.replace(path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
