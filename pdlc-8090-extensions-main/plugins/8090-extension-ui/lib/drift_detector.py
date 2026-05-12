"""Drift detection between local PDLC docs and 8090 Software Factory.

Provides mapping resolution (local files → 8090 entity IDs), content drift
detection (local vs remote hash comparison), and plan rendering for the
pdlc-sync pipeline.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

from content_validator import (
    validate_blueprint,
    validate_overview,
    validate_requirement,
)
from sync_helpers import (
    SyncItem,
    SyncPlan,
    build_feature_maps,
    content_hash,
    fuzzy_match,
    load_hash_cache,
    load_mapping,
    normalize_content,
    prune_stale_mappings,
    save_hash_cache,
    save_mapping,
)
from sync_artifacts import artifact_folder_segments
from sync_inventory import LocalInventory

if TYPE_CHECKING:
    from api_client_8090 import SoftwareFactoryClient

logger = logging.getLogger(__name__)


def _is_overview_requirement_path(path: str) -> bool:
    return "product-overview/" in path or "/requirements/overview/" in path


def _artifact_items(data) -> list[dict]:
    """Normalize artifact list responses across API response shapes."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        items = data.get("items") or data.get("results") or []
        return items if isinstance(items, list) else []
    return []


def _artifact_folder_segments(path_str: str) -> list[str]:
    """Compatibility wrapper for existing tests/imports."""
    return artifact_folder_segments(path_str)


def _find_artifact_child_id(
    client: SoftwareFactoryClient,
    name: str,
    parent_folder_id: str | None,
    *,
    artifact_type: str | None = None,
) -> str | None:
    """Return an exact child artifact/folder id under a parent, if present."""
    resp = client.list_artifacts(
        name=name,
        parent_folder_id=parent_folder_id or "null",
        page=1,
        page_size=100,
    )
    if not resp.ok:
        return None
    for item in _artifact_items(resp.json()):
        if item.get("name") != name:
            continue
        if artifact_type and item.get("artifact_type") != artifact_type:
            continue
        return item.get("id")
    return None


def _resolve_existing_artifact(
    client: SoftwareFactoryClient,
    local_path: str,
) -> tuple[str, list[str]] | None:
    """Resolve a local artifact path to an existing 8090 artifact id."""
    root_id = _find_artifact_child_id(
        client,
        "PDLC References",
        None,
        artifact_type="folder",
    )
    if not root_id:
        return None

    parent_id = root_id
    segments = _artifact_folder_segments(local_path)
    for segment in segments:
        next_parent = _find_artifact_child_id(
            client,
            segment,
            parent_id,
            artifact_type="folder",
        )
        if not next_parent:
            return None
        parent_id = next_parent

    artifact_id = _find_artifact_child_id(
        client,
        Path(local_path).name,
        parent_id,
        artifact_type="file",
    )
    if not artifact_id:
        return None
    return artifact_id, segments


def resolve_mappings(
    inv: LocalInventory,
    client: SoftwareFactoryClient,
    mapping_path: Path,
    project_id: str,
) -> tuple[dict, dict, dict, dict, dict]:
    """Resolve local files to 8090 entity IDs via fuzzy title matching.

    Returns (mappings, overview_map, feature_req_map, blueprint_map,
    sysdiag_map). Callers that don't need every map can unpack and
    discard with ``_``.
    """
    mappings = load_mapping(mapping_path)

    resp = client.list_requirements_tree()
    if not resp.ok:
        raise RuntimeError(f"Failed to fetch requirements tree: HTTP {resp.status}")
    tree = resp.json()
    resp2 = client.list_blueprints()
    if not resp2.ok:
        raise RuntimeError(f"Failed to fetch blueprints: HTTP {resp2.status}")
    bps = resp2.json()

    overview_map, feature_req_map, blueprint_map, _feat_to_bp = build_feature_maps(
        tree, bps
    )

    sysdiag_map: dict[str, dict] = {}
    for sd in bps.get("system_diagrams", []):
        sysdiag_map[sd["title"].lower()] = {
            "blueprint_id": sd.get("blueprint_document_id")
            or sd.get("blueprint_id", ""),
            "title": sd["title"],
        }

    all_files = (
        [(f, "overview") for f in inv.overview_docs]
        + [(f, "project_req") for f in inv.project_feature_reqs]
        + [(f, "project_bp") for f in inv.project_feature_bps]
        + [(f, "sys_diagram") for f in inv.project_sys_diagrams]
        + [(f, "plugin_req") for f in inv.plugin_reqs]
        + [(f, "plugin_bp") for f in inv.plugin_bps]
    )

    for fpath, category in all_files:
        key = str(fpath)
        if key in mappings:
            continue

        slug = fpath.stem

        # Pass local_path so fuzzy_match's hierarchy tiebreak fires when
        # multiple titles score within 0.05 of each other. Most useful
        # for blueprints (parent/child collisions like "Loan Application"
        # vs "Application Form") but harmless for the other categories.
        if category == "overview":
            matched = fuzzy_match(slug, overview_map, local_path=key)
            if matched:
                info = overview_map[matched]
                mappings[key] = {
                    "type": "requirement",
                    "title": info["title"],
                    "doc_id": info["doc_id"],
                }

        elif category == "sys_diagram":
            matched = fuzzy_match(slug, sysdiag_map, local_path=key)
            if matched:
                info = sysdiag_map[matched]
                mappings[key] = {
                    "type": "system_diagram",
                    "title": info["title"],
                    "blueprint_id": info["blueprint_id"],
                }

        elif category in ("project_req", "plugin_req"):
            matched = fuzzy_match(slug, feature_req_map, local_path=key)
            if matched:
                info = feature_req_map[matched]
                mappings[key] = {
                    "type": "requirement",
                    "title": info["title"],
                    "doc_id": info["doc_id"],
                    "feature_id": info["feature_id"],
                }

        elif category in ("project_bp", "plugin_bp"):
            matched = fuzzy_match(slug, blueprint_map, local_path=key)
            if matched:
                info = blueprint_map[matched]
                mappings[key] = {
                    "type": "blueprint",
                    "title": info["title"],
                    "blueprint_id": info["blueprint_document_id"],
                    "feature_id": info.get("feature_id", ""),
                }

    for fpath in inv.plugin_refs:
        key = str(fpath)
        if key in mappings:
            continue
        resolved = _resolve_existing_artifact(client, key)
        if resolved:
            artifact_id, segments = resolved
            mappings[key] = {
                "type": "artifact",
                "title": fpath.name,
                "artifact_id": artifact_id,
                "folder_segments": segments,
            }

    prune_stale_mappings(mappings)
    save_mapping(mapping_path, mappings, project_id)
    return mappings, overview_map, feature_req_map, blueprint_map, sysdiag_map


def _infer_docs_root(inv: LocalInventory) -> Path:
    """Find the common ancestor of all inventory paths.

    Falls back to ``Path("docs/pdlc")`` when the inferred ancestor is
    suspiciously shallow (no ``pdlc``/``docs`` segment AND fewer than
    4 path components). This guards against pathological cases like
    a single inventory file under ``/Users/me/...`` collapsing the
    common ancestor up to ``/Users``, which would produce a warning
    storm in :func:`detect_drift`.
    """
    all_paths: list[Path] = []
    for attr in (
        "overview_docs",
        "project_feature_reqs",
        "project_feature_bps",
        "project_sys_diagrams",
        "plugin_reqs",
        "plugin_bps",
    ):
        all_paths.extend(getattr(inv, attr, []))
    if not all_paths:
        return Path("docs/pdlc")
    resolved = [Path(p).resolve() for p in all_paths]
    common = resolved[0].parent
    for p in resolved[1:]:
        while not p.is_relative_to(common):
            common = common.parent

    parts = {seg.lower() for seg in common.parts}
    has_marker = bool(parts & {"pdlc", "docs"})
    if not has_marker and len(common.parts) < 4:
        logger.warning(
            "Inferred docs_root %s is suspiciously shallow; falling back to docs/pdlc",
            common,
        )
        return Path("docs/pdlc")
    return common


def detect_drift(
    inv: LocalInventory,
    mappings: dict,
    client: SoftwareFactoryClient,
    *,
    docs_root: Path | None = None,
    use_cache: bool = True,
    force_push: bool = False,
) -> SyncPlan:
    """Compare local docs against 8090 remote content to detect drift."""
    hash_cache = load_hash_cache() if use_cache else {}
    updated_cache: dict = dict(hash_cache)
    plan = SyncPlan(
        project_id=client.project_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )

    all_mapped = (
        [(f, "requirement") for f in inv.overview_docs]
        + [(f, "requirement") for f in inv.project_feature_reqs]
        + [(f, "blueprint") for f in inv.project_feature_bps]
        + [(f, "system_diagram") for f in inv.project_sys_diagrams]
        + [(f, "requirement") for f in inv.plugin_reqs]
        + [(f, "blueprint") for f in inv.plugin_bps]
    )

    if docs_root is None:
        docs_root = _infer_docs_root(inv)
    collated_parents = {}
    for p, _ in all_mapped:
        stem = Path(p).stem
        try:
            parent_dir = Path(p).relative_to(docs_root).parent
        except ValueError:
            parent_dir = Path(p).parent
            logger.warning("File %s is outside docs_root %s", p, docs_root)
        child_dir = docs_root / parent_dir / stem
        if child_dir.is_dir() and list(child_dir.glob("*.md")):
            collated_parents[str(p)] = child_dir

    checked = 0
    for fpath, default_type in all_mapped:
        key = str(fpath)
        mapping = mappings.get(key)
        if not mapping:
            continue

        local_content = fpath.read_text()
        local_h = content_hash(local_content)
        entity_type = mapping.get("type", default_type)
        remote_id = (
            mapping.get("doc_id")
            or mapping.get("blueprint_id")
            or mapping.get("bp_id", "")
        )
        title = mapping.get("title", fpath.stem)

        cached = hash_cache.get(key)
        if (
            use_cache
            and cached
            and cached.get("local_hash") == local_h
            and cached.get("status") == "in_sync"
        ):
            plan.in_sync.append(
                SyncItem(
                    local_path=key,
                    entity_type=entity_type,
                    title=title,
                    remote_id=remote_id,
                    status="in_sync",
                    local_hash=local_h,
                )
            )
            continue

        try:
            if entity_type == "requirement":
                resp = client.get_requirement(remote_id)
                remote_md = resp.json().get("content_markdown", "") if resp.ok else ""
            else:
                resp = client.get_blueprint(remote_id)
                data = resp.json() if resp.ok else {}
                remote_md = data.get("markdown_text", "") or data.get(
                    "content_markdown", ""
                )

            if not resp.ok:
                if resp.status == 405 and force_push:
                    local_lines = len(normalize_content(local_content).splitlines())
                    item = SyncItem(
                        local_path=key,
                        entity_type=entity_type,
                        title=title,
                        remote_id=remote_id,
                        status="local_drift",
                        local_lines=local_lines,
                        local_hash=local_h,
                        feature_id=mapping.get("feature_id", ""),
                        extra={"force_push_reason": "GET returned 405"},
                    )
                    plan.drifted.append(item)
                    continue
                plan.errors.append(
                    {"path": key, "error": f"HTTP {resp.status}", "title": title}
                )
                continue
        except Exception as e:
            plan.errors.append({"path": key, "error": str(e)[:200], "title": title})
            continue

        remote_h = content_hash(remote_md)
        local_lines = len(normalize_content(local_content).splitlines())
        remote_lines = len(normalize_content(remote_md).splitlines())

        item = SyncItem(
            local_path=key,
            entity_type=entity_type,
            title=title,
            remote_id=remote_id,
            local_lines=local_lines,
            remote_lines=remote_lines,
            local_hash=local_h,
            remote_hash=remote_h,
            feature_id=mapping.get("feature_id", ""),
        )

        if local_h == remote_h:
            item.status = "in_sync"
            plan.in_sync.append(item)
            updated_cache[key] = {
                "local_hash": local_h,
                "remote_hash": remote_h,
                "status": "in_sync",
                "last_synced": datetime.now(timezone.utc).isoformat(),
            }
        else:
            item.status = "local_drift"
            plan.drifted.append(item)

        checked += 1
        if checked % 20 == 0:
            print(f"  ...checked {checked} items", file=sys.stderr)

    # Identify unmapped requirement/blueprint files as new feature candidates
    req_mapped_keys = {str(f) for f in inv.overview_docs}
    req_mapped_keys |= {str(f) for f in inv.project_feature_reqs}
    req_mapped_keys |= {str(f) for f in inv.plugin_reqs}
    bp_mapped_keys = {str(f) for f in inv.project_feature_bps}
    bp_mapped_keys |= {str(f) for f in inv.plugin_bps}
    all_req_bp = req_mapped_keys | bp_mapped_keys

    seen_slugs: set[str] = set()
    mapped_slugs = {Path(key).stem for key in mappings}
    for key in sorted(all_req_bp):
        if key in mappings:
            continue
        fpath = Path(key)
        slug = fpath.stem
        if slug in mapped_slugs:
            continue
        if slug in seen_slugs:
            continue
        seen_slugs.add(slug)
        title = slug.replace("-", " ").title()
        req_path = None
        bp_path = None
        if key in req_mapped_keys:
            req_path = key
            bp_candidate = key.replace("/requirements/", "/blueprints/")
            if Path(bp_candidate).exists():
                bp_path = bp_candidate
        else:
            bp_path = key
            req_candidate = key.replace("/blueprints/", "/requirements/")
            if Path(req_candidate).exists():
                req_path = req_candidate
        plan.new_features.append(
            {
                "slug": slug,
                "title": title,
                "req_path": req_path,
                "bp_path": bp_path,
            }
        )

    plan.artifacts = [
        str(f)
        for f in inv.plugin_refs
        if mappings.get(str(f), {}).get("type") != "artifact"
    ]
    plan.adrs = [
        str(f) for f in inv.project_adrs if mappings.get(str(f), {}).get("type") != "adr"
    ]
    plan.unmapped = [str(f) for f in inv.unmapped]

    save_hash_cache(updated_cache)
    return plan


def print_plan(plan: SyncPlan, as_json: bool = False) -> None:
    """Render the sync plan as a formatted table or JSON."""
    if as_json:
        print(
            json.dumps(
                {
                    "project_id": plan.project_id,
                    "timestamp": plan.timestamp,
                    "drifted": [vars(d) for d in plan.drifted],
                    "in_sync_count": len(plan.in_sync),
                    "new_features": plan.new_features,
                    "artifacts": plan.artifacts,
                    "adrs": plan.adrs,
                    "unmapped": plan.unmapped,
                    "errors": plan.errors,
                },
                indent=2,
            )
        )
        return

    drift_reqs = [d for d in plan.drifted if d.entity_type == "requirement"]
    drift_bps = [
        d for d in plan.drifted if d.entity_type in ("blueprint", "system_diagram")
    ]

    print(f"\n{'=' * 52}")
    print("  PDLC SYNC PLAN")
    print(f"  Project: {plan.project_id}")
    print(f"  Time:    {plan.timestamp}")
    print(f"{'=' * 52}")
    print(f"  Requirements to update:    {len(drift_reqs):>3}")
    print(f"  Blueprints to update:      {len(drift_bps):>3}")
    print(f"  New features to create:    {len(plan.new_features):>3}")
    print(f"  Artifacts to upload:       {len(plan.artifacts):>3}")
    print(f"  ADRs to upload:            {len(plan.adrs):>3}")
    print(f"  Already in sync:           {len(plan.in_sync):>3}")
    total = (
        len(plan.drifted)
        + len(plan.new_features) * 3
        + len(plan.artifacts)
        + len(plan.adrs)
    )
    print(f"  {'─' * 40}")
    print(f"  Total API writes:          {total:>3}")

    if plan.drifted:
        print("\n  --- Drifted Items ---")
        for d in plan.drifted:
            delta = d.local_lines - d.remote_lines
            sign = "+" if delta > 0 else ""
            print(f"  [{d.entity_type[:3].upper()}] {d.title} ({sign}{delta} lines)")

        items_with_warnings: list[tuple[SyncItem, str]] = []
        for d in plan.drifted:
            try:
                local_md = Path(d.local_path).read_text()
            except Exception:
                continue
            if d.entity_type == "requirement":
                if _is_overview_requirement_path(d.local_path):
                    vr = validate_overview(local_md)
                else:
                    vr = validate_requirement(local_md)
            elif d.entity_type in ("blueprint", "system_diagram"):
                vr = validate_blueprint(local_md)
            else:
                continue
            if vr.has_warnings:
                items_with_warnings.append((d, vr.summary()))

        if items_with_warnings:
            print("\n  --- Validation Warnings (would block with --validate) ---")
            for d, summary in items_with_warnings:
                tag = d.entity_type[:3].upper()
                print(f"  [{tag}] {d.title}: {summary}")
            print(
                f"  Items that would fail validation: "
                f"{len(items_with_warnings)} of {len(plan.drifted)}"
            )

    if plan.new_features:
        print("\n  --- New Features ---")
        for nf in plan.new_features:
            print(f"  [NEW] {nf['title']}")

    if plan.errors:
        print(f"\n  --- Errors ({len(plan.errors)}) ---")
        for e in plan.errors:
            print(f"  [ERR] {e['title']}: {e['error']}")

    if plan.unmapped:
        print(f"\n  --- Unmapped ({len(plan.unmapped)}) ---")
        for u in plan.unmapped:
            print(f"  [???] {u}")
    print()
