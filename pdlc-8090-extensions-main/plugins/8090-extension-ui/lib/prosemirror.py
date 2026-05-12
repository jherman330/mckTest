#!/usr/bin/env python3
"""Convert markdown text to TipTap-compatible ProseMirror JSON.

Used by the 8090 Software Factory direct API to push blueprint and
requirement content. The API requires both markdown and ProseMirror
representations; this module handles the conversion.

No external dependencies -- stdlib only.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field


_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)")
_BULLET_RE = re.compile(r"^(\s*)[-*]\s+")
_ORDERED_RE = re.compile(r"^(\s*)\d+\.\s+")
_HR_RE = re.compile(r"^---+\s*$")
_TABLE_SEP_RE = re.compile(r"^\|[\s\-:|]+\|")


@dataclass
class ConversionResult:
    """Result of a markdown-to-ProseMirror conversion.

    Attributes:
        doc: The ProseMirror document dict.
        warnings: Non-fatal issues detected during conversion (e.g.
            unclosed code fences).
    """

    doc: dict
    warnings: list[str] = field(default_factory=list)


def _heading_id(text: str) -> str:
    """Generate a deterministic heading id compatible with 8090 TipTap.

    Format: ``{slug}-{8-digit-hash}`` matching the pattern used by the
    8090 Refinery editor (e.g. ``business-problem-55065823``).
    """
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    hash_val = (
        int(hashlib.md5(text.encode(), usedforsecurity=False).hexdigest()[:8], 16)
        % 100000000
    )
    return f"{slug}-{hash_val:08d}"


def markdown_to_prosemirror_doc(markdown: str) -> dict:
    """Convenience wrapper returning only the ProseMirror doc dict.

    Use when only the document structure is needed and conversion
    warnings can be ignored (the common case in API write paths).
    """
    return markdown_to_prosemirror(markdown).doc


def markdown_to_prosemirror(markdown: str) -> ConversionResult:
    """Convert markdown text to a TipTap-compatible ProseMirror JSON document.

    Supports: headings (h1-h6), paragraphs, code blocks (incl. mermaid),
    tables, bullet lists, ordered lists (flat and nested), blockquotes,
    horizontal rules, and inline marks (bold, italic, code, links).

    Returns a :class:`ConversionResult` with ``.doc`` (the ProseMirror
    dict) and ``.warnings`` (list of non-fatal issues).
    """
    doc: dict = {"type": "doc", "content": []}
    warnings: list[str] = []
    lines = markdown.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i]

        # Code block (fenced)
        if line.startswith("```"):
            i = _parse_code_block(lines, i, doc, warnings)
            continue

        # Heading
        heading_match = _HEADING_RE.match(line)
        if heading_match:
            level = len(heading_match.group(1))
            text = heading_match.group(2).strip()
            hid = _heading_id(text)
            doc["content"].append(
                {
                    "type": "heading",
                    "attrs": {
                        "id": hid,
                        "data-toc-id": hid,
                        "level": float(level),
                    },
                    "content": _parse_inline(text),
                }
            )
            i += 1
            continue

        # Table (requires header + separator line)
        if (
            line.strip().startswith("|")
            and i + 1 < len(lines)
            and _TABLE_SEP_RE.match(lines[i + 1])
        ):
            i = _parse_table(lines, i, doc)
            continue

        # Bullet list
        if _BULLET_RE.match(line):
            i = _parse_bullet_list(lines, i, doc)
            continue

        # Ordered list
        if _ORDERED_RE.match(line):
            i = _parse_ordered_list(lines, i, doc)
            continue

        # Horizontal rule
        if _HR_RE.match(line):
            doc["content"].append({"type": "horizontalRule"})
            i += 1
            continue

        # Blockquote (multi-line)
        if line.startswith("> ") or line == ">":
            i = _parse_blockquote(lines, i, doc)
            continue

        # Empty line -- skip
        if not line.strip():
            i += 1
            continue

        # Paragraph (default)
        doc["content"].append(
            {
                "type": "paragraph",
                "content": _parse_inline(line),
            }
        )
        i += 1

    if not doc["content"]:
        doc["content"].append(
            {
                "type": "paragraph",
                "content": [{"type": "text", "text": " "}],
            }
        )

    return ConversionResult(doc=doc, warnings=warnings)


# ---------------------------------------------------------------------------
# Block-level parsers
# ---------------------------------------------------------------------------


def _parse_code_block(
    lines: list[str],
    i: int,
    doc: dict,
    warnings: list[str],
) -> int:
    opening = lines[i]
    fence = opening[: len(opening) - len(opening.lstrip("`"))]
    opening_line = i + 1  # 1-indexed for human-readable warnings
    lang = opening[len(fence) :].strip()
    code_lines: list[str] = []
    i += 1
    while i < len(lines) and lines[i].strip() != fence:
        code_lines.append(lines[i])
        i += 1
    if i >= len(lines):
        lang_hint = f" ({lang})" if lang else ""
        warnings.append(
            f"Unclosed code fence{lang_hint} starting at line {opening_line}"
        )
    else:
        i += 1  # skip closing ```
    code_text = "\n".join(code_lines)
    node: dict = {
        "type": "codeBlock",
        "content": [{"type": "text", "text": code_text}],
    }
    if lang:
        node["attrs"] = {"language": lang}
    doc["content"].append(node)
    return i


def _parse_table(lines: list[str], i: int, doc: dict) -> int:
    header_cells = _split_table_row(lines[i])
    i += 2  # skip header + separator

    rows: list[list[str]] = [header_cells]
    while i < len(lines) and lines[i].strip().startswith("|"):
        rows.append(_split_table_row(lines[i]))
        i += 1

    table_node: dict = {"type": "table", "content": []}
    for row_idx, row in enumerate(rows):
        cell_type = "tableHeader" if row_idx == 0 else "tableCell"
        row_node: dict = {"type": "tableRow", "content": []}
        for cell_text in row:
            cell_content = (
                _parse_inline(cell_text)
                if cell_text.strip()
                else [{"type": "text", "text": " "}]
            )
            row_node["content"].append(
                {
                    "type": cell_type,
                    "attrs": {"colspan": 1.0, "rowspan": 1.0},
                    "content": [{"type": "paragraph", "content": cell_content}],
                }
            )
        table_node["content"].append(row_node)

    doc["content"].append(table_node)
    return i


def _split_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _parse_list(
    lines: list[str],
    i: int,
    doc: dict,
    list_type: str,
    item_re: re.Pattern[str],
) -> int:
    """Shared parser for bullet and ordered lists.

    Args:
        list_type: ProseMirror node type (``"bulletList"`` or ``"orderedList"``).
        item_re: Pre-compiled regex matching the list-item prefix.
    """
    other_re = _ORDERED_RE if list_type == "bulletList" else _BULLET_RE
    list_node: dict = {"type": list_type, "content": []}
    while i < len(lines) and item_re.match(lines[i]):
        item_text = item_re.sub("", lines[i])
        list_node["content"].append(
            {
                "type": "listItem",
                "content": [{"type": "paragraph", "content": _parse_inline(item_text)}],
            }
        )
        i += 1
        while (
            i < len(lines)
            and lines[i].strip()
            and not item_re.match(lines[i])
            and not other_re.match(lines[i])
            and not lines[i].startswith("#")
            and not lines[i].startswith("```")
            and not lines[i].startswith("|")
            and lines[i].startswith("  ")
        ):
            cont_text = lines[i].strip()
            last_item = list_node["content"][-1]
            last_item["content"].append(
                {
                    "type": "paragraph",
                    "content": _parse_inline(cont_text),
                }
            )
            i += 1
    doc["content"].append(list_node)
    return i


def _parse_bullet_list(lines: list[str], i: int, doc: dict) -> int:
    return _parse_list(lines, i, doc, "bulletList", _BULLET_RE)


def _parse_ordered_list(lines: list[str], i: int, doc: dict) -> int:
    return _parse_list(lines, i, doc, "orderedList", _ORDERED_RE)


def _parse_blockquote(lines: list[str], i: int, doc: dict) -> int:
    quote_lines: list[str] = []
    while i < len(lines) and (lines[i].startswith("> ") or lines[i] == ">"):
        text = lines[i][2:] if lines[i].startswith("> ") else ""
        quote_lines.append(text)
        i += 1
    quote_content: list[dict] = []
    for ql in quote_lines:
        if ql.strip():
            quote_content.append(
                {
                    "type": "paragraph",
                    "content": _parse_inline(ql),
                }
            )
    if not quote_content:
        quote_content.append(
            {
                "type": "paragraph",
                "content": [{"type": "text", "text": " "}],
            }
        )
    doc["content"].append({"type": "blockquote", "content": quote_content})
    return i


# ---------------------------------------------------------------------------
# Inline parser
# ---------------------------------------------------------------------------

_IMG_EXTRACT_RE = re.compile(r"!\[([^\]]*)\]\(([^()]*(?:\([^()]*\))*[^()]*)\)")
_LINK_EXTRACT_RE = re.compile(r"\[([^\]]+)\]\(([^()]*(?:\([^()]*\))*[^()]*)\)")

_INLINE_PATTERN = re.compile(
    r"(`[^`]+`)"  # inline code
    r"|(\*\*[^*]+\*\*)"  # bold
    r"|(\*[^*]+\*)"  # italic
    r"|(!\[[^\]]*\]\([^()]*(?:\([^()]*\))*[^()]*\))"  # image (balanced parens)
    r"|(\[[^\]]+\]\([^()]*(?:\([^()]*\))*[^()]*\))"  # link (balanced parens)
)


def _parse_inline(text: str) -> list[dict]:
    """Parse inline markdown into ProseMirror text nodes with marks.

    TODO: Nested inline marks (e.g. ``***bold italic***``,
    ``**bold with `code`**``) are not handled correctly. The regex-based
    approach matches each mark type independently and cannot represent
    overlapping or nested marks. A proper fix requires a multi-pass or
    state-machine inline parser.
    """
    if not text.strip():
        return [{"type": "text", "text": " "}]

    result: list[dict] = []
    last_end = 0

    for m in _INLINE_PATTERN.finditer(text):
        if m.start() > last_end:
            result.append({"type": "text", "text": text[last_end : m.start()]})

        matched = m.group()

        if matched.startswith("`"):
            result.append(
                {
                    "type": "text",
                    "text": matched[1:-1],
                    "marks": [{"type": "code"}],
                }
            )
        elif matched.startswith("**"):
            result.append(
                {
                    "type": "text",
                    "text": matched[2:-2],
                    "marks": [{"type": "bold"}],
                }
            )
        elif matched.startswith("*"):
            result.append(
                {
                    "type": "text",
                    "text": matched[1:-1],
                    "marks": [{"type": "italic"}],
                }
            )
        elif matched.startswith("!["):
            img_match = _IMG_EXTRACT_RE.match(matched)
            if img_match:
                result.append(
                    {
                        "type": "image",
                        "attrs": {
                            "src": img_match.group(2),
                            "alt": img_match.group(1),
                        },
                    }
                )
        elif matched.startswith("["):
            link_match = _LINK_EXTRACT_RE.match(matched)
            if link_match:
                result.append(
                    {
                        "type": "text",
                        "text": link_match.group(1),
                        "marks": [
                            {"type": "link", "attrs": {"href": link_match.group(2)}}
                        ],
                    }
                )

        last_end = m.end()

    if last_end < len(text):
        result.append({"type": "text", "text": text[last_end:]})

    return result if result else [{"type": "text", "text": text}]
