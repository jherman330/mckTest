from __future__ import annotations

import json
import warnings
from typing import TYPE_CHECKING, Literal

import urllib.parse

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse
    from sse import AgentResponse


AgentName = Literal[
    "requirements-agent",
    "blueprints-agent",
    "work-orders-agent",
    "foundry-agent",
]
AGENT_NAMES: tuple[str, ...] = (
    "requirements-agent",
    "blueprints-agent",
    "work-orders-agent",
    "foundry-agent",
)


class AgentMixin(_MixinBase):
    def chat_with_agent(
        self,
        agent_name: AgentName,
        message: str,
        *,
        current_document_id: str | None = None,
        current_document_title: str | None = None,
        document_diffs: list[dict] | None = None,
        model: str | None = None,
    ) -> AgentResponse:
        """Send a message to a 8090 agent and parse the SSE response.

        v0.35.3 contract:
        - URL: ``POST /v2/project/{pid}/agents/{agent_name}/chat``
          where *agent_name* is one of the four values in
          :data:`AGENT_NAMES`.
        - Body:
          ``{user_message_chunks: [{type:"text", text: <message>}],
          client_state: {current_document_id, current_document_title,
          document_diffs}, model: {type: <model_id>}}``.

        Args:
            agent_name: Which agent to chat with.
            message: User message text.
            current_document_id: UUID of the document the user is
                currently focused on (requirement / blueprint / work
                order). May be ``None`` for free-floating chats.
            current_document_title: Display title of the focused
                document; surfaces in the agent's context window.
            document_diffs: Pending in-editor diffs, in the agent's
                expected diff shape. Defaults to ``[]``.
            model: Server model id (e.g. ``"claude-sonnet-4"``). Sent
                as ``{"model": {"type": <model>}}``. Pass ``None`` to
                let the server pick its default.

        Returns:
            :class:`AgentResponse` with assembled content, thinking,
            model, tool_calls, and finish_reason. Headers
            ``x-conversation-id`` and ``x-trace-id`` are forwarded.

        Note:
            Requires ``X-Sofa-Active-Org-Id`` (sent automatically
            when ``org_id`` is configured on the client).
        """
        from sse import AgentResponse, parse_agent_response

        if agent_name not in AGENT_NAMES:
            raise ValueError(
                f"agent_name must be one of {AGENT_NAMES!r}, got {agent_name!r}"
            )

        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/agents/{agent_name}/chat"
        )
        body: dict = {
            "user_message_chunks": [{"type": "text", "text": message}],
            "client_state": {
                "current_document_id": current_document_id,
                "current_document_title": current_document_title,
                "document_diffs": document_diffs or [],
            },
        }
        if model is not None:
            body["model"] = {"type": model}
        resp = self._request("POST", url, body, timeout=120)

        if not resp.ok:
            # Cap the body preview at 1000 chars so the error context
            # stays log-safe even when the server returns a large
            # HTML error page (FastAPI 422 JSON, Cognito SAML error
            # pages, gateway 504 docs, etc.). Operators get the HTTP
            # status, the trace id, and enough body to identify the
            # cause without flooding logs.
            body_preview = (resp.body or "")[:1000]
            return AgentResponse(
                content="",
                finish_reason="error",
                conversation_id=resp.headers.get("x-conversation-id", ""),
                trace_id=resp.trace_id,
                error={
                    "status": resp.status,
                    "body_preview": body_preview,
                    "trace_id": resp.trace_id,
                },
            )

        return parse_agent_response(
            resp.body,
            conversation_id=resp.headers.get("x-conversation-id", ""),
            trace_id=resp.trace_id,
        )

    def list_agent_models(self) -> ApiResponse:
        """List the model identifiers this project's agents may use.

        ``GET /v2/project/{pid}/agents/models`` returns the catalog of
        model ids the user can pass as the ``model`` argument to
        :meth:`chat_with_agent`. Response shape is project-scoped —
        models depend on the project's organization tier.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/agents/models"
        return self._request("GET", url)

    def record_edit_suggestion_event(self, event_body: dict) -> ApiResponse:
        """Record accept/reject event for agent-suggested edits."""
        url = f"{API_BASE}/v2/project/{self._project_id}/agents/edit-suggestions/events"
        return self._request("POST", url, event_body)

    def get_blueprints_agent_alerts(
        self,
        *,
        blueprint_id: str | None = None,
        conversation_id: str | None = None,
        is_code_analysis_active: bool = False,
        dismissal_timestamps: dict[str, str] | None = None,
    ) -> ApiResponse:
        """Get pending Blueprints agent alerts.

        Replaces the legacy ``POST /foundry-old/agent/alerts`` (404 on the
        live server). Module-scoped: the alerts surface is per-module —
        Requirements has none (404), Blueprints uses this endpoint, and
        Work Orders uses :meth:`get_work_orders_agent_alerts`.

        Body shape is backward-compatible with the legacy foundry alerts
        request — only ``project_id`` is strictly required by the server,
        the rest are forwarded as-is.
        """
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/agent/alerts"
        body: dict = {
            "project_id": self._project_id,
            "agent_alert_context": {
                "blueprint_id": blueprint_id,
                "is_code_analysis_active": is_code_analysis_active,
            },
            "dismissal_timestamps": dismissal_timestamps or {},
        }
        if conversation_id:
            body["conversation_id"] = conversation_id
        return self._request("POST", url, body)

    def get_foundry_agent_alerts(self, **kwargs) -> ApiResponse:
        """Deprecated alias for :meth:`get_blueprints_agent_alerts`.

        The legacy ``POST /foundry-old/agent/alerts`` endpoint is dead
        (404) on the live server. This shim now routes calls to the
        v2 module-scoped endpoint. Slated for removal in a future
        plugin release (the legacy ``0.33.0`` removal target was reset
        when the plugin adopted the API server's 0.35.3 version
        scheme — Step 13).
        """
        warnings.warn(
            "get_foundry_agent_alerts is deprecated; use "
            "get_blueprints_agent_alerts (the legacy /foundry-old/agent/alerts "
            "endpoint is 404 on the live server). Slated for removal in "
            "a future plugin release.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.get_blueprints_agent_alerts(**kwargs)

    def get_work_orders_agent_alerts(
        self,
        body: dict | None = None,
    ) -> ApiResponse:
        """Get pending Work Orders agent alerts."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/agents/work-orders-agent/alerts"
        )
        return self._request("POST", url, body or {})

    def list_conversations(
        self,
        *,
        agent_name: str | None = None,
        agent_id: str | None = None,
        page: int | None = None,
        page_size: int | None = None,
    ) -> ApiResponse:
        """List agent conversations for the current project.

        The live API requires scoping to a single agent — there is no
        "all conversations" endpoint.

        Args:
            agent_name: One of ``requirements-agent``, ``blueprints-agent``,
                ``work-orders-agent``, ``foundry-agent``. REQUIRED by the
                v2 endpoint.
            agent_id: Deprecated alias for ``agent_name``. The legacy
                ``/common/conversations`` endpoint used ``agent_id``;
                if passed, it is forwarded as ``agent_name``.
            page: No longer honored by the v2 endpoint; emits
                a DeprecationWarning if passed.
            page_size: No longer honored by the v2 endpoint; emits
                a DeprecationWarning if passed.

        Returns:
            ``{conversations: [{id, project_id, agent_name, user_id,
            created_at, updated_at, title}]}``.
        """
        if agent_name is None and agent_id is not None:
            warnings.warn(
                "list_conversations(agent_id=...) is deprecated; pass "
                "agent_name=... instead. The v2 endpoint renamed the "
                "parameter (the value space is unchanged).",
                DeprecationWarning,
                stacklevel=2,
            )
            agent_name = agent_id

        if agent_name is None:
            return self._make_response(
                400,
                json.dumps(
                    {
                        "error": (
                            "agent_name is required — the v2 conversations "
                            "endpoint scopes to a single agent. Allowed "
                            "values: requirements-agent, blueprints-agent, "
                            "work-orders-agent, foundry-agent."
                        )
                    }
                ),
                recovery_hint=(
                    "Pass agent_name=<one of the four agent names> when "
                    "calling list_conversations."
                ),
            )

        if page is not None or page_size is not None:
            warnings.warn(
                "list_conversations(page=..., page_size=...) is deprecated; "
                "the v2 endpoint does not paginate the conversations list. "
                "Use get_conversation_events_tail for per-conversation "
                "event pagination.",
                DeprecationWarning,
                stacklevel=2,
            )

        qs = {"agent_name": agent_name}
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/conversations"
            f"?{urllib.parse.urlencode(qs)}"
        )
        return self._request("GET", url)

    def get_conversation(self, conversation_id: str) -> ApiResponse:
        """Get a specific conversation with message history."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/conversations/{conversation_id}"
        )
        return self._request("GET", url)

    def get_conversation_events_tail(
        self,
        conversation_id: str,
        *,
        tail_user_messages: int = 10,
        oldest_event_id: str | None = None,
    ) -> ApiResponse:
        """Fetch the trailing events of a conversation, with cursor pagination.

        Args:
            conversation_id: The conversation UUID.
            tail_user_messages: How many of the most recent user messages
                (and their assistant replies) to include before applying
                the ``oldest_event_id`` cursor. REQUIRED by the server.
            oldest_event_id: Cursor — pass the ``oldest_event_id`` field
                from a prior response to fetch older events. Omit to read
                the most recent tail.

        Returns:
            ``{conversation_id, events: [...], context_usage,
            has_older_events, oldest_event_id}``.

            Loop until ``has_older_events`` is ``false``, advancing
            ``oldest_event_id`` between calls.
        """
        qs: dict[str, str | int] = {"tail_user_messages": tail_user_messages}
        if oldest_event_id is not None:
            qs["oldest_event_id"] = oldest_event_id
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/conversations/{conversation_id}/events/tail"
            f"?{urllib.parse.urlencode(qs)}"
        )
        return self._request("GET", url)

    def get_custom_skills(self, module: str) -> ApiResponse:
        """List custom skills for a module.

        ``GET /v2/project/{pid}/custom-skills?module={module}``.

        Args:
            module: REQUIRED. One of ``refinery``, ``foundry``,
                ``planner`` (per live UI capture). Other values may
                return empty arrays without 4xx; the server does not
                validate the enum strictly.

        Returns:
            ``{skills: [{id, name, description, display_description,
            prompt, module, skill_identifier, created_by_name,
            created_at, updated_at}, ...]}``.

        Note:
            :meth:`list_custom_skills` is an alias kept on the
            :class:`SettingsMixin` for naming consistency with the
            other CRUD wrappers there.
        """
        if not module or not module.strip():
            raise ValueError("module is required")
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/custom-skills"
            f"?{urllib.parse.urlencode({'module': module})}"
        )
        return self._request("GET", url)
