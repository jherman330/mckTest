#!/usr/bin/env python3
"""Validate that file references in AGENTS.md files exist on disk.

Parses backtick-quoted file paths from AGENTS.md files and checks
each one resolves to an existing file or directory. Reports broken
references with line numbers and exits non-zero if any are found.

Usage:
    python3 scripts/validate_references.py [path/to/AGENTS.md ...]

When no arguments are given, scans both .factory/AGENTS.md and root
AGENTS.md relative to the repo root.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

BACKTICK_REF = re.compile(r"`([^`]+)`")

FILE_EXTENSIONS = {
    ".md",
    ".py",
    ".sh",
    ".ts",
    ".js",
    ".yaml",
    ".yml",
    ".json",
}

TEMPLATE_SKIP = re.compile(
    r"\{|\[session\]|\b\d{8}[-_]\d{4}[-_]|^~/|<[^>]+>|^\d+-[a-z]"
)

IMPLICIT_SEARCH_DIRS = [
    Path(".agents/reference"),
]

OPTIONAL_REFS = {
    ".agents/handoff.md",
    ".agents/work/todo.md",
    ".agents/work/lessons.md",
    ".cursor/",
    ".factory/",
    ".github/copilot/",
    ".github/hooks/",
    "hooks/hooks.json",
    "todo.md",
    "CLAUDE.md",
    "plugin.json",
    ".plugin-manifest.json",
    # Conventional filenames used as generic referents (one-per-skill,
    # one-per-rule, etc.) rather than pointers to a single canonical
    # file. Resolving them would require ambiguous globbing; the test
    # suite covers their existence in their actual locations.
    "SKILL.md",
    "RULE.md",
    "sync-manifest.json",
    "prereqs.json",
}

DEFAULT_TARGETS = [
    Path(".factory") / "AGENTS.md",
    Path("AGENTS.md"),
]


def find_repo_root(start_path: Path) -> Path:
    """Walk up from start_path to find the repo root (contains .git)."""
    candidate = start_path.resolve()
    if candidate.is_file():
        candidate = candidate.parent
    while candidate != candidate.parent:
        if (candidate / ".git").exists():
            return candidate
        candidate = candidate.parent
    return start_path.resolve().parent


def is_file_reference(token: str) -> bool:
    """Return True if the token looks like a file/directory path reference."""
    if TEMPLATE_SKIP.search(token):
        return False
    path = Path(token.rstrip("/"))
    if path.suffix.lower() in FILE_EXTENSIONS:
        return True
    if token.endswith("/"):
        return True
    return False


def resolve_reference(token: str, repo_root: Path) -> Path | None:
    """Try to resolve a reference to an existing path. Return None if not found."""
    clean = token.rstrip("/")
    candidate = repo_root / clean
    if candidate.exists():
        return candidate
    for search_dir in IMPLICIT_SEARCH_DIRS:
        candidate = repo_root / search_dir / clean
        if candidate.exists():
            return candidate
    return None


_BARE_DIR_RE = re.compile(r"^[a-zA-Z][\w-]*(/[\w-]+)*/+$")


def validate_file(
    agents_md: Path,
    repo_root: Path,
) -> list[tuple[int, str]]:
    """Parse agents_md and return list of (line_number, reference) for broken refs."""
    broken: list[tuple[int, str]] = []
    seen: set[str] = set()
    in_code_fence = False

    with open(agents_md, encoding="utf-8") as fh:
        for line_num, line in enumerate(fh, start=1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code_fence = not in_code_fence
                continue
            if in_code_fence:
                continue

            for match in BACKTICK_REF.finditer(line):
                token = match.group(1)
                if not is_file_reference(token):
                    continue
                if token in seen:
                    continue
                seen.add(token)
                if token in OPTIONAL_REFS:
                    continue
                if _BARE_DIR_RE.match(token):
                    continue
                if resolve_reference(token, repo_root) is None:
                    broken.append((line_num, token))

    return broken


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    repo_root = find_repo_root(Path(__file__))

    if args:
        targets = [Path(a) for a in args]
    else:
        targets = [repo_root / t for t in DEFAULT_TARGETS]

    all_broken: dict[Path, list[tuple[int, str]]] = {}
    files_checked = 0

    for target in targets:
        if not target.exists():
            continue
        files_checked += 1
        broken = validate_file(target, repo_root)
        if broken:
            all_broken[target] = broken

    if files_checked == 0:
        print("ERROR: No AGENTS.md files found to validate", file=sys.stderr)
        return 1

    if not all_broken:
        print(f"OK: All references valid across {files_checked} file(s).")
        return 0

    total = sum(len(v) for v in all_broken.values())
    print(f"FAILED: {total} broken reference(s) across {len(all_broken)} file(s):\n")
    for path, broken in all_broken.items():
        print(f"  {path.name} ({path}):")
        for line_num, ref in broken:
            print(f"    line {line_num}: `{ref}`")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
