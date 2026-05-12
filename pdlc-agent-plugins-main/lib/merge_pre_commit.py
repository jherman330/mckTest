#!/usr/bin/env python3
"""
merge_pre_commit.py — Merge baseline pre-commit hooks into an existing
.pre-commit-config.yaml without overwriting what's already there.

Usage:
    merge_pre_commit.py <source_yaml> <target_yaml>

    source_yaml  — the template .pre-commit-config.yaml to merge from
    target_yaml  — the project's existing .pre-commit-config.yaml

Algorithm:
    For each (repo, hook_id) in the source config:
      - If the target already has that (repo, hook_id) → skip.
      - If the target has the repo but not the hook_id → append the hook
        to the existing repo block (under the target's existing rev).
      - If the target doesn't have the repo at all → append the entire
        repo block.

    The target's existing revs are always preserved. The source's rev is
    only used when the entire repo block is new.

Exit codes:
    0 — merge completed (or nothing to add)
    1 — usage error or unrecoverable parse failure

Output (stdout):
    One line per action: [added], [skip], or [warning].
    Final summary line: "N hook(s) added, M skipped."
"""

from __future__ import annotations

import sys
from pathlib import Path


def _load_yaml(path: Path) -> dict | None:
    """Load a YAML file, returning None on parse failure."""
    try:
        import yaml
    except ImportError:
        print(
            "  [warning] PyYAML not installed — cannot merge .pre-commit-config.yaml",
            file=sys.stderr,
        )
        return None

    try:
        text = path.read_text(encoding="utf-8")
        data = yaml.safe_load(text)
    except Exception as exc:
        print(
            f"  [warning] Failed to parse {path.name}: {exc}",
            file=sys.stderr,
        )
        return None

    if not isinstance(data, dict):
        print(
            f"  [warning] {path.name} is not a YAML mapping — skipping merge",
            file=sys.stderr,
        )
        return None

    return data


def _save_yaml(path: Path, data: dict) -> None:
    import yaml

    text = yaml.dump(
        data, default_flow_style=False, sort_keys=False, allow_unicode=True
    )
    path.write_text(text, encoding="utf-8")


def _build_hook_index(config: dict) -> dict[tuple[str, str], dict]:
    """Build a set of (repo_url, hook_id) from a pre-commit config.

    Returns a dict mapping (repo, hook_id) → hook entry dict.
    """
    index: dict[tuple[str, str], dict] = {}
    for repo_block in config.get("repos", []):
        repo_url = repo_block.get("repo", "")
        for hook in repo_block.get("hooks", []):
            hook_id = hook.get("id", "")
            if repo_url and hook_id:
                index[(repo_url, hook_id)] = hook
    return index


def _find_repo_block(config: dict, repo_url: str) -> dict | None:
    """Find an existing repo block by URL."""
    for repo_block in config.get("repos", []):
        if repo_block.get("repo") == repo_url:
            return repo_block
    return None


def merge(source: dict, target: dict) -> tuple[dict, int, int]:
    """Merge source hooks into target config.

    Returns (merged_config, added_count, skipped_count).
    """
    target.setdefault("repos", [])
    target_index = _build_hook_index(target)

    added = 0
    skipped = 0

    for src_repo in source.get("repos", []):
        repo_url = src_repo.get("repo", "")
        if not repo_url:
            continue

        for hook in src_repo.get("hooks", []):
            hook_id = hook.get("id", "")
            if not hook_id:
                continue

            if (repo_url, hook_id) in target_index:
                print(f"  [skip] {hook_id} (already present)")
                skipped += 1
                continue

            existing_block = _find_repo_block(target, repo_url)
            if existing_block is not None:
                existing_block.setdefault("hooks", []).append(dict(hook))
            else:
                target["repos"].append(
                    {
                        "repo": repo_url,
                        "rev": src_repo.get("rev", ""),
                        "hooks": [dict(hook)],
                    }
                )

            print(f"  [added] {hook_id}")
            added += 1

    return target, added, skipped


def main() -> None:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <source_yaml> <target_yaml>", file=sys.stderr)
        sys.exit(1)

    source_path = Path(sys.argv[1])
    target_path = Path(sys.argv[2])

    if not source_path.is_file():
        print(f"Error: source file not found: {source_path}", file=sys.stderr)
        sys.exit(1)

    source = _load_yaml(source_path)
    if source is None:
        sys.exit(1)

    if not target_path.is_file():
        print(f"Error: target file not found: {target_path}", file=sys.stderr)
        sys.exit(1)

    target = _load_yaml(target_path)
    if target is None:
        sys.exit(0)

    merged, added, skipped = merge(source, target)
    if added > 0:
        _save_yaml(target_path, merged)

    print(f"  {added} hook(s) added, {skipped} skipped.")


if __name__ == "__main__":
    main()
