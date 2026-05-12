"""Server-Sent Events parser following the W3C EventSource specification.

Stdlib-only (no external dependencies). Intended for parsing SSE streams from
the 8090 Foundry Agent chat endpoint. Implements the W3C spec generically so
it will work regardless of the event types used.

The 8090 Foundry Agent chat endpoint uses the following SSE event types
(documented via Playwright investigation 2026-03-21):

- ``context_usage``  — token tracking (current_tokens, max_tokens)
- ``thinking``       — extended thinking deltas (part_id, delta, active)
- ``completion_details`` — model info (model, requested_models)
- ``content``        — response text deltas (part_id, delta)
- ``tool_call_partial`` — streaming tool call args (id, name, arguments_json_chunk)
- ``blocking_tool_call`` — complete tool call (id, name, arguments)
- ``done``           — stream end (finish_reason: stop | pending_tools)

See ``.agents/work/20260321_2105-sse-investigation-results.md`` for full
format documentation.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Iterator, NamedTuple

logger = logging.getLogger(__name__)


@dataclass
class SSEEvent:
    """A single parsed Server-Sent Event."""

    event: str = "message"
    data: str = ""
    id: str | None = None
    retry: int | None = None

    def json(self) -> dict:
        """Parse data as JSON. Raises ValueError/JSONDecodeError on failure."""
        return json.loads(self.data)


def _split_lines(text: str) -> list[str]:
    """Split on \\n, \\r\\n, or \\r (per W3C spec)."""
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


class SSEFieldResult(NamedTuple):
    """Result of processing a single SSE field line."""

    event: str
    data_parts: list[str]
    last_id: str | None
    retry: int | None


def _process_field(
    field_name: str,
    field_value: str,
    event: str,
    data_parts: list[str],
    last_id: str | None,
    retry: int | None,
) -> SSEFieldResult:
    if field_name == "event":
        event = field_value
    elif field_name == "data":
        data_parts.append(field_value)
    elif field_name == "id":
        last_id = field_value
    elif field_name == "retry":
        try:
            retry = int(field_value)
        except ValueError:
            pass
    return SSEFieldResult(event, data_parts, last_id, retry)


def _dispatch(
    event: str,
    data_parts: list[str],
    last_id: str | None,
    retry: int | None,
) -> SSEEvent | None:
    data = "\n".join(data_parts)
    if not data:
        return None
    return SSEEvent(event=event, data=data, id=last_id, retry=retry)


def parse_sse_stream(text: str) -> list[SSEEvent]:
    """Parse a complete SSE text body into a list of events.

    Follows the W3C Server-Sent Events specification:
    - Lines starting with ":" are comments (ignored)
    - Empty lines dispatch the current event
    - "event:" sets event type (default "message")
    - "data:" appends to data (newline between multiple data lines)
    - "id:" sets event ID
    - "retry:" sets retry interval (integer only)
    - Field names without ":" use the whole line as field name with empty value
    - Unknown field names are ignored

    Returns list of SSEEvent objects. Events with empty data are excluded.
    """
    events: list[SSEEvent] = []
    lines = _split_lines(text)

    event_type = "message"
    data_parts: list[str] = []
    last_id: str | None = None
    retry: int | None = None

    for line in lines:
        if line == "":
            evt = _dispatch(event_type, data_parts, last_id, retry)
            if evt is not None:
                events.append(evt)
            event_type = "message"
            data_parts = []
            continue

        if line.startswith(":"):
            continue

        if ":" in line:
            field_name, raw_value = line.split(":", 1)
            if raw_value.startswith(" "):
                raw_value = raw_value[1:]
        else:
            field_name = line
            raw_value = ""

        event_type, data_parts, last_id, retry = _process_field(
            field_name,
            raw_value,
            event_type,
            data_parts,
            last_id,
            retry,
        )

    evt = _dispatch(event_type, data_parts, last_id, retry)
    if evt is not None:
        events.append(evt)

    return events


def iter_sse_lines(response) -> Iterator[SSEEvent]:
    """Parse SSE events from an HTTP response object line-by-line.

    The response object must support iteration yielding bytes lines
    (like urllib.request.urlopen() responses do).

    Yields SSEEvent objects as complete events are parsed.
    Events with empty data are skipped.
    """
    event_type = "message"
    data_parts: list[str] = []
    last_id: str | None = None
    retry: int | None = None

    for raw_line in response:
        line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")

        if line == "":
            evt = _dispatch(event_type, data_parts, last_id, retry)
            if evt is not None:
                yield evt
            event_type = "message"
            data_parts = []
            continue

        if line.startswith(":"):
            continue

        if ":" in line:
            field_name, raw_value = line.split(":", 1)
            if raw_value.startswith(" "):
                raw_value = raw_value[1:]
        else:
            field_name = line
            raw_value = ""

        event_type, data_parts, last_id, retry = _process_field(
            field_name,
            raw_value,
            event_type,
            data_parts,
            last_id,
            retry,
        )

    evt = _dispatch(event_type, data_parts, last_id, retry)
    if evt is not None:
        yield evt


# ── 8090 agent response types ────────────────────────────────────────
#
# These types are emitted by the four 8090 agents (requirements,
# blueprints, work-orders, foundry). The class was named
# ``FoundryAgentResponse`` historically because the foundry agent was
# the only one accessible via the plugin; v0.35.3 added the other
# three agents and the SSE event shape is shared across all of them.
# The legacy name is retained as a module-level alias for one release.


@dataclass
class ToolCall:
    """A tool call requested by an 8090 agent."""

    id: str
    name: str
    arguments: dict[str, Any]
    validation_error: str | None = None
    confirmation_message: str | None = None


@dataclass
class AgentResponse:
    """Parsed response from a 8090 agent chat SSE stream.

    Assembles streaming deltas into complete content, thinking text,
    and tool calls. Used by all four agents (requirements, blueprints,
    work-orders, foundry).

    On non-2xx responses from the chat endpoint, ``finish_reason`` is
    set to ``"error"`` and ``error`` carries the diagnostic context
    (HTTP status, truncated body preview, ``x-trace-id``). Without
    this field the upstream caller could see ``finish_reason=="error"``
    but had no way to tell why — the original ``ApiResponse.body`` was
    discarded as soon as ``chat_with_agent`` returned. The body
    preview is truncated to 1000 chars to keep the structure
    log-safe even when the server returns a multi-megabyte HTML
    error page.
    """

    content: str = ""
    thinking: str = ""
    model: str = ""
    finish_reason: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    current_tokens: int = 0
    max_tokens: int = 0
    conversation_id: str = ""
    trace_id: str = ""
    error: dict | None = None

    @property
    def has_tool_calls(self) -> bool:
        return len(self.tool_calls) > 0

    @property
    def is_complete(self) -> bool:
        return self.finish_reason == "stop"

    @property
    def is_pending_tools(self) -> bool:
        return self.finish_reason == "pending_tools"


FoundryAgentResponse = AgentResponse
"""Deprecated alias — use :class:`AgentResponse`. Slated for removal
in a future plugin release (the legacy ``0.34.0`` removal target was
reset when the plugin adopted the API server's 0.35.3 version
scheme — Step 13)."""


def parse_agent_response(
    raw_sse: str,
    *,
    conversation_id: str = "",
    trace_id: str = "",
) -> AgentResponse:
    """Parse a raw SSE text body from a 8090 agent chat into a typed response.

    Args:
        raw_sse: The raw SSE text body from the chat endpoint.
        conversation_id: The ``x-conversation-id`` response header value.
        trace_id: The ``x-trace-id`` response header value.

    Returns:
        An :class:`AgentResponse` with assembled content, thinking,
        and tool calls.
    """
    result = AgentResponse(
        conversation_id=conversation_id,
        trace_id=trace_id,
    )

    thinking_parts: dict[str, list[str]] = {}
    content_parts: dict[str, list[str]] = {}
    tool_call_chunks: dict[str, list[str]] = {}
    tool_call_names: dict[str, str] = {}

    for event in parse_sse_stream(raw_sse):
        try:
            data = event.json()
        except (json.JSONDecodeError, ValueError):
            continue

        event_type = data.get("type", "")

        if event_type == "context_usage":
            result.current_tokens = data.get("current_tokens", 0)
            result.max_tokens = data.get("max_tokens", 0)

        elif event_type == "thinking":
            part_id = data.get("part_id", "default")
            thinking_parts.setdefault(part_id, []).append(
                data.get("delta", ""),
            )

        elif event_type == "completion_details":
            result.model = data.get("model", "")

        elif event_type == "content":
            part_id = data.get("part_id", "default")
            content_parts.setdefault(part_id, []).append(
                data.get("delta", ""),
            )

        elif event_type == "tool_call_partial":
            tool_id = data.get("id", "")
            tool_call_chunks.setdefault(tool_id, []).append(
                data.get("arguments_json_chunk", ""),
            )
            if data.get("name"):
                tool_call_names[tool_id] = data["name"]

        elif event_type == "blocking_tool_call":
            tc = ToolCall(
                id=data.get("id", ""),
                name=data.get("name", ""),
                arguments=data.get("arguments", {}),
                validation_error=data.get("validation_error"),
                confirmation_message=data.get("confirmation_message"),
            )
            result.tool_calls.append(tc)

        elif event_type == "done":
            result.finish_reason = data.get("finish_reason", "")

    for parts in thinking_parts.values():
        result.thinking += "".join(parts)
    for parts in content_parts.values():
        result.content += "".join(parts)

    for tool_id, chunks in tool_call_chunks.items():
        if not any(tc.id == tool_id for tc in result.tool_calls):
            assembled_json = "".join(chunks)
            name = tool_call_names.get(tool_id, "")
            try:
                args = json.loads(assembled_json) if assembled_json else {}
            except json.JSONDecodeError:
                args = {"_raw": assembled_json}
            result.tool_calls.append(ToolCall(id=tool_id, name=name, arguments=args))

    return result


def parse_foundry_agent_response(
    raw_sse: str,
    *,
    conversation_id: str = "",
    trace_id: str = "",
) -> AgentResponse:
    """Deprecated alias for :func:`parse_agent_response`.

    Slated for removal in a future plugin release (the legacy
    ``0.34.0`` removal target was reset when the plugin adopted the
    API server's 0.35.3 version scheme — Step 13). The SSE event
    shape is shared across all four 8090 agents (requirements,
    blueprints, work-orders, foundry); the foundry-specific name
    was historical.
    """
    import warnings

    warnings.warn(
        "parse_foundry_agent_response is deprecated; use parse_agent_response. "
        "Slated for removal in a future plugin release.",
        DeprecationWarning,
        stacklevel=2,
    )
    return parse_agent_response(
        raw_sse, conversation_id=conversation_id, trace_id=trace_id
    )
