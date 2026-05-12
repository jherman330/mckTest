# Forward Sync (Pull) — Feature Blueprint

## Feature Summary

Forward Sync fetches a work order and its full upstream PDLC knowledge chain
(requirement → blueprint → work order → artifacts) from 8090 Software Factory
into the agent's conversation context, preserving dependency order and injecting
platform-specific references when relevant. This blueprint describes how the
feature is built, grounded in the approved requirements in
`docs/pdlc/plugins/8090-extension-ui/requirements/forward-sync-pull.md`.

## Component Blueprint Composition

### @Session Bootstrap (`lib/boot.py`)

The pull operation cannot execute without a bootstrapped session. `boot()`
resolves `project_id` from a URL or bare UUID, obtains a Cognito token from
`pass`, validates token expiry, discovers `org_id` via `GET /common/projects`,
and runs a three-probe preflight. The returned `BootResult` gates all
downstream API calls — `BootResult.ready` must be `True` (auth resolved AND
REST client GREEN) before the pull proceeds. (FR-1, FR-9)

### @Preflight (`lib/preflight.py`)

Three dependency probes — REST Client, Playwright, Git — each return
`ProbeResult(name, status, detail)`. Pull requires only the REST Client probe
to be GREEN (`PreflightResult.pull_ready`). Playwright and Git are not
required. This asymmetry is intentional: pull is read-only and never touches
the working tree or browser. (FR-1)

### @REST API Client (`lib/api_client_8090.py`)

All data retrieval goes through `SoftwareFactoryClient`. The pull operation
uses the read-only subset of the 44-operation client. The client handles
Cognito Bearer auth, automatic retry on 5xx, and structured error responses
via `ApiResponse`. (FR-1, FR-2, FR-9)

### @Client-Side Search (`lib/search.py`)

When the work order lacks a `blueprint_id`, the pull falls back to
`search_blueprints()` which fetches the full navigator tree, reads each
blueprint, and applies case-insensitive regex matching against content.
Requirement lookup uses `search_requirements()` with the same
fetch-all-then-filter pattern. (FR-2)

### @Operation State Tracker (`lib/state_tracker.py`)

Every pull operation is tracked through a five-state machine persisted to
`.agents/work/8090-operation-state.json`. The tracker supports resume from
interrupted states and writes a final audit JSON on completion. (FR-7)

## Solution Design

### Data Model

#### BootResult (Session Context)

```python
@dataclass
class BootResult:
    project_id: str          # 8090 project UUID
    project_url: str         # normalized URL (empty for bare UUIDs)
    auth_status: str         # "resolved" | "expired" | "not_found" | "error"
    auth_error: str | None   # human-readable when auth_status != "resolved"
    org_id: str              # organization UUID (enrichment, not gate)
    preflight: PreflightResult | None
```

`BootResult.ready` requires `auth_status == "resolved"` AND
`preflight.pull_ready == True`.

#### ApiResponse (Transport)

```python
@dataclass
class ApiResponse:
    status: int
    body: str
    headers: dict[str, str]
```

All client methods return `ApiResponse`. The `ok` property checks
`200 <= status < 300`. The `json()` method deserializes `body`.

#### PullState (State Machine)

```python
class PullState(str, Enum):
    PREFLIGHT            = "PREFLIGHT"
    DISPATCHING_SUBAGENT = "DISPATCHING_SUBAGENT"
    AWAITING_SUBAGENT    = "AWAITING_SUBAGENT"
    LOADING_CONTEXT      = "LOADING_CONTEXT"
    PRESENTING_SUMMARY   = "PRESENTING_SUMMARY"
    COMPLETED            = "COMPLETED"
    FAILED               = "FAILED"
```

#### Artifact Envelope (Subagent Output)

Each fetched artifact is returned with YAML frontmatter:

```yaml
type: requirement | blueprint | work_order | artifact | error
subtype: feature | overview | platform_constraint | extended_ref
title: <artifact title>
id: <artifact UUID>
total_lines: <int>
quality: scaffolded | populated
```

Quality tagging rule (FR-4): `total_lines < 10` OR content matches template
placeholders (`REQ-XXX-001`, `[role]`, `[perform action]`) → `scaffolded`.
Otherwise → `populated`.

### API Implementation

The pull operation calls the following REST endpoints in sequence.
All endpoints require Cognito JWT via `Authorization: Bearer {token}`.

| Step | Method | Endpoint | Client Method | Req |
|------|--------|----------|---------------|-----|
| 1 | GET | `/planner/{project_id}/work-orders/{wo_id}` | `get_work_order()` | FR-1 |
| 2a | GET | `/blueprints/projects/{project_id}/blueprintsv2/{bp_id}` | `get_blueprint()` | FR-2 |
| 2b | GET | `/blueprints/projects/{project_id}/blueprintsv2/navigator-blueprints` | `list_blueprints()` | FR-2 |
| 3a | GET | `/v2/project/{project_id}/requirements/document/tree` | `list_requirements_tree()` | FR-2 |
| 3b | GET | `/v2/project/{project_id}/requirements/document?requirements_document_id={id}` | `get_requirement()` | FR-2 |
| 4 | GET | `/common/artifacts?project_id={id}&name={kw}` | `list_artifacts()` | FR-2 |
| 5 | GET | `/common/artifacts/{id}/download` | `download_artifact()` | FR-2 |

#### Work Order Resolution (FR-1)

The WO number is parsed from user input (e.g., "pull WO-42" → 42). The
subagent calls `list_work_orders_grouped()` to get all WOs, then matches by
`work_order_number`. `get_work_order()` reads the full WO by UUID with
`include_implementation_plan=true`, extracting `blueprint_id` and `feature_id`
from the response.

#### Upstream Chain Resolution (FR-2)

```
Work Order → blueprint_id → get_blueprint()
           → feature_name → list_requirements_tree() → match by title → get_requirement()
```

**Blueprint**: If `blueprint_id` is present in the WO, read directly via
`get_blueprint(blueprint_id)`. Otherwise, fall back to `search_blueprints()`
with WO title keywords — this fetches the entire navigator tree and reads
each blueprint to regex-match content.

**Requirement**: Search by `feature_name` (NOT `feature_id` — these are
different entities in the 8090 data model). `list_requirements_tree()` returns
a recursive tree; `search.py::_extract_requirement_ids()` flattens it. The
title match uses case-insensitive comparison. Note: the filter uses lowercase
`"feature"` but the API response returns uppercase `"FEATURE"` for
`document_type`.

**Artifacts** (optional): `list_artifacts(name=<keywords>)` filtered by
`supported_by_agent: true`, then `download_artifact()` for text-readable ones.

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant Skill as SKILL.md (Orchestrator)
    participant Boot as boot.py
    participant PF as preflight.py
    participant ST as state_tracker.py
    participant Sub as Subagent
    participant Client as api_client_8090.py
    participant Search as search.py
    participant API as 8090 REST API

    User->>Skill: "pull WO-42"
    Skill->>Boot: boot(project_uuid)
    Boot->>PF: run_preflight()
    PF-->>Boot: PreflightResult (REST=GREEN)
    Boot-->>Skill: BootResult(ready=True)

    Skill->>ST: start() → PREFLIGHT
    ST->>ST: transition(DISPATCHING_SUBAGENT)

    Skill->>Sub: dispatch with subagent prompt
    ST->>ST: transition(AWAITING_SUBAGENT)

    Sub->>Client: list_work_orders_grouped()
    Client->>API: GET /v2/project/{id}/work-orders/list/grouped
    API-->>Client: GroupedWorkOrderResponse
    Client-->>Sub: WO UUID resolved

    Sub->>Client: get_work_order(wo_uuid)
    Client->>API: GET /planner/{id}/work-orders/{wo_id}
    API-->>Client: WO with blueprint_id, feature_id

    alt blueprint_id present
        Sub->>Client: get_blueprint(blueprint_id)
    else no blueprint_id
        Sub->>Search: search_blueprints(pattern)
        Search->>Client: list_blueprints() + get_blueprint() per entry
    end
    Client->>API: GET /blueprints/.../blueprintsv2/{bp_id}
    API-->>Client: blueprint markdown

    Sub->>Client: list_requirements_tree()
    Client->>API: GET /v2/project/{id}/requirements/document/tree
    API-->>Client: recursive tree
    Sub->>Client: get_requirement(doc_id)
    Client->>API: GET /v2/project/{id}/requirements/document
    API-->>Client: requirement markdown

    Sub-->>Skill: ARTIFACTS_START...ARTIFACTS_END

    ST->>ST: transition(LOADING_CONTEXT)
    Skill->>Skill: Platform constraints injection (keyword scan)
    Skill->>Skill: Extended references injection

    ST->>ST: transition(PRESENTING_SUMMARY)
    Skill->>User: Summary with artifact list
    ST->>ST: complete() → audit JSON written, state file deleted
```

#### Module Dependency Graph

```mermaid
graph TD
    SKILL["SKILL.md<br/>(orchestrator)"] --> BOOT["boot.py"]
    SKILL --> ST["state_tracker.py"]
    SKILL --> PULL_PROTO["8090-pull-protocol.md"]

    BOOT --> PF["preflight.py"]
    BOOT --> PC["project_config.py"]
    BOOT --> PS["pass_secrets.py"]
    BOOT --> CLIENT["api_client_8090.py"]

    PF --> PS
    PF --> CLIENT

    CLIENT --> JWT["jwt_utils.py"]
    CLIENT --> PM["prosemirror.py"]

    SEARCH["search.py"] --> CLIENT

    PULL_PROTO --> SUBAGENT["Subagent Prompt"]
    SUBAGENT --> CLIENT
    SUBAGENT --> SEARCH

    style SKILL fill:#2d6a4f,color:#fff
    style CLIENT fill:#1b4332,color:#fff
    style ST fill:#40916c,color:#fff
```

#### Data Flow

1. **Input parsing**: SKILL.md extracts WO number via regex from user message.
2. **Bootstrap gate**: `boot.py` composes `project_config` + `pass_secrets` +
   `preflight` into a `BootResult`. Only `pull_ready` (REST Client GREEN) is
   required — Git and Playwright are not gated.
3. **State tracking**: `OperationStateTracker("pull", work_order_number=42)`
   persists JSON state at `.agents/work/8090-operation-state.json` on each
   transition.
4. **Subagent dispatch**: The structured prompt in `8090-pull-protocol.md` is
   sent to a subagent (Task tool or equivalent). If subagent dispatch is
   unavailable, steps execute inline. (FR-7)
5. **API calls**: All HTTP goes through `SoftwareFactoryClient._request()` which
   adds `Authorization: Bearer`, `Content-Type: application/json`, and
   `X-Sofa-Active-Org-Id` headers. Retries 5xx once after 3s delay.
6. **Quality tagging**: Applied per-artifact by the subagent before returning.
7. **Contextual injection**: SKILL.md applies keyword regex against blueprint +
   WO content for platform constraints and extended references.
8. **Summary**: Formatted output with boot status, preflight, liveness, and
   per-artifact line counts.

## System Contracts

### Key Contracts

| Contract | Description | Enforced By | Req |
|----------|-------------|-------------|-----|
| Read-only operation | Pull never mutates 8090 state — all calls are GET | Subagent prompt ("READ-ONLY") | FR-1 |
| Dependency order | Artifacts returned as requirement → blueprint → work_order → artifacts | Subagent prompt, ARTIFACTS_START/END wrapper | FR-3 |
| Token expiry buffer | Token rejected if < 300s remaining | `SoftwareFactoryClient.token_is_expired` (5 min buffer) | FR-9 |
| State file cleanup | State file deleted on COMPLETED or FAILED; audit record persisted first | `OperationStateTracker.complete()` / `.fail()` | FR-7 |
| No summarizing | Subagent returns full raw content, never summarized | Subagent prompt ("Return FULL raw content. No summarizing.") | FR-7 |
| Scaffolded warning | Artifacts with < 10 lines or template placeholders tagged `scaffolded` | Subagent quality logic | FR-4 |
| Feature name search | Requirement lookup uses `feature_name`, not `feature_id` | Subagent prompt, search.py title matching | FR-2 |

### Integration Contracts

| Surface | Contract | Detail |
|---------|----------|--------|
| 8090 REST API | Cognito JWT auth | All endpoints require `Authorization: Bearer {token}` |
| 8090 REST API | Org header | `X-Sofa-Active-Org-Id` sent when `org_id` is set on client |
| 8090 REST API | Grouped WO response | `list_work_orders_grouped` returns `{groups: [{group_key, items, ...}]}` parsed by `parse_grouped_work_orders()` |
| 8090 REST API | Requirements tree | Recursive `{children: [{requirements_document_id, title, document_type, children}]}` |
| 8090 REST API | Blueprint navigator | `{features_tree, foundations, system_diagrams}` — `search.py` walks all three arrays |
| `pass` (password store) | Credential resolution | Token at `pdlc/8090/cognito_token`; resolved by `PassProvider` |
| State file | JSON schema | `{operation_type, current_state, work_order_number, timestamp, artifacts_processed, error, state_history}` |
| Platform constraints | File presence | `references/8090-platform-constraints.md` must exist in plugin for injection to fire |
| API staleness | Verification file | `.api-verified-at.json` in plugin root; checked by `scripts/api_staleness_check.py` before any operation |

## Architecture Decision Records

### ADR-001: Client-Side Search via Fetch-All + Local Regex

**Context:** The 8090 API does not expose server-side full-text search for
blueprint or requirement content. The WO response may lack a `blueprint_id`,
requiring a search fallback (FR-2).

**Decision:** `search.py` implements a fetch-all-then-filter strategy: list the
entire navigator/requirements tree, read each document, and apply
case-insensitive regex locally. `search_blueprints()` walks `features_tree`,
`foundations`, and `system_diagrams` arrays from the navigator response.

**Consequences:** Network cost scales linearly with project size — every
blueprint/requirement is fetched. Acceptable for current project sizes but will
need pagination or server-side search for large projects. The
`search_artifacts()` function includes an explicit logger warning about S3
download cost.

### ADR-002: Subagent Dispatch for Context Isolation

**Context:** Pull fetches 3+ artifacts with full raw content. Injecting API
call output directly into the main conversation pollutes context and wastes
token budget (FR-7).

**Decision:** The pull operation is dispatched as a subagent (Task tool) with a
structured prompt defined in `references/8090-pull-protocol.md`. The subagent
returns full raw content wrapped in `ARTIFACTS_START` / `ARTIFACTS_END`
delimiters. If the harness doesn't support subagent dispatch, steps execute
inline as a graceful fallback.

**Consequences:** Main conversation stays clean — only the structured summary
is visible to the user. Trade-off: subagent dispatch adds latency and the
prompt must be self-contained (no access to conversation history).

### ADR-003: Preflight Asymmetry — Pull Only Requires REST Client

**Context:** Push operations need Git (for diffing against root branch) and
optionally Playwright (for browser-based verification). Pull is purely
read-only against the REST API (FR-1).

**Decision:** `PreflightResult.pull_ready` checks only the REST Client probe.
`push_ready` additionally requires Git GREEN. Playwright is informational
for both.

**Consequences:** Pull can succeed in environments without Git installed (e.g.,
sandboxed CI containers). The asymmetry is explicit in the `PreflightResult`
dataclass properties.

### ADR-004: Quality Tagging as Pre-Implementation Signal

**Context:** Some 8090 artifacts contain only template boilerplate from project
scaffolding. Agents that implement against scaffolded requirements produce
unreliable output (FR-4).

**Decision:** Each artifact is tagged `scaffolded` or `populated` using a
two-rule heuristic: (1) fewer than 10 lines, or (2) content matches template
placeholders via regex (`REQ-XXX-001`, `[role]`, `[perform action]`).
Scaffolded artifacts emit a user-facing warning.

**Consequences:** Simple heuristic may produce false positives on short but
substantive documents. The 10-line threshold and placeholder patterns are
tunable. Warning is advisory — it does not block the pull.

### ADR-005: Platform Constraints Injection via Keyword Scan

**Context:** Work orders touching AWS infrastructure need platform-specific
guardrails (Lambda limits, Step Function quotas, DynamoDB patterns, etc.)
that are not captured in the WO or blueprint (FR-5, FR-6).

**Decision:** A compiled regex of ~20 platform-relevant keywords is applied
case-insensitively to blueprint + WO content. On match,
`references/8090-platform-constraints.md` is appended to the pull output.
If the file doesn't exist, injection is skipped silently.

**Consequences:** Keyword list is static and may miss novel platform terms.
False positives (e.g., "pipeline" in a non-AWS context) are low-cost since
the constraints document is advisory. Extended references follow the same
pattern but use project-level config mappings.

### ADR-006: Stdlib-Only HTTP Client

**Context:** The plugin must work in environments without `pip install`
access — agent sandboxes, ephemeral CI containers, air-gapped workstations.

**Decision:** `api_client_8090.py` uses only `urllib.request` from the Python
standard library. No `requests`, `httpx`, or `aiohttp` dependency. Retry logic
(3s delay, 1 retry on 5xx) and auth error enrichment are implemented inline.

**Consequences:** No connection pooling, no async I/O, no automatic redirect
following (except S3 presigned URLs which use `urlopen` directly). The
simplicity-over-performance trade-off is appropriate for the low request volume
of pull operations (typically 3-6 API calls per pull).
