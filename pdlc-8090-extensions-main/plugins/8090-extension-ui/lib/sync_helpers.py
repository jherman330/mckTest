"""Content normalization, hashing, mapping persistence, and fuzzy matching for PDLC sync.

Extracted from pdlc-sync.py to provide reusable helpers for sync operations,
health checks, and drift detection without pulling in API dependencies.
"""

from __future__ import annotations

import difflib
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

_MAX_BLUEPRINT_TREE_DEPTH = 32


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class SyncItem:
    local_path: str
    entity_type: str  # requirement | blueprint | system_diagram
    title: str
    remote_id: str  # doc_id or blueprint_id
    status: str = "pending"  # in_sync | local_drift | new | artifact | adr
    local_lines: int = 0
    remote_lines: int = 0
    local_hash: str = ""
    remote_hash: str = ""
    feature_id: str = ""
    extra: dict = field(default_factory=dict)


@dataclass
class SyncPlan:
    project_id: str
    timestamp: str
    drifted: list[SyncItem] = field(default_factory=list)
    in_sync: list[SyncItem] = field(default_factory=list)
    new_features: list[dict] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)
    adrs: list[str] = field(default_factory=list)
    unmapped: list[str] = field(default_factory=list)
    errors: list[dict] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Content normalization
# ---------------------------------------------------------------------------


def normalize_content(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\r\n", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def content_hash(text: str) -> str:
    from hashing import content_fingerprint

    return content_fingerprint(normalize_content(text), truncate=True)


# ---------------------------------------------------------------------------
# Hash cache
# ---------------------------------------------------------------------------


def load_hash_cache(
    hash_cache_file: Path = Path(".agents/work/.sync-hashes.json"),
) -> dict:
    if not hash_cache_file.exists():
        return {}
    try:
        data = json.loads(hash_cache_file.read_text())
        return data.get("hashes", {})
    except (json.JSONDecodeError, KeyError):
        return {}


def save_hash_cache(
    hashes: dict,
    work_dir: Path = Path(".agents/work"),
    hash_cache_file: Path = Path(".agents/work/.sync-hashes.json"),
) -> None:
    work_dir.mkdir(parents=True, exist_ok=True)
    tmp = hash_cache_file.with_suffix(".tmp")
    try:
        tmp.write_text(
            json.dumps(
                {
                    "version": 1,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "hashes": hashes,
                },
                indent=2,
            )
        )
        tmp.replace(hash_cache_file)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


# ---------------------------------------------------------------------------
# Mapping persistence
# ---------------------------------------------------------------------------


def load_mapping(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text())
        return data.get("mappings", {})
    except (json.JSONDecodeError, KeyError):
        return {}


def save_mapping(path: Path, mappings: dict, project_id: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    try:
        tmp.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": project_id,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "mappings": mappings,
                },
                indent=2,
            )
        )
        tmp.replace(path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def prune_stale_mappings(mappings: dict) -> list[str]:
    """Remove mapping entries whose local files no longer exist. Returns pruned keys."""
    stale = [k for k in mappings if not Path(k).exists()]
    for k in stale:
        del mappings[k]
    if stale:
        print(
            f"  Pruned {len(stale)} stale mapping(s): "
            + ", ".join(Path(k).name for k in stale[:5])
            + ("..." if len(stale) > 5 else ""),
            file=sys.stderr,
        )
    return stale


# ---------------------------------------------------------------------------
# Fuzzy matching
# ---------------------------------------------------------------------------


def _walk_blueprint_nodes(
    nodes: list[dict],
    accumulator: dict[str, dict],
    _depth: int = 0,
) -> None:
    """Recursively index blueprint nodes into *accumulator* keyed by lowercase title.

    Bails out at ``_MAX_BLUEPRINT_TREE_DEPTH`` to defensively guard
    against pathological nesting or cycles in the API response — the
    8090 tree shape is a contract we don't fully control.

    The depth check fires per-node (not per-call) so each truncated
    branch logs its own boundary node id+title. This makes a real cycle
    distinguishable from a single deep chain in the logs.

    At the boundary we still index the node (if it has the required
    fields) and only skip its children. Dropping a real, valid blueprint
    just because it sits at the depth limit would cause silent data loss
    with no recovery short of bumping the constant — losing recursion is
    the correct bound, losing the node is not.
    """
    for node in nodes:
        title = node.get("title", "")
        bp_doc_id = node.get("blueprint_document_id", "")
        if title and bp_doc_id:
            accumulator[title.lower()] = {
                "blueprint_document_id": bp_doc_id,
                "title": title,
                "feature_id": node.get("feature_id", ""),
                "node_id": node.get("id", ""),
            }
        if _depth >= _MAX_BLUEPRINT_TREE_DEPTH:
            logger.warning(
                "Blueprint tree depth exceeded %d at node id=%r title=%r; "
                "node indexed, truncating recursion into children",
                _MAX_BLUEPRINT_TREE_DEPTH,
                node.get("id", "<unknown>"),
                node.get("title", "<unknown>"),
            )
            continue
        _walk_blueprint_nodes(node.get("children", []), accumulator, _depth + 1)


def build_feature_maps(
    tree_data: dict, bp_data: dict
) -> tuple[dict[str, dict], dict[str, dict], dict[str, dict], dict[str, str]]:
    """Build overview, feature-requirement, and blueprint maps from API responses.

    Args:
        tree_data: JSON from ``list_requirements_tree()``.
        bp_data: JSON from ``list_blueprints()``. Expected top-level keys
            (v0.31.0+): ``foundation_blueprints``, ``feature_blueprints``,
            ``system_diagram_blueprints``.

    Returns:
        ``(overview_map, feature_req_map, blueprint_map, feature_id_to_bp)``
        where ``blueprint_map`` is keyed by lowercased title with
        ``blueprint_document_id`` values, and ``feature_id_to_bp`` maps
        feature IDs to ``blueprint_document_id`` for backward compat.
    """
    overview_map: dict[str, dict] = {}
    for ov in tree_data.get("overview_documents", []):
        overview_map[ov["title"].lower()] = {
            "doc_id": ov["requirements_document_id"],
            "node_id": ov["id"],
            "title": ov["title"],
        }

    feature_req_map: dict[str, dict] = {}
    for f in tree_data.get("feature_requirements", []):
        feature_req_map[f["title"].lower()] = {
            "doc_id": f["requirements_document_id"],
            "feature_id": f["id"],
            "title": f["title"],
        }

    blueprint_map: dict[str, dict] = {}
    for key in (
        "foundation_blueprints",
        "feature_blueprints",
        "system_diagram_blueprints",
    ):
        _walk_blueprint_nodes(bp_data.get(key, []), blueprint_map)

    # Legacy compat: also try features_tree if the new keys are empty
    if not blueprint_map:
        for f in bp_data.get("features_tree", []):
            fid = f.get("feature_id", "")
            bp_doc_id = f.get("blueprint_document_id") or f.get("blueprint_id", "")
            title = f.get("title", "")
            if title and bp_doc_id:
                blueprint_map[title.lower()] = {
                    "blueprint_document_id": bp_doc_id,
                    "title": title,
                    "feature_id": fid,
                    "node_id": f.get("id", ""),
                }
            for c in f.get("children", []):
                ct = c.get("title", "")
                cbd = c.get("blueprint_document_id") or c.get("blueprint_id", "")
                if ct and cbd:
                    blueprint_map[ct.lower()] = {
                        "blueprint_document_id": cbd,
                        "title": ct,
                        "feature_id": c.get("feature_id", ""),
                        "node_id": c.get("id", ""),
                    }

    feature_id_to_bp: dict[str, str] = {}
    for info in blueprint_map.values():
        fid = info.get("feature_id")
        if fid:
            feature_id_to_bp[fid] = info["blueprint_document_id"]

    return overview_map, feature_req_map, blueprint_map, feature_id_to_bp


# Acronyms and compound terms that get split differently between
# filename slugs (hyphen-separated) and 8090 titles (space-separated).
# E.g. a local file "cicd-pipeline.md" needs to match a remote title
# "CI CD Pipeline", while "api-gateway.md" must match "API Gateway".
# The space-separated letter forms ("a p i") handle cases where the
# title tokenizer splits acronyms into individual characters.
SLUG_ALIASES: dict[str, str] = {
    "cicd": "ci cd",
    "ci cd": "cicd",
    "llm": "l l m",
    "l l m": "llm",
    "api": "a p i",
    "a p i": "api",
    "ui": "u i",
    "u i": "ui",
}


def _expand_slug(slug_norm: str) -> list[str]:
    """Return slug plus any alias variants for improved matching.

    Substitutions are applied at word boundaries only — naive substring
    replace would let ``"api"`` rewrite ``"rapid"`` into ``"r a p i d"``,
    producing nonsense variants that can occasionally collide with
    candidate titles and cause false-positive matches. After
    ``slug.replace("-", " ").lower()`` the slug is whitespace-tokenized,
    so we use ``\\b`` against the lowercased form, which correctly
    treats start-of-string, end-of-string, and spaces as boundaries.
    """
    variants = [slug_norm]
    for pattern, replacement in SLUG_ALIASES.items():
        if re.search(rf"\b{re.escape(pattern)}\b", slug_norm):
            expanded = re.sub(rf"\b{re.escape(pattern)}\b", replacement, slug_norm)
            if expanded not in variants:
                variants.append(expanded)
    return variants


def _score_candidate(slug_norm: str, slug_words: set[str], key: str) -> float:
    """Score a single candidate key against a normalized slug."""
    seq_score = difflib.SequenceMatcher(None, slug_norm, key).ratio()
    title_words = key.split()
    matched_words = 0
    for sw in slug_words:
        if any(tw == sw or tw.startswith(sw) for tw in title_words):
            matched_words += 1
    containment = matched_words / len(slug_words) if slug_words else 0.0
    prefix = 0.9 if key.startswith(slug_norm) else 0.0
    if slug_norm != key and not prefix and containment < 0.67:
        seq_score = 0.0
    return max(seq_score, containment, prefix)


def fuzzy_match(
    slug: str,
    candidates: dict[str, dict],
    threshold: float = 0.65,
    local_path: str | None = None,
) -> str | None:
    """Match a filename slug against 8090 titles.

    Args:
        slug: Filename stem (hyphens replaced with spaces for comparison).
        candidates: Dict keyed by lowercased titles.
        threshold: Minimum score to accept a match.
        local_path: Optional local file path. When provided, used to
            break ties by preferring candidates whose hierarchy matches
            the local directory structure.

    Returns:
        Matched title key or ``None``.
    """
    slug_base = slug.replace("-", " ").lower()
    slug_variants = _expand_slug(slug_base)

    best_score = 0.0
    best_key = None
    # Track near-ties for hierarchy-based tiebreaking
    top_matches: list[tuple[float, str]] = []

    for key in candidates:
        score = 0.0
        for variant in slug_variants:
            variant_words = set(variant.split())
            s = _score_candidate(variant, variant_words, key)
            score = max(score, s)
        if score >= threshold:
            top_matches.append((score, key))
        if score > best_score:
            best_score = score
            best_key = key

    if best_score < threshold or best_key is None:
        return None

    if local_path and len(top_matches) > 1:
        near_ties = [(s, k) for s, k in top_matches if s >= best_score - 0.05]
        if len(near_ties) > 1:
            path_parts = set(Path(local_path).parts)
            for _s, k in sorted(near_ties, key=lambda x: -x[0]):
                title_words = set(k.split())
                if title_words & path_parts:
                    return k

    return best_key
