"""Client-side search helpers via fetch-all + local regex.

Stdlib-only — no external dependencies.
"""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

_MAX_PATTERN_LEN = 500


def search_with_context(
    text: str,
    pattern: str,
    context_lines: int = 2,
) -> list[dict]:
    """Search text line-by-line with a case-insensitive regex; include surrounding lines as context.

    Returns list of dicts with keys:
    - line_number (1-indexed)
    - match_text (the matching line)
    - context_before (list of preceding context lines)
    - context_after (list of following context lines)

    Pattern is compiled as case-insensitive regex.
    Returns empty list if pattern is invalid regex.
    """
    if len(pattern) > _MAX_PATTERN_LEN:
        raise ValueError(
            f"Search pattern too long ({len(pattern)} chars, max {_MAX_PATTERN_LEN})"
        )
    try:
        compiled = re.compile(pattern, re.IGNORECASE)
        compiled.search("")
    except re.error as exc:
        raise ValueError(f"Invalid regex pattern: {exc}") from exc

    lines = text.splitlines()
    results: list[dict] = []
    for i, line in enumerate(lines):
        if compiled.search(line):
            start = max(0, i - context_lines)
            end = min(len(lines), i + context_lines + 1)
            results.append(
                {
                    "line_number": i + 1,
                    "match_text": line,
                    "context_before": lines[start:i],
                    "context_after": lines[i + 1 : end],
                }
            )
    return results


def _node_blueprint_id(node: dict) -> str:
    """Extract a blueprint document id from a tree node.

    v0.31.0 returns ``blueprint_document_id``; older responses used
    ``blueprint_id``. Accept either so this function tolerates a
    server-side rollout in progress.
    """
    return node.get("blueprint_document_id") or node.get("blueprint_id") or ""


def _extract_blueprint_ids(tree: list[dict]) -> list[dict]:
    """Recursively extract blueprint ids and titles from a features tree."""
    results: list[dict] = []
    for node in tree:
        bp_id = _node_blueprint_id(node)
        if bp_id:
            results.append({"blueprint_id": bp_id, "title": node.get("title", "")})
        for child in node.get("children", []):
            child_results = _extract_blueprint_ids([child])
            results.extend(child_results)
    return results


def _extract_category_blueprint_ids(categories: list[dict]) -> list[dict]:
    """Extract blueprint ids from v0.35.3 ``categories[].items[]`` trees."""
    results: list[dict] = []
    for category in categories:
        results.extend(_extract_blueprint_ids(category.get("items", [])))
    return results


# Tree-shape keys vary across API versions. v0.31.0 uses the
# ``*_blueprints`` keys; older responses used the bare names. Walking
# both unioned (with dedup by id) keeps us compatible during rollouts.
_BP_TREE_KEYS = (
    "feature_blueprints",
    "foundation_blueprints",
    "system_diagram_blueprints",
    "features_tree",
    "foundations",
    "system_diagrams",
)


def search_blueprints(
    client: Any,
    pattern: str,
    context_lines: int = 2,
    max_items: int = 50,
) -> list[dict]:
    """Search blueprint content by regex pattern.

    Fetches the navigator tree, reads each blueprint, and applies
    search_with_context on the markdown content.
    """
    nav_resp = client.list_blueprints()
    if not nav_resp.ok:
        return []

    nav = nav_resp.json()
    entries: list[dict] = []
    seen_ids: set[str] = set()
    for entry in _extract_category_blueprint_ids(nav.get("categories", [])):
        if entry["blueprint_id"] not in seen_ids:
            seen_ids.add(entry["blueprint_id"])
            entries.append(entry)
    for key in _BP_TREE_KEYS:
        for item in nav.get(key, []):
            extracted = _extract_blueprint_ids([item])
            for entry in extracted:
                if entry["blueprint_id"] not in seen_ids:
                    seen_ids.add(entry["blueprint_id"])
                    entries.append(entry)

    if len(entries) > max_items:
        logger.warning(
            "search_blueprints: truncating from %d to %d entries (max_items limit).",
            len(entries),
            max_items,
        )
        entries = entries[:max_items]
    elif len(entries) > 10:
        logger.warning(
            "search_blueprints will fetch %d blueprints sequentially; "
            "this may take a while for large projects.",
            len(entries),
        )

    results: list[dict] = []
    for entry in entries:
        bp_resp = client.get_blueprint(entry["blueprint_id"])
        if not bp_resp.ok:
            continue
        bp_data = bp_resp.json()
        content = bp_data.get("content_markdown") or bp_data.get("markdown_text", "")
        try:
            matches = search_with_context(content, pattern, context_lines)
        except ValueError:
            return []
        if matches:
            results.append(
                {
                    "blueprint_id": entry["blueprint_id"],
                    "title": entry["title"],
                    "matches": matches,
                }
            )
    return results


def _extract_requirement_ids(nodes: list[dict]) -> list[dict]:
    """Recursively extract document IDs from a requirements tree."""
    results: list[dict] = []
    for node in nodes:
        doc_id = node.get("requirements_document_id")
        if doc_id:
            results.append(
                {
                    "document_id": doc_id,
                    "title": node.get("title", ""),
                    "document_type": node.get("document_type", ""),
                }
            )
        for child in node.get("children", []):
            results.extend(_extract_requirement_ids([child]))
    return results


def search_requirements(
    client: Any,
    pattern: str,
    context_lines: int = 2,
    document_type: str | None = None,
    max_items: int = 50,
) -> list[dict]:
    """Search requirement document content by regex pattern.

    Fetches the requirements tree, reads each document, and applies
    search_with_context on the markdown content.
    """
    tree_resp = client.list_requirements_tree()
    if not tree_resp.ok:
        return []

    tree_data = tree_resp.json()
    nodes = tree_data if isinstance(tree_data, list) else tree_data.get("children", [])
    entries = _extract_requirement_ids(nodes)

    if document_type:
        entries = [e for e in entries if e["document_type"] == document_type]

    if len(entries) > max_items:
        logger.warning(
            "search_requirements: truncating from %d to %d entries (max_items limit).",
            len(entries),
            max_items,
        )
        entries = entries[:max_items]
    elif len(entries) > 10:
        logger.warning(
            "search_requirements will fetch %d documents sequentially; "
            "this may take a while for large projects.",
            len(entries),
        )

    results: list[dict] = []
    for entry in entries:
        doc_resp = client.get_requirement(entry["document_id"])
        if not doc_resp.ok:
            continue
        content = doc_resp.json().get("content_markdown", "")
        try:
            matches = search_with_context(content, pattern, context_lines)
        except ValueError:
            return []
        if matches:
            results.append(
                {
                    "document_id": entry["document_id"],
                    "title": entry["title"],
                    "document_type": entry["document_type"],
                    "matches": matches,
                }
            )
    return results


def search_work_orders(
    client: Any,
    query: str,
) -> list[dict]:
    """Search work orders by case-insensitive substring match on title.

    Description is NOT available in the list response.
    """
    resp = client.list_work_orders_grouped()
    if not resp.ok:
        return []

    from api_client_8090 import SoftwareFactoryClient as _Cls

    grouped = _Cls.parse_grouped_work_orders(resp)
    flat = grouped.flatten()

    query_lower = query.lower()
    return [wo for wo in flat if query_lower in wo.get("title", "").lower()]


def _artifact_list_items(data: Any) -> list[dict]:
    """Normalize artifact list response shapes across API versions."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        items = data.get("items")
        if isinstance(items, list):
            return items
        results = data.get("results")
        if isinstance(results, list):
            return results
    return []


def search_artifacts(
    client: Any,
    pattern: str,
    context_lines: int = 2,
    max_items: int = 50,
) -> list[dict]:
    """Search artifact **text content** by regex pattern.

    Downloads each text-bearing artifact from S3 and runs ``re.search``
    against the bytes. Returns matching lines with surrounding context.

    WARNING: Downloads each artifact from S3 — expensive for large projects.

    For metadata search across the whole project (artifacts plus
    requirements, blueprints, work orders, and feedback), use
    :meth:`api_client_8090.SoftwareFactoryClient.knowledge_search`
    instead. ``knowledge_search`` is the typed facade over
    ``POST /common/knowledge-search`` (the indexed search the UI's
    search modal uses) — different semantics and a fraction of the
    cost.
    """
    logger.warning(
        "search_artifacts downloads every text artifact from S3; "
        "this may be slow and expensive for large projects."
    )

    artifacts: list[dict] = []
    page = 1
    while True:
        list_resp = client.list_artifacts(page=page, page_size=100)
        if not list_resp.ok:
            break
        data = list_resp.json()
        batch = _artifact_list_items(data)
        artifacts.extend(batch)
        if len(artifacts) >= max_items or len(batch) < 100:
            break
        page += 1

    if len(artifacts) > max_items:
        logger.warning(
            "search_artifacts: truncating from %d to %d artifacts (max_items limit).",
            len(artifacts),
            max_items,
        )
        artifacts = artifacts[:max_items]

    results: list[dict] = []
    for art in artifacts:
        if not art.get("supported_by_agent") and art.get("text_content") is None:
            continue

        dl_resp = client.download_artifact(art["id"])
        if not dl_resp.ok:
            continue
        try:
            matches = search_with_context(dl_resp.body, pattern, context_lines)
        except ValueError:
            return []
        if matches:
            results.append(
                {
                    "artifact_id": art["id"],
                    "name": art.get("name", ""),
                    "matches": matches,
                }
            )
    return results
