"""Tests for SSE parser module."""

import json
import warnings

import pytest

from sse import (
    AgentResponse,
    FoundryAgentResponse,
    SSEEvent,
    ToolCall,
    iter_sse_lines,
    parse_agent_response,
    parse_foundry_agent_response,
    parse_sse_stream,
)


# ── SSEEvent ─────────────────────────────────────────────────────────


class TestSSEEvent:
    def test_default_values(self):
        evt = SSEEvent()
        assert evt.event == "message"
        assert evt.data == ""
        assert evt.id is None
        assert evt.retry is None

    def test_json_parses_valid_data(self):
        evt = SSEEvent(data='{"key": "value"}')
        assert evt.json() == {"key": "value"}

    def test_json_raises_on_invalid(self):
        evt = SSEEvent(data="not json")
        with pytest.raises(json.JSONDecodeError):
            evt.json()

    def test_json_nested_objects(self):
        payload = {"outer": {"inner": [1, 2, 3]}, "flag": True}
        evt = SSEEvent(data=json.dumps(payload))
        assert evt.json() == payload


# ── parse_sse_stream ─────────────────────────────────────────────────


class TestParseSSEStream:
    def test_single_data_event_defaults_to_message(self):
        text = "data: hello\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].event == "message"
        assert events[0].data == "hello"

    def test_explicit_event_type(self):
        text = "event: status\ndata: ok\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].event == "status"
        assert events[0].data == "ok"

    def test_multiple_data_lines_concatenated(self):
        text = "data: line1\ndata: line2\ndata: line3\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].data == "line1\nline2\nline3"

    def test_multiple_events(self):
        text = "data: first\n\ndata: second\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 2
        assert events[0].data == "first"
        assert events[1].data == "second"

    def test_comment_lines_ignored(self):
        text = ": this is a comment\ndata: payload\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].data == "payload"

    def test_event_id_captured(self):
        text = "id: 42\ndata: hello\n\n"
        events = parse_sse_stream(text)
        assert events[0].id == "42"

    def test_retry_parsed_as_integer(self):
        text = "retry: 3000\ndata: hello\n\n"
        events = parse_sse_stream(text)
        assert events[0].retry == 3000

    def test_invalid_retry_ignored(self):
        text = "retry: not-a-number\ndata: hello\n\n"
        events = parse_sse_stream(text)
        assert events[0].retry is None
        assert events[0].data == "hello"

    def test_unknown_fields_ignored(self):
        text = "bogus: whatever\ndata: real\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].data == "real"

    def test_empty_data_events_excluded(self):
        text = "event: ping\n\ndata: real\n\n"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].data == "real"

    def test_leading_space_stripped_from_value(self):
        text = "data: hello\n\n"
        events = parse_sse_stream(text)
        assert events[0].data == "hello"

        text_no_space = "data:hello\n\n"
        events2 = parse_sse_stream(text_no_space)
        assert events2[0].data == "hello"

    def test_mixed_events_comments_empty_lines(self):
        text = (
            ": start\n"
            "event: update\n"
            "data: alpha\n"
            "\n"
            ": middle comment\n"
            "data: beta\n"
            "\n"
            "event: done\n"
            "id: 99\n"
            "data: gamma\n"
            "\n"
        )
        events = parse_sse_stream(text)
        assert len(events) == 3
        assert events[0].event == "update"
        assert events[0].data == "alpha"
        assert events[1].event == "message"
        assert events[1].data == "beta"
        assert events[2].event == "done"
        assert events[2].id == "99"
        assert events[2].data == "gamma"

    def test_no_trailing_empty_line_still_dispatches(self):
        text = "data: final"
        events = parse_sse_stream(text)
        assert len(events) == 1
        assert events[0].data == "final"


# ── iter_sse_lines ───────────────────────────────────────────────────


class TestIterSSELines:
    def _make_response(self, lines: list[str]) -> list[bytes]:
        return [line.encode("utf-8") for line in lines]

    def test_yields_events_from_byte_iterator(self):
        response = self._make_response(["data: hello\n", "\n"])
        events = list(iter_sse_lines(response))
        assert len(events) == 1
        assert events[0].data == "hello"

    def test_handles_utf8_decoding(self):
        response = self._make_response(["data: caf\u00e9 \u2603\n", "\n"])
        events = list(iter_sse_lines(response))
        assert len(events) == 1
        assert events[0].data == "caf\u00e9 \u2603"

    def test_multiple_events(self):
        response = self._make_response(
            [
                "event: a\n",
                "data: one\n",
                "\n",
                "event: b\n",
                "data: two\n",
                "\n",
            ]
        )
        events = list(iter_sse_lines(response))
        assert len(events) == 2
        assert events[0].event == "a"
        assert events[1].event == "b"

    def test_empty_stream_yields_nothing(self):
        events = list(iter_sse_lines([]))
        assert events == []


# ── AgentResponse (formerly FoundryAgentResponse) ───────────────────


def _build_sse(*events: dict) -> str:
    return "\n\n".join(f"data: {json.dumps(e)}" for e in events) + "\n\n"


class TestAgentResponse:
    def test_default_values(self):
        r = AgentResponse()
        assert r.content == ""
        assert r.thinking == ""
        assert r.model == ""
        assert r.finish_reason == ""
        assert r.tool_calls == []
        assert not r.has_tool_calls
        assert not r.is_complete
        assert not r.is_pending_tools

    def test_is_complete(self):
        r = AgentResponse(finish_reason="stop")
        assert r.is_complete
        assert not r.is_pending_tools

    def test_is_pending_tools(self):
        r = AgentResponse(finish_reason="pending_tools")
        assert r.is_pending_tools
        assert not r.is_complete

    def test_has_tool_calls(self):
        r = AgentResponse(tool_calls=[ToolCall("id", "name", {})])
        assert r.has_tool_calls

    def test_foundry_agent_response_alias(self):
        """The legacy ``FoundryAgentResponse`` name is preserved as a
        module-level alias. Slated for removal in a future plugin
        release (the legacy ``0.34.0`` target was reset when the
        plugin adopted the 0.35.3 API-tracking version scheme —
        Step 13)."""
        assert FoundryAgentResponse is AgentResponse


class TestParseFoundryAgentResponseDeprecationShim:
    """The legacy ``parse_foundry_agent_response`` function is
    preserved as a one-release deprecation shim that emits
    ``DeprecationWarning`` and delegates to ``parse_agent_response``."""

    def test_emits_deprecation_warning_and_returns_agent_response(self):
        raw = _build_sse(
            {"type": "content", "part_id": "p1", "delta": "ok"},
            {"type": "done", "finish_reason": "stop"},
        )
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            r = parse_foundry_agent_response(raw)
        assert isinstance(r, AgentResponse)
        assert r.content == "ok"
        assert any(
            issubclass(w.category, DeprecationWarning)
            and "parse_agent_response" in str(w.message)
            for w in caught
        )


class TestParseAgentResponse:
    def test_content_assembly(self):
        raw = _build_sse(
            {"type": "content", "part_id": "p1", "delta": "Hello"},
            {"type": "content", "part_id": "p1", "delta": " world"},
            {"type": "done", "finish_reason": "stop"},
        )
        r = parse_agent_response(raw)
        assert r.content == "Hello world"
        assert r.is_complete

    def test_thinking_assembly(self):
        raw = _build_sse(
            {"type": "thinking", "part_id": "t1", "delta": "Let me ", "active": True},
            {"type": "thinking", "part_id": "t1", "delta": "think", "active": True},
            {"type": "thinking", "part_id": "t1", "delta": "", "active": False},
            {"type": "content", "part_id": "c1", "delta": "Answer"},
            {"type": "done", "finish_reason": "stop"},
        )
        r = parse_agent_response(raw)
        assert r.thinking == "Let me think"
        assert r.content == "Answer"

    def test_model_captured(self):
        raw = _build_sse(
            {
                "type": "completion_details",
                "model": "claude-4",
                "requested_models": ["a", "b"],
            },
            {"type": "content", "part_id": "c1", "delta": "hi"},
            {"type": "done", "finish_reason": "stop"},
        )
        r = parse_agent_response(raw)
        assert r.model == "claude-4"

    def test_context_usage_tracked(self):
        raw = _build_sse(
            {"type": "context_usage", "current_tokens": 100, "max_tokens": 200000},
            {"type": "content", "part_id": "c1", "delta": "ok"},
            {"type": "context_usage", "current_tokens": 150, "max_tokens": 200000},
            {"type": "done", "finish_reason": "stop"},
        )
        r = parse_agent_response(raw)
        assert r.current_tokens == 150
        assert r.max_tokens == 200000

    def test_tool_call_parsed(self):
        raw = _build_sse(
            {
                "type": "tool_call_partial",
                "part_id": "p1",
                "id": "tc1",
                "name": "read_blueprint",
                "arguments_json_chunk": '{"blue',
            },
            {
                "type": "tool_call_partial",
                "part_id": "p1",
                "id": "tc1",
                "name": "read_blueprint",
                "arguments_json_chunk": 'print_id": "x"}',
            },
            {
                "type": "blocking_tool_call",
                "part_id": "p2",
                "id": "tc1",
                "name": "read_blueprint",
                "arguments": {"blueprint_id": "x"},
                "validation_error": None,
                "confirmation_message": None,
            },
            {"type": "done", "finish_reason": "pending_tools"},
        )
        r = parse_agent_response(raw)
        assert r.is_pending_tools
        assert r.has_tool_calls
        assert len(r.tool_calls) == 1
        assert r.tool_calls[0].name == "read_blueprint"
        assert r.tool_calls[0].arguments == {"blueprint_id": "x"}

    def test_tool_call_partial_assembled_without_blocking(self):
        """tool_call_partial chunks should be assembled into a ToolCall
        even when no blocking_tool_call event follows."""
        raw = _build_sse(
            {
                "type": "tool_call_partial",
                "id": "tc-orphan",
                "name": "search_blueprints",
                "arguments_json_chunk": '{"pat',
            },
            {
                "type": "tool_call_partial",
                "id": "tc-orphan",
                "name": "",
                "arguments_json_chunk": 'tern": "auth"}',
            },
            {"type": "done", "finish_reason": "pending_tools"},
        )
        r = parse_agent_response(raw)
        assert r.has_tool_calls
        assert len(r.tool_calls) == 1
        tc = r.tool_calls[0]
        assert tc.id == "tc-orphan"
        assert tc.name == "search_blueprints"
        assert tc.arguments == {"pattern": "auth"}

    def test_tool_call_partial_invalid_json_stored_as_raw(self):
        """Malformed JSON chunks should be stored under _raw key."""
        raw = _build_sse(
            {
                "type": "tool_call_partial",
                "id": "tc-bad",
                "name": "broken_tool",
                "arguments_json_chunk": '{"incomplete',
            },
            {"type": "done", "finish_reason": "pending_tools"},
        )
        r = parse_agent_response(raw)
        assert len(r.tool_calls) == 1
        assert r.tool_calls[0].arguments == {"_raw": '{"incomplete'}

    def test_tool_call_partial_skipped_when_blocking_exists(self):
        """tool_call_partial chunks already covered by a blocking_tool_call
        should not produce a duplicate ToolCall."""
        raw = _build_sse(
            {
                "type": "tool_call_partial",
                "id": "tc1",
                "name": "read_bp",
                "arguments_json_chunk": '{"id',
            },
            {
                "type": "tool_call_partial",
                "id": "tc1",
                "name": "",
                "arguments_json_chunk": '": "x"}',
            },
            {
                "type": "blocking_tool_call",
                "id": "tc1",
                "name": "read_bp",
                "arguments": {"id": "x"},
            },
            {"type": "done", "finish_reason": "pending_tools"},
        )
        r = parse_agent_response(raw)
        assert len(r.tool_calls) == 1
        assert r.tool_calls[0].arguments == {"id": "x"}

    def test_conversation_and_trace_ids(self):
        raw = _build_sse(
            {"type": "content", "part_id": "c1", "delta": "hi"},
            {"type": "done", "finish_reason": "stop"},
        )
        r = parse_agent_response(
            raw,
            conversation_id="conv-1",
            trace_id="trace-1",
        )
        assert r.conversation_id == "conv-1"
        assert r.trace_id == "trace-1"

    def test_invalid_json_events_skipped(self):
        raw = 'data: not-json\n\ndata: {"type": "done", "finish_reason": "stop"}\n\n'
        r = parse_agent_response(raw)
        assert r.finish_reason == "stop"

    def test_full_realistic_stream(self):
        raw = _build_sse(
            {"type": "context_usage", "current_tokens": 444, "max_tokens": 200000},
            {"type": "thinking", "part_id": "t1", "delta": "", "active": True},
            {
                "type": "completion_details",
                "model": "bedrock/claude-sonnet",
                "requested_models": ["bedrock/claude-sonnet", "openai/gpt-5.2"],
            },
            {
                "type": "thinking",
                "part_id": "t1",
                "delta": "Simple question",
                "active": True,
            },
            {"type": "thinking", "part_id": "t1", "delta": "", "active": False},
            {"type": "content", "part_id": "c1", "delta": "Hi Iz, "},
            {"type": "content", "part_id": "c1", "delta": "I'm here to help!"},
            {"type": "context_usage", "current_tokens": 601, "max_tokens": 200000},
            {"type": "done", "finish_reason": "stop"},
        )
        r = parse_agent_response(
            raw,
            conversation_id="05b15165",
            trace_id="db0234b3",
        )
        assert r.content == "Hi Iz, I'm here to help!"
        assert r.thinking == "Simple question"
        assert r.model == "bedrock/claude-sonnet"
        assert r.is_complete
        assert r.current_tokens == 601
        assert r.conversation_id == "05b15165"
        assert r.trace_id == "db0234b3"
