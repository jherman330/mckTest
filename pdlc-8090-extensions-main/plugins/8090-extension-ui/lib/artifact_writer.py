"""Unified write interface for 8090 Software Factory artifacts.

Routes save operations to the correct API method and handles the
ProseMirror format asymmetry between requirements (JSON string)
and blueprints (JSON object) transparently.

After a successful REST write the writer optionally syncs the content
to the TipTap collaborative editing layer via the Yjs WebSocket
protocol (see :mod:`collab_sync`).

The underlying :class:`SoftwareFactoryClient` primitives remain
available as an escape hatch for edge cases.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from collab_sync import sync_to_editor

if TYPE_CHECKING:
    from api_client_8090 import SoftwareFactoryClient
from content_validator import (
    ValidationResult,
    validate_blueprint,
    validate_blueprint_summary,
    validate_overview,
    validate_prosemirror_fidelity,
    validate_requirement,
    validate_work_order,
)
from prosemirror import markdown_to_prosemirror

logger = logging.getLogger(__name__)

ALLOWED_WO_KWARGS = frozenset(
    {
        "title",
        "status",
        "wo_type",
        "phase_id",
        "blueprint_id",
        "assignee_id",
        "parent_id",
        "save_source",
        "agent_name",
        "actor_id",
        "actor",
    }
)
ALLOWED_FEATURE_KWARGS = frozenset({"parent_id"})
ALLOWED_ARTIFACT_KWARGS = frozenset({"file_path", "parent_folder_id", "name"})
ALLOWED_DIAGRAM_KWARGS = frozenset({"diagram_skeleton", "agent_instructions"})


def _response_is_noop(resp: Any) -> bool:
    """Detect the ``_no_op`` annotation produced by short-circuited writes.

    The blueprint client (and any future symmetric requirement path)
    sets ``_no_op: True`` on the synthesized response when the write
    is skipped because server content already matched. We surface this
    through :class:`SaveResult.noop` so executors can distinguish
    "wrote N artifacts" from "verified N already in sync" without
    having to peek at JSON internals.

    A malformed body (non-JSON, missing key) is treated as a normal
    write — the field is purely informational and a missed signal
    just degrades reporting fidelity, not correctness.
    """
    if not getattr(resp, "ok", False):
        return False
    try:
        data = resp.json()
    except Exception:
        return False
    return bool(isinstance(data, dict) and data.get("_no_op"))


@dataclass
class SaveResult:
    """Outcome of an artifact save operation."""

    success: bool
    artifact_type: str
    artifact_id: str
    status_code: int | None = None
    detail: str = ""
    validation: ValidationResult | None = None
    # True when the underlying client short-circuited the write because
    # the server-side content already matched. ``success`` stays True
    # in this case (the post-condition "remote == local" still holds),
    # but executors and summary reports should distinguish "wrote N"
    # from "verified N already in sync".
    noop: bool = False


class ArtifactWriter:
    """Unified save interface over SoftwareFactoryClient.

    Args:
        client: An authenticated :class:`SoftwareFactoryClient` instance
            for requirement and blueprint writes.
        validate: If ``True``, run content validation before saving.
            Warning-level findings cause the save to be rejected with
            the validation result attached to :class:`SaveResult`.
    """

    def __init__(
        self,
        client: SoftwareFactoryClient,
        *,
        validate: bool = False,
    ) -> None:
        self._client = client
        self._validate = validate

    def save(
        self,
        artifact_type: str,
        artifact_id: str,
        markdown: str,
        version_id: str | None = None,
        title: str = "",
        validation_type: str | None = None,
        **kwargs: Any,
    ) -> SaveResult:
        """Save an artifact to 8090.

        Args:
            artifact_type: One of ``"requirement"``, ``"blueprint"``,
                or ``"work_order"``.
            artifact_id: The UUID of the target artifact.
            markdown: Full markdown content to write.
            version_id: Required for requirements (auto-resolved if
                ``None``).  Ignored for blueprints and work orders.
            title: Work order title (used for validation only).
            validation_type: Override the validation profile. Use
                ``"overview"`` for narrative docs that should skip
                strict requirement checks. Defaults to *artifact_type*.
            **kwargs: Additional fields forwarded to the underlying
                save method (e.g. ``status`` for work orders).

        Raises:
            ValueError: If *artifact_type* is unknown or *markdown*
                is empty.
        """
        if artifact_type == "artifact":
            if not kwargs.get("file_path") and (not markdown or not markdown.strip()):
                raise ValueError("Artifact requires either file_path or content")
        elif artifact_type not in ("feature", "system_diagram") and (
            not markdown or not markdown.strip()
        ):
            raise ValueError("Empty markdown content")

        if self._validate:
            vr = self._run_validation(
                validation_type or artifact_type,
                markdown,
                title,
            )
            if vr and vr.has_warnings:
                return SaveResult(
                    success=False,
                    artifact_type=artifact_type,
                    artifact_id=artifact_id,
                    detail=f"Validation blocked: {vr.summary()}",
                    validation=vr,
                )

        match artifact_type:
            case "requirement":
                return self._save_requirement(artifact_id, markdown, version_id)
            case "blueprint":
                return self._save_blueprint(artifact_id, markdown)
            case "work_order":
                wo_kwargs = dict(kwargs)
                if title and "title" not in wo_kwargs:
                    wo_kwargs["title"] = title
                return self._save_work_order(artifact_id, markdown, **wo_kwargs)
            case "feature":
                return self._save_feature(
                    artifact_id,
                    markdown,
                    title=title,
                    **kwargs,
                )
            case "artifact":
                return self._save_artifact(
                    artifact_id,
                    markdown,
                    title=title,
                    **kwargs,
                )
            case "system_diagram":
                return self._save_system_diagram(
                    artifact_id,
                    markdown,
                    title=title,
                    **kwargs,
                )
            case _:
                raise ValueError(f"Unknown artifact type: {artifact_type}")

    def _save_requirement(
        self,
        document_id: str,
        markdown: str,
        version_id: str | None,
    ) -> SaveResult:
        if self._validate:
            fidelity = validate_prosemirror_fidelity(markdown)
            if fidelity.has_warnings:
                return SaveResult(
                    success=False,
                    artifact_type="requirement",
                    artifact_id=document_id,
                    detail=f"ProseMirror fidelity: {fidelity.summary()}",
                    validation=fidelity,
                )
        resp = self._client.save_requirement(
            document_id,
            version_id=version_id,
            markdown=markdown,
            verify=True,
        )
        noop = _response_is_noop(resp)
        result = SaveResult(
            success=resp.ok,
            artifact_type="requirement",
            artifact_id=document_id,
            status_code=resp.status,
            detail=(
                "no-op (content unchanged)"
                if noop
                else (resp.body if not resp.ok else "")
            ),
            noop=noop,
        )
        if result.success:
            self._sync_collab(document_id, markdown, "requirement", result)
        return result

    def _save_blueprint(self, blueprint_id: str, markdown: str) -> SaveResult:
        if self._validate:
            fidelity = validate_prosemirror_fidelity(markdown)
            if fidelity.has_warnings:
                return SaveResult(
                    success=False,
                    artifact_type="blueprint",
                    artifact_id=blueprint_id,
                    detail=f"ProseMirror fidelity: {fidelity.summary()}",
                    validation=fidelity,
                )
        resp = self._client.save_blueprint(blueprint_id, markdown, verify=True)
        noop = _response_is_noop(resp)
        result = SaveResult(
            success=resp.ok,
            artifact_type="blueprint",
            artifact_id=blueprint_id,
            status_code=resp.status,
            detail=(
                "no-op (content unchanged)"
                if noop
                else (resp.body if not resp.ok else "")
            ),
            noop=noop,
        )
        if result.success:
            self._sync_collab(blueprint_id, markdown, "blueprint", result)
        return result

    def sync_collab(
        self,
        doc_id: str,
        markdown: str,
        doc_type: str,
    ) -> str:
        """Push content to the TipTap/Yjs collaborative editing layer.

        Use this when you need to sync editor state independently of
        :meth:`save` (e.g. after a direct REST call that bypassed
        ``ArtifactWriter``).

        Returns:
            Empty string on success, or a warning/error description.
        """
        token = getattr(self._client, "token", "") or ""
        if not token:
            logger.warning("Skipping collab sync: client has no token")
            return "client has no token"
        project_id = getattr(self._client, "project_id", "") or ""
        if not project_id:
            logger.warning("Skipping collab sync: client has no project_id")
            return "client has no project_id"
        try:
            conversion = markdown_to_prosemirror(markdown)
            pm_json = conversion.doc
            org_id = getattr(self._client, "org_id", "") or ""
            sync_result = sync_to_editor(
                project_id=project_id,
                doc_id=doc_id,
                doc_type=doc_type,
                pm_json=pm_json,
                token=token,
                org_id=org_id,
            )
            if not sync_result.success:
                logger.warning(
                    "Editor sync failed for %s %s: %s",
                    doc_type,
                    doc_id,
                    sync_result.detail,
                )
                return f"editor sync failed: {sync_result.detail}"
        except Exception as exc:
            logger.warning(
                "Editor sync error for %s %s: %s",
                doc_type,
                doc_id,
                exc,
            )
            return f"editor sync error: {exc}"
        return ""

    def _sync_collab(
        self,
        doc_id: str,
        markdown: str,
        doc_type: str,
        result: SaveResult,
    ) -> None:
        """Best-effort sync to the collaborative editor layer."""
        warning = self.sync_collab(doc_id, markdown, doc_type)
        if warning:
            # Preserve any pre-existing detail (e.g. the no-op marker)
            # so executors don't lose the "content unchanged" signal
            # just because collab sync hiccupped.
            prefix = f"{result.detail}; " if result.detail else ""
            result.detail = f"{prefix}[SYNC_WARNING] DB saved OK but {warning}"

    def _save_work_order(
        self,
        work_order_id: str,
        markdown: str,
        **kwargs: Any,
    ) -> SaveResult:
        """Save a work order via the v0.35.3 split write path.

        The legacy ``update_work_order`` composite was removed in the
        v0.35.3 alignment pass; callers must now route description
        and field updates through separate endpoints:

        - ``update_work_order_description`` — dedicated PATCH endpoint
          for the description body. Uses *save_source* / *agent_name*
          when present in *kwargs* so AI-driven writes are tagged
          correctly server-side.
        - ``update_work_orders([ops])`` — v2 op envelope for any
          other fields (title, status, wo_type, phase_id,
          blueprint_id, assignee_id, parent_id). Each field maps to
          one envelope op; all ops ride one round-trip so a partial
          failure reports as a single envelope HTTP status.

        When both writes are needed, the description PATCH runs first
        (mirrors the previous composite ordering). If the description
        write fails we short-circuit and surface that error; we never
        leave the WO with a "fields updated, description silently
        unchanged" state.
        """
        unrecognized = set(kwargs) - ALLOWED_WO_KWARGS
        if unrecognized:
            logger.warning("Unrecognized kwargs ignored: %s", unrecognized)

        actor_id = kwargs.get("actor_id")
        actor = kwargs.get("actor")
        save_source = kwargs.get("save_source", "UserEdit")
        agent_name = kwargs.get("agent_name")

        if not hasattr(self._client, "update_work_order_description"):
            raise ValueError(
                "Cannot save work orders: client has no "
                "update_work_order_description method"
            )

        desc_resp = None
        if markdown and markdown.strip():
            desc_resp = self._client.update_work_order_description(
                work_order_id,
                markdown,
                save_source=save_source,
                agent_name=agent_name,
            )
            if not desc_resp.ok:
                return SaveResult(
                    success=False,
                    artifact_type="work_order",
                    artifact_id=work_order_id,
                    status_code=desc_resp.status,
                    detail=desc_resp.body,
                )

        envelope_resp = self._apply_work_order_field_updates(
            work_order_id, kwargs, actor_id=actor_id, actor=actor
        )

        if envelope_resp is not None and not envelope_resp.ok:
            return SaveResult(
                success=False,
                artifact_type="work_order",
                artifact_id=work_order_id,
                status_code=envelope_resp.status,
                detail=(
                    f"description PATCH succeeded but envelope ops failed: "
                    f"{envelope_resp.body}"
                    if desc_resp is not None
                    else envelope_resp.body
                ),
            )

        last_resp = envelope_resp if envelope_resp is not None else desc_resp
        if last_resp is None:
            return SaveResult(
                success=False,
                artifact_type="work_order",
                artifact_id=work_order_id,
                detail=(
                    "No write performed: empty markdown and no field "
                    "kwargs provided."
                ),
            )

        return SaveResult(
            success=True,
            artifact_type="work_order",
            artifact_id=work_order_id,
            status_code=last_resp.status,
        )

    def _apply_work_order_field_updates(
        self,
        work_order_id: str,
        kwargs: dict[str, Any],
        *,
        actor_id: str | None,
        actor: dict | None,
    ) -> Any:
        """Build and submit envelope ops for non-description fields.

        Returns the envelope ``ApiResponse`` when ops were submitted,
        or ``None`` when no fields needed updating. Each field maps to
        a single op; the helper does NOT do any phase/assignee
        resolution — the caller is responsible for passing UUIDs.
        """
        from api_client_8090 import WOOperationType  # local import to dodge cycles

        ops: list[dict] = []
        target = {"work_order_id": work_order_id}

        if (title := kwargs.get("title")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.UPDATE_TITLE, {"title": title}, target
                )
            )
        if (status := kwargs.get("status")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.UPDATE_STATUS, {"status": status}, target
                )
            )
        if (wo_type := kwargs.get("wo_type")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.SET_TYPE, {"type": wo_type}, target
                )
            )
        if (parent_id := kwargs.get("parent_id")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.SET_PARENT,
                    {"parent_id": parent_id},
                    target,
                )
            )
        if (blueprint_id := kwargs.get("blueprint_id")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.LINK_BLUEPRINTS,
                    {"blueprint_ids": [blueprint_id]},
                    target,
                )
            )
        if (phase_id := kwargs.get("phase_id")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.SET_PHASE,
                    {"phase_id": phase_id},
                    target,
                )
            )
        if (assignee_id := kwargs.get("assignee_id")) is not None:
            ops.append(
                self._client._build_work_order_operation(
                    WOOperationType.SET_ASSIGNEE,
                    {"user_id": assignee_id},
                    target,
                )
            )

        if not ops:
            return None

        return self._client.update_work_orders(
            ops, actor_id=actor_id, actor=actor
        )

    def _save_feature(
        self,
        feature_id: str,
        markdown: str,
        *,
        title: str = "",
        **kwargs: Any,
    ) -> SaveResult:
        """Create a new feature in 8090.

        This method **always creates** a new feature node via
        ``create_feature``. If *feature_id* is supplied it is only used
        as a fallback identifier in the returned :class:`SaveResult` —
        the platform assigns the real ID.
        """
        if feature_id:
            logger.warning(
                "_save_feature always creates; provided artifact_id=%s is ignored",
                feature_id,
            )
        unrecognized = set(kwargs) - ALLOWED_FEATURE_KWARGS
        if unrecognized:
            logger.warning("Unrecognized kwargs ignored: %s", unrecognized)
        parent_id = kwargs.get("parent_id")
        resp = self._client.create_feature(title or "Untitled Feature", parent_id)
        if not resp.ok:
            return SaveResult(
                success=False,
                artifact_type="feature",
                artifact_id=feature_id,
                status_code=resp.status,
                detail=resp.body,
            )

        resp_data = resp.json()
        new_feature_id = feature_id or resp_data.get("id", "")
        result = SaveResult(
            success=True,
            artifact_type="feature",
            artifact_id=new_feature_id,
            status_code=resp.status,
        )

        if markdown and markdown.strip():
            doc_id = resp_data.get("requirements_document_id", "")
            if not doc_id:
                doc_id = self._find_requirement_doc_for_feature(
                    title or "Untitled Feature",
                )
            if doc_id:
                req_result = self._save_requirement(doc_id, markdown, version_id=None)
                if not req_result.success:
                    result.detail = (
                        f"Feature created but requirement save failed: "
                        f"{req_result.detail}"
                    )
            else:
                result.detail = (
                    "Feature created but could not locate requirement "
                    "document to save markdown content"
                )
                logger.warning(
                    "No requirements_document_id for feature %s",
                    new_feature_id,
                )

        return result

    def _find_requirement_doc_for_feature(self, title: str) -> str:
        """Fallback: search the requirements tree for a doc matching *title*."""
        try:
            resp = self._client.list_requirements_tree()
            if not resp.ok:
                return ""
            tree = resp.json()
            candidates = tree.get("feature_requirements", []) + tree.get(
                "overview_documents", []
            )
            for node in candidates:
                if node.get("title", "").strip() == title.strip():
                    return node.get("requirements_document_id", "")
        except Exception as exc:
            logger.warning("Requirement doc lookup failed: %s", exc)
        return ""

    def _save_artifact(
        self,
        artifact_id: str,
        content: str,
        *,
        title: str = "",
        **kwargs: Any,
    ) -> SaveResult:
        unrecognized = set(kwargs) - ALLOWED_ARTIFACT_KWARGS
        if unrecognized:
            logger.warning("Unrecognized kwargs ignored: %s", unrecognized)
        file_path = kwargs.get("file_path")
        parent_folder_id = kwargs.get("parent_folder_id")
        name = kwargs.get("name", title or "untitled.txt")
        if file_path:
            resp = self._client.upload_artifact(
                Path(file_path),
                name=name,
                parent_folder_id=parent_folder_id,
            )
        else:
            resp = self._client.upload_text_artifact(
                name,
                content,
                parent_folder_id=parent_folder_id,
            )
        data = resp.json() if resp.ok else {}
        return SaveResult(
            success=resp.ok,
            artifact_type="artifact",
            artifact_id=artifact_id or data.get("artifact_id", ""),
            status_code=resp.status,
            detail=resp.body if not resp.ok else "",
        )

    def _save_system_diagram(
        self,
        artifact_id: str,
        markdown: str,
        *,
        title: str = "",
        **kwargs: Any,
    ) -> SaveResult:
        unrecognized = set(kwargs) - ALLOWED_DIAGRAM_KWARGS
        if unrecognized:
            logger.warning("Unrecognized kwargs ignored: %s", unrecognized)
        diagram_skeleton = kwargs.get("diagram_skeleton", "")
        agent_instructions = kwargs.get("agent_instructions", "")
        if not title:
            raise ValueError("System diagram requires a title")
        if not diagram_skeleton:
            raise ValueError("System diagram requires a diagram_skeleton")
        resp = self._client.create_system_diagram(
            title,
            diagram_skeleton,
            agent_instructions,
        )
        if not resp.ok:
            return SaveResult(
                success=False,
                artifact_type="system_diagram",
                artifact_id=artifact_id,
                status_code=resp.status,
                detail=resp.body,
            )
        new_id = resp.json().get("blueprint_id", artifact_id)
        if markdown and markdown.strip():
            return self._save_blueprint(new_id, markdown)
        return SaveResult(
            success=True,
            artifact_type="system_diagram",
            artifact_id=new_id,
            status_code=resp.status,
        )

    def rename(self, entity_type: str, **kwargs: Any) -> SaveResult:
        """Rename an artifact or feature in 8090.

        Separate from :meth:`save` because renames share none of the
        content pipeline (no ProseMirror, no collab sync, no validation).

        Args:
            entity_type: ``"artifact"`` or ``"feature"``.
            **kwargs: For artifacts: ``artifact_id``, ``name``.
                For features: ``node_id``, ``title``.

        Raises:
            ValueError: If *entity_type* is unsupported.
        """
        match entity_type:
            case "artifact":
                artifact_id = kwargs.get("artifact_id")
                name = kwargs.get("name")
                if not artifact_id or not name:
                    raise ValueError(
                        "artifact rename requires 'artifact_id' and 'name' kwargs"
                    )
                # v0.32.0: 8090 API removed artifact rename; the client
                # raises NotImplementedError. Surface that as a structured
                # failure rather than letting it bubble through writers
                # that expect a SaveResult on every path.
                try:
                    resp = self._client.rename_artifact(
                        artifact_id=artifact_id,
                        name=name,
                    )
                except NotImplementedError as exc:
                    return SaveResult(
                        success=False,
                        artifact_type="artifact_rename",
                        artifact_id=artifact_id,
                        status_code=405,
                        detail=str(exc),
                    )
                return SaveResult(
                    success=resp.ok,
                    artifact_type="artifact_rename",
                    artifact_id=artifact_id,
                    status_code=resp.status,
                    detail=resp.body if not resp.ok else "",
                )
            case "feature":
                node_id = kwargs.get("node_id")
                title = kwargs.get("title")
                if not node_id or not title:
                    raise ValueError(
                        "feature rename requires 'node_id' and 'title' kwargs"
                    )
                resp = self._client.rename_feature(
                    node_id=node_id,
                    title=title,
                )
                return SaveResult(
                    success=resp.ok,
                    artifact_type="feature_rename",
                    artifact_id=node_id,
                    status_code=resp.status,
                    detail=resp.body if not resp.ok else "",
                )
            case _:
                raise ValueError(f"Unsupported rename entity: {entity_type}")

    @staticmethod
    def _run_validation(
        artifact_type: str,
        markdown: str,
        title: str,
    ) -> ValidationResult | None:
        """Run content validation for the given artifact type."""
        match artifact_type:
            case "requirement":
                return validate_requirement(markdown)
            case "blueprint":
                return validate_blueprint(markdown)
            case "blueprint_summary":
                return validate_blueprint_summary(markdown)
            case "work_order":
                return validate_work_order(title, markdown)
            case "overview":
                return validate_overview(markdown)
            case _:
                return None
