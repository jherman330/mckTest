"""Slicing engine — decompose a single 8090 document into local feature files.

Inverse of collation: takes a composed document and splits it into
parent (preamble) + child (per-H2-section) files matching the manifest structure.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from collation import CHILDREN_SEPARATOR

if TYPE_CHECKING:
    from manifest_schema import ManifestFeatureV2


@dataclass
class SliceResult:
    """Result of slicing a single 8090 document into local files."""

    parent_path: Path
    parent_content: str
    children: list[tuple[Path, str]]
    unmatched_sections: list[str] = field(default_factory=list)


def _split_into_sections(content: str) -> tuple[str, list[tuple[str, str]]]:
    """Split markdown into preamble + list of (heading_text, section_content).

    Returns (preamble, [(section_title, section_body), ...]).
    """
    lines = content.split("\n")
    preamble_lines: list[str] = []
    sections: list[tuple[str, str]] = []
    current_title = ""
    current_lines: list[str] = []

    for line in lines:
        h2_match = re.match(r"^##\s+(.+)$", line)
        if h2_match:
            if current_title:
                sections.append((current_title, "\n".join(current_lines).strip()))
            elif not sections:
                preamble_lines = list(current_lines)
            current_title = h2_match.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_title:
        sections.append((current_title, "\n".join(current_lines).strip()))
    elif not sections:
        preamble_lines = list(current_lines)

    preamble = "\n".join(preamble_lines).strip()
    return preamble, sections


def _promote_headings(content: str, levels: int = 1) -> str:
    """Promote markdown headings by N levels (e.g., H3->H2, H2->H1).

    Matches H2–H6; H1 headings are never promoted (already top level).
    """

    def _promote(m: re.Match) -> str:
        hashes = m.group(1)
        rest = m.group(2)
        new_level = max(1, len(hashes) - levels)
        return "#" * new_level + rest

    return re.sub(r"^(#{2,6})([ \t]+.*)$", _promote, content, flags=re.MULTILINE)


def _slug_from_title(title: str) -> str:
    """Convert a title to a filename slug."""
    slug = title.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s]+", "-", slug)
    return slug


def _match_section_to_child(
    section_title: str,
    children: list["ManifestFeatureV2"],
) -> "ManifestFeatureV2 | None":
    """Match a section title to a manifest child feature."""
    title_lower = section_title.lower().strip()
    for child in children:
        if child.title.lower().strip() == title_lower:
            return child
    for child in children:
        child_slug = _slug_from_title(child.title)
        section_slug = _slug_from_title(section_title)
        if child_slug == section_slug:
            return child
    return None


def slice_document(
    content: str,
    feature: "ManifestFeatureV2",
    docs_root: Path,
    *,
    doc_type: str = "requirement",
) -> SliceResult:
    """Slice a composed document into parent + child files per manifest structure.

    Strategy:
    - Preamble (before first H2) -> parent file
    - Each H2 section -> matched to a child feature by title
    - Unmatched H2 sections -> appended to parent content
    - Child content headings promoted by 1 level (H3->H2, H4->H3)
    """
    path_attr = "requirement" if doc_type == "requirement" else "blueprint"
    parent_rel = getattr(feature, path_attr, None)
    if not parent_rel:
        return SliceResult(
            parent_path=docs_root / "unknown.md",
            parent_content=content,
            children=[],
        )

    parent_path = docs_root / parent_rel

    if CHILDREN_SEPARATOR in content:
        parent_text, child_text = content.split(CHILDREN_SEPARATOR, 1)
    else:
        parent_text = content
        child_text = ""

    preamble, parent_sections = _split_into_sections(parent_text)
    _, child_sections = (
        _split_into_sections(child_text) if child_text.strip() else ("", [])
    )

    parent_parts = [preamble]
    for title, body in parent_sections:
        parent_parts.append(f"## {title}\n\n{body}")

    children_out: list[tuple[Path, str]] = []
    unmatched: list[str] = []

    for section_title, section_body in child_sections:
        child_feat = _match_section_to_child(section_title, feature.children)
        if child_feat:
            child_rel = getattr(child_feat, path_attr, None)
            if child_rel:
                child_path = docs_root / child_rel
                promoted = _promote_headings(section_body)
                child_content = f"# {section_title}\n\n{promoted}\n"
                children_out.append((child_path, child_content))
                continue
        unmatched.append(section_title)
        parent_parts.append(f"## {section_title}\n\n{section_body}")

    parent_content = "\n\n".join(parent_parts) + "\n"

    return SliceResult(
        parent_path=parent_path,
        parent_content=parent_content,
        children=children_out,
        unmatched_sections=unmatched,
    )


def slice_and_write(
    content: str,
    feature: "ManifestFeatureV2",
    docs_root: Path,
    *,
    doc_type: str = "requirement",
    overwrite: bool = False,
    backup: bool = True,
) -> SliceResult:
    """Slice a document and write all resulting files to disk."""
    import shutil

    result = slice_document(content, feature, docs_root, doc_type=doc_type)

    all_files = [(result.parent_path, result.parent_content)] + result.children
    for path, file_content in all_files:
        if path.exists() and not overwrite:
            continue
        if path.exists() and backup:
            shutil.copy2(path, path.with_suffix(".md.bak"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(file_content, encoding="utf-8")

    return result
