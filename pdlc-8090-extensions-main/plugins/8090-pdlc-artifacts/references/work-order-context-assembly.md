# Work Order Context Assembly

This reference defines the shared, transport-neutral protocol for loading a
Work Order and its upstream 8090 artifacts into an execution-ready agent
context. Transport plugins provide adapters; this protocol owns the ordering,
state layout, quality checks, and blocking gates.

## Ownership

- `8090-pdlc-artifacts` owns this protocol, templates, and local state layout.
- Transport plugins own how remote content is resolved and fetched.
- The shared protocol never calls MCP tools, REST clients, browser automation,
  or direct HTTP. It only names semantic adapter operations.

## Intent Boundary

| User intent | Outcome |
|-------------|---------|
| `pull WO-<n>` / `load work order` | Fetch and summarize remote context for the current conversation. Does not imply implementation. |
| `implement WO-<n>` / `work on WO-<n>` | Fetch context, write durable per-WO execution state, analyze code, and pause at the coherence gate before implementation. |

Do not force the full implementation pipeline onto read-only pull requests.
Do not treat a read-only pull as approval to edit code.

## Accepted Work Order References

The adapter must accept these forms:

- Work Order number: `WO-109`, `109`
- Work Order UUID: bare UUID or UUID embedded in an 8090 URL
- Description or title text: allowed only when search returns exactly one
  confident match; ambiguous matches must be presented to the user first

## Context Assembly Stages

### Stage 0: Initialize Or Resume State

For execution intent, create or resume:

```text
.agents/work/wo-execution/WO-<n>/
  checklist.md
  context.md
  implementation-plan.md
  review-log.md
```

If files already exist, resume from them. Do not overwrite user-filled state.

### Stage 1: Resolve Work Orders

Use the transport adapter to resolve every user-supplied reference into a
canonical Work Order envelope containing:

- Work Order id
- Work Order number
- title
- status
- description or normalized markdown
- linked context metadata
- relationship metadata when available
- linked pull request metadata when available

Completed Work Orders must be called out before implementation proceeds.

### Stage 2: Extract Linked Contexts

Use the adapter's `list_linked_contexts` operation to produce semantic links:

- Requirements
- Blueprints
- text-readable artifacts
- platform or extended references

The adapter maps transport-specific fields to these semantic link types.

### Stage 3: De-Duplicate Batch References

For multiple Work Orders, de-duplicate Requirements, Blueprints, and artifacts
by semantic type plus id. Preserve provenance back to every Work Order that
referenced the item.

The durable `context.md` must retain per-Work-Order provenance even when the
content is fetched only once.

### Stage 4: Read Requirements

Requirements must be read before Blueprints. Extract and record:

- acceptance criteria relevant to the target Work Orders
- domain terminology
- behavior rules
- constraints
- cross-references to other Requirements

Empty, scaffolded, or missing Requirements are blocking gaps for implementation
unless the user explicitly accepts the risk.

### Stage 5: Read Blueprints

Blueprints must be read after Requirements and before Work Order-specific code
analysis. Extract and record:

- solution design sections relevant to the target Work Orders
- system contracts, API contracts, and data models
- ADRs and constraints
- traceability back to Requirements
- component composition references

#### `@BlueprintName` Follow Rule

Feature Blueprints frequently compose Component Blueprints by mention. Scan
Blueprint content for `@BlueprintName` references.

- Exact match: read the referenced Blueprint and record it in `context.md`.
- Multiple matches: record an ambiguous blocking gap and ask the user.
- No match: record an unresolved blocking gap and ask the user.

Do not certify context gathering while an unresolved `@BlueprintName` mention
could change implementation contracts.

### Stage 6: Read Artifacts

Read text-readable artifacts after Requirements, Blueprints, and Work Order
detail. Include only artifact content the adapter can safely normalize to text.
Binary or unsupported artifacts should be listed with a quality verdict of
`unreadable`, not silently ignored.

### Stage 7: Write Context State

For execution intent, update each Work Order's `context.md` with:

- Work Order metadata
- user request summary
- linked Requirement table
- linked Blueprint table
- followed `@BlueprintName` table
- artifact table
- quality verdicts
- blocking gaps
- relationship and PR metadata when available

### Stage 8: Code-Aware Gap Analysis

After remote context is assembled, analyze local code against the Work Order
scope. Record files to inspect, files to modify, files to create, tests to add,
conflicts, and assumptions in `implementation-plan.md`.

### Stage 9: Coherence Gate

Before implementation, present the action plan to the user and receive explicit
approval. Implementation must not start until the plan is approved or revised.

## Artifact Envelope

Every fetched source is normalized to this shared envelope:

| Field | Description |
|-------|-------------|
| `source_type` | `work_order`, `requirement`, `blueprint`, `artifact`, `platform_constraint`, or `extended_reference` |
| `source_id` | Transport-provided stable id when available |
| `source_title` | Human-readable title |
| `transport` | `mcp`, `rest`, or another named adapter |
| `fetched_at` | UTC timestamp for the fetch |
| `normalized_markdown` | Full readable markdown/text payload |
| `provenance` | Tool name, API method, URL, or adapter-provided source reference |
| `quality` | `populated`, `scaffolded`, `partial`, `unreadable`, or `missing` |
| `blocking_gaps` | List of gaps that block implementation |
| `referenced_by` | Work Order ids/numbers that referenced this source |

## Dependency Order

The canonical dependency order is:

```text
Requirement -> Blueprint -> Work Order -> artifacts -> code analysis
```

Summaries and returned artifact lists should preserve this order even when the
adapter fetches some data earlier for resolution.

## Blocking Gap Rules

Implementation must pause when any of these are present:

- Work Order reference cannot be resolved
- description search produces multiple plausible Work Orders
- linked Requirement is missing, empty, or only scaffolded
- linked Blueprint is missing, empty, or only scaffolded
- `@BlueprintName` mention is unresolved or ambiguous
- adapter cannot prove source provenance for required content
- transport guardrails failed or were bypassed

The user may explicitly accept a documented risk and proceed, but the risk must
remain visible in `context.md` and `implementation-plan.md`.
