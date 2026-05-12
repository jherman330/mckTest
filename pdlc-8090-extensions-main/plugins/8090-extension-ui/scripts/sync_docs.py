#!/usr/bin/env python3
"""Sync PDLC docs to 8090 Software Factory via manifest.

Usage:
    python3 scripts/sync_docs.py <manifest_path> <project_uuid> [--dry-run] [--yes]

Examples:
    python3 scripts/sync_docs.py sync-manifest.json 10647487-... --dry-run
    python3 scripts/sync_docs.py sync-manifest.json 10647487-... --yes

Stages:
    1. Parse manifest and resolve file paths
    2. Reconcile against existing 8090 entities
    3. Validate content
    4. Interactive prompt (per-feature)
    5. Execute writes + track receipts
"""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

from _shared import PASS_PREFIX, ensure_lib_on_path

ensure_lib_on_path()

_SCRIPTS_DIR = Path(__file__).resolve().parent
_AUTH_SCRIPT = _SCRIPTS_DIR / "auth.py"

from api_client_8090 import SoftwareFactoryClient, TOKEN_EXPIRY_BUFFER_SECONDS
from pass_secrets import PassProvider
from secret_provider import SecretNotFoundError
from sync_pipeline import (
    BreakingChangeError,
    PipelineSyncItem,
    PipelineSyncPlan,
    SyncPipeline,
    SyncValidationError,
)
from collation import collate_feature
from sync_artifacts import is_supported_artifact_file

# Conservative wall-clock estimates (seconds) for auth-duration preflight.
_RECONCILE_LIST_CALL_SEC = 25
_PER_DOC_ITEM_PIPELINE_SEC = 40  # worst case: snapshot GET + write per item
_PER_ARTIFACT_CREATE_SEC = 35
_INTERACTIVE_SEC_PER_ITEM = 90
_INTERACTIVE_SLACK_MAX = 3600


@dataclass
class ManifestFeature:
    """A feature entry from the manifest."""

    title: str
    requirement_path: Path | None
    requirement_content: str = ""
    requirement_hash: str = ""
    blueprint_path: Path | None = None
    blueprint_content: str = ""
    blueprint_hash: str = ""


@dataclass
class ParsedManifest:
    """Fully resolved manifest with file contents loaded."""

    features: list[ManifestFeature] = field(default_factory=list)
    artifact_folder: str = ""
    artifact_files: list[Path] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def _estimate_sync_duration_seconds(
    manifest: ParsedManifest,
    *,
    dry_run: bool,
    interactive: bool,
) -> int:
    """Upper-bound estimate of time still needed after Stage 1 (includes reconcile)."""
    reconcile_sec = 2 * _RECONCILE_LIST_CALL_SEC

    if dry_run:
        return reconcile_sec

    n_req = sum(1 for f in manifest.features if f.requirement_content)
    n_bp = sum(1 for f in manifest.features if f.blueprint_content)
    doc_items = n_req + n_bp
    n_art = len(manifest.artifact_files)

    pipeline_sec = (
        doc_items * _PER_DOC_ITEM_PIPELINE_SEC + n_art * _PER_ARTIFACT_CREATE_SEC
    )

    interactive_sec = 0
    if interactive and (doc_items + n_art) > 0:
        n = doc_items + n_art
        interactive_sec = min(
            n * _INTERACTIVE_SEC_PER_ITEM,
            _INTERACTIVE_SLACK_MAX,
        )

    return reconcile_sec + pipeline_sec + interactive_sec


def parse_manifest(manifest_path: Path) -> ParsedManifest:
    """Stage 1: Parse manifest and load all referenced files."""
    result = ParsedManifest()

    if not manifest_path.exists():
        result.errors.append(f"Manifest not found: {manifest_path}")
        return result

    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    docs_root = (manifest_path.parent / data["docs_root"]).resolve()

    if not docs_root.is_dir():
        result.errors.append(f"docs_root not found: {docs_root}")
        return result

    exclude = set(data.get("exclude", []))

    def load_feature(feat: dict) -> ManifestFeature:
        mf = ManifestFeature(title=feat["title"], requirement_path=None)

        req_rel = feat.get("requirement")
        if req_rel:
            req_path = docs_root / req_rel
            if req_path.exists():
                mf.requirement_path = req_path
                mf.requirement_content = req_path.read_text(encoding="utf-8")
                mf.requirement_hash = hashlib.sha256(
                    mf.requirement_content.encode()
                ).hexdigest()
            else:
                result.errors.append(f"Missing requirement: {req_path}")

        bp_rel = feat.get("blueprint")
        if bp_rel:
            bp_path = docs_root / bp_rel
            if bp_path.exists():
                mf.blueprint_path = bp_path
                mf.blueprint_content = bp_path.read_text(encoding="utf-8")
                mf.blueprint_hash = hashlib.sha256(
                    mf.blueprint_content.encode()
                ).hexdigest()
            else:
                result.errors.append(f"Missing blueprint: {bp_path}")

        return mf

    for feat in data.get("features", []):
        result.features.append(load_feature(feat))

    # Collation pass: for v2 manifests with parent-child features,
    # compose child content into parent and exclude children from the feature list.
    if data.get("$schema") == "sync-manifest-v2":
        title_to_feature = {mf.title: mf for mf in result.features}
        folded_titles: set[str] = set()
        for feat_raw in data.get("features", []):
            children_raw = feat_raw.get("children", [])
            if not children_raw:
                continue
            parent = title_to_feature.get(feat_raw["title"])
            if not parent:
                continue

            child_req_paths = []
            child_bp_paths = []
            for child_raw in children_raw:
                child_title = child_raw.get("title", "")
                child_feat = title_to_feature.get(child_title) or load_feature(child_raw)
                if child_feat.requirement_path:
                    child_req_paths.append(child_feat.requirement_path)
                if child_feat.blueprint_path:
                    child_bp_paths.append(child_feat.blueprint_path)
                if child_title in title_to_feature:
                    folded_titles.add(child_title)

            if child_req_paths and parent.requirement_path:
                req_result = collate_feature(parent.requirement_path, child_req_paths)
                if req_result:
                    parent.requirement_content = req_result.composed_content
                    parent.requirement_hash = hashlib.sha256(
                        parent.requirement_content.encode()
                    ).hexdigest()

            if child_bp_paths and parent.blueprint_path:
                bp_result = collate_feature(parent.blueprint_path, child_bp_paths)
                if bp_result:
                    parent.blueprint_content = bp_result.composed_content
                    parent.blueprint_hash = hashlib.sha256(
                        parent.blueprint_content.encode()
                    ).hexdigest()

        result.features = [
            mf for mf in result.features if mf.title not in folded_titles
        ]

    # Artifacts
    artifacts_cfg = data.get("artifacts", {})
    if artifacts_cfg:
        result.artifact_folder = artifacts_cfg.get("folder", "")
        source_dir = docs_root / artifacts_cfg.get("source", "")
        glob_pattern = artifacts_cfg.get("glob", "*.md")
        if source_dir.is_dir():
            for f in sorted(source_dir.glob(glob_pattern)):
                if not is_supported_artifact_file(f):
                    continue
                # Check excludes
                skip = False
                for ex in exclude:
                    if ex.rstrip("/") in str(f.relative_to(docs_root)):
                        skip = True
                        break
                if not skip:
                    result.artifact_files.append(f)

    return result


def reconcile(
    manifest: ParsedManifest,
    client: SoftwareFactoryClient,
) -> PipelineSyncPlan:
    """Stage 2: Reconcile manifest against existing 8090 entities."""
    plan = PipelineSyncPlan()

    # Fetch existing requirements and blueprints
    existing_reqs: dict[str, str] = {}
    existing_bps: dict[str, str] = {}

    req_resp = client.list_requirements_tree()
    if req_resp.ok:
        _extract_titles(req_resp.json(), existing_reqs)

    bp_resp = client.list_blueprints()
    if bp_resp.ok:
        _extract_bp_titles(bp_resp.json(), existing_bps)

    for feat in manifest.features:
        if feat.requirement_content:
            action = "UPDATE" if feat.title in existing_reqs else "CREATE"
            entity_id = existing_reqs.get(feat.title, "")
            plan.items.append(
                PipelineSyncItem(
                    title=feat.title,
                    entity_type="requirement",
                    entity_id=entity_id,
                    action=action,
                    content=feat.requirement_content,
                    source_path=feat.requirement_path,
                    content_hash=feat.requirement_hash,
                )
            )

        if feat.blueprint_content:
            action = "UPDATE" if feat.title in existing_bps else "CREATE"
            entity_id = existing_bps.get(feat.title, "")
            plan.items.append(
                PipelineSyncItem(
                    title=feat.title,
                    entity_type="blueprint",
                    entity_id=entity_id,
                    action=action,
                    content=feat.blueprint_content,
                    source_path=feat.blueprint_path,
                    content_hash=feat.blueprint_hash,
                )
            )

    # Artifacts: create-only uploads (no list/update API on client)
    for art_path in manifest.artifact_files:
        art_hash = hashlib.sha256(art_path.read_bytes()).hexdigest()
        plan.items.append(
            PipelineSyncItem(
                title=art_path.name,
                entity_type="artifact",
                entity_id="",
                action="CREATE",
                content="",
                source_path=art_path,
                content_hash=art_hash,
                artifact_folder=manifest.artifact_folder,
            )
        )

    # Pre-push diff: skip items whose content matches upstream
    for item in plan.items:
        if item.action != "UPDATE" or not item.entity_id:
            continue
        try:
            if item.entity_type == "requirement":
                resp = client.get_requirement(item.entity_id)
            elif item.entity_type == "blueprint":
                resp = client.get_blueprint(item.entity_id)
            else:
                continue
            if resp.ok:
                data = resp.json()
                upstream_content = data.get(
                    "content_markdown", data.get("markdown_text", "")
                )
                upstream_hash = hashlib.sha256(
                    upstream_content.encode("utf-8")
                ).hexdigest()
                if upstream_hash == item.content_hash:
                    item.action = "SKIP_IDENTICAL"
        except Exception:
            pass  # On error, leave as UPDATE (safe default)

    return plan


def _extract_titles(tree: object, out: dict[str, str]) -> None:
    """Recursively extract {title: id} from a requirements tree."""
    if isinstance(tree, list):
        for item in tree:
            _extract_titles(item, out)
    elif isinstance(tree, dict):
        title = tree.get("title", "")
        doc_id = tree.get("requirements_document_id", tree.get("id", ""))
        if title and doc_id:
            out[title] = doc_id
        for child in tree.get("children", []):
            _extract_titles(child, out)


def _extract_bp_titles(data: object, out: dict[str, str]) -> None:
    """Extract {title: id} from a navigator-blueprints response."""
    if isinstance(data, dict):
        for section_key in (
            "feature_blueprints",
            "foundation_blueprints",
            "system_diagram_blueprints",
            "features_tree",
            "foundations",
            "system_diagrams",
        ):
            for item in data.get(section_key, []):
                _walk_bp_tree(item, out)
    elif isinstance(data, list):
        for item in data:
            _walk_bp_tree(item, out)


def _walk_bp_tree(node: dict, out: dict[str, str]) -> None:
    title = node.get("title", "")
    bp_id = (
        node.get("blueprint_document_id")
        or node.get("blueprint_id")
        or node.get("id", "")
    )
    if title and bp_id:
        out[title] = bp_id
    for child in node.get("children", node.get("blueprints", [])):
        if isinstance(child, dict):
            _walk_bp_tree(child, out)


def main() -> int:
    if len(sys.argv) < 3:
        print(
            "Usage: python3 scripts/sync_docs.py "
            "<manifest_path> <project_uuid> [--dry-run] [--yes]",
            file=sys.stderr,
        )
        return 2

    manifest_path = Path(sys.argv[1])
    project_id = sys.argv[2]
    dry_run = "--dry-run" in sys.argv
    auto_yes = "--yes" in sys.argv

    # Stage 1: Parse
    print("Stage 1: Parsing manifest...")
    manifest = parse_manifest(manifest_path)
    if manifest.errors:
        for err in manifest.errors:
            print(f"  ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"  {len(manifest.features)} features, "
        f"{len(manifest.artifact_files)} artifact files"
    )

    # Get authenticated client
    provider = PassProvider(prefix=PASS_PREFIX)
    try:
        token = provider.get("cognito_token")
    except SecretNotFoundError:
        print(
            f"No Cognito token in pass. Run: {_AUTH_SCRIPT} login",
            file=sys.stderr,
        )
        return 1

    org_id = ""
    temp_client = SoftwareFactoryClient(token, project_id)
    if not temp_client.token_is_expired:
        resp = temp_client.get_project()
        if resp.ok:
            org_id = resp.json().get("organization_id", "")

    client = SoftwareFactoryClient(token, project_id, org_id=org_id)
    if client.token_is_expired:
        print(
            f"Cognito token expired. Run: {_AUTH_SCRIPT} refresh",
            file=sys.stderr,
        )
        return 1

    remaining = client.token_remaining_seconds
    if remaining is not None and remaining < 300:
        print(
            f"Warning: token expires in {remaining / 60:.0f} minutes.",
            file=sys.stderr,
        )

    if remaining is not None:
        est = _estimate_sync_duration_seconds(
            manifest,
            dry_run=dry_run,
            interactive=not auto_yes,
        )
        need = est + TOKEN_EXPIRY_BUFFER_SECONDS
        if remaining < need:
            print(
                "Auth preflight: remaining token time is likely insufficient for "
                f"this sync (estimated need ≈ {need / 60:.0f} min including API "
                f"buffer, ≈ {remaining / 60:.0f} min left). "
                f"Run: {_AUTH_SCRIPT} refresh",
                file=sys.stderr,
            )
            return 1

    # Stage 2: Reconcile
    print("\nStage 2: Reconciling against 8090...")
    plan = reconcile(manifest, client)

    if manifest.artifact_files:
        print(
            "\n  Note: Each artifact file is planned as CREATE. "
            "If an artifact with the same name already exists upstream, "
            "the upload may be skipped or rejected by the API.",
        )

    print("\n  RECONCILIATION:")
    for item in plan.items:
        print(f"    [{item.action}] {item.entity_type}: {item.title}")
    print(f"\n  {plan.summary()}")
    n_artifacts = sum(1 for i in plan.items if i.entity_type == "artifact")
    if n_artifacts:
        print(f"  Artifacts: {n_artifacts} file(s) (all CREATE)")

    if dry_run:
        print("\n--dry-run: no writes performed.")
        return 0

    # Stages 3-5: Pipeline
    print("\nStages 3-5: Pipeline (validate → prompt → execute)...")
    pipeline = SyncPipeline(
        client,
        project_id,
        dry_run=False,
        interactive=not auto_yes,
    )

    try:
        result = pipeline.run(plan)
    except BreakingChangeError as exc:
        print(f"\nABORTED: {exc}", file=sys.stderr)
        return 1
    except SyncValidationError as exc:
        print(f"\nVALIDATION ERROR: {exc}", file=sys.stderr)
        return 1

    # Summary
    print(
        f"\nSync complete: {result.success_count} succeeded, {result.failure_count} failed"
    )
    if result.warnings:
        print("\nWarnings:")
        for title, vr in result.warnings:
            print(f"  {title}: {vr.summary()}")
    for r in result.results:
        status = "OK" if r.success else f"FAILED: {r.error}"
        print(f"  {r.method:6s} {r.entity_type}: {r.title} — {status}")

    return 0 if result.failure_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
