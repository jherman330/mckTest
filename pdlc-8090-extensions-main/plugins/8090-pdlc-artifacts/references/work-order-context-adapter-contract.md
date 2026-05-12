# Work Order Context Adapter Contract

This contract names the semantic operations a transport plugin must provide to
use the shared Work Order context assembly protocol. Adapters translate their
own MCP tool payloads or REST API responses into these semantics.

## Contract Principles

- The shared protocol is transport-neutral.
- Adapters must use their plugin's approved access path.
- Adapters must preserve source provenance.
- Adapters must report unavailable or partial data explicitly.
- Adapters must not silently fall back to a different data source.

## Required Operations

### `resolve_work_order(ref: str) -> ResolvedWorkOrder`

Resolve a user reference into one Work Order. Accepted refs are Work Order
numbers, UUIDs, URLs containing UUIDs, and title/description text.

Ambiguous title/description matches must return an ambiguity error with the
candidate list. They must not pick the first result silently.

### `read_work_order_detail(work_order_id: str) -> WorkOrderDetail`

Read the canonical Work Order detail payload. The returned detail should include
description content, status, implementation-plan metadata when available,
linked contexts, relationships, labels, dependencies, and linked pull requests.

### `list_linked_contexts(detail: WorkOrderDetail) -> list[LinkedContext]`

Extract semantic linked contexts from the canonical Work Order detail.

Each item must include:

- `context_type`: `requirement`, `blueprint`, `artifact`, or another explicit type
- `context_entity_id`
- `context_entity_title`
- provenance fields from the source payload
- raw transport metadata worth preserving downstream

### `read_requirement(requirement_id: str) -> ContextArtifact`

Read a Requirement document and return a normalized artifact envelope. Preserve
the original id, title, markdown, version metadata, and source provenance.

### `read_blueprint(blueprint_id: str) -> ContextArtifact`

Read a Blueprint document and return a normalized artifact envelope. Preserve
document id, title, markdown, version metadata, and source provenance.

### `search_requirements(query: str) -> list[ContextArtifact]`

Search Requirements by title or content when linked context metadata is missing
or when a Blueprint-derived reference needs resolution.

### `search_blueprints(query: str) -> list[ContextArtifact]`

Search Blueprints by title or content. This operation is required for the
`@BlueprintName` follow rule.

### `read_text_artifacts(query: str) -> list[ContextArtifact]`

Find and read text-readable supporting artifacts relevant to the Work Order.
Unsupported binary artifacts must be reported as unreadable rather than hidden.

### `record_source_provenance(source: ContextArtifact) -> str`

Return a stable human-readable provenance string for the source. Examples:

- `MCP read_blueprint(blueprint_id=...)`
- `REST get_work_order_detail(...).linked_contexts[2]`
- `REST download_artifact(...)`

## Shared Data Shapes

### `ResolvedWorkOrder`

```text
id: str
number: int | None
title: str
status: str
description_markdown: str
transport: str
provenance: str
raw: mapping
```

### `WorkOrderDetail`

```text
id: str
number: int | None
title: str
status: str
description_markdown: str
linked_contexts: list[LinkedContext]
relationships: mapping
linked_pull_requests: list[mapping]
transport: str
provenance: str
raw: mapping
```

### `LinkedContext`

```text
context_type: str
context_entity_id: str
context_entity_title: str
artifact_type: str | None
file_type: str | None
provenance: str
raw: mapping
```

### `ContextArtifact`

```text
source_type: str
source_id: str
source_title: str
transport: str
fetched_at: str
normalized_markdown: str
provenance: str
quality: str
blocking_gaps: list[str]
referenced_by: list[str]
raw: mapping
```

## Adapter-Specific Guardrails

### MCP Adapter

The MCP adapter must use installed 8090 MCP read tools for Stages 1-5 and MCP
status tools only where the MCP execution skill permits them.

### REST Adapter

The REST adapter must use `plugins/8090-extension-ui/lib/api_client_8090.py`.
It must preserve session bootstrap, Cognito credential resolution, API
staleness checks, liveness/preflight checks, and markdown sanitization.

## Error Handling

Adapters should return explicit errors for:

- unresolved Work Order references
- ambiguous Work Order matches
- failed remote reads
- missing linked contexts
- unsupported artifacts
- source content that cannot be normalized

Partial context is allowed for read-only pull summaries. Partial context blocks
implementation until the user explicitly accepts the documented risk.
