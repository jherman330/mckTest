"""Composition layer for 8090 push/pull workflows.

Wires together the island modules (artifact_writer, content_validator,
snapshot, state_tracker, preflight) into reusable orchestration
functions. The SKILL.md protocol calls these instead of manually
composing 5-6 separate module interactions.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from api_client_8090 import SoftwareFactoryClient

from artifact_writer import ArtifactWriter, SaveResult
from content_validator import (
    ValidationResult,
    validate_blueprint,
    validate_requirement,
    validate_work_order,
)
from preflight import PreflightResult, run_preflight
from snapshot import SnapshotRecord, generate_rollback_instructions, take_snapshot
from state_tracker import DEFAULT_WORK_DIR, OperationStateTracker, PushState

_SNAPSHOT_FETCH: dict[str, tuple[str, tuple[str, ...]]] = {
    "blueprint": ("get_blueprint", ("content_markdown", "markdown_text")),
    "requirement": ("get_requirement", ("content_markdown",)),
}


@dataclass
class ArtifactPayload:
    """Input for a single artifact in a push operation."""

    artifact_type: str
    artifact_id: str
    title: str
    markdown: str
    current_content: str = ""
    version_id: str | None = None
    parent_id: str | None = None
    push_comment: str | None = None


@dataclass
class PushConfig:
    """Configuration for a push workflow."""

    client: SoftwareFactoryClient
    validate: bool = True
    snapshot: bool = True
    state_dir: Path = field(default_factory=lambda: DEFAULT_WORK_DIR)


@dataclass
class PushResult:
    """Output of a push workflow."""

    save_results: list[SaveResult] = field(default_factory=list)
    snapshots: list[SnapshotRecord] = field(default_factory=list)
    validation_results: dict[str, ValidationResult] = field(default_factory=dict)
    blocked_by_validation: bool = False
    error: str | None = None

    @property
    def success(self) -> bool:
        if self.blocked_by_validation or self.error:
            return False
        return all(r.success for r in self.save_results)

    @property
    def rollback_instructions(self) -> str:
        return generate_rollback_instructions(self.snapshots)


@dataclass
class PullContextSource:
    """Normalized source loaded for a Work Order pull."""

    source_type: str
    source_id: str
    source_title: str
    transport: str
    fetched_at: str
    normalized_markdown: str
    provenance: str
    quality: str
    blocking_gaps: list[str] = field(default_factory=list)
    referenced_by: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class PullContextResult:
    """Output of REST-backed Work Order context assembly."""

    work_order: dict[str, Any]
    sources: list[PullContextSource] = field(default_factory=list)
    blocking_gaps: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return not self.blocking_gaps


_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
_UUID_IN_TEXT_RE = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)
_WO_NUMBER_RE = re.compile(r"^(?:WO-)?(\d+)$", re.IGNORECASE)
_BLUEPRINT_MENTION_RE = re.compile(r"@([A-Za-z][A-Za-z0-9_-]*)")
_PLACEHOLDER_RE = re.compile(
    r"REQ-XXX-001|\[role\]|\[perform action\]|\[system\]|\[entity\]|"
    r"\[TBD\]|\[TODO\]|write document content here",
    re.IGNORECASE,
)


def _validate_artifact(payload: ArtifactPayload) -> ValidationResult | None:
    """Run content validation for a single artifact payload."""
    match payload.artifact_type:
        case "requirement":
            return validate_requirement(payload.markdown)
        case "blueprint":
            return validate_blueprint(payload.markdown)
        case "work_order":
            return validate_work_order(payload.title, payload.markdown)
        case "feature" | "artifact":
            return None
        case _:
            return None


def pull_work_order_context(
    client: SoftwareFactoryClient,
    work_order_ref: str,
) -> PullContextResult:
    """Load execution-relevant Work Order context through the REST client.

    This is intentionally a pure orchestration wrapper: callers are still
    responsible for session bootstrap, API staleness checks, and liveness gates.
    """

    work_order = _resolve_work_order(client, work_order_ref)
    work_order_id = str(work_order["id"])
    detail_resp = client.get_work_order_detail(work_order_id)
    if not detail_resp.ok:
        raise ValueError(f"Failed to read Work Order detail {work_order_id}")

    detail = detail_resp.json()
    detail.setdefault("id", work_order_id)
    detail.setdefault("title", work_order.get("title", ""))
    detail.setdefault(
        "work_order_number",
        work_order.get("work_order_number")
        or work_order.get("wo_number")
        or work_order.get("number"),
    )

    result = PullContextResult(work_order=detail)
    linked_contexts = _linked_contexts(detail)
    referenced_by = [_work_order_label(detail)]

    requirement_links = _contexts_of_type(linked_contexts, "requirement")
    blueprint_links = _contexts_of_type(linked_contexts, "blueprint")
    artifact_links = _contexts_of_type(linked_contexts, "artifact")

    for link in requirement_links:
        source = _read_requirement_source(client, link, referenced_by)
        if source is None:
            gap = f"Failed to read requirement {_context_id(link)}"
            result.blocking_gaps.append(gap)
            continue
        result.sources.append(source)
        result.blocking_gaps.extend(source.blocking_gaps)

    seen_blueprints: set[str] = set()
    for link in blueprint_links:
        source = _read_blueprint_source(client, link, referenced_by)
        if source is None:
            gap = f"Failed to read blueprint {_context_id(link)}"
            result.blocking_gaps.append(gap)
            continue
        result.sources.append(source)
        result.blocking_gaps.extend(source.blocking_gaps)
        seen_blueprints.add(source.source_id)
        _follow_blueprint_mentions(
            client,
            source,
            result,
            referenced_by,
            seen_blueprints,
        )

    result.sources.append(_work_order_source(detail, referenced_by))

    for link in artifact_links:
        source = _read_artifact_source(client, link, referenced_by)
        if source is None:
            result.blocking_gaps.append(f"Failed to read artifact {_context_id(link)}")
            continue
        result.sources.append(source)
        result.blocking_gaps.extend(source.blocking_gaps)

    return result


def _resolve_work_order(
    client: SoftwareFactoryClient,
    work_order_ref: str,
) -> dict[str, Any]:
    ref = work_order_ref.strip()
    uuid_match = _UUID_IN_TEXT_RE.search(ref)
    if uuid_match:
        work_order_id = uuid_match.group(0)
        resp = client.get_work_order(work_order_id)
        if not resp.ok:
            raise ValueError(f"Work Order {work_order_id} not found")
        data = resp.json()
        data.setdefault("id", work_order_id)
        return data

    grouped_resp = client.list_work_orders_grouped()
    if not grouped_resp.ok:
        raise ValueError("Failed to list Work Orders")
    work_orders = _flatten_work_orders(grouped_resp.json())

    number_match = _WO_NUMBER_RE.match(ref)
    if number_match:
        number = int(number_match.group(1))
        matches = [wo for wo in work_orders if _wo_number(wo) == number]
        if not matches:
            raise ValueError(f"Work Order WO-{number} not found")
        if len(matches) > 1:
            raise ValueError(f"Ambiguous Work Order reference: {work_order_ref}")
        return matches[0]

    lowered = ref.casefold()
    matches = [
        wo
        for wo in work_orders
        if lowered in str(wo.get("title", "")).casefold()
        or lowered in str(wo.get("description", "")).casefold()
    ]
    if not matches:
        raise ValueError(f"Work Order reference not found: {work_order_ref}")
    if len(matches) > 1:
        raise ValueError(f"Ambiguous Work Order reference: {work_order_ref}")
    return matches[0]


def _flatten_work_orders(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []
    if isinstance(payload.get("items"), list):
        return [item for item in payload["items"] if isinstance(item, dict)]
    items: list[dict[str, Any]] = []
    for group in payload.get("groups", []):
        if isinstance(group, dict):
            items.extend(
                item for item in group.get("items", []) if isinstance(item, dict)
            )
    return items


def _linked_contexts(detail: dict[str, Any]) -> list[dict[str, Any]]:
    contexts = detail.get("linked_contexts", [])
    return [ctx for ctx in contexts if isinstance(ctx, dict)]


def _contexts_of_type(
    contexts: list[dict[str, Any]],
    context_type: str,
) -> list[dict[str, Any]]:
    return [
        ctx
        for ctx in contexts
        if str(ctx.get("context_type", "")).casefold() == context_type
    ]


def _read_requirement_source(
    client: SoftwareFactoryClient,
    link: dict[str, Any],
    referenced_by: list[str],
) -> PullContextSource | None:
    requirement_id = _context_id(link)
    if not requirement_id:
        return _missing_linked_source("requirement", link, referenced_by)
    resp = client.get_requirement(requirement_id)
    if not resp.ok:
        return None
    payload = resp.json()
    source = _source_from_payload(
        source_type="requirement",
        source_id=requirement_id,
        title=_context_title(link, payload),
        payload=payload,
        markdown=_markdown_from_payload(payload),
        provenance=f"REST get_requirement({requirement_id})",
        referenced_by=referenced_by,
    )
    if source.quality == "scaffolded":
        source.blocking_gaps.append(f"Requirement {requirement_id} is scaffolded")
    return source


def _read_blueprint_source(
    client: SoftwareFactoryClient,
    link: dict[str, Any],
    referenced_by: list[str],
) -> PullContextSource | None:
    blueprint_id = _context_id(link)
    if not blueprint_id:
        return _missing_linked_source("blueprint", link, referenced_by)
    resp = client.get_blueprint(blueprint_id)
    if not resp.ok:
        return None
    payload = resp.json()
    source = _source_from_payload(
        source_type="blueprint",
        source_id=blueprint_id,
        title=_context_title(link, payload),
        payload=payload,
        markdown=_markdown_from_payload(payload),
        provenance=f"REST get_blueprint({blueprint_id})",
        referenced_by=referenced_by,
    )
    if source.quality == "scaffolded":
        source.blocking_gaps.append(f"Blueprint {blueprint_id} is scaffolded")
    return source


def _read_artifact_source(
    client: SoftwareFactoryClient,
    link: dict[str, Any],
    referenced_by: list[str],
) -> PullContextSource | None:
    artifact_id = _context_id(link)
    if not artifact_id:
        return _missing_linked_source("artifact", link, referenced_by)
    metadata_resp = client.get_artifact(artifact_id)
    if not metadata_resp.ok:
        return None
    metadata = metadata_resp.json()
    if not _is_text_readable_artifact(link, metadata):
        return PullContextSource(
            source_type="artifact",
            source_id=artifact_id,
            source_title=_context_title(link, metadata),
            transport="rest",
            fetched_at=datetime.now(timezone.utc).isoformat(),
            normalized_markdown="",
            provenance=f"REST get_artifact({artifact_id})",
            quality="unreadable",
            referenced_by=list(referenced_by),
            raw=metadata,
        )
    download_resp = client.download_artifact(artifact_id)
    if not download_resp.ok:
        return None
    markdown = download_resp.body
    return _source_from_payload(
        source_type="artifact",
        source_id=artifact_id,
        title=_context_title(link, metadata),
        payload=metadata,
        markdown=markdown,
        provenance=f"REST download_artifact({artifact_id})",
        referenced_by=referenced_by,
    )


def _missing_linked_source(
    source_type: str,
    link: dict[str, Any],
    referenced_by: list[str],
) -> PullContextSource:
    gap = f"Missing {source_type} linked context id"
    return PullContextSource(
        source_type=source_type,
        source_id="",
        source_title=_context_title(link, {}),
        transport="rest",
        fetched_at=datetime.now(timezone.utc).isoformat(),
        normalized_markdown="",
        provenance="REST get_work_order_detail(...).linked_contexts",
        quality="missing",
        blocking_gaps=[gap],
        referenced_by=list(referenced_by),
        raw=link,
    )


def _is_text_readable_artifact(
    link: dict[str, Any],
    metadata: dict[str, Any],
) -> bool:
    supported = metadata.get("supported_by_agent", link.get("supported_by_agent"))
    if isinstance(supported, bool):
        return supported

    file_type = str(
        metadata.get("file_type")
        or metadata.get("content_type")
        or link.get("file_type")
        or link.get("artifact_type")
        or ""
    ).casefold()
    if file_type.startswith("text/"):
        return True
    if file_type in {
        "md",
        "markdown",
        "text",
        "json",
        "application/json",
        "application/xml",
        "application/yaml",
        "application/x-yaml",
    }:
        return True

    name = str(metadata.get("name") or metadata.get("filename") or "").casefold()
    return name.endswith((".md", ".markdown", ".txt", ".json", ".yaml", ".yml"))


def _work_order_source(
    detail: dict[str, Any],
    referenced_by: list[str],
) -> PullContextSource:
    work_order_id = str(detail.get("id", ""))
    return _source_from_payload(
        source_type="work_order",
        source_id=work_order_id,
        title=str(detail.get("title", "")),
        payload=detail,
        markdown=_markdown_from_payload(detail),
        provenance=f"REST get_work_order_detail({work_order_id})",
        referenced_by=referenced_by,
    )


def _source_from_payload(
    *,
    source_type: str,
    source_id: str,
    title: str,
    payload: dict[str, Any],
    markdown: str,
    provenance: str,
    referenced_by: list[str],
) -> PullContextSource:
    quality = _quality_for(markdown)
    return PullContextSource(
        source_type=source_type,
        source_id=source_id,
        source_title=title,
        transport="rest",
        fetched_at=datetime.now(timezone.utc).isoformat(),
        normalized_markdown=markdown,
        provenance=provenance,
        quality=quality,
        referenced_by=list(referenced_by),
        raw=payload,
    )


def _follow_blueprint_mentions(
    client: SoftwareFactoryClient,
    source: PullContextSource,
    result: PullContextResult,
    referenced_by: list[str],
    seen_blueprints: set[str],
) -> None:
    for mention in sorted(set(_BLUEPRINT_MENTION_RE.findall(source.normalized_markdown))):
        matches = _search_blueprint_title(client, mention)
        if not matches:
            result.blocking_gaps.append(f"Unresolved Blueprint mention @{mention}")
            continue
        if len(matches) > 1:
            result.blocking_gaps.append(f"Ambiguous Blueprint mention @{mention}")
            continue
        match = matches[0]
        blueprint_id = str(
            match.get("id")
            or match.get("blueprint_document_id")
            or match.get("document_id")
            or ""
        )
        if not blueprint_id or blueprint_id in seen_blueprints:
            continue
        followed = _read_blueprint_source(
            client,
            {
                "context_entity_id": blueprint_id,
                "context_entity_title": match.get("title") or match.get("name") or mention,
            },
            referenced_by,
        )
        if followed is None:
            result.blocking_gaps.append(f"Failed to read Blueprint mention @{mention}")
            continue
        seen_blueprints.add(followed.source_id)
        result.sources.append(followed)
        result.blocking_gaps.extend(followed.blocking_gaps)


def _search_blueprint_title(
    client: SoftwareFactoryClient,
    title: str,
) -> list[dict[str, Any]]:
    resp = client.list_blueprints()
    if not resp.ok:
        return []
    candidates = _flatten_tree_items(resp.json())
    return [
        item
        for item in candidates
        if str(item.get("title") or item.get("name") or "").casefold()
        == title.casefold()
    ]


def _flatten_tree_items(payload: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if isinstance(payload, list):
        iterable = payload
    elif isinstance(payload, dict):
        iterable = []
        for value in payload.values():
            if isinstance(value, (dict, list)):
                iterable.append(value)
        if any(key in payload for key in ("title", "name", "id", "blueprint_document_id")):
            items.append(payload)
    else:
        return items

    for item in iterable:
        if isinstance(item, dict):
            items.extend(_flatten_tree_items(item))
        elif isinstance(item, list):
            items.extend(_flatten_tree_items(item))
    return items


def _markdown_from_payload(payload: dict[str, Any]) -> str:
    for field_name in (
        "content_markdown",
        "markdown_text",
        "description_markdown",
        "description",
        "body",
        "content",
    ):
        value = payload.get(field_name)
        if isinstance(value, str) and value:
            return value
    return ""


def _quality_for(markdown: str) -> str:
    non_empty_lines = [line for line in markdown.splitlines() if line.strip()]
    if not markdown.strip():
        return "missing"
    if len(non_empty_lines) < 10 or _PLACEHOLDER_RE.search(markdown):
        return "scaffolded"
    return "populated"


def _context_id(link: dict[str, Any]) -> str:
    return str(link.get("context_entity_id") or link.get("id") or "")


def _context_title(link: dict[str, Any], payload: dict[str, Any]) -> str:
    return str(
        link.get("context_entity_title")
        or payload.get("title")
        or payload.get("name")
        or ""
    )


def _wo_number(work_order: dict[str, Any]) -> int | None:
    for field_name in ("work_order_number", "wo_number", "number"):
        value = work_order.get(field_name)
        if isinstance(value, int):
            return value
        if isinstance(value, str) and value.isdigit():
            return int(value)
    title = str(work_order.get("title", ""))
    match = re.search(r"\bWO-(\d+)\b", title, re.IGNORECASE)
    return int(match.group(1)) if match else None


def _work_order_label(detail: dict[str, Any]) -> str:
    number = detail.get("work_order_number") or detail.get("wo_number") or detail.get("number")
    if number:
        return f"WO-{number}"
    return str(detail.get("id", ""))


def push_artifacts(
    config: PushConfig,
    artifacts: list[ArtifactPayload],
    work_order_number: int | None = None,
) -> PushResult:
    """Orchestrate a push: validate -> snapshot -> save -> track state.

    Args:
        config: Push configuration with client, options.
        artifacts: Artifact payloads to push.
        work_order_number: Optional WO number for audit context.

    Returns:
        PushResult with save results, snapshots, and validation output.
    """
    result = PushResult()
    sm = OperationStateTracker(
        "push",
        work_order_number=work_order_number,
        state_dir=config.state_dir,
    )
    sm.start()

    # --- Validate ---
    if config.validate:
        sm.transition(PushState.COMPUTING_CHANGESET.value)
        has_blocking = False
        for art in artifacts:
            vr = _validate_artifact(art)
            if vr is not None:
                result.validation_results[art.artifact_id] = vr
                if vr.has_warnings:
                    has_blocking = True
        if has_blocking:
            result.blocked_by_validation = True
            sm.fail("Blocked by content validation warnings")
            return result

    # --- Snapshot ---
    if config.snapshot:
        sm.transition(PushState.SNAPSHOTTING.value)
        for art in artifacts:
            content = art.current_content
            if not content and art.artifact_type in _SNAPSHOT_FETCH:
                method_name, content_fields = _SNAPSHOT_FETCH[art.artifact_type]
                fetch_resp = getattr(config.client, method_name)(art.artifact_id)
                if fetch_resp.ok:
                    fetched = fetch_resp.json()
                    for field in content_fields:
                        if fetched.get(field):
                            content = fetched[field]
                            break
            if not content:
                content = art.markdown
            record = take_snapshot(
                art.artifact_type,
                art.artifact_id,
                art.title,
                content,
                output_dir=config.state_dir,
            )
            result.snapshots.append(record)

    # --- Push ---
    sm.transition(PushState.PUSHING.value)
    writer = ArtifactWriter(config.client, validate=config.validate)
    for art in artifacts:
        sm.add_artifact(art.artifact_id, art.artifact_type)
        save_result = writer.save(
            art.artifact_type,
            art.artifact_id,
            art.markdown,
            version_id=art.version_id,
            title=art.title,
        )
        status = "completed" if save_result.success else "failed"
        sm.update_artifact(art.artifact_id, status)
        result.save_results.append(save_result)

    # --- Post push comments ---
    for art, save_result in zip(artifacts, result.save_results):
        if (
            art.push_comment
            and save_result.success
            and art.artifact_type == "work_order"
        ):
            try:
                config.client.create_work_order_comment(
                    art.artifact_id,
                    art.push_comment,
                )
            except Exception:
                logger.warning(
                    "Failed to post push comment on WO %s",
                    art.artifact_id,
                )

    # --- Finalize ---
    if result.success:
        sm.complete()
    else:
        failed_count = sum(1 for r in result.save_results if not r.success)
        sm.fail(f"{failed_count} artifact(s) failed")

    return result


def run_preflight_check(
    probe_callables: dict[str, Callable] | None = None,
) -> PreflightResult:
    """Run preflight probes and return the result.

    Thin wrapper for discoverability. See :func:`preflight.run_preflight`
    for probe callable details.
    """
    return run_preflight(probe_callables)
