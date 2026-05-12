# Search, Schema Validation & SSE — Feature Blueprint

## Feature Summary

Three stdlib-only utility modules that support the 8090 Software Factory
plugin's read and agent interaction paths. `#Search` provides client-side
regex search across all entity types via fetch-all plus local matching.
`#SchemaValidator` compares live API responses against an OpenAPI spec to
detect drift. `#SSEParser` implements the W3C Server-Sent Events
specification for consuming the 8090 Foundry Agent chat endpoint.
Together they satisfy @Search, Schema Validation & SSE Requirements.

## Component Blueprint Composition

### @8090 Sync Operations

`#Search` depends on `#SoftwareFactoryClient` for data fetching — it
calls `list_blueprints()`, `get_blueprint()`, `list_requirements_tree()`,
`get_requirement()`, `list_work_orders_grouped()`, and
`list_artifacts()` / `download_artifact()` to retrieve content, then
applies regex locally.

### @Session/Auth Management

All `#Search` functions require an authenticated `#SoftwareFactoryClient`
session. `#SchemaValidator` and `#SSEParser` are standalone and have no
auth dependency.

## Solution Design

### Search (`lib/search.py`)

Client-side search via fetch-all across entities plus local regex
matching.

#### Core Functions

| Function | Purpose | Data Source |
|----------|---------|-------------|
| `search_with_context(text, pattern, context_lines)` | Regex search with surrounding context lines | Any text |
| `search_blueprints(client, pattern)` | Fetch navigator tree, read each blueprint, search content | `#SoftwareFactoryClient` |
| `search_requirements(client, pattern, document_type?)` | Fetch requirements tree, read each document, search content | `#SoftwareFactoryClient` |
| `search_work_orders(client, query)` | Fetch grouped work orders, substring match on title | `#SoftwareFactoryClient` |
| `search_artifacts(client, pattern)` | Paginate all artifacts, download text content, search | `#SoftwareFactoryClient` (S3) |

#### Internal Helpers

| Function | Purpose |
|----------|---------|
| `_extract_blueprint_ids(tree)` | Recursively extract `blueprint_id` + `title` from features tree |
| `_extract_requirement_ids(nodes)` | Recursively extract `document_id` + `title` from requirements tree |

Each `search_*` function returns a list of match dicts with entity
metadata and context lines, using a consistent structured shape across
entity types. Patterns are compiled as case-insensitive regex. Invalid
regex patterns return an empty list.

### Schema Validator (`lib/schema_validator.py`)

Response shape validation against the OpenAPI spec to detect API drift.

#### Architecture

```mermaid
flowchart LR
    RESP[API Response] --> VAL[validate_response]
    SPEC[OpenAPI JSON] --> VAL
    VAL --> FINDINGS[list of SchemaDrift]
    FINDINGS --> REPORT[ValidationReport]
```

#### Data Model

```model
name: SchemaDrift
store: CacheMemory
description: A single schema drift finding between response and spec.
fields:
  - path: str (required)
  - drift_type: str (required; "missing_field" | "new_field" | "type_mismatch")
  - severity: DriftSeverity (required; ERROR | WARNING)
  - detail: str (required)
  - expected: str (nullable)
  - actual: str (nullable)
```

```model
name: ValidationReport
store: CacheMemory
description: Aggregated validation results for one endpoint.
fields:
  - endpoint: str (required)
  - findings: list[SchemaDrift] (required)
constraints:
  - has_errors derived from findings with severity ERROR
  - error_count and warning_count computed properties
```

#### Drift Types

| Drift | Severity | Meaning |
|-------|----------|---------|
| `new_field` | WARNING | Field in response not in spec (additive, non-breaking) |
| `missing_field` | ERROR | Required field absent from response (breaking) |
| `type_mismatch` | ERROR | Field type differs from spec (breaking) |

#### Spec Handling

- `load_spec(path)` reads the OpenAPI JSON from disk
- `resolve_ref(spec, ref)` resolves `$ref` pointers (`#/components/schemas/Foo`)
- Handles OpenAPI 3.0 (`type` + `nullable: true`) and 3.1 (`type` as list)
- `anyOf`/`oneOf` tried in order; passes if any sub-schema matches
- Array validation checks up to the first 10 elements (`_ARRAY_VALIDATION_LIMIT = 10`)

### SSE Parser (`lib/sse.py`)

W3C Server-Sent Events parser for the 8090 Foundry Agent chat endpoint.

#### Event Types (8090 Foundry Agent)

| Event | Data Fields | Purpose |
|-------|-------------|---------|
| `context_usage` | `current_tokens`, `max_tokens` | Token tracking |
| `thinking` | `part_id`, `delta`, `active` | Extended thinking deltas |
| `completion_details` | `model`, `requested_models` | Model info |
| `content` | `part_id`, `delta` | Response text deltas |
| `tool_call_partial` | `id`, `name`, `arguments_json_chunk` | Streaming tool call |
| `blocking_tool_call` | `id`, `name`, `arguments` | Complete tool call |
| `done` | `finish_reason` | Stream end (`stop` or `pending_tools`) |

#### API

| Class/Function | Purpose |
|----------------|---------|
| `SSEEvent` | Parsed event with `event`, `data`, `id`, `retry` fields; `.json()` for data parsing |
| `parse_sse_stream(text)` | Parse complete SSE text body into list of events |
| `iter_sse_lines(response)` | Parse streaming HTTP response line-by-line, yielding events |
| `ToolCall` | Typed tool call with `id`, `name`, `arguments`, optional `validation_error` |
| `FoundryAgentResponse` | Assembled response: `content`, `thinking`, `model`, `finish_reason`, `tool_calls` |
| `parse_foundry_agent_response(raw_sse)` | High-level parser assembling deltas into typed response |

#### W3C Compliance

The parser follows the W3C EventSource specification:
- Lines starting with `:` are comments (ignored)
- Empty lines dispatch the current event
- Supports `\n`, `\r\n`, and `\r` line endings
- Unknown field names are ignored
- Events with empty data are excluded from output

### Error Handling

| Module | Condition | Behavior |
|--------|-----------|----------|
| Search | Invalid regex pattern | Returns empty list (no exception) |
| Search | API call fails (`resp.ok` is False) | Returns empty list for that entity type |
| Search | Large project (>10 entities) | Logs warning about sequential fetch latency |
| Search (artifacts) | Non-text artifact | Skipped silently |
| Schema Validator | `$ref` cannot be resolved | Returns empty findings for that node |
| Schema Validator | No `type` in schema node | Returns empty findings (permissive) |
| SSE Parser | Malformed JSON in event data | `SSEEvent.json()` raises `ValueError`/`JSONDecodeError` |
| SSE Parser | Truncated stream | Dispatches any buffered event on stream end |
| SSE Parser (Foundry) | JSON decode error in event | Skipped with `continue` (logged) |

## System Contracts

### Key Contracts

| ID | Contract | Enforcement |
|----|----------|-------------|
| SC-SSV-K1 | **Search returns all matches.** `search_*` functions fetch every entity of the given type and apply regex locally — there is no server-side pagination cutoff that silently drops results. | Fetch-all pattern with pagination in `search_artifacts` |
| SC-SSV-K2 | **Schema validation is read-only.** `validate_response()` never modifies the response body or the spec — it produces findings only. | Pure function with no side effects |
| SC-SSV-K3 | **SSE parser handles malformed streams gracefully.** Truncated streams, unknown fields, and non-JSON data never raise unhandled exceptions from the parser itself. | Comment lines ignored, unknown fields ignored, `parse_foundry_agent_response` catches `JSONDecodeError` |
| SC-SSV-K4 | **Stdlib-only.** All three modules use Python standard library only — no `requests`, `httpx`, `aiohttp`, or third-party SSE libraries. | Import-time enforcement; CI would catch violations |

### Integration Contracts

| ID | Contract | Consumer |
|----|----------|----------|
| SC-SSV-I1 | `#Search` depends on `#SoftwareFactoryClient` for authenticated API calls. Search functions accept a `client` parameter and call its public methods. | `pdlc-8090-sync` skill |
| SC-SSV-I2 | `#SchemaValidator` depends on the OpenAPI spec file at `references/openapi-8090-factory.json`. Spec updates require re-validation. | API drift detection workflows |
| SC-SSV-I3 | `#SSEParser` is standalone — no dependencies on other modules. Consumed by any code that needs to parse 8090 Foundry Agent SSE responses. | Future Foundry Agent integration |

## Architecture Decision Records

### ADR-001: Client-Side Search via Fetch-All

**Context:** Search could be implemented server-side (if the API supports
it) or client-side by fetching all entities and filtering locally.

**Decision:** Client-side fetch-all with local regex. The 8090 API does
not expose a search endpoint. Fetching all entities and applying regex
locally keeps search available wherever authenticated API calls work.

**Consequences:** O(n) API calls per search — acceptable for current
project sizes (<100 entities per type). `search_artifacts` is explicitly
warned as expensive (S3 downloads). Trade-off: latency scales linearly
with project size.

### ADR-002: Stdlib-Only Constraint

**Context:** These modules could use `requests`, `httpx`, or
`sseclient-py` for convenience.

**Decision:** stdlib-only (`re`, `json`, `urllib`, `logging`). The plugin
targets environments where pip-installing dependencies is friction. The
API client already handles HTTP via `urllib`.

**Consequences:** No dependency management burden. Trade-off: more
verbose HTTP handling code, no streaming JSON parser, manual SSE parsing.

### ADR-003: SSE Parser as Separate Module

**Context:** SSE parsing could be inlined into the API client or kept as
a standalone module.

**Decision:** Standalone `sse.py` with generic W3C parsing plus a
Foundry-specific `parse_foundry_agent_response()` layer.

**Consequences:** The generic parser is reusable for any SSE source. The
Foundry-specific layer assembles deltas into typed `FoundryAgentResponse`
objects. Trade-off: two-level API (raw events vs. assembled response)
requires callers to choose the right entry point.

### ADR-004: Array Validation Checks First 10 Elements

**Context:** Schema validation could check every array element, just
the first, or a bounded sample.

**Decision:** Validate up to the first 10 elements
(`_ARRAY_VALIDATION_LIMIT = 10`). This catches heterogeneous responses
while bounding validation cost for large lists.

**Consequences:** Reasonable coverage without unbounded iteration.
Trade-off: won't detect drift in elements beyond position 10 (unlikely
in practice for this API). *(Reconciled 2026-04-06 — aligned spec to
implementation.)*

## Requirement Traceability

| Module | Requirements Satisfied | Implementation |
|--------|----------------------|----------------|
| Search | Content search across entity types | `search_with_context`, `search_blueprints`, `search_requirements`, `search_work_orders`, `search_artifacts` |
| Schema Validator | API drift detection | `validate_response`, `load_spec`, `ValidationReport` |
| SSE Parser | Foundry Agent stream consumption | `parse_sse_stream`, `iter_sse_lines`, `parse_foundry_agent_response` |
