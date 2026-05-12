"""Sanitize markdown from the 8090 API server-side ProseMirror serializer.

The 8090 TipTap editor stores content as ProseMirror JSON and converts
to markdown for the ``markdown_text`` field in API responses.  The
server-side serializer introduces two known artifacts:

1. **Escaped heading numbers** — ``## \\1. Overview`` instead of
   ``## 1. Overview``.  The serializer escapes ``\\d+\\.`` to prevent
   ordered-list interpretation, even inside headings where the ``##``
   prefix already disambiguates.

2. **Empty link URLs** — ``[Azure]()`` instead of
   ``[Azure](https://...)``.  Link ``href`` attributes are dropped
   during the PM→MD conversion.

Call :func:`sanitize_api_markdown` after fetching ``markdown_text``
from any 8090 API response.  Pass the ``doc_prosemirror`` dict from
the same response to recover empty link URLs; without it only heading
escapes are fixed.
"""

from __future__ import annotations

import re
from collections import deque


def sanitize_api_markdown(
    markdown_text: str,
    doc_prosemirror: dict | None = None,
) -> str:
    """Clean known server-side markdown serialization artifacts.

    Args:
        markdown_text: Raw ``markdown_text`` from the 8090 API response.
        doc_prosemirror: Optional ``doc_prosemirror`` dict from the same
            API response.  When provided, empty link URLs are recovered
            from ProseMirror link mark ``href`` attributes.

    Returns:
        Sanitized markdown text.
    """
    result = _fix_escaped_heading_numbers(markdown_text)
    if doc_prosemirror is not None:
        result = _recover_empty_links(result, doc_prosemirror)
    return result


def _fix_escaped_heading_numbers(text: str) -> str:
    r"""Remove backslash escapes before numbered sequences in headings.

    Converts ``## \1. Overview`` → ``## 1. Overview``.

    The TipTap markdown serializer escapes ``\d+\.`` at the start of
    text nodes to prevent ordered-list interpretation.  Inside a heading
    (``#{1,6} ``), the prefix already disambiguates, so the escape is
    unnecessary.
    """
    return re.sub(
        r"^(#{1,6}\s+)\\(\d+\.)",
        r"\1\2",
        text,
        flags=re.MULTILINE,
    )


def _format_md_link(text: str, href: str) -> str:
    """Format a markdown link, using angle-bracket syntax when needed.

    If the URL contains ``)`` the standard ``[text](url)`` syntax is
    ambiguous — the first ``)`` may close the link prematurely.
    CommonMark §6.7 allows ``[text](<url>)`` which handles any URL.
    """
    if ")" in href:
        return f"[{text}](<{href}>)"
    return f"[{text}]({href})"


def _recover_empty_links(
    markdown_text: str,
    doc_prosemirror: dict,
) -> str:
    """Replace empty markdown links with URLs recovered from ProseMirror JSON.

    For each ``[text]()`` in the markdown, looks up the corresponding
    link mark in the ProseMirror document and substitutes the ``href``.
    Links that already have URLs are left untouched.
    """
    links = _extract_links_from_prosemirror(doc_prosemirror)
    if not links:
        return markdown_text

    link_queue: dict[str, deque[str]] = {}
    for link_text, href in links:
        if href:
            link_queue.setdefault(link_text, deque()).append(href)

    def _replace_empty_link(m: re.Match) -> str:
        link_text = m.group(1)
        if link_text in link_queue and link_queue[link_text]:
            href = link_queue[link_text].popleft()
            return _format_md_link(link_text, href)
        return m.group(0)

    return re.sub(r"\[([^\]]+)\]\(\)", _replace_empty_link, markdown_text)


def _extract_links_from_prosemirror(doc: dict) -> list[tuple[str, str]]:
    """Extract ``(text, href)`` pairs from ProseMirror link marks in document order."""
    results: list[tuple[str, str]] = []
    _walk_pm_node(doc, results)
    return results


def _walk_pm_node(node: dict, results: list[tuple[str, str]]) -> None:
    """Recursively walk ProseMirror nodes collecting link marks."""
    if node.get("type") == "text":
        for mark in node.get("marks", []):
            if mark.get("type") == "link":
                href = mark.get("attrs", {}).get("href", "")
                text = node.get("text", "")
                if text:
                    results.append((text, href))
    for child in node.get("content", []):
        if isinstance(child, dict):
            _walk_pm_node(child, results)
