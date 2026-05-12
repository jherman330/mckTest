#!/usr/bin/env python3
"""Tests for agent-related methods on SoftwareFactoryClient."""

import json
import warnings
from unittest.mock import patch

import pytest

from api_client_8090 import ApiResponse, SoftwareFactoryClient
from sse import AgentResponse, FoundryAgentResponse


def _sse_body(*events: dict) -> str:
    """Build a valid SSE text body from JSON event dicts."""
    return "\n\n".join(f"data: {json.dumps(e)}" for e in events) + "\n\n"


_SIMPLE_SSE = _sse_body(
    {"type": "context_usage", "current_tokens": 10, "max_tokens": 200000},
    {"type": "completion_details", "model": "claude-test", "requested_models": []},
    {"type": "content", "part_id": "c1", "delta": "Hello!"},
    {"type": "done", "finish_reason": "stop"},
)


# ── chat_with_agent (new v0.35.3 surface) ────────────────────────────


def _mock_sse(status=200, body=_SIMPLE_SSE, headers=None):
    return ApiResponse(
        status,
        body,
        headers=headers
        or {
            "x-conversation-id": "conv-test",
            "x-trace-id": "trace-test",
        },
    )


class TestChatWithAgent:
    """v0.35.3 contract:
    - URL: ``POST /v2/project/{pid}/agents/{agent_name}/chat``.
    - Body: ``{user_message_chunks: [{type:"text", text}],
      client_state: {current_document_id, current_document_title,
      document_diffs}, model: {type: <model_id>}}``.
    The plugin's pre-Batch-D body shape (``content`` chunk key,
    ``blueprint_id`` in client_state, flat ``model_override``) was
    rejected by the live API."""

    @pytest.mark.parametrize(
        "agent_name",
        [
            "requirements-agent",
            "blueprints-agent",
            "work-orders-agent",
            "foundry-agent",
        ],
    )
    def test_url_per_agent_name(self, agent_name):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request", return_value=_mock_sse()) as mock_req:
            client.chat_with_agent(agent_name, "hello")
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert f"/v2/project/proj-1/agents/{agent_name}/chat" in url

    def test_rejects_invalid_agent_name(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request") as mock_req:
            with pytest.raises(ValueError, match="agent_name must be one of"):
                client.chat_with_agent("bogus-agent", "hi")
            mock_req.assert_not_called()

    def test_default_body_shape(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request", return_value=_mock_sse()) as mock_req:
            client.chat_with_agent("foundry-agent", "hello")
            body = mock_req.call_args[0][2]
            assert body["user_message_chunks"] == [
                {"type": "text", "text": "hello"},
            ]
            assert body["client_state"] == {
                "current_document_id": None,
                "current_document_title": None,
                "document_diffs": [],
            }
            assert "model" not in body, (
                "model is omitted when caller passes None — server picks default"
            )

    def test_with_document_context_and_diffs(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        diffs = [{"op": "replace", "path": "/title", "value": "new"}]
        with patch.object(client, "_request", return_value=_mock_sse()) as mock_req:
            client.chat_with_agent(
                "blueprints-agent",
                "update this",
                current_document_id="bp-1",
                current_document_title="My BP",
                document_diffs=diffs,
            )
            body = mock_req.call_args[0][2]
            assert body["client_state"] == {
                "current_document_id": "bp-1",
                "current_document_title": "My BP",
                "document_diffs": diffs,
            }

    def test_model_wrapped_as_typed_object(self):
        """v0.35.3 takes ``{model: {type: <id>}}``, NOT a flat
        ``model_override`` string."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request", return_value=_mock_sse()) as mock_req:
            client.chat_with_agent("foundry-agent", "hi", model="claude-sonnet-4")
            body = mock_req.call_args[0][2]
            assert body["model"] == {"type": "claude-sonnet-4"}
            assert "model_override" not in body

    def test_timeout_120(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request", return_value=_mock_sse()) as mock_req:
            client.chat_with_agent("foundry-agent", "hi")
            assert mock_req.call_args[1]["timeout"] == 120

    def test_returns_agent_response(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request", return_value=_mock_sse()):
            resp = client.chat_with_agent("foundry-agent", "hi")
            assert isinstance(resp, AgentResponse)
            assert resp.content == "Hello!"
            assert resp.model == "claude-test"
            assert resp.is_complete
            assert resp.conversation_id == "conv-test"
            assert resp.trace_id == "trace-test"

    def test_error_returns_response_with_diagnostic_context(self):
        """Non-2xx responses must surface ``error`` with status,
        body_preview, and trace_id. Without the structured field,
        upstream callers see ``finish_reason == "error"`` but have no
        way to tell *why* — the original ApiResponse.body is otherwise
        discarded by ``chat_with_agent``."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                401,
                '{"error": "unauthorized"}',
                headers={"x-trace-id": "t1"},
            ),
        ):
            resp = client.chat_with_agent("foundry-agent", "hi")
            assert isinstance(resp, AgentResponse)
            assert resp.finish_reason == "error"
            assert resp.content == ""
            assert resp.trace_id == "t1"
            assert resp.error == {
                "status": 401,
                "body_preview": '{"error": "unauthorized"}',
                "trace_id": "t1",
            }

    def test_error_body_preview_truncated_at_1000_chars(self):
        """Server can return arbitrarily large error bodies (HTML
        error pages, huge JSON validation traces). The preview is
        capped at 1000 chars so the structure stays log-safe."""
        big_body = "x" * 5000
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                500, big_body, headers={"x-trace-id": "trace-big"}
            ),
        ):
            resp = client.chat_with_agent("foundry-agent", "hi")
            assert resp.error is not None
            assert resp.error["status"] == 500
            assert len(resp.error["body_preview"]) == 1000
            assert resp.error["body_preview"] == "x" * 1000
            assert resp.error["trace_id"] == "trace-big"

    def test_success_response_has_no_error_field(self):
        """The error field is None on the happy path so callers can
        use ``if resp.error is not None`` as the failure check
        without relying on finish_reason string comparisons."""
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request", return_value=_mock_sse()):
            resp = client.chat_with_agent("foundry-agent", "hi")
            assert resp.error is None
            assert resp.finish_reason == "stop"

    def test_foundry_agent_response_alias_is_agent_response(self):
        """Backward-compat alias — both names should refer to the
        same dataclass."""
        assert FoundryAgentResponse is AgentResponse


class TestChatWithFoundryAgentRemoved:
    """The ``chat_with_foundry_agent`` deprecation shim was removed
    in the v0.35.3 alignment pass (Step 3b, 2026-05-08). Callers must
    use :meth:`chat_with_agent` with ``"foundry-agent"`` as the agent
    identifier instead. The shim's translations
    (``blueprint_id`` → ``current_document_id``, ``blueprint_diffs``
    → ``document_diffs``, ``model_override`` → ``model``) now happen
    on the caller side."""

    def test_method_is_gone(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        assert not hasattr(client, "chat_with_foundry_agent"), (
            "chat_with_foundry_agent was removed in v0.35.3 alignment. "
            "Use chat_with_agent('foundry-agent', ...) directly."
        )


class TestListAgentModels:
    def test_url(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock_req:
            client.list_agent_models()
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert url.endswith("/v2/project/proj-1/agents/models")

    def test_capability_registered(self):
        result = SoftwareFactoryClient.check_capability("read", "agent_models")
        assert result["exists"] is True
        assert result["method"] == "list_agent_models"

    def test_v2_capability_registered_for_chat_with_agent(self):
        result = SoftwareFactoryClient.check_capability("write", "agent_chat_v2")
        assert result["exists"] is True
        assert result["method"] == "chat_with_agent"


# ── record_edit_suggestion_event ─────────────────────────────────────


class TestRecordEditSuggestionEvent:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.record_edit_suggestion_event({"action": "accept"})
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/agents/edit-suggestions/events" in url

    def test_body_forwarding(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        event = {"action": "reject", "suggestion_id": "s-1", "reason": "wrong"}
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.record_edit_suggestion_event(event)
            body = mock_req.call_args[0][2]
            assert body == event

    def test_error_propagation_500(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(500, '{"error": "server error"}'),
        ):
            resp = client.record_edit_suggestion_event({"action": "accept"})
            assert not resp.ok
            assert resp.status == 500


# ── get_blueprints_agent_alerts ──────────────────────────────────────


class TestGetBlueprintsAgentAlerts:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_blueprints_agent_alerts()
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/agent/alerts" in url
            # Regression: legacy /foundry-old/agent/alerts is dead (404 on
            # the live 0.35.3 server). Plugin must no longer hit it.
            assert "/foundry-old/" not in url

    def test_default_params(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_blueprints_agent_alerts()
            body = mock_req.call_args[0][2]
            assert body["project_id"] == "proj-1"
            assert body["agent_alert_context"]["blueprint_id"] is None
            assert body["agent_alert_context"]["is_code_analysis_active"] is False
            assert body["dismissal_timestamps"] == {}
            assert "conversation_id" not in body

    def test_with_all_params(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        timestamps = {"alert-1": "2026-01-01T00:00:00Z"}
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_blueprints_agent_alerts(
                blueprint_id="bp-1",
                conversation_id="conv-1",
                is_code_analysis_active=True,
                dismissal_timestamps=timestamps,
            )
            body = mock_req.call_args[0][2]
            assert body["agent_alert_context"]["blueprint_id"] == "bp-1"
            assert body["agent_alert_context"]["is_code_analysis_active"] is True
            assert body["conversation_id"] == "conv-1"
            assert body["dismissal_timestamps"] == timestamps

    def test_project_id_from_client(self):
        client = SoftwareFactoryClient("tok", "my-project")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_blueprints_agent_alerts()
            url = mock_req.call_args[0][1]
            assert "/v2/project/my-project/blueprints/agent/alerts" in url
            body = mock_req.call_args[0][2]
            assert body["project_id"] == "my-project"

    def test_error_propagation_403(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                403,
                '{"error": "forbidden"}',
                recovery_hint="AUTH_RECOVERY: HTTP 403",
            ),
        ):
            resp = client.get_blueprints_agent_alerts()
            assert not resp.ok
            assert resp.status == 403


class TestGetFoundryAgentAlertsDeprecationShim:
    """The legacy method name is preserved for one release as a
    deprecation shim that routes to ``get_blueprints_agent_alerts``.
    The legacy ``/foundry-old/agent/alerts`` URL is 404 on the live
    0.35.3 server; this regression test guarantees the plugin no longer
    constructs that URL even when callers use the old method name.
    """

    def test_emits_deprecation_warning_and_routes_to_v2(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                client.get_foundry_agent_alerts(blueprint_id="bp-1")

            assert any(
                issubclass(w.category, DeprecationWarning)
                and "get_blueprints_agent_alerts" in str(w.message)
                for w in caught
            )

            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/agent/alerts" in url
            assert "/foundry-old/" not in url
            body = mock_req.call_args[0][2]
            assert body["agent_alert_context"]["blueprint_id"] == "bp-1"


# ── get_work_orders_agent_alerts ─────────────────────────────────────


class TestPerAgentAlertsCoverage:
    """P1-13 regression. The plugin exposes module-scoped agent
    alert endpoints for the two modules that have them in v0.35.3
    live traffic:

    - ``POST /v2/project/{pid}/blueprints/agent/alerts`` — covered
      by :meth:`get_blueprints_agent_alerts`.
    - ``POST /v2/project/{pid}/agents/work-orders-agent/alerts`` —
      covered by :meth:`get_work_orders_agent_alerts`.

    The Requirements module has NO agent-alerts endpoint
    (``POST /requirements/agent/alerts`` returned 404 in the live
    capture; see P0-07). The plugin must NOT expose a
    ``get_requirements_agent_alerts`` method that would shoot the
    dead URL.
    """

    def test_no_requirements_agent_alerts_method(self):
        """Regression: do not re-introduce the dead requirements-agent
        alerts surface. The endpoint returns 404 on the live server."""
        client = SoftwareFactoryClient("tok", "proj-1")
        assert not hasattr(client, "get_requirements_agent_alerts"), (
            "The /requirements/agent/alerts endpoint is 404 on v0.35.3 "
            "(see P0-07). Do not add this method back."
        )

    def test_blueprints_alerts_url_is_v2_module_scoped(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "[]")
        ) as mock_req:
            client.get_blueprints_agent_alerts()
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/blueprints/agent/alerts" in url

    def test_work_orders_alerts_url_is_v2_agent_scoped(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client, "_request", return_value=ApiResponse(200, "{}")
        ) as mock_req:
            client.get_work_orders_agent_alerts()
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/agents/work-orders-agent/alerts" in url


class TestGetWorkOrdersAgentAlerts:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_work_orders_agent_alerts()
            assert mock_req.call_args[0][0] == "POST"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/agents/work-orders-agent/alerts" in url

    def test_default_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_work_orders_agent_alerts()
            body = mock_req.call_args[0][2]
            assert body == {}

    def test_custom_body(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        custom = {"filter": "unread", "limit": 5}
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_work_orders_agent_alerts(body=custom)
            body = mock_req.call_args[0][2]
            assert body == custom

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_work_orders_agent_alerts()
            assert not resp.ok
            assert resp.status == 404


# ── list_conversations ───────────────────────────────────────────────


class TestListConversations:
    def test_v2_path_with_agent_name(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.list_conversations(agent_name="requirements-agent")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/conversations" in url
            assert "agent_name=requirements-agent" in url
            # Regression: legacy /common/conversations is now 404 on the live
            # server. Plugin must no longer hit it.
            assert "/common/conversations" not in url

    def test_each_agent_name(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        for agent_name in (
            "requirements-agent",
            "blueprints-agent",
            "work-orders-agent",
            "foundry-agent",
        ):
            with patch.object(
                client,
                "_request",
                return_value=ApiResponse(200, "[]"),
            ) as mock_req:
                client.list_conversations(agent_name=agent_name)
                url = mock_req.call_args[0][1]
                assert f"agent_name={agent_name}" in url

    def test_missing_agent_name_returns_400_without_request(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(client, "_request") as mock_req:
            resp = client.list_conversations()
            assert mock_req.call_count == 0, (
                "Should not hit the network when agent_name is missing"
            )
            assert resp.status == 400
            assert "agent_name is required" in resp.body

    def test_legacy_agent_id_kwarg_is_translated_with_warning(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                client.list_conversations(agent_id="foundry-agent")

            url = mock_req.call_args[0][1]
            assert "agent_name=foundry-agent" in url
            assert "agent_id=" not in url
            assert any(
                issubclass(w.category, DeprecationWarning)
                and "agent_name" in str(w.message)
                for w in caught
            )

    def test_legacy_pagination_kwargs_warn(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                client.list_conversations(
                    agent_name="foundry-agent", page=2, page_size=25
                )
            url = mock_req.call_args[0][1]
            assert "page=" not in url
            assert any(
                issubclass(w.category, DeprecationWarning)
                and "does not paginate" in str(w.message)
                for w in caught
            )

    def test_error_propagation_500(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(500, '{"error": "server error"}'),
        ):
            resp = client.list_conversations(agent_name="foundry-agent")
            assert not resp.ok
            assert resp.status == 500


# ── get_conversation_events_tail ─────────────────────────────────────


class TestGetConversationEventsTail:
    def test_url_construction_no_cursor(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_conversation_events_tail("conv-abc")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/conversations/conv-abc/events/tail" in url
            assert "tail_user_messages=10" in url
            assert "oldest_event_id" not in url

    def test_custom_tail_user_messages(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_conversation_events_tail("conv-1", tail_user_messages=3)
            url = mock_req.call_args[0][1]
            assert "tail_user_messages=3" in url

    def test_with_cursor(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_conversation_events_tail(
                "conv-1",
                tail_user_messages=5,
                oldest_event_id="evt-cursor-99",
            )
            url = mock_req.call_args[0][1]
            assert "tail_user_messages=5" in url
            assert "oldest_event_id=evt-cursor-99" in url

    def test_pagination_round_trip(self):
        """Verify a caller can advance the cursor across two calls using
        the response's ``oldest_event_id`` field.
        """
        client = SoftwareFactoryClient("tok", "proj-1")
        page1 = json.dumps(
            {
                "conversation_id": "conv-1",
                "events": [{"id": "evt-3"}, {"id": "evt-2"}],
                "has_older_events": True,
                "oldest_event_id": "evt-2",
            }
        )
        page2 = json.dumps(
            {
                "conversation_id": "conv-1",
                "events": [{"id": "evt-1"}],
                "has_older_events": False,
                "oldest_event_id": "evt-1",
            }
        )
        with patch.object(
            client,
            "_request",
            side_effect=[ApiResponse(200, page1), ApiResponse(200, page2)],
        ) as mock_req:
            r1 = client.get_conversation_events_tail("conv-1", tail_user_messages=2)
            assert r1.json()["has_older_events"] is True
            cursor = r1.json()["oldest_event_id"]
            r2 = client.get_conversation_events_tail(
                "conv-1", tail_user_messages=2, oldest_event_id=cursor
            )
            assert r2.json()["has_older_events"] is False

            url1 = mock_req.call_args_list[0][0][1]
            url2 = mock_req.call_args_list[1][0][1]
            assert "oldest_event_id" not in url1
            assert "oldest_event_id=evt-2" in url2

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_conversation_events_tail("missing")
            assert not resp.ok
            assert resp.status == 404


# ── get_conversation ─────────────────────────────────────────────────


class TestGetConversation:
    def test_url_construction(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "{}"),
        ) as mock_req:
            client.get_conversation("conv-abc")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/conversations/conv-abc" in url

    def test_error_propagation_404(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(404, '{"error": "not found"}'),
        ):
            resp = client.get_conversation("bad-id")
            assert not resp.ok
            assert resp.status == 404


# ── get_custom_skills ────────────────────────────────────────────────


class TestGetCustomSkills:
    def test_url_with_foundry_module(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_custom_skills("foundry")
            assert mock_req.call_args[0][0] == "GET"
            url = mock_req.call_args[0][1]
            assert "/v2/project/proj-1/custom-skills?module=foundry" in url

    def test_url_with_requirements_module(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(200, "[]"),
        ) as mock_req:
            client.get_custom_skills("requirements")
            url = mock_req.call_args[0][1]
            assert "module=requirements" in url

    def test_error_propagation_403(self):
        client = SoftwareFactoryClient("tok", "proj-1")
        with patch.object(
            client,
            "_request",
            return_value=ApiResponse(
                403,
                '{"error": "forbidden"}',
                recovery_hint="AUTH_RECOVERY: HTTP 403",
            ),
        ):
            resp = client.get_custom_skills("foundry")
            assert not resp.ok
            assert resp.status == 403


# ── Capabilities ─────────────────────────────────────────────────────


class TestAgentCapabilities:
    def test_write_agent_chat_capability_removed(self):
        """``("write", "agent_chat")`` was removed from the registry
        in v0.35.3 alignment when the underlying
        ``chat_with_foundry_agent`` shim was deleted (Step 3b). The
        canonical entry is now ``("write", "agent_chat_v2")`` →
        ``chat_with_agent``."""
        result = SoftwareFactoryClient.check_capability("write", "agent_chat")
        assert result["exists"] is False

        v2 = SoftwareFactoryClient.check_capability("write", "agent_chat_v2")
        assert v2["exists"] is True
        assert v2["method"] == "chat_with_agent"

    def test_write_edit_events(self):
        result = SoftwareFactoryClient.check_capability("write", "edit_events")
        assert result["exists"] is True
        assert result["method"] == "record_edit_suggestion_event"

    def test_read_blueprints_alerts(self):
        result = SoftwareFactoryClient.check_capability("read", "blueprints_alerts")
        assert result["exists"] is True
        assert result["method"] == "get_blueprints_agent_alerts"

    def test_read_foundry_alerts_legacy_name_still_resolves(self):
        result = SoftwareFactoryClient.check_capability("read", "foundry_alerts")
        assert result["exists"] is True
        assert result["method"] == "get_foundry_agent_alerts"

    def test_read_wo_alerts(self):
        result = SoftwareFactoryClient.check_capability("read", "wo_alerts")
        assert result["exists"] is True
        assert result["method"] == "get_work_orders_agent_alerts"

    def test_list_conversations(self):
        result = SoftwareFactoryClient.check_capability("list", "conversations")
        assert result["exists"] is True
        assert result["method"] == "list_conversations"

    def test_read_conversations(self):
        result = SoftwareFactoryClient.check_capability("read", "conversations")
        assert result["exists"] is True
        assert result["method"] == "get_conversation"

    def test_read_conversation_events_tail(self):
        result = SoftwareFactoryClient.check_capability(
            "read", "conversation_events_tail"
        )
        assert result["exists"] is True
        assert result["method"] == "get_conversation_events_tail"

    def test_list_custom_skills(self):
        result = SoftwareFactoryClient.check_capability("list", "custom_skills")
        assert result["exists"] is True
        assert result["method"] == "get_custom_skills"
