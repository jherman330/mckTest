"""Guardrail pipeline for 8090 doc sync operations.

Enforces mandatory guardrails around write operations:
1. Changelog monitoring (breaking-change detection)
2. Content validation (template/format checks)
3. Pre-push snapshots (rollback safety)
4. Push receipt tracking (audit trail)
5. ArtifactWriter usage (correct write routing)

See also:
    references/8090-push-guardrails.md
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from api_client_8090 import SoftwareFactoryClient

from state_tracker import DEFAULT_WORK_DIR

logger = logging.getLogger(__name__)


@dataclass
class PipelineSyncItem:
    """A single item in the sync plan."""

    title: str
    entity_type: str  # "requirement", "blueprint", "artifact"
    entity_id: str  # empty for CREATE
    action: str  # "CREATE", "UPDATE", or "SKIP_IDENTICAL"
    content: str
    source_path: Path | None = None
    content_hash: str = ""
    artifact_folder: str = ""

    def __post_init__(self) -> None:
        if not self.content_hash and self.content:
            self.content_hash = hashlib.sha256(self.content.encode("utf-8")).hexdigest()


@dataclass
class PipelineSyncPlan:
    """Reconciliation plan produced by the pipeline."""

    items: list[PipelineSyncItem] = field(default_factory=list)

    @property
    def creates(self) -> list[PipelineSyncItem]:
        return [i for i in self.items if i.action == "CREATE"]

    @property
    def updates(self) -> list[PipelineSyncItem]:
        return [i for i in self.items if i.action == "UPDATE"]

    @property
    def skips(self) -> list[PipelineSyncItem]:
        return [i for i in self.items if i.action == "SKIP_IDENTICAL"]

    def summary(self) -> str:
        total = len(self.items)
        c = len(self.creates)
        u = len(self.updates)
        s = len(self.skips)
        parts = [f"{total} items"]
        if c:
            parts.append(f"{c} create")
        if u:
            parts.append(f"{u} update")
        if s:
            parts.append(f"{s} skip (identical)")
        return ", ".join(parts)


@dataclass
class SyncResult:
    """Result of executing a single sync item."""

    success: bool
    entity_type: str
    entity_id: str
    title: str
    content: str
    method: str  # "create", "update", or "skip"
    error: str = ""
    content_hash: str = ""


@dataclass
class PipelineResult:
    """Aggregated result of a full pipeline run."""

    plan: PipelineSyncPlan
    results: list[SyncResult] = field(default_factory=list)
    warnings: list[tuple[str, Any]] = field(default_factory=list)
    dry_run: bool = False

    @property
    def success_count(self) -> int:
        return sum(1 for r in self.results if r.success)

    @property
    def failure_count(self) -> int:
        return sum(1 for r in self.results if not r.success)


class BreakingChangeError(Exception):
    """Raised when the changelog contains breaking API changes."""


class SyncValidationError(Exception):
    """Raised when content validation produces errors."""


def _artifact_items(data: Any) -> list[dict]:
    """Normalize artifact list responses across API response shapes."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        items = data.get("items") or data.get("results") or []
        return items if isinstance(items, list) else []
    return []


def _created_artifact_id(data: Any) -> str | None:
    """Extract an artifact/folder id from create responses."""
    if not isinstance(data, dict):
        return None
    artifact = data.get("artifact")
    if isinstance(artifact, dict) and artifact.get("id"):
        return artifact["id"]
    return data.get("id") or data.get("artifact_id")


def _resolve_artifact_folder(
    client: SoftwareFactoryClient,
    folder_name: str,
) -> tuple[str | None, str]:
    """Find or create a top-level artifact folder."""
    if not folder_name:
        return None, ""

    resp = client.list_artifacts(
        name=folder_name,
        parent_folder_id="null",
        page=1,
        page_size=100,
    )
    if not resp.ok:
        return None, f"Failed to list artifact folder {folder_name!r}: HTTP {resp.status}"

    for item in _artifact_items(resp.json()):
        if item.get("name") == folder_name and item.get("artifact_type") == "folder":
            folder_id = item.get("id")
            if folder_id:
                return folder_id, ""
            return None, f"Artifact folder {folder_name!r} exists without an id"

    resp = client.create_artifact_folder(folder_name, parent_folder_id=None)
    if not resp.ok:
        return None, f"Failed to create artifact folder {folder_name!r}: HTTP {resp.status}"

    folder_id = _created_artifact_id(resp.json())
    if not folder_id:
        return None, f"Artifact folder {folder_name!r} was created without an id"
    return folder_id, ""


class SyncPipeline:
    """Pipeline runner that enforces guardrails around write operations."""

    def __init__(
        self,
        client: SoftwareFactoryClient,
        project_id: str,
        *,
        dry_run: bool = False,
        interactive: bool = False,
        changelog_content: str = "",
        changelog_state_path: Path | None = None,
    ) -> None:
        self.client = client
        self.project_id = project_id
        self.dry_run = dry_run
        self.interactive = interactive
        self.changelog_content = changelog_content
        self.changelog_state_path = changelog_state_path
        self.warnings: list[tuple[str, Any]] = []

    def run(self, plan: PipelineSyncPlan) -> PipelineResult:
        """Execute the full pipeline with all guardrails.

        Stages:
        1. Check changelog for breaking changes
        2. Validate content
        3. If dry_run, return plan without executing
        4. Interactive prompt (per-item)
        5. Snapshot targets before mutation
        6. Execute writes via ArtifactWriter
        7. Record push receipts
        """
        self._check_changelog()
        self._validate_content(plan)

        if self.dry_run:
            return PipelineResult(
                plan=plan,
                warnings=self.warnings,
                dry_run=True,
            )

        accepted = self._prompt(plan)
        filtered_plan = PipelineSyncPlan(items=accepted)
        self._snapshot_targets(filtered_plan)
        results = self._execute(filtered_plan)
        self._record_receipts(results)

        return PipelineResult(
            plan=filtered_plan,
            results=results,
            warnings=self.warnings,
        )

    def _check_changelog(self) -> None:
        """E1: Check for breaking API changes in the changelog."""
        if not self.changelog_content:
            return

        from changelog_monitor import Severity, check_changelog, ChangelogState

        state = None
        if self.changelog_state_path:
            state = ChangelogState.from_file(self.changelog_state_path)

        entries, new_state = check_changelog(self.changelog_content, state)

        if self.changelog_state_path:
            new_state.to_file(self.changelog_state_path)

        breaking = [e for e in entries if e.severity == Severity.BREAKING]
        if breaking:
            summary = "; ".join(f"v{e.version}: {e.text[:100]}" for e in breaking)
            raise BreakingChangeError(
                f"{len(breaking)} breaking change(s) detected: {summary}"
            )

    def _validate_content(self, plan: PipelineSyncPlan) -> None:
        """E2: Run content validation against each item."""
        from content_validator import (
            validate_blueprint,
            validate_requirement,
        )

        for item in plan.items:
            if not item.content:
                continue
            if item.entity_type == "artifact":
                continue

            if item.entity_type == "requirement":
                result = validate_requirement(item.content)
            elif item.entity_type == "blueprint":
                result = validate_blueprint(item.content)
            else:
                continue

            if result.has_warnings:
                self.warnings.append((item.title, result))

    def _prompt(self, plan: PipelineSyncPlan) -> list[PipelineSyncItem]:
        """Q2: Interactive per-item prompt (skip in --yes mode)."""
        if not self.interactive:
            return list(plan.items)

        accepted: list[PipelineSyncItem] = []
        for item in plan.items:
            if item.action == "SKIP_IDENTICAL":
                print(f"  [SKIP] {item.entity_type}: {item.title} (content identical)")
                accepted.append(item)
                continue
            label = f"  [{item.action}] {item.entity_type}: {item.title}"
            try:
                answer = input(f"{label}  [y/S]kip? ").strip().lower()
            except EOFError:
                answer = "y"
            except KeyboardInterrupt:
                return []
            if answer != "s":
                accepted.append(item)
        return accepted

    def _snapshot_targets(self, plan: PipelineSyncPlan) -> None:
        """E3: Take pre-push snapshots for UPDATE items."""
        from snapshot import take_snapshot

        for item in plan.items:
            if item.entity_type == "artifact":
                continue
            if item.action != "UPDATE" or not item.entity_id:
                continue
            try:
                current = self._fetch_current(item)
                if current:
                    take_snapshot(
                        item.entity_type,
                        item.entity_id,
                        item.title,
                        current,
                    )
            except Exception as exc:
                logger.warning(
                    "Snapshot failed for %s %s: %s",
                    item.entity_type,
                    item.entity_id,
                    exc,
                )

    def _fetch_current(self, item: PipelineSyncItem) -> str:
        """Fetch current content from 8090 for snapshot purposes."""
        if item.entity_type == "requirement":
            resp = self.client.get_requirement(item.entity_id)
        elif item.entity_type == "blueprint":
            resp = self.client.get_blueprint(item.entity_id)
        else:
            return ""
        if resp.ok:
            data = resp.json()
            return data.get("content_markdown", data.get("markdown_text", ""))
        return ""

    def _execute(self, plan: PipelineSyncPlan) -> list[SyncResult]:
        """E5: Execute writes using ArtifactWriter."""
        from artifact_writer import ArtifactWriter

        writer = ArtifactWriter(self.client)
        results: list[SyncResult] = []

        for item in plan.items:
            if item.action == "SKIP_IDENTICAL":
                results.append(
                    SyncResult(
                        success=True,
                        entity_type=item.entity_type,
                        entity_id=item.entity_id,
                        title=item.title,
                        content=item.content,
                        method="skip",
                        content_hash=item.content_hash,
                    )
                )
                continue
            method = "create" if item.action == "CREATE" else "update"
            try:
                save_kwargs = {"title": item.title}
                if item.entity_type == "artifact" and item.source_path is not None:
                    save_kwargs.update(
                        {
                            "file_path": str(item.source_path),
                            "name": item.title,
                        }
                    )
                    if item.artifact_folder:
                        parent_folder_id, folder_error = _resolve_artifact_folder(
                            self.client,
                            item.artifact_folder,
                        )
                        if folder_error:
                            results.append(
                                SyncResult(
                                    success=False,
                                    entity_type=item.entity_type,
                                    entity_id=item.entity_id,
                                    title=item.title,
                                    content=item.content,
                                    method=method,
                                    error=folder_error,
                                    content_hash=item.content_hash,
                                )
                            )
                            continue
                        save_kwargs["parent_folder_id"] = parent_folder_id
                save_result = writer.save(
                    item.entity_type,
                    item.entity_id,
                    item.content,
                    **save_kwargs,
                )
                results.append(
                    SyncResult(
                        success=save_result.success,
                        entity_type=item.entity_type,
                        entity_id=save_result.artifact_id or item.entity_id,
                        title=item.title,
                        content=item.content,
                        method=method,
                        error=save_result.detail if not save_result.success else "",
                        content_hash=item.content_hash,
                    )
                )
            except Exception as exc:
                results.append(
                    SyncResult(
                        success=False,
                        entity_type=item.entity_type,
                        entity_id=item.entity_id,
                        title=item.title,
                        content=item.content,
                        method=method,
                        error=str(exc),
                        content_hash=item.content_hash,
                    )
                )
        return results

    def _record_receipts(self, results: list[SyncResult]) -> None:
        """E4: Append push receipts for successful writes."""
        path = DEFAULT_WORK_DIR / "8090-push-receipts.json"
        existing: list[dict] = []
        if path.exists():
            try:
                existing = json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                existing = []

        for r in results:
            if not r.success:
                continue
            existing.append(
                {
                    "artifact_type": r.entity_type,
                    "artifact_id": r.entity_id,
                    "title": r.title,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "changeset_hash": r.content_hash
                    or hashlib.sha256(r.content.encode("utf-8")).hexdigest(),
                    "push_method": r.method,
                    "status": "success",
                }
            )

        max_receipts = 300
        keep_count = 200
        if len(existing) > max_receipts:
            logger.info(
                "Truncating push receipts from %d to %d (oldest dropped)",
                len(existing),
                keep_count,
            )
            existing = existing[-keep_count:]

        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
