"""Collation engine — compose parent + child feature files into single documents.

Used during push (local → 8090) to combine a parent overview document with
its child feature documents into a single cohesive markdown document suitable
for 8090 Software Factory's one-document-per-feature model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

CHILDREN_SEPARATOR = "<!-- pdlc:children -->"


@dataclass
class CollationResult:
    """Result of collating parent + children into a single document."""

    composed_content: str
    source_files: list[Path]
    section_map: dict[str, str]  # child filename slug → H2 heading text
    content_hash: str = ""

    def __post_init__(self) -> None:
        if not self.content_hash and self.composed_content:
            from hashing import content_fingerprint

            self.content_hash = content_fingerprint(
                self.composed_content, normalize=False, truncate=True
            )


def _split_at_first_h2(content: str) -> tuple[str, str]:
    """Split markdown at the first H2 heading.
    Returns (preamble, remainder). If no H2, remainder is empty.
    """
    match = re.search(r"^## ", content, re.MULTILINE)
    if match:
        return content[: match.start()].rstrip(), content[match.start() :]
    return content.rstrip(), ""


def _extract_h1_title(content: str) -> str:
    """Extract the H1 title from markdown content."""
    match = re.match(r"^#\s+(.+)", content.strip())
    return match.group(1).strip() if match else ""


def _demote_headings(content: str, levels: int = 1) -> str:
    """Demote all markdown headings by N levels (e.g., H1→H2, H2→H3).

    Matches H1–H5; H6 headings are left unchanged (markdown maximum).
    """

    def _demote(m: re.Match) -> str:
        hashes = m.group(1)
        rest = m.group(2)
        new_level = min(len(hashes) + levels, 6)
        return "#" * new_level + rest

    return re.sub(r"^(#{1,5})([ \t]+.*)$", _demote, content, flags=re.MULTILINE)


def _slug_from_path(path: Path) -> str:
    """Derive a slug from a file path (e.g., 'forward-sync-pull.md' → 'forward-sync-pull')."""
    return path.stem


def collate_feature(
    parent_path: Path,
    children_paths: list[Path],
) -> CollationResult | None:
    """Compose a parent doc + child docs into a single 8090-ready document.

    Returns None if children_paths is empty (pass-through, no collation needed).

    Strategy:
    1. Parent preamble (everything before first H2) becomes the document header
    2. Parent H2+ sections are preserved after the preamble
    3. Each child becomes an H2 section (headings demoted by 1 level)
    4. Children are ordered by the list order (caller controls ordering)
    """
    if not children_paths:
        return None

    parent_content = parent_path.read_text(encoding="utf-8")
    preamble, parent_remainder = _split_at_first_h2(parent_content)

    sections: list[str] = []
    section_map: dict[str, str] = {}
    source_files = [parent_path]

    for child_path in children_paths:
        child_content = child_path.read_text(encoding="utf-8")
        child_title = _extract_h1_title(child_content)
        if not child_title:
            child_title = child_path.stem.replace("-", " ").title()

        demoted = _demote_headings(child_content)
        demoted_lines = demoted.strip().split("\n")
        if (
            demoted_lines
            and demoted_lines[0].startswith("## ")
            and re.sub(r"^#+\s*", "", demoted_lines[0]).strip() == child_title
        ):
            demoted = "\n".join(demoted_lines[1:]).strip()

        section = f"## {child_title}\n\n{demoted}"
        sections.append(section)
        section_map[_slug_from_path(child_path)] = child_title
        source_files.append(child_path)

    parts = [preamble]
    if parent_remainder:
        parts.append(parent_remainder)
    parts.append(CHILDREN_SEPARATOR)
    parts.extend(sections)

    composed = "\n\n".join(parts) + "\n"

    return CollationResult(
        composed_content=composed,
        source_files=source_files,
        section_map=section_map,
    )


def collate_from_paths(
    parent_path: Path,
    children_dir: Path,
) -> CollationResult | None:
    """Convenience: collate by discovering children from a directory."""
    if not children_dir.is_dir():
        return None
    children = sorted(children_dir.glob("*.md"))
    if not children:
        return None
    return collate_feature(parent_path, children)
