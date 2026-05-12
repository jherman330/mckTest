from __future__ import annotations

import json
import logging
import warnings
from dataclasses import dataclass
import uuid
from typing import Any, Literal, TYPE_CHECKING

import urllib.parse

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE, ApiResponse
from prosemirror import markdown_to_prosemirror_doc

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


@dataclass
class WorkOrderGroup:
    """A single phase group from the grouped work order list."""

    group_key: str
    group_label: str
    items: list[dict]
    total_count: int
    has_more: bool
    offset: int = 0


@dataclass
class GroupedWorkOrderResponse:
    """Response from ``list_work_orders_grouped``."""

    groups: list[WorkOrderGroup]
    total_count: int = 0
    group_by: str = "phase"

    def flatten(self) -> list[dict]:
        """Return all work orders as a flat list."""
        return [item for group in self.groups for item in group.items]


class WOOperationType:
    """Known v2 work-order operation types.

    Used as a constant bag for IDE autocompletion and documentation.
    The API validates the value server-side; no runtime enforcement here.
    """

    CREATE = "CreateWorkOrder"
    UPDATE_TITLE = "UpdateTitle"
    UPDATE_STATUS = "UpdateStatus"
    SET_TYPE = "SetType"
    # Server rejects ClearType at runtime (per
    # wo-update-ops-catalog.json fixture). Constant retained for
    # defensive parsing of any ClearType op the server might echo
    # back, but it is intentionally absent from ALL so callers
    # can't accidentally include it in an envelope batch.
    CLEAR_TYPE = "ClearType"
    SET_PHASE = "SetPhase"
    CLEAR_PHASE = "ClearPhase"
    SET_ASSIGNEE = "SetAssignee"
    CLEAR_ASSIGNEE = "ClearAssignee"
    SET_PARENT = "SetParent"
    CLEAR_PARENT = "ClearParent"
    ADD_BLOCKED_BY = "AddBlockedBy"
    REMOVE_BLOCKED_BY = "RemoveBlockedBy"
    REPLACE_BLOCKED_BY = "ReplaceBlockedBy"
    LINK_ARTIFACTS = "LinkArtifacts"
    UNLINK_ARTIFACT = "UnlinkArtifact"
    LINK_BLUEPRINTS = "LinkBlueprints"
    UNLINK_BLUEPRINT = "UnlinkBlueprint"
    LINK_REQUIREMENTS = "LinkRequirements"
    UNLINK_REQUIREMENT = "UnlinkRequirement"
    LINK_LABELS = "LinkLabels"
    UNLINK_LABEL = "UnlinkLabel"
    UPDATE_PRIORITY = "UpdatePriority"
    UPDATE_SORT_ORDER = "UpdateSortOrder"

    ALL = (
        CREATE,
        UPDATE_TITLE,
        UPDATE_STATUS,
        SET_TYPE,
        # CLEAR_TYPE intentionally excluded — server rejects at runtime.
        SET_PHASE,
        CLEAR_PHASE,
        SET_ASSIGNEE,
        CLEAR_ASSIGNEE,
        SET_PARENT,
        CLEAR_PARENT,
        ADD_BLOCKED_BY,
        REMOVE_BLOCKED_BY,
        REPLACE_BLOCKED_BY,
        LINK_ARTIFACTS,
        UNLINK_ARTIFACT,
        LINK_BLUEPRINTS,
        UNLINK_BLUEPRINT,
        LINK_REQUIREMENTS,
        UNLINK_REQUIREMENT,
        LINK_LABELS,
        UNLINK_LABEL,
        UPDATE_PRIORITY,
        UPDATE_SORT_ORDER,
    )


WorkOrderPriority = Literal[
    "no_priority",
    "low",
    "medium",
    "high",
    "urgent",
]
WORK_ORDER_PRIORITIES: tuple[str, ...] = (
    "no_priority",
    "low",
    "medium",
    "high",
    "urgent",
)
WorkOrderStatus = Literal[
    "backlog",
    "ready",
    "in_progress",
    "in_review",
    "blocked",
    "completed",
]
WORK_ORDER_STATUSES: tuple[str, ...] = (
    "backlog",
    "ready",
    "in_progress",
    "in_review",
    "blocked",
    "completed",
)
WorkOrderType = Literal[
    "build",
    "fix",
    "requirements",
    "blueprint",
    "artifact",
    "other",
]
WORK_ORDER_TYPES: tuple[str, ...] = (
    "build",
    "fix",
    "requirements",
    "blueprint",
    "artifact",
    "other",
)
LabelColor = Literal[
    "gray",
    "brown",
    "orange",
    "yellow",
    "green",
    "blue",
    "purple",
    "pink",
    "red",
]


def _resolve_request_id(request_id: str | None) -> str:
    """Return the given request_id or generate a new UUID."""
    return request_id or str(uuid.uuid4())


class WorkOrdersMixin(_MixinBase):
    @staticmethod
    def _build_comment_body(content: str) -> dict:
        """Build a comment payload with ProseMirror representation."""
        return {
            "content": content,
            "content_prosemirror": markdown_to_prosemirror_doc(content),
            "artifacts": [],
            "mentioned_user_ids": [],
            "mention_notification_data": None,
        }

    @staticmethod
    def _build_work_order_operation(
        operation_type: str,
        patch: dict,
        target: dict | None = None,
    ) -> dict:
        """Build a standard work-order operation envelope."""
        return {
            "operation_id": str(uuid.uuid4()),
            "operation_type": operation_type,
            "target": target or {},
            "patch": patch,
        }

    def _build_work_order_actor(
        self,
        actor: dict | None = None,
        actor_id: str | None = None,
    ) -> dict:
        """Build an actor payload compatible with work-order operation APIs.

        Resolves the actor identity in this priority order:

        1. ``actor`` dict (any of the three accepted shapes — see below).
        2. Explicit ``actor_id``.
        3. JWT ``sub`` claim from the bearer token configured on the
           client (best-effort; returns ``None`` for non-JWT tokens
           and tokens without a ``sub`` claim).

        Centralizing the JWT fallback here means every entry point
        that builds a work-order envelope (``update_work_orders``,
        ``create_work_order_v2``, the per-op convenience methods, the
        delete/restore/preflight endpoints, ``link_pull_request``)
        gets the same fallback for free, including direct callers of
        ``update_work_orders`` that previously had to thread the JWT
        lookup through the wrapper layer themselves.

        Accepted ``actor`` shapes:

        - ``{actor_type, actor_id}`` — the canonical v2 operation
          response shape.
        - ``{type, id}`` — the initialize-user / JWT profile shape.
        - ``{actor_type, id}`` — hybrid shape from some list endpoints.

        Raises:
            ValueError: when no actor identity can be resolved from
            any of the three sources. The error message names all
            three so operators can tell whether they need to pass an
            explicit identity or fix their token.
        """
        if actor:
            if "actor_type" in actor and "actor_id" in actor:
                return {
                    "actor_type": actor["actor_type"],
                    "actor_id": actor["actor_id"],
                }
            if "type" in actor and "id" in actor:
                return {"actor_type": actor["type"], "actor_id": actor["id"]}
            if "actor_type" in actor and "id" in actor:
                return {"actor_type": actor["actor_type"], "actor_id": actor["id"]}
        if not actor_id:
            actor_id = self._actor_id_from_bearer_token()
        if not actor_id:
            raise ValueError(
                "No actor identity could be resolved for the work-order "
                "operation. Pass actor (dict with actor_type+actor_id), "
                "actor_id (UUID), or ensure the client was constructed "
                "with a Cognito access token whose JWT 'sub' claim is "
                "the user UUID. Enable DEBUG logging on the "
                "_mixin_work_orders logger to see the underlying decode "
                "failure if a token is present."
            )
        return {
            "actor_type": "User",
            "actor_id": actor_id,
        }

    def _actor_id_from_bearer_token(self) -> str | None:
        """Best-effort Cognito user id from the client's JWT ``sub`` claim.

        Returns ``None`` when no token is present, when the token cannot
        be decoded, or when the payload lacks a usable ``sub`` claim.
        Decode failures are logged at DEBUG with the truncated exception
        text — the upstream caller (typically
        :meth:`create_full_work_order` or one of the v2 op wrappers)
        raises a ``ValueError`` that names actor resolution as the
        problem, so the operator gets actionable guidance even though
        this method itself swallows the underlying exception.

        We deliberately do not log at WARNING/ERROR here because a
        token without a ``sub`` claim is also a legitimate code path
        (e.g. the X-App-Key auth surface used by ``submit_feedback``)
        and we don't want to spam logs for benign cases.
        """
        if not getattr(self, "_token", ""):
            return None
        try:
            from jwt_utils import decode_jwt_payload

            sub = decode_jwt_payload(self._token).get("sub")
            return sub if isinstance(sub, str) and sub else None
        except ValueError as exc:
            # Truncate to keep the log line readable and avoid leaking
            # any token fragments that the underlying decoder might
            # have included in its message.
            logger.debug(
                "Could not decode bearer token to extract JWT 'sub' "
                "claim for actor_id fallback: %s",
                str(exc)[:200],
            )
            return None

    def list_work_orders_grouped(
        self,
        *,
        status: str | None = None,
        group_limit: int = 50,
        global_offset: int = 0,
    ) -> ApiResponse:
        """List work orders grouped by phase.

        Returns a ``GroupedWorkOrderResponse`` accessible via
        ``parse_grouped_work_orders()``. The raw JSON is still available
        in ``ApiResponse.body``.

        Args:
            status: Filter by work order status (e.g. ``"backlog"``).
            group_limit: Max items per group (default 50).
            global_offset: Pagination offset across all groups.
        """
        qs: dict[str, str | int] = {
            "view": "table",
            "groupBy": "phase",
            "loadingMode": "exhaust",
            "groupLimit": group_limit,
            "globalOffset": global_offset,
        }
        if status:
            qs["status"] = status
        params = urllib.parse.urlencode(qs)
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/list/grouped?{params}"
        )
        return self._request("GET", url)

    @staticmethod
    def parse_grouped_work_orders(resp: ApiResponse) -> GroupedWorkOrderResponse:
        """Parse a ``list_work_orders_grouped`` response into typed dataclasses."""
        data = resp.json()
        groups = [
            WorkOrderGroup(
                group_key=g.get("group_key", ""),
                group_label=g.get("group_label", ""),
                items=g.get("items", []),
                total_count=g.get("total_count", 0),
                has_more=g.get("has_more", False),
                offset=g.get("offset", 0),
            )
            for g in data.get("groups", [])
        ]
        return GroupedWorkOrderResponse(
            groups=groups,
            total_count=data.get("total_count", 0),
            group_by=data.get("group_by", "phase"),
        )

    def get_work_order(self, work_order_id: str) -> ApiResponse:
        """Read a single work order by UUID."""
        url = f"{API_BASE}/planner/{self._project_id}/work-orders/{work_order_id}"
        return self._request("GET", url)

    def create_work_order_v2(
        self,
        title: str,
        markdown: str,
        status: str = "backlog",
        *,
        wo_type: str | None = None,
        phase_id: str | None = None,
        blueprint_id: str | None = None,
        assignee_id: str | None = None,
        parent_id: str | None = None,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Create a work order using the `/v2/project/{project_id}/work-orders/create` endpoint.

        This is the operation-based create flow used by the web app runtime.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/create"
        patch: dict = {
            "title": title,
            "status": status,
            "description_markdown": markdown,
            "description_prosemirror": markdown_to_prosemirror_doc(markdown),
        }
        if wo_type is not None:
            patch["type"] = wo_type
        if phase_id is not None:
            patch["phase_id"] = phase_id
        if assignee_id is not None:
            patch["assignee_id"] = assignee_id
        if parent_id is not None:
            patch["parent_id"] = parent_id
        if blueprint_id is not None:
            patch["blueprint_ids"] = [blueprint_id]

        operation = self._build_work_order_operation(
            "CreateWorkOrder",
            patch,
            target={},
        )
        body = {
            "request_id": _resolve_request_id(request_id),
            "actor": self._build_work_order_actor(actor=actor, actor_id=actor_id),
            "operations": [operation],
        }
        return self._request("POST", url, body)

    def update_work_orders(
        self,
        operations: list[dict],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Submit one or more work-order operation updates."""
        if not operations:
            raise ValueError("operations is required and cannot be empty")
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/update"
        body = {
            "request_id": _resolve_request_id(request_id),
            "actor": self._build_work_order_actor(actor=actor, actor_id=actor_id),
            "operations": operations,
        }
        return self._request("POST", url, body)

    def update_work_order_status(
        self,
        work_order_id: str,
        status: str,
    ) -> ApiResponse:
        """Deprecated — use :meth:`set_status` instead.

        The legacy ``PUT /planner/{pid}/work-orders/{id}/status`` path is
        routed through the v2 ``UpdateStatus`` op. The v2 envelope
        response shape differs from the legacy response: callers that
        relied on a flat work-order body in the response should migrate
        to ``set_status`` and inspect ``results[0].status``.
        """
        warnings.warn(
            "update_work_order_status() is deprecated — use set_status(). "
            "Routing through the v2 UpdateStatus op envelope.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.set_status(work_order_id, status)  # type: ignore[arg-type]

    def assign_work_order(
        self,
        work_order_id: str,
        assignee_user_id: str,
    ) -> ApiResponse:
        """Deprecated — use :meth:`set_assignee` instead.

        Routes through the v2 ``SetAssignee`` op.
        """
        warnings.warn(
            "assign_work_order() is deprecated — use set_assignee(). "
            "Routing through the v2 SetAssignee op envelope.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.set_assignee(work_order_id, assignee_user_id)

    def unassign_work_order(
        self,
        work_order_id: str,
    ) -> ApiResponse:
        """Deprecated — use :meth:`clear_assignee` instead.

        Routes through the v2 ``ClearAssignee`` op.
        """
        warnings.warn(
            "unassign_work_order() is deprecated — use clear_assignee(). "
            "Routing through the v2 ClearAssignee op envelope.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.clear_assignee(work_order_id)

    def update_work_order_phase(
        self,
        work_order_id: str,
        phase_number: int,
    ) -> ApiResponse:
        """Deprecated — use :meth:`set_phase` (with phase_id) instead.

        The v2 ``SetPhase`` op takes a phase **UUID**, not a 1-based
        ``phase_number``. This shim resolves *phase_number* to a
        ``phase_id`` via :meth:`list_phases` before routing through
        ``set_phase``. The extra GET makes this shim slower than calling
        :meth:`set_phase` directly with a known UUID.
        """
        warnings.warn(
            "update_work_order_phase() is deprecated — use set_phase(work_order_id, phase_id). "
            "The v2 op envelope takes phase_id (UUID), not phase_number.",
            DeprecationWarning,
            stacklevel=2,
        )
        phases_resp = self.list_phases()
        if not phases_resp.ok:
            return phases_resp
        phases = phases_resp.json()
        if isinstance(phases, dict):
            phases = phases.get("phases", phases.get("items", []))
        match = next(
            (p for p in phases if p.get("number") == phase_number),
            None,
        )
        if match is None:
            return self._make_response(
                404,
                json.dumps(
                    {
                        "error": (
                            f"phase_number {phase_number} not found among "
                            f"{len(phases)} project phases."
                        )
                    }
                ),
                recovery_hint=(
                    "List phases via list_phases() and pass the matching "
                    "phase id directly to set_phase()."
                ),
            )
        return self.set_phase(work_order_id, match["id"])

    def update_work_order_sequence(
        self,
        work_order_id: str,
        phase_id: str | None,
        sequence_number: int | None,
    ) -> ApiResponse:
        """Removed — use :meth:`set_sort_order` instead.

        The v2 envelope replaced absolute ``sequence_number`` ordering
        with relative ``after_id`` / ``before_id`` positioning. There
        is no clean translation: ``sequence_number`` was a 1-based
        per-phase index, while ``set_sort_order`` accepts sibling work
        order UUIDs. Migrating callers must look up the desired
        neighbor IDs from the grouped list response and pass them
        explicitly.
        """
        raise NotImplementedError(
            "update_work_order_sequence() has been removed. The v2 envelope "
            "uses relative ordering (after_id / before_id) instead of an "
            "absolute sequence_number. Use set_sort_order(work_order_id, "
            "after_id=..., before_id=...) with the desired neighbor UUIDs."
        )

    def bulk_update_work_order_status(
        self,
        work_order_ids: list[str],
        status: str,
    ) -> ApiResponse:
        """Bulk update work-order status."""
        if not work_order_ids:
            raise ValueError("work_order_ids is required")
        url = f"{API_BASE}/planner/{self._project_id}/work-orders/bulk/status"
        body = {"work_order_ids": work_order_ids, "status": status}
        return self._request("POST", url, body)

    def bulk_assign_work_orders(
        self,
        work_order_ids: list[str],
        assignee_user_id: str | None = None,
    ) -> ApiResponse:
        """Bulk assign work orders.

        Omit ``assignee_user_id`` to clear assignments for selected work orders.
        """
        if not work_order_ids:
            raise ValueError("work_order_ids is required")
        url = f"{API_BASE}/planner/{self._project_id}/work-orders/bulk/assign"
        body: dict[str, Any] = {"work_order_ids": work_order_ids}
        if assignee_user_id is not None:
            body["assignee_user_id"] = assignee_user_id
        return self._request("POST", url, body)

    def bulk_update_work_order_phase(
        self,
        work_order_ids: list[str],
        phase_id: str | None = None,
    ) -> ApiResponse:
        """Bulk update work-order phase.

        Omit ``phase_id`` (or pass ``None``) to clear phase.
        """
        if not work_order_ids:
            raise ValueError("work_order_ids is required")
        url = f"{API_BASE}/planner/{self._project_id}/work-orders/bulk/phase"
        body: dict[str, Any] = {"work_order_ids": work_order_ids}
        if phase_id is not None:
            body["phase_id"] = phase_id
        return self._request("POST", url, body)

    def bulk_delete_work_orders(
        self,
        work_order_ids: list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Bulk delete work orders."""
        if not work_order_ids:
            raise ValueError("work_order_ids is required")
        url = f"{API_BASE}/planner/{self._project_id}/work-orders/bulk/delete"
        body: dict = {"work_order_ids": work_order_ids}
        if request_id is not None:
            body["request_id"] = request_id
        if actor is not None or actor_id is not None:
            body["actor"] = self._build_work_order_actor(actor=actor, actor_id=actor_id)
        return self._request("POST", url, body)

    def delete_work_order_preflight(
        self,
        work_order_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Prepare a work-order delete operation."""
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/{work_order_id}/delete-preflight"
        body = {
            "request_id": _resolve_request_id(request_id),
            "actor": self._build_work_order_actor(actor=actor, actor_id=actor_id),
        }
        return self._request("POST", url, body)

    def delete_work_order_execute(
        self,
        work_order_id: str,
        confirmation_token: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Execute a work-order delete operation."""
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/{work_order_id}/delete-execute"
        body = {
            "request_id": _resolve_request_id(request_id),
            "actor": self._build_work_order_actor(actor=actor, actor_id=actor_id),
            "confirmation_token": confirmation_token,
        }
        return self._request("POST", url, body)

    def restore_work_order(
        self,
        work_order_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Restore a deleted work order."""
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/{work_order_id}/restore"
        body = {
            "request_id": _resolve_request_id(request_id),
            "actor": self._build_work_order_actor(actor=actor, actor_id=actor_id),
        }
        return self._request("POST", url, body)

    def get_phase_configuration(self) -> ApiResponse:
        """Get phase configuration for the project."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/work-orders/phases/configuration"
        )
        return self._request("GET", url)

    def get_assignee_options(
        self,
        *,
        offset: int = 0,
        limit: int = 25,
    ) -> ApiResponse:
        """Get available assignee options for work order filters."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/attribute-options/assignees"
            f"?{urllib.parse.urlencode({'offset': offset, 'limit': limit})}"
        )
        return self._request("GET", url)

    def get_phase_options(
        self,
        *,
        offset: int = 0,
        limit: int = 25,
    ) -> ApiResponse:
        """Get available phase options for work order filters."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/attribute-options/phases"
            f"?{urllib.parse.urlencode({'offset': offset, 'limit': limit})}"
        )
        return self._request("GET", url)

    def create_work_order(
        self,
        title: str,
        markdown: str,
        status: str = "backlog",
        *,
        parent_id: str | None = None,
    ) -> ApiResponse:
        """Create a new work order.

        .. deprecated::
            Use :meth:`create_work_order_v2` for new integrations.

        Args:
            title: Work order title.
            markdown: Description in markdown (converted to ProseMirror
                automatically).
            status: Initial status (default ``"backlog"``).
            parent_id: Parent work order UUID for creating child work
                orders.  Omit or pass ``None`` for top-level work orders.

        Returns:
            Response with the created work order (includes ``id`` and
                ``work_order_number``).
        """
        url = f"{API_BASE}/planner/{self._project_id}/work-orders/"
        body: dict = {
            "title": title,
            "description": markdown,
            "description_prosemirror": markdown_to_prosemirror_doc(markdown),
            "project_id": self._project_id,
            "status": status,
            "implementation_plan": {"files": []},
        }
        if parent_id is not None:
            body["parent_id"] = parent_id
        return self._request("POST", url, body)

    def create_full_work_order(
        self,
        title: str,
        markdown: str,
        *,
        status: str = "backlog",
        phase_id: str | None = None,
        blueprint_id: str | None = None,
        assignee_id: str | None = None,
        wo_type: str | None = None,
        parent_id: str | None = None,
        actor_id: str | None = None,
        actor: dict | None = None,
        request_id: str | None = None,
    ) -> ApiResponse:
        """Create a work order and configure phase and assignee.

        Convenience wrapper that calls :meth:`create_work_order_v2`
        followed by :meth:`set_phase` and/or :meth:`set_assignee` when
        *phase_id* or *assignee_id* are provided. Each follow-up is
        issued as a separate v2 envelope op (one round-trip per field)
        so the failure surface stays per-op.

        Both *phase_id* and *assignee_id* are UUID-only — the v2
        envelope does not accept human-friendly identifiers (phase
        number, name, email). Resolve them on the caller side via
        :meth:`list_phases` and :meth:`get_assignee_options` if you
        only have a user-facing label.

        v2 create requires an actor. Pass *actor* / *actor_id*, or use
        a bearer token whose JWT includes a ``sub`` claim (typical
        Cognito).

        Returns the response from :meth:`create_work_order_v2`
        (contains ``id`` and ``work_order_number`` when successful).
        If a follow-up phase/assignee op fails, the original create
        response is returned with a ``_verify_warning`` annotation so
        the caller knows which side-effects partially landed.
        """
        eff_actor_id = actor_id
        eff_actor = actor
        if eff_actor is None and eff_actor_id is None:
            eff_actor_id = self._actor_id_from_bearer_token()
        if eff_actor is None and eff_actor_id is None:
            # Three distinct upstream causes funnel through this branch:
            # (1) caller passed neither actor nor actor_id and no token
            #     was configured on the client,
            # (2) a token was configured but it isn't a JWT (e.g. the
            #     X-App-Key value the feedback endpoint uses), so the
            #     decoder raised and _actor_id_from_bearer_token logged
            #     at DEBUG and returned None,
            # (3) the token decoded fine but had no 'sub' claim
            #     (atypical for Cognito but possible for re-issued or
            #     downscoped tokens).
            # Naming all three keeps operators from chasing the wrong
            # one — the most common in practice is (2).
            raise ValueError(
                "create_full_work_order could not resolve an actor identity. "
                "Pass actor_id (UUID), actor ({actor_type, actor_id}), or "
                "ensure the client was constructed with a Cognito access "
                "token whose JWT 'sub' claim is the user UUID. "
                "Enable DEBUG logging on the api_client_8090 logger to see "
                "the underlying decode failure if a token is present."
            )
        resp = self.create_work_order_v2(
            title,
            markdown,
            status,
            wo_type=wo_type,
            blueprint_id=blueprint_id,
            parent_id=parent_id,
            actor_id=eff_actor_id,
            actor=eff_actor,
            request_id=request_id,
        )
        if not resp.ok:
            return resp

        wo_id = resp.json().get("id")
        if not wo_id:
            return resp

        followup_failures: list[str] = []
        if phase_id is not None:
            phase_resp = self.set_phase(
                wo_id,
                phase_id,
                actor_id=eff_actor_id,
                actor=eff_actor,
            )
            if not phase_resp.ok:
                logger.warning(
                    "Work order created but set_phase failed: %s",
                    phase_resp.status,
                )
                followup_failures.append(
                    f"set_phase (HTTP {phase_resp.status})"
                )
        if assignee_id is not None:
            assignee_resp = self.set_assignee(
                wo_id,
                assignee_id,
                actor_id=eff_actor_id,
                actor=eff_actor,
            )
            if not assignee_resp.ok:
                logger.warning(
                    "Work order created but set_assignee failed: %s",
                    assignee_resp.status,
                )
                followup_failures.append(
                    f"set_assignee (HTTP {assignee_resp.status})"
                )

        if followup_failures:
            resp = self._make_response(
                status=resp.status,
                body=json.dumps(
                    {
                        **resp.json(),
                        "_verify_warning": (
                            "Work order created but follow-up op(s) failed: "
                            + ", ".join(followup_failures)
                            + ". Phase or assignee may not be set. "
                            "Check the 8090 UI to confirm."
                        ),
                    }
                ),
                recovery_hint=(
                    "Work order was created successfully but a follow-up "
                    "op (phase/assignee) failed. Retry the failed op "
                    "(set_phase / set_assignee) directly or check the "
                    "8090 UI."
                ),
            )
        return resp

    def get_work_order_activity(
        self,
        work_order_id: str,
    ) -> ApiResponse:
        """Get the activity feed for a work order.

        Returns mutations (field changes) and comments interleaved
        chronologically.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/activity"
        )
        return self._request("GET", url)

    def create_work_order_comment(
        self,
        work_order_id: str,
        content: str,
    ) -> ApiResponse:
        """Add a comment to a work order.

        Both plain text and ProseMirror representations are sent.
        ProseMirror is generated automatically from the plain text.

        Args:
            work_order_id: Work order UUID.
            content: Comment text (plain text or markdown).
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/comments"
        )
        return self._request("POST", url, self._build_comment_body(content))

    def edit_work_order_comment(
        self,
        work_order_id: str,
        comment_id: str,
        content: str,
    ) -> ApiResponse:
        """Edit a comment on a work order.

        Args:
            work_order_id: Work order UUID.
            comment_id: Comment UUID to edit.
            content: Updated comment text.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/comments/{comment_id}"
        )
        return self._request("PUT", url, self._build_comment_body(content))

    def delete_work_order_comment(
        self,
        work_order_id: str,
        comment_id: str,
    ) -> ApiResponse:
        """Delete a comment from a work order.

        Args:
            work_order_id: Work order UUID.
            comment_id: Comment UUID to delete.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/comments/{comment_id}"
        )
        return self._request("DELETE", url)

    def get_work_order_detail(self, work_order_id: str) -> ApiResponse:
        """Get full work order detail including context links and relationships.

        Returns the canonical work order representation with fields not
        available on the legacy planner GET endpoint:

        - ``linked_contexts`` — array of ``{context_type, context_entity_id,
          context_entity_title, artifact_type, file_type}``
        - ``labels`` — array of Label objects
        - ``relationships`` — ``{parent, children, blocking, blocked_by}``
        - ``linked_pull_requests`` — array of PR link objects
        - ``latest_description_version_id`` / ``latest_description_version_number``
        - ``priority`` — one of ``no_priority``, ``low``, ``medium``,
          ``high``, ``critical``
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/detail"
        )
        return self._request("GET", url)

    def update_work_order_description(
        self,
        work_order_id: str,
        description: str,
        *,
        save_source: Literal["UserEdit", "AgentEdit", "Repair"] = "UserEdit",
        agent_name: str | None = None,
    ) -> ApiResponse:
        """Update only the description of a work order.

        Uses the dedicated ``PATCH /v2/.../work-orders/{id}/description``
        endpoint (v0.29.0+); description is NOT in the v2 op envelope.

        Args:
            work_order_id: Work order UUID.
            description: New markdown description. The ProseMirror
                representation is generated automatically and sent
                alongside (the server stores both forms; ProseMirror
                is canonical for the editor).
            save_source: Provenance marker. v0.35.3 enum:
                - ``"UserEdit"`` (default) — human-driven edit. Use
                  this for normal interactive saves.
                - ``"Repair"`` — auto-save sync from a ProseMirror
                  reconciliation pass. The UI sets this when content
                  is saved as part of an editor sync rather than a
                  user keystroke.
                - ``"AgentEdit"`` — agent-driven edit. When set, you
                  MUST also pass *agent_name* (the agent identifier,
                  e.g. ``"work-orders-agent"``).
            agent_name: Required when ``save_source="AgentEdit"``;
                otherwise must be ``None``. Sent as ``null`` in the
                request body when omitted.

        Note (wire contract — v0.35.3, verified 2026-05-08):
            Body keys are ``content_markdown`` / ``content_prosemirror``.
            Earlier plugin versions sent ``description`` /
            ``description_prosemirror`` and a fallback ``save_source``
            of ``"User"`` / ``"Agent"``; the live server returns 422
            for both — legacy body keys are silently ignored, then
            "field required" fires for the missing canonical names,
            and the legacy enum values trigger ``literal_error``.
            GET responses still return ``description_markdown`` /
            ``description_json`` (read/write key asymmetry is by
            design). Probe capture:
            ``.agents/work/20260508_1508-description-patch-probe.json``.
        """
        if save_source == "AgentEdit" and not agent_name:
            raise ValueError(
                "save_source='AgentEdit' requires agent_name "
                "(e.g. 'work-orders-agent')"
            )
        if save_source != "AgentEdit" and agent_name is not None:
            raise ValueError(
                "agent_name must be None unless save_source='AgentEdit'"
            )
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/description"
        )
        body = {
            "content_markdown": description,
            "content_prosemirror": markdown_to_prosemirror_doc(description),
            "save_source": save_source,
            "agent_name": agent_name,
        }
        return self._request("PATCH", url, body)

    # ------------------------------------------------------------------
    # PR Linkage (GitHub Integration)
    # ------------------------------------------------------------------

    def list_linked_pull_requests(
        self,
        work_order_id: str,
    ) -> ApiResponse:
        """List pull requests linked to a work order.

        Requires a connected GitHub repo on the 8090 project.

        Args:
            work_order_id: Work order UUID.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/{work_order_id}/github-linkage/prs"
        )
        return self._request("GET", url)

    def link_pull_request(self, *args, **kwargs) -> ApiResponse:
        """Removed — PR linkage is read-only on the v0.35.3 server.

        The server returns 405 for ``POST /github-linkage/pr``. The
        canonical link/unlink flow is the GitHub webhook integration
        plus the PR description key (e.g. ``WO-7`` mention auto-links
        the PR via webhook, removing the mention auto-unlinks). This
        plugin can only **read** the resulting links via
        :meth:`list_linked_pull_requests`.
        """
        raise NotImplementedError(
            "link_pull_request has been removed: the v0.35.3 server returns "
            "405 for write attempts on /github-linkage/pr. PR links are "
            "managed by the GitHub webhook integration (mention WO-N in the "
            "PR description to link, remove the mention to unlink). Use "
            "list_linked_pull_requests() to read existing links."
        )

    def unlink_pull_request(self, *args, **kwargs) -> ApiResponse:
        """Removed — PR linkage is read-only. See :meth:`link_pull_request`."""
        raise NotImplementedError(
            "unlink_pull_request has been removed: the v0.35.3 server returns "
            "405 for write attempts on /github-linkage/pr. Remove the WO-N "
            "mention from the PR description to unlink via the GitHub webhook."
        )

    # ------------------------------------------------------------------
    # v2 Operation Convenience Methods
    # ------------------------------------------------------------------

    def _single_wo_operation(
        self,
        work_order_id: str,
        operation_type: str,
        patch: dict,
        *,
        target_extra: dict | None = None,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Submit a single v2 work-order operation.

        Actor resolution (including the JWT ``sub`` fallback) lives in
        :meth:`_build_work_order_actor`, which ``update_work_orders``
        invokes — there is no need to pre-resolve the actor here.
        """
        target = {"work_order_id": work_order_id}
        if target_extra:
            target.update(target_extra)
        op = self._build_work_order_operation(operation_type, patch, target)
        return self.update_work_orders(
            [op],
            actor_id=actor_id,
            actor=actor,
        )

    def add_dependency(
        self,
        work_order_id: str,
        blocked_by: str | list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Add one or more blocking dependencies (AddBlockedBy).

        The v2 envelope ``AddBlockedBy`` op takes one blocker per
        operation: ``patch: {"blocker_work_order_id": "<uuid>"}``.
        When *blocked_by* is a list, this method emits one
        ``AddBlockedBy`` op per id within a single envelope.

        Args:
            work_order_id: Work order UUID to add blockers to.
            blocked_by: Single blocker UUID or a list of UUIDs.

        Raises:
            ValueError: If ``blocked_by`` is an empty list.
        """
        ids = [blocked_by] if isinstance(blocked_by, str) else list(blocked_by)
        if not ids:
            raise ValueError("blocked_by cannot be empty")
        ops = [
            self._build_work_order_operation(
                WOOperationType.ADD_BLOCKED_BY,
                {"blocker_work_order_id": bid},
                {"work_order_id": work_order_id},
            )
            for bid in ids
        ]
        # Actor resolution (incl. JWT 'sub' fallback) lives in
        # _build_work_order_actor, called by update_work_orders.
        return self.update_work_orders(
            ops, actor_id=actor_id, actor=actor
        )

    def remove_dependency(
        self,
        work_order_id: str,
        blocked_by_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Remove a blocking dependency (RemoveBlockedBy).

        Patch field is ``blocker_work_order_id`` in ``patch`` (not in
        ``target``), per the v2 envelope contract documented in
        ``wo-update-ops-catalog.json``.
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.REMOVE_BLOCKED_BY,
            {"blocker_work_order_id": blocked_by_id},
            actor_id=actor_id,
            actor=actor,
        )

    def replace_dependencies(
        self,
        work_order_id: str,
        blocker_work_order_ids: list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Replace the full set of blockers (ReplaceBlockedBy).

        Replaces the existing blocker set with *blocker_work_order_ids*.
        Pass an empty list to clear all blockers.
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.REPLACE_BLOCKED_BY,
            {"blocker_work_order_ids": list(blocker_work_order_ids)},
            actor_id=actor_id,
            actor=actor,
        )

    def link_blueprints(
        self,
        work_order_id: str,
        blueprint_ids: list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Link one or more blueprints to a work order (LinkBlueprints)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.LINK_BLUEPRINTS,
            {"blueprint_ids": blueprint_ids},
            actor_id=actor_id,
            actor=actor,
        )

    def unlink_blueprint(
        self,
        work_order_id: str,
        blueprint_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Unlink a blueprint from a work order (UnlinkBlueprint).

        Per ``wo-update-ops-catalog.json`` and corroborated by the
        confirmed ``UnlinkLabel`` shape (live probe 2026-05-08), the
        unlink ops put the singular id in ``patch``, NOT in ``target``.
        ``target_extra={"blueprint_id": ...}`` returned 422 prior to
        this fix.
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UNLINK_BLUEPRINT,
            {"blueprint_id": blueprint_id},
            actor_id=actor_id,
            actor=actor,
        )

    def link_artifacts(
        self,
        work_order_id: str,
        artifact_ids: list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Link one or more artifacts to a work order (LinkArtifacts)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.LINK_ARTIFACTS,
            {"artifact_ids": artifact_ids},
            actor_id=actor_id,
            actor=actor,
        )

    def unlink_artifact(
        self,
        work_order_id: str,
        artifact_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Unlink an artifact from a work order (UnlinkArtifact).

        See :meth:`unlink_blueprint` for the patch-vs-target rationale.
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UNLINK_ARTIFACT,
            {"artifact_id": artifact_id},
            actor_id=actor_id,
            actor=actor,
        )

    def link_requirements(
        self,
        work_order_id: str,
        requirement_ids: list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Link one or more requirements to a work order (LinkRequirements).

        Note:
            The v0.35.3 catalog (``wo-update-ops-catalog.json``)
            documents the patch field as
            ``requirements_document_ids`` (plural array). This
            replaces an older comment in this file claiming
            ``requirements_ids`` was the canonical name; that
            assertion was based on a different probe and does not
            match the documented v0.35.3 envelope.
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.LINK_REQUIREMENTS,
            {"requirements_document_ids": list(requirement_ids)},
            actor_id=actor_id,
            actor=actor,
        )

    def unlink_requirement(
        self,
        work_order_id: str,
        requirement_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Unlink a requirement from a work order (UnlinkRequirement).

        Per the v0.35.3 envelope catalog, the patch carries
        ``requirements_document_id`` (singular); see
        :meth:`unlink_blueprint` for the patch-vs-target rationale.
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UNLINK_REQUIREMENT,
            {"requirements_document_id": requirement_id},
            actor_id=actor_id,
            actor=actor,
        )

    def link_labels(
        self,
        work_order_id: str,
        label_ids: list[str],
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Link labels to a work order (LinkLabels)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.LINK_LABELS,
            {"label_ids": label_ids},
            actor_id=actor_id,
            actor=actor,
        )

    def unlink_label(
        self,
        work_order_id: str,
        label_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Unlink a label from a work order (UnlinkLabel).

        Live probe 2026-05-08 confirmed the server requires
        ``label_id`` in ``patch``; the previous shape with the id in
        ``target`` returned 422 ("label_id field required").
        """
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UNLINK_LABEL,
            {"label_id": label_id},
            actor_id=actor_id,
            actor=actor,
        )

    # -- Field setters via the v2 envelope -----------------------------

    def update_title(
        self,
        work_order_id: str,
        title: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Update a work order's title (UpdateTitle)."""
        if not title or not title.strip():
            raise ValueError("title must be a non-empty string")
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UPDATE_TITLE,
            {"title": title},
            actor_id=actor_id,
            actor=actor,
        )

    def set_status(
        self,
        work_order_id: str,
        status: WorkOrderStatus,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Update a work order's status (UpdateStatus).

        Args:
            status: One of ``backlog``, ``ready``, ``in_progress``,
                ``in_review``, ``blocked``, ``completed``.
        """
        if status not in WORK_ORDER_STATUSES:
            raise ValueError(
                f"status must be one of {WORK_ORDER_STATUSES!r}, got {status!r}"
            )
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UPDATE_STATUS,
            {"status": status},
            actor_id=actor_id,
            actor=actor,
        )

    def set_type(
        self,
        work_order_id: str,
        wo_type: WorkOrderType,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Set a work order's type (SetType).

        Args:
            wo_type: One of ``build``, ``fix``, ``requirements``,
                ``blueprint``, ``artifact``, ``other``.

        Note:
            ``ClearType`` exists in the operation enum but is rejected
            at runtime with "Clearing work order type is not allowed.
            Use SetType to change the type." The plugin therefore
            does not expose a ``clear_type`` helper.
        """
        if wo_type not in WORK_ORDER_TYPES:
            raise ValueError(
                f"wo_type must be one of {WORK_ORDER_TYPES!r}, got {wo_type!r}"
            )
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.SET_TYPE,
            {"type": wo_type},
            actor_id=actor_id,
            actor=actor,
        )

    def set_phase(
        self,
        work_order_id: str,
        phase_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Assign a work order to a phase (SetPhase)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.SET_PHASE,
            {"phase_id": phase_id},
            actor_id=actor_id,
            actor=actor,
        )

    def clear_phase(
        self,
        work_order_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Clear the phase assignment from a work order (ClearPhase)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.CLEAR_PHASE,
            {},
            actor_id=actor_id,
            actor=actor,
        )

    def set_assignee(
        self,
        work_order_id: str,
        user_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Assign a work order to a user (SetAssignee)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.SET_ASSIGNEE,
            {"user_id": user_id},
            actor_id=actor_id,
            actor=actor,
        )

    def clear_assignee(
        self,
        work_order_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Clear the assignee from a work order (ClearAssignee)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.CLEAR_ASSIGNEE,
            {},
            actor_id=actor_id,
            actor=actor,
        )

    def set_parent(
        self,
        work_order_id: str,
        parent_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Set a work order's parent (SetParent)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.SET_PARENT,
            {"parent_id": parent_id},
            actor_id=actor_id,
            actor=actor,
        )

    def clear_parent(
        self,
        work_order_id: str,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Detach a work order from its parent (ClearParent)."""
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.CLEAR_PARENT,
            {},
            actor_id=actor_id,
            actor=actor,
        )

    def set_sort_order(
        self,
        work_order_id: str,
        *,
        after_id: str | None = None,
        before_id: str | None = None,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Reposition a work order relative to siblings (UpdateSortOrder).

        The v2 envelope uses **relative** positioning, not a fractional
        sort key. Provide one or both of ``after_id`` / ``before_id``;
        either can be ``None`` to express a list edge (e.g. ``after_id``
        of the bottom item with ``before_id=None`` places the WO at
        the very bottom of the column). At least one must be set.
        """
        if after_id is None and before_id is None:
            raise ValueError(
                "set_sort_order requires at least one of after_id or before_id"
            )
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UPDATE_SORT_ORDER,
            {"after_id": after_id, "before_id": before_id},
            actor_id=actor_id,
            actor=actor,
        )

    def update_priority(
        self,
        work_order_id: str,
        priority: WorkOrderPriority,
        *,
        actor_id: str | None = None,
        actor: dict | None = None,
    ) -> ApiResponse:
        """Update work order priority (UpdatePriority).

        Args:
            work_order_id: Work order UUID.
            priority: One of ``no_priority``, ``low``, ``medium``,
                ``high``, ``urgent``.

        Note:
            Earlier plugin versions documented ``critical`` as the
            top-priority value; the v0.35.3 server enum is
            ``urgent``. ``critical`` is rejected with 422 by the
            live API. The Literal and runtime guard here are aligned
            to the v0.35.3 enum; the prior ``critical`` literal was
            a silent bug.
        """
        if priority not in WORK_ORDER_PRIORITIES:
            raise ValueError(
                f"priority must be one of {WORK_ORDER_PRIORITIES!r}, "
                f"got {priority!r}. The server enum changed in v0.35.3 — "
                f"if you previously passed 'critical', use 'urgent' instead."
            )
        return self._single_wo_operation(
            work_order_id,
            WOOperationType.UPDATE_PRIORITY,
            {"priority": priority},
            actor_id=actor_id,
            actor=actor,
        )

    # ------------------------------------------------------------------
    # Work Order Labels (CRUD)
    # ------------------------------------------------------------------

    def list_labels(
        self,
        *,
        archived: bool | None = None,
        search: str | None = None,
        offset: int | None = None,
        limit: int | None = None,
    ) -> ApiResponse:
        """List work order labels for the project.

        Args:
            archived: If ``True``, return archived labels; if ``False``,
                explicitly filter to non-archived. If ``None`` (default),
                the server's default is used (non-archived).
            search: Substring match on label title (case-insensitive on
                the server). The UI fires this with each keystroke when
                the user types in the label combobox.
            offset: 0-indexed offset for pagination.
            limit: Page size cap.

        Returns:
            ``{labels: [...], total_count, page, page_size}``.
        """
        qs: dict[str, str | int] = {}
        if archived is not None:
            qs["archived"] = "true" if archived else "false"
        if search is not None:
            qs["search"] = search
        if offset is not None:
            qs["offset"] = offset
        if limit is not None:
            qs["limit"] = limit

        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/labels"
        if qs:
            url = f"{url}?{urllib.parse.urlencode(qs)}"
        return self._request("GET", url)

    def create_label(self, title: str, color: LabelColor) -> ApiResponse:
        """Create a work order label.

        Args:
            title: Label display text.
            color: One of ``gray``, ``brown``, ``orange``, ``yellow``,
                ``green``, ``blue``, ``purple``, ``pink``, ``red``.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/labels"
        return self._request("POST", url, {"title": title, "color": color})

    def delete_label(self, label_id: str) -> ApiResponse:
        """Delete a work order label. Returns 204 on success."""
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/labels/{label_id}"
        return self._request("DELETE", url)

    # ------------------------------------------------------------------
    # Phase Management
    # ------------------------------------------------------------------

    def list_phases(self) -> ApiResponse:
        """List all phases with dates and metadata.

        ``GET /v2/project/{pid}/work-orders/phases/configuration``
        returns a **bare list** (NOT ``{phases: [...]}``). Each item
        is a phase object: ``{id, project_id, organization_id,
        number, start_date (YYYY-MM-DD), end_date (YYYY-MM-DD),
        created_at, updated_at}``.

        Note:
            Earlier versions of the plugin called the legacy
            ``/planner/{pid}/phases`` path. The live UI v0.35.3
            uses the v2 path; both currently return data, but only
            the v2 path is guaranteed to remain.

        Returns ``ApiResponse`` whose body is a JSON array.
        Iterate it directly — there is no ``.phases`` wrapper.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/phases/configuration"
        )
        return self._request("GET", url)

    def create_phase(
        self,
        name: str | None = None,
        *,
        start_date: str | None = None,
        end_date: str | None = None,
        number: int | None = None,
    ) -> ApiResponse:
        """Create a new project phase.

        ``POST /v2/project/{pid}/work-orders/phases``. Server accepts
        an empty body and computes all defaults (next ``number``,
        default dates).

        Args:
            name: Deprecated. The v2 endpoint does not accept a
                ``name`` field; the value is silently dropped.
                Phase identity is the auto-assigned ``number``.
                Passing this argument now emits a
                :class:`DeprecationWarning`.
            start_date: ISO date string (``YYYY-MM-DD``). Optional —
                server defaults if omitted.
            end_date: ISO date string (``YYYY-MM-DD``). Optional —
                server defaults if omitted.
            number: Explicit phase number. Optional — server
                auto-assigns the next sequential number if omitted.

        Returns:
            The created phase object: ``{id, project_id,
            organization_id, number, start_date, end_date,
            created_at, updated_at}``.

        Warning:
            This endpoint is **destructive on probe** — calling it
            with an empty body actually creates a phase. Only invoke
            with intent.
        """
        if name is not None:
            warnings.warn(
                "create_phase(name=...) is deprecated; the v2 endpoint "
                "does not accept a name field. Phase identity is the "
                "auto-assigned number. Slated for removal in a future "
                "plugin release.",
                DeprecationWarning,
                stacklevel=2,
            )
        body: dict = {}
        if start_date is not None:
            body["start_date"] = start_date
        if end_date is not None:
            body["end_date"] = end_date
        if number is not None:
            body["number"] = number
        url = f"{API_BASE}/v2/project/{self._project_id}/work-orders/phases"
        return self._request("POST", url, body)

    def delete_phase(self, phase_id: str) -> ApiResponse:
        """Delete a project phase.

        ``DELETE /v2/project/{pid}/work-orders/phases/{phase_id}``
        returns 204 (no body) on success. The plugin previously had
        no phase-delete wrapper; the legacy ``/planner/.../phases/{id}``
        DELETE returns 405.

        Note:
            There is **no** PATCH/PUT endpoint for phase mutation
            (server returns 405). To change a phase's dates,
            delete-and-recreate is the only path. There is also no
            "replace whole configuration" endpoint — POST/PATCH/PUT
            on ``.../phases/configuration`` all return 405.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/work-orders/phases/{phase_id}"
        )
        return self._request("DELETE", url)
