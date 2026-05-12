"""Execution engine for pushing PDLC sync plans to 8090 Software Factory.

Decomposes the monolithic execute_plan into focused sub-operations:
push drifted items, create new features/diagrams, and upload artifacts.
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

from state_tracker import DEFAULT_WORK_DIR as WORK_DIR
from sync_helpers import (
    SyncPlan,
    build_feature_maps,
    content_hash,
    load_hash_cache,
    save_hash_cache,
    save_mapping,
)
from sync_artifacts import artifact_folder_segments
from sync_inventory import LocalInventory

if TYPE_CHECKING:
    from api_client_8090 import SoftwareFactoryClient
    from artifact_writer import ArtifactWriter

FAILURE_RATE_THRESHOLD = 0.34


class SyncExecutionError(Exception):
    """Raised when sync execution encounters a fatal error."""


def _push_drifted_items(
    plan: SyncPlan,
    writer: ArtifactWriter,
    results: dict,
    *,
    dry_run: bool = False,
    failure_rate_threshold: float = FAILURE_RATE_THRESHOLD,
) -> tuple[int, int, int]:
    """Push locally-drifted items to 8090.

    Returns (total_writes, total_fails, validation_fails).
    """
    total_writes = 0
    total_fails = 0
    validation_fails = 0

    plan.drifted.sort(key=lambda item: item.local_path.count("/"))

    print("\n=== PUSHING DRIFTED ITEMS ===")
    try:
        import pycrdt  # noqa: F401
    except ImportError:
        print(
            "  NOTE: pycrdt not installed — editor sync unavailable. "
            "Content is saved via API but may need a page refresh in "
            "8090 to appear in the collaborative editor.",
            file=sys.stderr,
        )

    for i, item in enumerate(plan.drifted, 1):
        local_md = Path(item.local_path).read_text(encoding="utf-8")
        if dry_run:
            print(f"  DRY [{i}/{len(plan.drifted)}] {item.title} ({item.entity_type})")
            results["skipped"].append({"title": item.title, "type": item.entity_type})
            continue

        total_writes += 1

        try:
            is_overview = _is_overview_requirement_path(item.local_path)
            if item.entity_type == "requirement":
                result = writer.save(
                    "requirement",
                    item.remote_id,
                    local_md,
                    validation_type="overview" if is_overview else None,
                )
            else:
                result = writer.save("blueprint", item.remote_id, local_md)

            if result.success:
                print(f"  OK  [{i}/{len(plan.drifted)}] {item.title}")
                results["success"].append(
                    {
                        "title": item.title,
                        "type": item.entity_type,
                        "id": item.remote_id,
                    }
                )
            else:
                is_validation = result.detail.startswith("Validation blocked")
                if is_validation:
                    validation_fails += 1
                else:
                    total_fails += 1
                print(
                    f"  FAIL [{i}/{len(plan.drifted)}] {item.title}: {result.detail[:100]}"
                )
                results["failed"].append(
                    {
                        "title": item.title,
                        "type": item.entity_type,
                        "error": result.detail[:200],
                    }
                )
        except Exception as e:
            total_fails += 1
            print(f"  FAIL [{i}/{len(plan.drifted)}] {item.title}: {e}")
            results["failed"].append(
                {
                    "title": item.title,
                    "type": item.entity_type,
                    "error": str(e)[:200],
                }
            )

        if total_writes >= 3 and total_fails / total_writes >= failure_rate_threshold:
            print(
                f"\n  HALT: {total_fails}/{total_writes} API failures "
                f"({total_fails / total_writes:.0%}) exceeds threshold."
            )
            break

    if validation_fails > 0:
        print(
            f"\n  NOTE: {validation_fails} items skipped due to validation "
            f"(use --no-validate to override)"
        )

    return total_writes, total_fails, validation_fails


def _is_overview_requirement_path(path: str) -> bool:
    return "product-overview/" in path or "/requirements/overview/" in path


def _create_new_features(
    plan: SyncPlan,
    client: SoftwareFactoryClient,
    writer: ArtifactWriter,
    mappings: dict,
    results: dict,
    *,
    dry_run: bool = False,
) -> int:
    """Create new features in 8090 and push their requirement/blueprint content.

    Returns total failure count.
    """
    total_fails = 0

    plan.new_features.sort(key=lambda f: f.get("path", "").count("/"))

    print("\n=== CREATING NEW FEATURES ===")
    if dry_run:
        for nf in plan.new_features:
            print(f"  DRY [NEW] {nf['title']}")
        return 0

    for i, nf in enumerate(plan.new_features, 1):
        try:
            resp = client.create_feature(title=nf["title"], parent_id=None)
            if not resp.ok:
                total_fails += 1
                print(f"  FAIL [{i}] Create {nf['title']}: HTTP {resp.status}")
                results["failed"].append(
                    {
                        "title": nf["title"],
                        "type": "feature_create",
                        "error": f"HTTP {resp.status}",
                    }
                )
                continue
            print(f"  OK  [{i}] Created: {nf['title']}")
            results["success"].append({"title": nf["title"], "type": "feature_create"})
        except Exception as e:
            total_fails += 1
            print(f"  FAIL [{i}] {nf['title']}: {e}")
            results["failed"].append(
                {
                    "title": nf["title"],
                    "type": "feature_create",
                    "error": str(e)[:200],
                }
            )

    # Re-fetch tree to get new doc_ids / bp_ids
    resp_tree = client.list_requirements_tree()
    if not resp_tree.ok:
        raise SyncExecutionError(
            f"Failed to fetch requirements tree: HTTP {resp_tree.status}"
        )
    resp_bps = client.list_blueprints()
    if not resp_bps.ok:
        raise SyncExecutionError(f"Failed to fetch blueprints: HTTP {resp_bps.status}")
    tree = resp_tree.json()
    bps_data = resp_bps.json()

    _, req_by_title, _bp_map, feat_to_bp = build_feature_maps(tree, bps_data)

    print("\n=== PUSHING NEW FEATURE CONTENT ===")
    for nf in plan.new_features:
        lookup = req_by_title.get(nf["title"].lower())
        if not lookup:
            print(f"  SKIP {nf['title']}: not found in tree after create")
            continue

        doc_id = lookup["doc_id"]
        fid = lookup["feature_id"]
        bp_id = feat_to_bp.get(fid)

        if nf.get("req_path"):
            try:
                md = Path(nf["req_path"]).read_text(encoding="utf-8")
                result = writer.save("requirement", doc_id, md)
                if result.success:
                    print(f"  OK  {nf['title']} requirement")
                    results["success"].append(
                        {
                            "title": nf["title"],
                            "type": "new_requirement",
                            "id": doc_id,
                        }
                    )
                    mappings[nf["req_path"]] = {
                        "type": "requirement",
                        "title": nf["title"],
                        "doc_id": doc_id,
                        "feature_id": fid,
                    }
                else:
                    total_fails += 1
                    print(f"  FAIL {nf['title']} req: {result.detail[:100]}")
                    results["failed"].append(
                        {
                            "title": nf["title"],
                            "type": "new_requirement",
                            "error": result.detail[:200],
                        }
                    )
            except Exception as e:
                total_fails += 1
                print(f"  FAIL {nf['title']} req: {e}")

        if bp_id and nf.get("bp_path"):
            try:
                md = Path(nf["bp_path"]).read_text(encoding="utf-8")
                result = writer.save("blueprint", bp_id, md)
                if result.success:
                    print(f"  OK  {nf['title']} blueprint")
                    results["success"].append(
                        {
                            "title": nf["title"],
                            "type": "new_blueprint",
                            "id": bp_id,
                        }
                    )
                    mappings[nf["bp_path"]] = {
                        "type": "blueprint",
                        "title": nf["title"],
                        "blueprint_id": bp_id,
                        "feature_id": fid,
                    }
                else:
                    total_fails += 1
                    print(f"  FAIL {nf['title']} bp: {result.detail[:100]}")
            except Exception as e:
                total_fails += 1
                print(f"  FAIL {nf['title']} bp: {e}")

    return total_fails


def _create_system_diagrams(
    inv: LocalInventory,
    mappings: dict,
    client: SoftwareFactoryClient,
    writer: ArtifactWriter,
    results: dict,
    *,
    dry_run: bool = False,
) -> int:
    """Create system diagrams in 8090 for unmapped local files.

    Returns total failure count.
    """
    total_fails = 0
    unmapped_diagrams = [f for f in inv.project_sys_diagrams if str(f) not in mappings]
    if not unmapped_diagrams:
        return 0

    print(f"\n=== CREATING SYSTEM DIAGRAMS ({len(unmapped_diagrams)}) ===")
    for i, fpath in enumerate(unmapped_diagrams, 1):
        title = fpath.stem.replace("-", " ").title()
        md = fpath.read_text(encoding="utf-8")
        if dry_run:
            print(f"  DRY [{i}] {title}")
            results["skipped"].append({"title": title, "type": "system_diagram"})
            continue
        try:
            skeleton = None
            for line in md.splitlines():
                if line.strip().startswith("```mermaid"):
                    skeleton = ""
                    continue
                if line.strip() == "```" and skeleton is not None:
                    break
                if skeleton is not None:
                    skeleton += line + "\n"
            if not skeleton:
                skeleton = f"graph TD\n  A[{title}]"
            resp = client.create_system_diagram(
                title=title,
                diagram_skeleton=skeleton,
            )
            if resp.ok:
                new_id = resp.json().get("blueprint_id", "")
                mappings[str(fpath)] = {
                    "type": "system_diagram",
                    "title": title,
                    "blueprint_id": new_id,
                }
                bp_result = writer.save("blueprint", new_id, md)
                status = "OK" if bp_result.success else "PARTIAL"
                print(f"  {status}  [{i}] {title}")
                results["success"].append(
                    {
                        "title": title,
                        "type": "system_diagram",
                        "id": new_id,
                    }
                )
            else:
                total_fails += 1
                print(f"  FAIL [{i}] {title}: HTTP {resp.status}")
                results["failed"].append(
                    {
                        "title": title,
                        "type": "system_diagram",
                        "error": f"HTTP {resp.status}",
                    }
                )
        except Exception as e:
            total_fails += 1
            print(f"  FAIL [{i}] {title}: {e}")
            results["failed"].append(
                {
                    "title": title,
                    "type": "system_diagram",
                    "error": str(e)[:200],
                }
            )

    return total_fails


def _artifact_items(data) -> list[dict]:
    """Normalize artifact list responses across API response shapes."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        items = data.get("items") or data.get("results") or []
        return items if isinstance(items, list) else []
    return []


def _created_artifact_id(data) -> str | None:
    """Extract an artifact/folder id from create responses."""
    if not isinstance(data, dict):
        return None
    artifact = data.get("artifact")
    if isinstance(artifact, dict) and artifact.get("id"):
        return artifact["id"]
    return data.get("id") or data.get("artifact_id")


def _find_folder_id(
    client: SoftwareFactoryClient,
    name: str,
    parent_folder_id: str | None,
) -> str | None:
    """Return the exact child folder id under a parent, if it exists."""
    resp = client.list_artifacts(
        name=name,
        parent_folder_id=parent_folder_id or "null",
        page=1,
        page_size=100,
    )
    if not resp.ok:
        return None
    for item in _artifact_items(resp.json()):
        if item.get("name") == name and item.get("artifact_type") == "folder":
            return item.get("id")
    return None


def _ensure_folder(
    client: SoftwareFactoryClient,
    name: str,
    parent_folder_id: str | None,
) -> str | None:
    """Find or create a folder and return its id."""
    existing_id = _find_folder_id(client, name, parent_folder_id)
    if existing_id:
        return existing_id
    resp = client.create_artifact_folder(name, parent_folder_id=parent_folder_id)
    if not resp.ok:
        return None
    return _created_artifact_id(resp.json())


def _artifact_folder_segments(path_str: str) -> list[str]:
    """Compatibility wrapper for existing tests/imports."""
    return artifact_folder_segments(path_str)


def _ensure_nested_artifact_folder(
    client: SoftwareFactoryClient,
    root_folder_id: str | None,
    segments: list[str],
) -> str | None:
    """Ensure artifact subfolders exist and return the deepest folder id."""
    if segments and not root_folder_id:
        return None
    parent_id = root_folder_id
    for segment in segments:
        parent_id = _ensure_folder(client, segment, parent_id)
        if not parent_id:
            return None
    return parent_id


def _upload_artifacts(
    plan: SyncPlan,
    client: SoftwareFactoryClient,
    results: dict,
    *,
    mappings: dict | None = None,
    dry_run: bool = False,
) -> int:
    """Upload reference artifacts and ADRs to 8090.

    Returns total failure count.
    """
    total_fails = 0

    print("\n=== UPLOADING ARTIFACTS ===")
    if dry_run:
        for a in plan.artifacts + plan.adrs:
            print(f"  DRY [ART] {Path(a).name}")
        return 0

    ref_folder_id = None
    adr_folder_id = None

    resp = client.list_artifacts(page=1, page_size=100)
    if resp.ok:
        data = resp.json()
        items = _artifact_items(data)
        for item in items:
            name = item.get("name", "")
            if name == "PDLC References":
                ref_folder_id = item["id"]
            elif name == "Architecture Decision Records":
                adr_folder_id = item["id"]

    if not ref_folder_id and plan.artifacts:
        resp = client.create_artifact_folder("PDLC References", parent_folder_id=None)
        if resp.ok:
            ref_folder_id = _created_artifact_id(resp.json())

    if not adr_folder_id and plan.adrs:
        resp = client.create_artifact_folder(
            "Architecture Decision Records", parent_folder_id=None
        )
        if resp.ok:
            adr_folder_id = _created_artifact_id(resp.json())

    for a in plan.artifacts:
        artifact_path = Path(a)
        name = artifact_path.name
        try:
            segments = _artifact_folder_segments(a)
            parent_folder_id = _ensure_nested_artifact_folder(
                client,
                ref_folder_id,
                segments,
            )
            if segments and parent_folder_id is None:
                total_fails += 1
                error = "failed to resolve artifact folder hierarchy"
                print(f"  FAIL {name}: {error}")
                results["failed"].append(
                    {
                        "title": name,
                        "type": "reference",
                        "error": error,
                    }
                )
                continue
            resp = client.upload_artifact(
                file_path=artifact_path,
                name=name,
                parent_folder_id=parent_folder_id,
            )
            if resp.ok:
                print(f"  OK  {name}")
                results["success"].append({"title": name, "type": "reference"})
                if mappings is not None:
                    mappings[a] = {
                        "type": "artifact",
                        "title": name,
                        "artifact_id": _created_artifact_id(resp.json()) or "",
                        "folder_segments": _artifact_folder_segments(a),
                    }
            else:
                total_fails += 1
                print(f"  FAIL {name}: HTTP {resp.status}")
                results["failed"].append(
                    {
                        "title": name,
                        "type": "reference",
                        "error": f"HTTP {resp.status}",
                    }
                )
        except Exception as e:
            total_fails += 1
            print(f"  FAIL {name}: {e}")

    for a in plan.adrs:
        name = Path(a).name
        content = Path(a).read_text(encoding="utf-8")
        try:
            resp = client.upload_text_artifact(
                name=name,
                content=content,
                parent_folder_id=adr_folder_id,
            )
            if resp.ok:
                print(f"  OK  {name}")
                results["success"].append({"title": name, "type": "adr"})
                if mappings is not None:
                    mappings[a] = {
                        "type": "adr",
                        "title": name,
                        "artifact_id": _created_artifact_id(resp.json()) or "",
                    }
            else:
                total_fails += 1
                print(f"  FAIL {name}: HTTP {resp.status}")
                results["failed"].append(
                    {
                        "title": name,
                        "type": "adr",
                        "error": f"HTTP {resp.status}",
                    }
                )
        except Exception as e:
            total_fails += 1
            print(f"  FAIL {name}: {e}")
            results["failed"].append(
                {
                    "title": name,
                    "type": "adr",
                    "error": str(e)[:200],
                }
            )

    return total_fails


def execute_plan(
    plan: SyncPlan,
    client: SoftwareFactoryClient,
    writer: ArtifactWriter,
    mappings: dict,
    mapping_path: Path,
    inv: LocalInventory | None = None,
    create_missing: bool = False,
    create_diagrams: bool = False,
    upload_artifacts: bool = False,
    dry_run: bool = False,
) -> dict:
    """Orchestrate sync plan execution: push drifted, create new, upload artifacts."""
    results: dict = {"success": [], "failed": [], "skipped": []}

    _push_drifted_items(plan, writer, results, dry_run=dry_run)

    if create_missing and plan.new_features:
        _create_new_features(plan, client, writer, mappings, results, dry_run=dry_run)

    if create_diagrams and inv:
        _create_system_diagrams(inv, mappings, client, writer, results, dry_run=dry_run)

    if upload_artifacts and (plan.artifacts or plan.adrs):
        _upload_artifacts(plan, client, results, mappings=mappings, dry_run=dry_run)

    # Update caches for successfully-pushed drifted items
    hash_cache = load_hash_cache()
    success_titles = {s["title"] for s in results["success"]}
    for item in plan.drifted:
        key = item.local_path
        if item.title in success_titles:
            local_h = item.local_hash or content_hash(
                Path(key).read_text(encoding="utf-8")
            )
            hash_cache[key] = {
                "local_hash": local_h,
                "remote_hash": local_h,
                "status": "in_sync",
                "last_synced": datetime.now(timezone.utc).isoformat(),
            }
    save_hash_cache(hash_cache)
    save_mapping(mapping_path, mappings, plan.project_id)

    # Generate summary
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
    summary_path = WORK_DIR / f"{ts}-push-summary.md"
    total_ok = len(results["success"])
    total_fail = len(results["failed"])
    summary = (
        f"# PDLC Sync Push Summary\n\n"
        f"**Timestamp**: {datetime.now(timezone.utc).isoformat()}\n"
        f"**Project**: {plan.project_id}\n\n"
        f"| Metric | Count |\n|--------|-------|\n"
        f"| Successful | {total_ok} |\n"
        f"| Failed | {total_fail} |\n"
        f"| Skipped (dry-run) | {len(results['skipped'])} |\n"
    )
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(summary)

    print(f"\n{'=' * 52}")
    print(
        f"  RESULTS: {total_ok} success, {total_fail} failed, "
        f"{len(results['skipped'])} skipped"
    )
    print(f"  Summary: {summary_path}")
    print(f"{'=' * 52}\n")

    return results
