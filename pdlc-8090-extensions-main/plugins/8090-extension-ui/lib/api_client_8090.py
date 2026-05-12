#!/usr/bin/env python3
"""Direct HTTP client for the 8090 Software Factory API covering all read and
write operations.

No external dependencies -- stdlib only.

See also:
    references/20260306-api-contract-8090-write.md  -- full endpoint docs
    references/8090-push-guardrails.md              -- usage guardrails
"""

from __future__ import annotations

import json
import logging
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Self

logger = logging.getLogger(__name__)

from ssl_context import SSL_CONTEXT  # noqa: E402

if TYPE_CHECKING:
    from secret_provider import SecretProvider

# API URL prefix mapping:
#   v2/project/{id}/  — Blueprints, requirements, work orders (v2), features,
#                        notifications, custom skills, agent hooks
#   planner/{id}/     — Work orders (legacy), phase config, bulk ops
#   foundry-old/      — System diagrams, comment threads, foundry template
#   common/           — Projects, users, artifacts, API keys, conversations
#   refinery/         — Refinery document versions
#   validator/        — Validator actions, configuration
API_BASE = os.environ.get("FACTORY_API_BASE", "https://api.factory.8090.dev")
VALIDATOR_ENDPOINT = f"{API_BASE}/v1/integration/validator/feedback"
VALID_FEEDBACK_TYPES = {"bug", "feature_request", "performance", "other"}
VALID_PRIORITIES = {"low", "medium", "high"}
TOKEN_EXPIRY_BUFFER_SECONDS = 300
RETRY_DELAY_SECONDS = 3
RETRYABLE_STATUS_CODES = (500, 502, 503, 504)
AUTH_ERROR_STATUS_CODES = (401, 403)
SENSITIVE_HEADERS = frozenset({"authorization", "x-app-key"})


def _redact_headers(headers: dict[str, str]) -> dict[str, str]:
    """Return a copy of *headers* with auth values replaced by ``[REDACTED]``."""
    return {
        k: "[REDACTED]" if k.lower() in SENSITIVE_HEADERS else v
        for k, v in headers.items()
    }


@dataclass
class ApiResponse:
    """Minimal response wrapper."""

    status: int
    body: str
    headers: dict[str, str] = field(default_factory=dict)
    recovery_hint: str | None = None

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    def json(self) -> dict:
        if not hasattr(self, "_json_cache"):
            self._json_cache = json.loads(self.body) if self.body else {}
        return self._json_cache

    @property
    def trace_id(self) -> str:
        """Return the ``x-trace-id`` response header, if present."""
        return self.headers.get("x-trace-id", "")

    def __repr__(self) -> str:
        return f"ApiResponse(status={self.status}, body_length={len(self.body)})"

    def __getattr__(self, name: str) -> object:
        hints = {
            "status_code": "ApiResponse uses .status (not .status_code)",
            "text": "ApiResponse uses .body (not .text)",
            "content": "ApiResponse uses .body (not .content)",
        }
        if name in hints:
            raise AttributeError(hints[name])
        raise AttributeError(
            f"'{type(self).__name__}' object has no attribute '{name}'"
        )


# Re-export WorkOrderGroup and GroupedWorkOrderResponse for backward compat

# Import all mixins
from _mixin_agent import AgentMixin  # noqa: E402
from _mixin_api_keys import ApiKeysMixin  # noqa: E402
from _mixin_artifacts import ArtifactsMixin  # noqa: E402
from _mixin_blueprints import BlueprintsMixin  # noqa: E402
from _mixin_codebase import CodebaseMixin  # noqa: E402
from _mixin_comments import CommentsMixin  # noqa: E402
from _mixin_features import FeaturesMixin  # noqa: E402
from _mixin_notifications import NotificationsMixin  # noqa: E402
from _mixin_feedback import FeedbackMixin  # noqa: E402
from _mixin_settings import SettingsMixin  # noqa: E402
from _mixin_requirements import RequirementsMixin  # noqa: E402
from _mixin_tasks import TasksMixin  # noqa: E402
from _mixin_work_orders import (  # noqa: E402
    GroupedWorkOrderResponse as GroupedWorkOrderResponse,
    WOOperationType as WOOperationType,
    WorkOrderGroup as WorkOrderGroup,
    WorkOrdersMixin,
)


class _SoftwareFactoryBase:
    """Base class with auth, token management, and HTTP infrastructure."""

    def _verify_write_readback(
        self,
        resp: ApiResponse,
        entity_id: str,
        readback_fn,
        content_field: str,
        pushed_content: str,
        entity_label: str = "entity",
    ) -> ApiResponse:
        """Read back a saved entity and warn if content diverged.

        Called by blueprint and requirement mixins after a successful
        write to detect silent API rejections.
        """
        readback = readback_fn(entity_id)
        if readback.ok:
            stored = readback.json().get(content_field, "")
            if stored != pushed_content:
                logger.warning(
                    "Read-back mismatch for %s %s: content hash differs",
                    entity_label,
                    entity_id,
                )
                resp = self._make_response(
                    status=resp.status,
                    body=json.dumps(
                        {
                            **resp.json(),
                            "_verify_warning": (
                                "Read-back content does not match pushed content. "
                                "The API may have rejected the update silently. "
                                "Check the 8090 UI to confirm."
                            ),
                        }
                    ),
                    recovery_hint=(
                        f"{entity_label.title()} write appeared to succeed but "
                        "re-read shows different content. The API may have "
                        "rejected the update silently — check the 8090 UI."
                    ),
                )
        return resp

    @staticmethod
    def _make_response(
        status: int,
        body: str,
        headers: dict[str, str] | None = None,
        recovery_hint: str | None = None,
    ) -> ApiResponse:
        """Construct an ``ApiResponse`` without importing the class at call site.

        Mixins use this to avoid circular imports when synthesizing
        responses outside the normal HTTP path.
        """
        return ApiResponse(
            status=status,
            body=body,
            headers=headers or {},
            recovery_hint=recovery_hint,
        )

    def __init__(
        self,
        access_token: str = "",
        project_id: str = "",
        validator_app_key: str = "",
        org_id: str = "",
        auto_refresh: bool = True,
    ) -> None:
        self._token = access_token
        self._project_id = project_id
        self._validator_app_key = validator_app_key
        self._org_id = org_id
        self._auto_refresh = auto_refresh
        self._provider: SecretProvider | None = None
        self._refresh_lock = threading.Lock()
        self._token_expires_at: float | None = self._parse_jwt_exp(access_token)

    @property
    def project_id(self) -> str:
        return self._project_id

    @property
    def token(self) -> str:
        return self._token

    @property
    def org_id(self) -> str:
        return self._org_id

    @org_id.setter
    def org_id(self, value: str) -> None:
        self._org_id = value

    @classmethod
    def for_feedback(cls, app_key: str = "") -> Self:
        """Create a client for Validator feedback only (no Cognito token needed)."""
        return cls(validator_app_key=app_key)

    @classmethod
    def from_provider(
        cls,
        provider: SecretProvider,
        project_id: str = "",
        org_id: str = "",
    ) -> Self:
        """Create a client with secrets resolved from a :class:`SecretProvider`.

        Fetches ``cognito_token`` and ``validator_app_key`` from the
        provider (expected prefix ``pdlc/8090``).  Missing keys are
        silently ignored so the client can still be used for operations
        that don't need them.
        """
        from secret_provider import SecretNotFoundError

        token = ""
        app_key = ""
        try:
            token = provider.get("cognito_token")
        except SecretNotFoundError:
            pass
        try:
            app_key = provider.get("validator_app_key")
        except SecretNotFoundError:
            pass
        if not token:
            logger.warning(
                "No cognito_token found in provider — API calls will fail with 401"
            )
        client = cls(
            access_token=token,
            project_id=project_id,
            validator_app_key=app_key,
            org_id=org_id,
        )
        client._provider = provider
        return client

    # ------------------------------------------------------------------
    # Token expiry awareness
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_jwt_exp(token: str) -> float | None:
        """Extract ``exp`` claim from a JWT without external deps."""
        from jwt_utils import token_expiry_epoch

        return token_expiry_epoch(token)

    @property
    def token_remaining_seconds(self) -> float | None:
        """Seconds until the token expires, or None if unknown."""
        if self._token_expires_at is None:
            return None
        return self._token_expires_at - time.time()

    @property
    def token_is_expired(self) -> bool:
        """True if the token expires within the buffer window."""
        remaining = self.token_remaining_seconds
        return remaining is not None and remaining < TOKEN_EXPIRY_BUFFER_SECONDS

    def _try_refresh_token(self) -> bool:
        """Attempt transparent token refresh via Cognito.

        Returns True if a new token was obtained, False otherwise.
        Uses a threading lock to prevent concurrent refresh attempts.
        """
        if not self._refresh_lock.acquire(blocking=False):
            return False
        try:
            from cognito_auth import refresh_token_from_provider

            provider = self._provider
            if provider is None:
                from pass_secrets import PassProvider

                provider = PassProvider(prefix="pdlc/8090")
            new_token = refresh_token_from_provider(provider)
            self._token = new_token
            self._token_expires_at = self._parse_jwt_exp(new_token)
            logger.info("Token auto-refreshed successfully")
            return True
        except Exception as exc:
            logger.warning("Token auto-refresh failed: %s", exc)
            return False
        finally:
            self._refresh_lock.release()

    # ------------------------------------------------------------------
    # Projects (Common)
    # ------------------------------------------------------------------

    def get_project(self) -> ApiResponse:
        """Fetch project metadata including organization_id."""
        url = f"{API_BASE}/common/projects/{self._project_id}"
        return self._request("GET", url)

    def list_projects(self) -> ApiResponse:
        """List all projects accessible to the current user."""
        url = f"{API_BASE}/common/projects"
        return self._request("GET", url)

    def get_project_dashboard(self) -> ApiResponse:
        """Fetch the Overview-page dashboard aggregate.

        Returns ``{refinery, foundry, planner, validator, codebase,
        pending_work_orders}`` with per-module status counts and a
        recent work-orders preview. Read-only.
        """
        url = f"{API_BASE}/common/projects/{self._project_id}/dashboard"
        return self._request("GET", url)

    def get_project_quick_start(self) -> ApiResponse:
        """Fetch the project's onboarding quick-start checklist.

        Returns ``{selected_path, items: [{item_id, completed,
        auto_completed, manually_completed}], all_initial_items_complete,
        all_items_complete}``. Read-only.
        """
        url = f"{API_BASE}/common/projects/{self._project_id}/quick-start"
        return self._request("GET", url)

    # ------------------------------------------------------------------
    # Knowledge search (Common)
    # ------------------------------------------------------------------

    KNOWLEDGE_SEARCH_ENTITY_TYPES: tuple[str, ...] = (
        "requirements_document",
        "blueprint_document",
        "work_order",
        "feedback_item",
        "feedback_theme",
        "artifact",
    )

    def knowledge_search(
        self,
        query: str,
        *,
        entity_types: list[str] | None = None,
        limit: int = 15,
    ) -> "ApiResponse":
        """Project-scoped semantic search across Software Factory entities.

        This is the typed facade over ``POST /common/knowledge-search``
        used by the search modal in the live UI. It is **NOT** a
        replacement for :func:`search.search_artifacts` (which downloads
        artifact bodies from S3 and runs regex against the bytes).
        ``knowledge_search`` searches metadata and indexed content —
        different semantics, different cost profile.

        Args:
            query: The free-text query string.
            entity_types: Restrict the search to one or more entity
                types. Each value must be one of
                :attr:`KNOWLEDGE_SEARCH_ENTITY_TYPES`. If ``None``
                (default), all six entity types are searched.
            limit: Max total results to return.

        Returns:
            ``{results: [...], total_count, counts_by_type: {...}}``.
        """
        if entity_types is None:
            entity_types = list(self.KNOWLEDGE_SEARCH_ENTITY_TYPES)

        for et in entity_types:
            if et not in self.KNOWLEDGE_SEARCH_ENTITY_TYPES:
                allowed = ", ".join(self.KNOWLEDGE_SEARCH_ENTITY_TYPES)
                raise ValueError(
                    f"Unknown knowledge-search entity_type: {et!r}. "
                    f"Allowed values: {allowed}."
                )

        url = f"{API_BASE}/common/knowledge-search"
        body = {
            "filters": {
                "project_id": self._project_id,
                "search_text": query,
                "entity_configs": [{"entity_type": et} for et in entity_types],
                "limit": limit,
            }
        }
        return self._request("POST", url, body)

    # ------------------------------------------------------------------
    # User (Common)
    # ------------------------------------------------------------------

    def initialize_user(self) -> ApiResponse:
        """Initialize user session and return profile (REST ``whoami``).

        Returns user profile, organization info, role, and billing
        status. Can also be used to discover ``org_id`` when it was
        not provided at construction time.
        """
        url = f"{API_BASE}/common/initialize-user"
        return self._request("POST", url, {})

    # ------------------------------------------------------------------
    # WebSocket (URL construction only)
    # ------------------------------------------------------------------

    def get_document_ws_url(
        self,
        doc_type: str,
        document_id: str,
        org_id: str | None = None,
    ) -> str:
        """Construct the Yjs collaborative editing WebSocket URL.

        Args:
            doc_type: ``"requirements_document"`` or ``"foundry_document"``.
            document_id: The document UUID.
            org_id: Organization UUID (uses client's org_id if not provided).

        Returns:
            The ``wss://`` URL string. Actual WebSocket connection is
            handled by ``collab_sync.py`` / ``yjs_sync.py``.
        """
        oid = org_id or self._org_id
        base = API_BASE.replace("https://", "wss://")
        url = f"{base}/ws/project/{self._project_id}/{doc_type}/{document_id}"
        if oid:
            url += f"?organization_id={urllib.parse.quote(oid, safe='')}"
        return url

    # ------------------------------------------------------------------
    # Internal HTTP
    # ------------------------------------------------------------------

    def _request(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        *,
        max_retries: int = 1,
        timeout: int = 30,
    ) -> ApiResponse:
        if self._auto_refresh and self.token_is_expired:
            self._try_refresh_token()

        response: ApiResponse | None = None
        for attempt in range(1 + max_retries):
            response = self._do_request(method, url, body, timeout=timeout)

            if (
                attempt == 0
                and response.status in AUTH_ERROR_STATUS_CODES
                and self._auto_refresh
            ):
                if self._try_refresh_token():
                    response = self._do_request(method, url, body, timeout=timeout)

            if response.status not in RETRYABLE_STATUS_CODES:
                return response

            if attempt < max_retries:
                time.sleep(RETRY_DELAY_SECONDS)

        return response  # type: ignore[return-value]

    def _request_validator(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        *,
        max_retries: int = 1,
    ) -> ApiResponse:
        """HTTP request using X-App-Key auth for Validator endpoints."""
        response: ApiResponse | None = None
        for attempt in range(1 + max_retries):
            response = self._do_request_validator(method, url, body)

            if response.status not in RETRYABLE_STATUS_CODES:
                return response

            if attempt < max_retries:
                time.sleep(RETRY_DELAY_SECONDS)

        return response  # type: ignore[return-value]

    # ------------------------------------------------------------------
    # Raw HTTP execution (shared by Bearer and X-App-Key paths)
    # ------------------------------------------------------------------

    def _do_request_raw(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        *,
        headers: dict[str, str],
        timeout: int = 30,
    ) -> ApiResponse:
        """Execute a single HTTP request without retry or refresh logic."""
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        for k, v in headers.items():
            req.add_header(k, v)
        if data is not None:
            req.add_header("Content-Type", "application/json")

        logger.debug(
            "%s %s headers=%s",
            method,
            url,
            _redact_headers(dict(req.headers)),
        )
        try:
            with urllib.request.urlopen(
                req, timeout=timeout, context=SSL_CONTEXT
            ) as resp:
                resp_headers = {k: v for k, v in resp.headers.items()}
                return ApiResponse(
                    resp.status,
                    resp.read().decode("utf-8", errors="replace"),
                    headers=resp_headers,
                )
        except urllib.error.HTTPError as e:
            raw_body = e.read().decode("utf-8", errors="replace")
            err_headers = {k: v for k, v in e.headers.items()} if e.headers else {}
            logger.debug(
                "%s %s failed status=%d headers=%s",
                method,
                url,
                e.code,
                _redact_headers(dict(req.headers)),
            )
            if e.code in AUTH_ERROR_STATUS_CODES:
                hint = (
                    f"AUTH_RECOVERY: HTTP {e.code} — API key or "
                    f"Cognito token is invalid/expired. "
                    f"Fix the key: pass insert pdlc/8090/<project-uuid>  "
                    f"Or re-acquire a Cognito token via pass."
                )
                return ApiResponse(
                    e.code, raw_body, headers=err_headers, recovery_hint=hint
                )
            return ApiResponse(e.code, raw_body, headers=err_headers)
        except (urllib.error.URLError, OSError) as e:
            logger.debug("%s %s network error: %s", method, url, e)
            return ApiResponse(
                0,
                str(e),
                recovery_hint=(
                    "NETWORK_ERROR: Could not reach the 8090 API. "
                    "Check network connectivity and DNS resolution. "
                    f"URL: {url}"
                ),
            )

    def _do_request(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        *,
        timeout: int = 30,
    ) -> ApiResponse:
        """Bearer-auth HTTP request (single attempt, no retry)."""
        headers: dict[str, str] = {"Authorization": f"Bearer {self._token}"}
        if self._org_id:
            headers["X-Sofa-Active-Org-Id"] = self._org_id
        return self._do_request_raw(method, url, body, headers=headers, timeout=timeout)

    def _do_request_validator(
        self,
        method: str,
        url: str,
        body: dict | None = None,
        *,
        timeout: int = 30,
    ) -> ApiResponse:
        """X-App-Key-auth HTTP request (single attempt, no retry)."""
        headers: dict[str, str] = {"X-App-Key": self._validator_app_key}
        return self._do_request_raw(method, url, body, headers=headers, timeout=timeout)


class SoftwareFactoryClient(
    BlueprintsMixin,
    RequirementsMixin,
    CommentsMixin,
    NotificationsMixin,
    SettingsMixin,
    WorkOrdersMixin,
    FeaturesMixin,
    ArtifactsMixin,
    AgentMixin,
    ApiKeysMixin,
    CodebaseMixin,
    FeedbackMixin,
    TasksMixin,
    _SoftwareFactoryBase,
):
    """Direct HTTP client for all 8090 Software Factory API operations.

    Composed from domain-specific mixins. Import and use this class
    directly — the mixins are implementation details.
    """

    CAPABILITIES: dict[tuple[str, str], str] = {
        # Requirements (Refinery)
        ("read", "requirements"): "get_requirement",
        ("write", "requirements"): "save_requirement",
        ("list", "requirements"): "list_requirements_tree",
        ("read", "refinery_versions"): "get_refinery_versions",
        ("list", "requirement_versions"): "list_requirement_versions",
        ("read", "requirement_version_body"): "get_requirement_version_body",
        ("write", "requirement_version_rename"): "rename_requirement_version",
        ("write", "requirement_version_named"): "create_named_requirement_version",
        ("write", "requirement_version_restore"): "restore_requirement_version",
        # Blueprints (Foundry)
        ("read", "blueprints"): "get_blueprint",
        ("write", "blueprints"): "save_blueprint",
        ("list", "blueprints"): "list_blueprints",
        ("list", "blueprint_categories"): "list_blueprint_categories",
        ("write", "blueprint_node"): "create_blueprint_node",
        ("write", "blueprint_node_rename"): "rename_blueprint_node",
        ("delete", "blueprint_node"): "delete_blueprint_node",
        ("read", "blueprint_sync"): "get_blueprint_sync_status",
        ("read", "blueprint_init"): "get_blueprint_init_status",
        ("read", "blueprint_comments"): "get_blueprint_comment_threads",
        ("list", "blueprint_versions"): "list_blueprint_versions",
        ("read", "blueprint_version_body"): "get_blueprint_version_body",
        ("write", "blueprint_version_rename"): "rename_blueprint_version",
        ("write", "blueprint_version_named"): "create_named_blueprint_version",
        ("write", "blueprint_version_restore"): "restore_blueprint_version",
        ("read", "comment_threads"): "get_comment_threads",
        ("read", "blueprint_comment_threads"): "get_blueprint_comment_threads",
        ("read", "requirement_comment_threads"): "get_requirement_comment_threads",
        ("read", "work_order_comment_threads"): "get_work_order_comment_threads",
        ("write", "comment_threads"): "create_comment_thread",
        ("write", "comment_replies"): "reply_to_comment_thread",
        ("write", "comment_resolve"): "resolve_comment_thread",
        ("write", "comment_unresolve"): "unresolve_comment_thread",
        ("write", "comment_flag"): "flag_comment_thread",
        ("write", "comment_unflag"): "unflag_comment_thread",
        ("delete", "comment_threads"): "delete_comment_thread",
        ("read", "wo_activity"): "get_work_order_activity",
        ("write", "wo_comments"): "create_work_order_comment",
        ("write", "wo_comment_edit"): "edit_work_order_comment",
        ("delete", "wo_comments"): "delete_work_order_comment",
        ("read", "flagged_comments"): "list_flagged_comments",
        ("read", "wo_detail"): "get_work_order_detail",
        ("write", "wo_description"): "update_work_order_description",
        # Work Orders (Planner)
        ("read", "work_orders"): "get_work_order",
        ("write", "work_orders"): "create_work_order",
        # ("write", "work_order_update"): removed in v0.35.3 alignment.
        # Use ("write", "work_order_operations") → update_work_orders for
        # the v2 envelope, or call per-field setters (set_status,
        # set_phase, set_assignee, update_title, set_type, set_parent,
        # link_blueprints) directly.
        ("write", "work_order_v2_create"): "create_work_order_v2",
        ("write", "work_order_operations"): "update_work_orders",
        # ("write", "work_order_status"): removed in v0.35.3 alignment.
        # Use ("write", "work_order_status_v2") → set_status. The
        # update_work_order_status shim still exists with a
        # DeprecationWarning but is no longer registry-discoverable.
        # ("write", "work_order_assign"): removed in v0.35.3 alignment.
        # Use ("write", "work_order_assignee_v2") → set_assignee.
        # ("write", "work_order_unassign"): removed in v0.35.3 alignment.
        # Use ("write", "work_order_assignee_clear") → clear_assignee.
        # ("write", "work_order_phase"): removed in v0.35.3 alignment.
        # Use ("write", "work_order_phase_v2") → set_phase. The
        # update_work_order_phase shim resolves phase_number → phase_id
        # via list_phases() and warns; per-method discovery still works,
        # but registry surface is the v2 entry only.
        # ("write", "work_order_sequence"): removed in v0.35.3 alignment.
        # update_work_order_sequence raises NotImplementedError outright
        # (no clean translation from absolute sequence_number to v2's
        # relative after_id/before_id ordering). Use
        # ("write", "work_order_sort_order") → set_sort_order with
        # neighbor UUIDs explicitly.
        ("write", "work_order_bulk_status"): "bulk_update_work_order_status",
        ("write", "work_order_bulk_assign"): "bulk_assign_work_orders",
        ("write", "work_order_bulk_phase"): "bulk_update_work_order_phase",
        ("write", "work_order_bulk_delete"): "bulk_delete_work_orders",
        ("write", "work_order_delete_preflight"): "delete_work_order_preflight",
        ("write", "work_order_delete_execute"): "delete_work_order_execute",
        ("write", "work_order_restore"): "restore_work_order",
        ("list", "work_orders"): "list_work_orders_grouped",
        ("read", "phase_config"): "get_phase_configuration",
        ("list", "assignees"): "get_assignee_options",
        ("list", "phases"): "get_phase_options",
        # Features
        ("write", "features"): "create_feature",
        ("write", "feature_rename"): "rename_feature",
        ("write", "feature_move"): "move_feature",
        ("delete", "features"): "delete_feature",
        # Artifacts (Common)
        ("write", "artifacts"): "upload_artifact",
        # ("write", "artifact_rename"): removed in v0.35.3 alignment.
        # The rename_artifact method always raises NotImplementedError
        # (server has no rename endpoint); registry-driven callers
        # were silently surfacing a method that could never run.
        # rename_artifact stays on the class so direct callers see the
        # NotImplementedError with its recovery hint.
        ("write", "text_artifacts"): "upload_text_artifact",
        ("write", "artifact_folders"): "create_artifact_folder",
        ("write", "artifact_access_url"): "mint_artifact_access_url",
        ("list", "artifacts"): "list_artifacts",
        ("read", "artifacts"): "get_artifact",
        ("read", "artifact_content"): "download_artifact",
        # Projects / User
        ("read", "projects"): "get_project",
        ("list", "projects"): "list_projects",
        ("read", "project_dashboard"): "get_project_dashboard",
        ("read", "project_quick_start"): "get_project_quick_start",
        ("read", "user"): "initialize_user",
        # Knowledge search (Common)
        ("read", "knowledge_search"): "knowledge_search",
        # Agent
        ("write", "agent_chat_v2"): "chat_with_agent",
        # ("write", "agent_chat"): removed in v0.35.3 alignment.
        # The legacy chat_with_foundry_agent shim was deleted; use
        # chat_with_agent("foundry-agent", ...) directly.
        ("read", "agent_models"): "list_agent_models",
        ("write", "edit_events"): "record_edit_suggestion_event",
        # Tasks (project-scoped polling)
        ("list", "task_statuses"): "list_recent_task_statuses",
        ("read", "task_wait"): "wait_for_task",
        ("read", "blueprints_alerts"): "get_blueprints_agent_alerts",
        ("read", "foundry_alerts"): "get_foundry_agent_alerts",
        ("read", "wo_alerts"): "get_work_orders_agent_alerts",
        ("list", "conversations"): "list_conversations",
        ("read", "conversations"): "get_conversation",
        ("read", "conversation_events_tail"): "get_conversation_events_tail",
        ("list", "custom_skills"): "get_custom_skills",
        # System Diagrams
        ("write", "system_diagrams"): "create_system_diagram",
        ("list", "system_diagrams"): "list_system_diagrams",
        # API Keys
        ("list", "api_keys"): "list_api_keys",
        ("write", "api_keys"): "create_api_key",
        ("delete", "api_keys"): "delete_api_key",
        # Validator Feedback
        ("write", "feedback"): "submit_feedback",
        ("list", "validator_actions"): "list_validator_actions",
        ("read", "validator_configuration"): "get_validator_configuration",
        ("write", "validator_generate"): "generate_feedback_tasks",
        ("write", "validator_theme_analysis"): "generate_theme_analysis",
        ("read", "validator_theme_analysis_status"): "get_theme_analysis_status",
        ("write", "internal_feedback"): "submit_internal_feedback",
        # Notifications
        ("list", "notifications"): "list_notifications",
        ("write", "notifications_read"): "mark_notifications_read",
        ("write", "notifications_unread"): "mark_notifications_unread",
        # v2 Operation Convenience Methods
        ("write", "work_order_dependency_add"): "add_dependency",
        ("write", "work_order_dependency_remove"): "remove_dependency",
        ("write", "work_order_dependency_replace"): "replace_dependencies",
        ("write", "work_order_link_blueprints"): "link_blueprints",
        ("write", "work_order_unlink_blueprint"): "unlink_blueprint",
        ("write", "work_order_link_artifacts"): "link_artifacts",
        ("write", "work_order_unlink_artifact"): "unlink_artifact",
        ("write", "work_order_link_requirements"): "link_requirements",
        ("write", "work_order_unlink_requirement"): "unlink_requirement",
        ("write", "work_order_link_labels"): "link_labels",
        ("write", "work_order_unlink_label"): "unlink_label",
        ("write", "work_order_priority"): "update_priority",
        ("write", "work_order_title_v2"): "update_title",
        ("write", "work_order_status_v2"): "set_status",
        ("write", "work_order_type_v2"): "set_type",
        ("write", "work_order_phase_v2"): "set_phase",
        ("write", "work_order_phase_clear"): "clear_phase",
        ("write", "work_order_assignee_v2"): "set_assignee",
        ("write", "work_order_assignee_clear"): "clear_assignee",
        ("write", "work_order_parent_v2"): "set_parent",
        ("write", "work_order_parent_clear"): "clear_parent",
        ("write", "work_order_sort_order"): "set_sort_order",
        # Work Order Labels
        ("list", "work_order_labels"): "list_labels",
        ("write", "work_order_labels"): "create_label",
        ("delete", "work_order_labels"): "delete_label",
        # Phase Management
        ("list", "phases_full"): "list_phases",
        ("write", "phases"): "create_phase",
        ("delete", "phases"): "delete_phase",
        # PR Linkage (GitHub Integration) — read-only on v0.35.3+
        # Writes (link/unlink) are managed by the GitHub webhook integration
        # via PR description "WO-N" mentions, not via the plugin.
        ("list", "pull_requests"): "list_linked_pull_requests",
        # Settings — Refinery
        ("read", "refinery_settings"): "get_refinery_settings",
        ("write", "refinery_settings"): "save_refinery_settings",
        ("write", "refinery_settings_reset"): "reset_refinery_settings",
        # Settings — Foundry / Blueprints Configuration
        # Legacy /foundry-old/projects/{pid}/template surface migrated
        # to /v2/project/{pid}/blueprints/configuration in 0.32.0.
        ("read", "blueprint_configuration"): "get_blueprint_configuration",
        ("write", "blueprint_configuration"): "update_blueprint_configuration",
        ("write", "blueprint_category_update"): "update_blueprint_category",
        ("write", "blueprint_categories_reorder"): "reorder_blueprint_categories",
        ("write", "blueprint_category_create"): "create_blueprint_category",
        ("delete", "blueprint_category"): "delete_blueprint_category",
        ("read", "foundry_settings"): "get_foundry_settings",  # deprecated shim
        ("write", "foundry_settings"): "save_foundry_settings",  # deprecated shim
        # Settings — Planner
        ("read", "planner_settings"): "get_planner_settings",
        ("write", "planner_settings"): "save_planner_settings",
        ("write", "planner_settings_reset"): "reset_planner_settings",
        ("list", "extraction_templates"): "list_extraction_templates",
        # ("list", "blueprint_templates"): removed in v0.35.3 alignment.
        # The /foundry-old/templates endpoint returns HTTP 410 Gone
        # with no documented successor; list_blueprint_templates() now
        # raises NotImplementedError. Probe capture:
        # .agents/work/20260508_1612-foundry-old-probe.json.
        # Custom Skills (list is in AgentMixin as get_custom_skills)
        ("write", "custom_skill_create"): "create_custom_skill",
        ("write", "custom_skill_update"): "update_custom_skill",
        ("delete", "custom_skills"): "delete_custom_skill",
        # Agent Hooks
        ("list", "agent_hooks"): "list_agent_hooks",
        ("write", "agent_hook_enabled"): "set_agent_hook_enabled",
        ("write", "agent_hook_toggle"): "toggle_agent_hook",  # alias
        ("write", "agent_hook_run"): "run_agent_hook",
        # Custom Skills — list alias on SettingsMixin (primary on AgentMixin)
        ("list", "custom_skills_settings"): "list_custom_skills",
        # Codebase / GitHub repository
        ("read", "codebase_repository"): "get_repository",
        ("read", "codebase_setup_state"): "get_setup_state",
        ("write", "codebase_repository_connect"): "connect_repository",
        ("write", "codebase_repository_update"): "update_repository",
        ("write", "codebase_repository_reindex"): "reindex_repository",
    }

    @classmethod
    def check_capability(
        cls,
        operation: str,
        module: str,
    ) -> dict[str, object]:
        """Check if a capability exists on this client.

        Args:
            operation: ``"read"``, ``"write"``, or ``"list"``.
            module: ``"requirements"``, ``"blueprints"``, ``"work_orders"``,
                ``"features"``, ``"artifacts"``, etc.

        Returns:
            Dict with ``exists`` (bool), ``method`` (str), and
            ``doc`` (str) if found; otherwise ``exists=False`` with a
            ``suggestion`` string.
        """
        key = (operation.lower().strip(), module.lower().strip())
        method_name = cls.CAPABILITIES.get(key)
        if method_name is not None:
            method = getattr(cls, method_name, None)
            return {
                "exists": True,
                "method": method_name,
                "doc": (method.__doc__ or "").split("\n")[0].strip(),
            }
        return {
            "exists": False,
            "suggestion": (
                "Check SKILL.md API Surface Map and "
                "api_client_8090.py for the full method list."
            ),
        }

    @classmethod
    def list_capabilities(cls) -> list[dict[str, str]]:
        """Return all registered capabilities as a list of dicts."""
        results = []
        for (op, mod), method_name in sorted(cls.CAPABILITIES.items()):
            method = getattr(cls, method_name, None)
            doc = (method.__doc__ or "").split("\n")[0].strip() if method else ""
            results.append(
                {
                    "operation": op,
                    "module": mod,
                    "method": method_name,
                    "doc": doc,
                }
            )
        return results
