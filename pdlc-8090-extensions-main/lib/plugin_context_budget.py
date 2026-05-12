#!/usr/bin/env python3
"""Estimate plugin file footprint for agent context budgeting."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from math import ceil
from pathlib import Path, PurePath
from typing import Iterable


SKIP_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".git"}
INSTALLED_CONTEXT_CATEGORIES = {
    "skill-main",
    "skill-support",
    "agent-definition",
    "rule",
    "command",
    "hook",
}
INVOCATION_CATEGORIES = {"skill-main", "agent-definition", "command"}
AUTOMATIC_CATEGORIES = {"rule"}


@dataclass(frozen=True)
class CategoryTotal:
    """Byte and token totals for one file category."""

    bytes: int
    estimated_tokens: int


@dataclass(frozen=True)
class FileEstimate:
    """Estimated context footprint for a single plugin file."""

    path: str
    category: str
    bytes: int
    estimated_tokens: int
    load_likelihood: str


@dataclass(frozen=True)
class PluginReport:
    """Estimated context footprint for a plugin directory."""

    plugin: str
    total_bytes: int
    estimated_tokens: int
    installed_context_bytes: int
    installed_context_tokens: int
    automatic_bytes: int
    automatic_tokens: int
    invocation_bytes: int
    invocation_tokens: int
    file_count: int
    category_totals: dict[str, CategoryTotal]
    files: list[FileEstimate]

    def to_dict(self) -> dict:
        """Return a JSON-serializable representation."""
        return {
            "plugin": self.plugin,
            "total_bytes": self.total_bytes,
            "estimated_tokens": self.estimated_tokens,
            "installed_context_bytes": self.installed_context_bytes,
            "installed_context_tokens": self.installed_context_tokens,
            "automatic_bytes": self.automatic_bytes,
            "automatic_tokens": self.automatic_tokens,
            "invocation_bytes": self.invocation_bytes,
            "invocation_tokens": self.invocation_tokens,
            "file_count": self.file_count,
            "category_totals": {
                category: {
                    "bytes": total.bytes,
                    "estimated_tokens": total.estimated_tokens,
                }
                for category, total in sorted(self.category_totals.items())
            },
            "files": [
                {
                    "path": item.path,
                    "category": item.category,
                    "bytes": item.bytes,
                    "estimated_tokens": item.estimated_tokens,
                    "load_likelihood": item.load_likelihood,
                }
                for item in self.files
            ],
        }


def estimate_tokens(byte_count: int) -> int:
    """Estimate model tokens from bytes using the repo's budget heuristic."""
    return ceil(byte_count / 4)


def classify_path(path: PurePath) -> str:
    """Classify a plugin-relative path by likely context behavior."""
    parts = path.parts
    if not parts:
        return "other"

    first = parts[0]
    if first == "skills":
        if path.name == "SKILL.md":
            return "skill-main"
        return "skill-support"
    if first in {"droids", "agents"}:
        return "agent-definition"
    if first == "rules":
        return "rule"
    if first == "commands":
        return "command"
    if first == "hooks":
        return "hook"
    if first in {"references", "docs"}:
        return "reference-doc"
    if first in {"lib", "scripts"}:
        return "runtime-source"
    if path.name in {
        "README.md",
        "AGENTS.md",
        "sync-manifest.json",
        "prereqs.json",
        "GETTING_STARTED.md",
    }:
        return "metadata-doc"
    return "other"


def load_likelihood(category: str) -> str:
    """Describe when a category is expected to enter context."""
    return {
        "rule": "automatic when installed/active",
        "skill-main": "loaded on skill invocation",
        "agent-definition": "loaded when agent/droid selected",
        "command": "loaded when command invoked",
        "hook": "installed/runtime; config may be read by harness",
        "skill-support": "installed; loaded only if skill reads/executes it",
        "reference-doc": "source-only/manual unless referenced",
        "metadata-doc": "catalog/manual/sync metadata",
        "runtime-source": "runtime/source-only unless coding task reads it",
        "other": "unclear/source-only",
    }[category]


def iter_text_files(plugin_dir: Path) -> Iterable[Path]:
    """Yield text-like files under plugin_dir, skipping caches and binaries."""
    for path in sorted(plugin_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        data = path.read_bytes()
        if b"\x00" in data:
            continue
        yield path


def analyze_plugin(plugin_dir: Path) -> PluginReport:
    """Analyze one plugin directory."""
    plugin_dir = plugin_dir.resolve()
    files: list[FileEstimate] = []
    category_bytes: dict[str, int] = {}

    for path in iter_text_files(plugin_dir):
        rel = path.relative_to(plugin_dir)
        category = classify_path(rel)
        byte_count = len(path.read_bytes())
        category_bytes[category] = category_bytes.get(category, 0) + byte_count
        files.append(
            FileEstimate(
                path=str(rel),
                category=category,
                bytes=byte_count,
                estimated_tokens=estimate_tokens(byte_count),
                load_likelihood=load_likelihood(category),
            )
        )

    total_bytes = sum(item.bytes for item in files)
    installed_bytes = sum(
        item.bytes for item in files if item.category in INSTALLED_CONTEXT_CATEGORIES
    )
    automatic_bytes = sum(
        item.bytes for item in files if item.category in AUTOMATIC_CATEGORIES
    )
    invocation_bytes = sum(
        item.bytes for item in files if item.category in INVOCATION_CATEGORIES
    )

    return PluginReport(
        plugin=plugin_dir.name,
        total_bytes=total_bytes,
        estimated_tokens=estimate_tokens(total_bytes),
        installed_context_bytes=installed_bytes,
        installed_context_tokens=estimate_tokens(installed_bytes),
        automatic_bytes=automatic_bytes,
        automatic_tokens=estimate_tokens(automatic_bytes),
        invocation_bytes=invocation_bytes,
        invocation_tokens=estimate_tokens(invocation_bytes),
        file_count=len(files),
        category_totals={
            category: CategoryTotal(bytes=value, estimated_tokens=estimate_tokens(value))
            for category, value in category_bytes.items()
        },
        files=sorted(files, key=lambda item: item.bytes, reverse=True),
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugins", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args(argv)

    reports = [analyze_plugin(plugin) for plugin in args.plugins]
    if args.json:
        print(json.dumps({"plugins": [report.to_dict() for report in reports]}, indent=2))
        return 0

    for report in reports:
        print(f"{report.plugin}:")
        print(f"  total: {report.estimated_tokens} tokens ({report.total_bytes} bytes)")
        print(
            "  installed context: "
            f"{report.installed_context_tokens} tokens "
            f"({report.installed_context_bytes} bytes)"
        )
        print(
            "  automatic: "
            f"{report.automatic_tokens} tokens ({report.automatic_bytes} bytes)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
