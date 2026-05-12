# Backward Sync (Push) — Feature Blueprint

## Feature Summary

Backward Sync detects implementation drift between local code changes and
upstream PDLC artifacts in 8090 Software Factory, generates per-artifact gap
analysis reports, and writes approved changes back via REST API. The feature
supports four operating modes — full push, inspect-only, apply-from-prior-inspect,
and dry-run — each sharing a common changeset analysis pipeline but differing
in their terminal behavior. This blueprint corresponds to the requirements
defined in `docs/pdlc/plugins/8090-extension-ui/requirements/backward-sync-push.md`.

## Component Blueprint Composition

### @Changeset Analysis Pipeline

Shared computation (steps 0–7) used by all four push variants. Defined in
`references/8090-changeset-analysis.md` and orchestrated by the `pdlc-8090-sync`
skill. Computes a three-layer git diff (FR-1), detects the root branch (FR-2),
fetches upstream artifacts via `SoftwareFactoryClient`, and categorizes drift
into matched-identical, matched-diverged, unmatched-local, and
unmatched-upstream buckets.

### @Operation State Machine

Tracks every push through a deterministic state sequence persisted to
`.agents/work/8090-operation-state.json`. Implemented in
`lib/state_tracker.py` (`OperationStateTracker`, `PushState` enum) and
documented in `references/8090-state-machine.md`. Enables resume-after-interrupt
and post-hoc audit.

### @ArtifactWriter

Unified write interface (`lib/artifact_writer.py`) that routes saves to the
correct API endpoint and handles the ProseMirror format asymmetry between
requirements (JSON string) and blueprints (JSON object). After each REST
write, optionally syncs to the TipTap collaborative editor via
`lib/collab_sync.py`.

### @Content Validator

Pre-push validation gate (`lib/content_validator.py`) enforcing 8090 platform
conventions. Warning-level findings soft-block the save; info-level findings
are reported but non-blocking. Also includes ProseMirror fidelity checks for
unsupported markdown features (strikethrough, task lists, deeply nested lists).

### @Snapshot & Rollback

Pre-push safety net (`lib/snapshot.py`) that captures upstream content to
`.agents/work/` before every write, enabling manual rollback if a push
produces unexpected results (FR-7).

---

## Solution Design

### Data Model

#### Entities and Relationships

```
┌──────────────────┐     routes to     ┌─────────────────────────┐
│  ArtifactWriter  │────────────────►  │  SoftwareFactoryClient  │
│                  │                   │  (api_client_8090.py)   │
│  validate: bool  │                   └────────┬────────────────┘
└──────┬───────────┘                            │
       │                              ┌─────────┴──────────┐
       │ pre-save                     │ REST API endpoints  │
       ▼                              │                     │
┌──────────────────┐                  │  save_requirement() │  POST
│ContentValidator  │                  │  patch_blueprint()  │  PATCH
│ (content_        │                  │  update_work_order()│  PUT
│  validator.py)   │                  │  create_feature()   │  POST
└──────────────────┘                  └────────────────────-┘
```

**SaveResult** (`artifact_writer.py:47-54`) — outcome of every write:

| Field | Type | Purpose |
|-------|------|---------|
| `success` | `bool` | Whether the API returned 2xx |
| `artifact_type` | `str` | `requirement`, `blueprint`, `work_order`, `feature` |
| `artifact_id` | `str` | UUID of the written artifact |
| `status_code` | `int \| None` | HTTP status from the API |
| `detail` | `str` | Error message or collab sync status |
| `validation` | `ValidationResult \| None` | Validation findings if validation blocked the save |

**ValidationResult** / **ValidationWarning** (`content_validator.py:19-58`) —
validation output attached to `SaveResult` when `validate=True`:

| Field | Type | Purpose |
|-------|------|---------|
| `artifact_type` | `str` | Which artifact type was validated |
| `warnings` | `list[ValidationWarning]` | Individual findings |
| `has_warnings` | `bool` (property) | True if any severity=warning findings exist |

**SnapshotRecord** (`snapshot.py:12-29`) — metadata for a pre-push snapshot:

| Field | Type | Purpose |
|-------|------|---------|
| `artifact_type` | `str` | requirement, blueprint, or work_order |
| `artifact_id` | `str` | UUID of the snapshotted artifact |
| `content_hash` | `str` | SHA-256 of the original content |
| `file_path` | `Path` | Location of the snapshot file in `.agents/work/` |

**PushState enum** (`state_tracker.py:18-30`) — valid push states:

```
PREFLIGHT → FETCHING_UPSTREAM → COMPUTING_CHANGESET → GENERATING_DRIFT
  → AWAITING_APPROVAL → SNAPSHOTTING → PUSHING → SUMMARIZING → COMPLETED
```

Any state may transition to `FAILED`.

#### Persisted Files

| File | Format | Lifecycle | Requirement |
|------|--------|-----------|-------------|
| `.agents/work/8090-operation-state.json` | JSON | Created on start, deleted on COMPLETED/FAILED | FR-9 (audit) |
| `.agents/work/{ts}-drift-{type}-{id}.md` | Markdown + YAML frontmatter | Created during gap analysis, consumed by Apply | FR-3 |
| `.agents/work/{ts}-snapshot-{type}-{title}.md` | Markdown with HTML comment header | Created before each write | FR-7 |
| `.agents/work/8090-push-receipts.json` | JSON array (append-only) | Persists across sessions | FR-9 |
| `.agents/work/{ts}-push-summary.md` | Markdown | One per push operation | FR-10 |
| `.agents/work/{ts}-dry-run-push.md` | Markdown | One per dry-run | FR-13 |

### API Implementation

All writes route through `ArtifactWriter.save()` which dispatches to the
correct `SoftwareFactoryClient` method based on `artifact_type`.

#### `POST` — Save Requirement (FR-8)

**Client method**: `SoftwareFactoryClient.save_requirement()` (`api_client_8090.py:429-491`)

```
POST /v2/project/{project_id}/requirements/document/save
```

Request body:
```json
{
  "version_id": "<top-level id from GET>",
  "requirements_document_id": "<doc UUID>",
  "content_markdown": "<full markdown>",
  "content_prosemirror": "<JSON string (double-serialized)>"
}
```

The `version_id` is the GET response's top-level `id` field — not a field
literally called `version_id`. Auto-resolved via
`get_requirement_version_id()` when not provided. The `content_prosemirror`
field must be a JSON **string** (`json.dumps(dict)`), not a dict.
Serialization is handled inside the mixin; callers pass markdown only.

Optional `verify=True` reads back after save and warns on content mismatch.

#### `POST` — Save Blueprint (FR-8, v0.31.0+)

**Client method**: `SoftwareFactoryClient.save_blueprint()` in `_mixin_blueprints.py`

```
POST /v2/project/{project_id}/blueprints/document/save
```

Request body:
```json
{
  "version_id": "<from GET .id>",
  "blueprint_document_id": "<document UUID>",
  "content_markdown": "<full markdown>",
  "content_prosemirror": "<json.dumps({\"type\":\"doc\", ...})>"
}
```

As of v0.31.0, blueprints use the same shape as requirements:
`content_prosemirror` is a JSON **string**. The legacy
`patch_blueprint()` PATCH endpoint is read-only (returns 405) and the
client method now delegates to `save_blueprint()` with a
`DeprecationWarning`. ProseMirror conversion is handled
internally by `markdown_to_prosemirror()`.

#### `PUT` — Update Work Order (FR-8)

**Client method**: `SoftwareFactoryClient.update_work_order()` (`api_client_8090.py:594-649`)

```
PUT /planner/{project_id}/work-orders/{work_order_id}
```

Partial update supported. When `description` is provided,
`description_prosemirror` is generated automatically. The `ArtifactWriter`
filters kwargs through `ALLOWED_WO_KWARGS` (title, status, wo_type,
phase_number, blueprint_id, assignee_name_or_email, parent_id,
implementation_plan).

#### `POST` — Create Feature (FR-14)

**Client method**: `SoftwareFactoryClient.create_feature()` (`api_client_8090.py:715-730`)

```
POST /v2/project/{project_id}/requirements/feature-node/create
```

Creates both a requirement document and a linked Foundry blueprint.
`ArtifactWriter._save_feature()` chains: create feature → extract
`requirements_document_id` → save requirement content into the new document.

### Architecture

#### Module Structure

```mermaid
graph LR
    SKILL["8090-sync SKILL.md<br/>(orchestrator)"]
    CA["changeset-analysis.md<br/>(shared steps 0-7)"]
    PP["push-protocol.md"]
    IP["inspect-protocol.md"]
    AP["apply-protocol.md"]
    DR["dry-run-protocol.md"]
    AW["artifact_writer.py"]
    CV["content_validator.py"]
    PM["prosemirror.py"]
    CS["collab_sync.py"]
    ST["state_tracker.py"]
    SN["snapshot.py"]
    AC["api_client_8090.py"]

    SKILL --> CA
    SKILL --> PP
    SKILL --> IP
    SKILL --> AP
    SKILL --> DR
    PP --> CA
    IP --> CA
    AP --> AW
    PP --> AW
    AW --> CV
    AW --> PM
    AW --> CS
    AW --> AC
    PP --> ST
    PP --> SN
```

#### Data Flow — Full Push

```mermaid
sequenceDiagram
    participant User
    participant Skill as 8090-sync Skill
    participant Git
    participant API as SoftwareFactoryClient
    participant ST as StateTracker
    participant CV as ContentValidator
    participant AW as ArtifactWriter
    participant CS as CollabSync

    User->>Skill: "push drift"
    Skill->>ST: start() → PREFLIGHT
    Skill->>API: initialize_user() (liveness check)
    ST->>ST: transition(FETCHING_UPSTREAM)
    Skill->>API: list_requirements_tree()
    Skill->>API: list_blueprints()
    Skill->>API: list_work_orders_grouped()
    ST->>ST: transition(COMPUTING_CHANGESET)
    Skill->>Git: three-layer diff (committed, staged, unstaged)
    Skill->>Skill: categorize drift (matched/diverged/unmatched)
    ST->>ST: transition(GENERATING_DRIFT)
    Skill->>Skill: generate gap analysis reports
    Skill->>CV: validate per artifact
    ST->>ST: transition(AWAITING_APPROVAL)
    Skill->>User: present reports, request per-artifact approval
    User->>Skill: approve/reject per artifact
    ST->>ST: transition(SNAPSHOTTING)
    Skill->>API: fetch current content (pre-write snapshot)
    Skill->>Skill: snapshot.take_snapshot() → .agents/work/
    ST->>ST: transition(PUSHING)
    loop each approved artifact
        Skill->>AW: writer.save(type, id, markdown)
        AW->>CV: validate (if enabled)
        AW->>API: save_requirement / patch_blueprint / update_work_order
        AW->>CS: sync_to_editor (best-effort)
        Skill->>Skill: append push receipt
    end
    ST->>ST: transition(SUMMARIZING)
    Skill->>Skill: generate push summary
    ST->>ST: complete() → COMPLETED (delete state file)
    Skill->>User: push summary with applied/rejected/failed tables
```

#### Variant Behavior Matrix

| Variant | Changeset Analysis | Gap Analysis | Approval Gate | Snapshot | API Write | Summary |
|---------|-------------------|-------------|---------------|----------|-----------|---------|
| **Push** (FR-1–10) | Yes | Yes | Yes | Yes | Yes | Yes |
| **Inspect** (FR-11) | Yes | Yes | No | No | No | Read-only |
| **Apply** (FR-12) | Reuse prior | Reuse prior | Yes | Yes | Yes | Yes |
| **Dry-Run** (FR-13) | Yes | Yes | No | No | No (bodies constructed only) | Validation report |

#### ProseMirror Format Unification (ADR-001, updated v0.31.0)

As of API v0.31.0, requirements and blueprints share a unified
serialization contract: `content_prosemirror` is a JSON **string**
(`json.dumps(dict)`) for both modules. The mixin methods
(`save_requirement()` and `save_blueprint()`) handle this transparently:

- Requirements: `json.dumps(conversion.doc)` → JSON string
- Blueprints:   `json.dumps(conversion.doc)` → JSON string

The `prosemirror.py` module (`markdown_to_prosemirror()`) produces a
`ConversionResult` with `.doc` as a dict; the serialization happens
inside the client methods.

> **History**: prior to v0.31.0, blueprints used `doc_prosemirror` as a
> dict, requiring a runtime `_validate_prosemirror_format()` guard to
> catch mistakes. The guard was removed when the formats unified.

#### Two-Phase Write (REST + Yjs Sync)

After a successful REST write, `ArtifactWriter._sync_collab()` pushes the
ProseMirror JSON to the TipTap collaborative editor via `collab_sync.py`
→ `yjs_sync.py` WebSocket protocol. This is best-effort: failure is logged
and attached to `SaveResult.detail` but does not fail the overall save.
This ensures content is persisted to the document store even if the
collaborative layer is unavailable.

---

## System Contracts

### Key Contracts

**C-1: Empty content rejection** (FR-4, FR-8)
`ArtifactWriter.save()` raises `ValueError` if markdown is empty or
whitespace-only for requirements, blueprints, and work orders.

**C-2: Validation soft-block** (FR-4)
When `ArtifactWriter(client, validate=True)`, any warning-level finding from
`content_validator` returns `SaveResult(success=False)` with the
`ValidationResult` attached — the API call is never made.

**C-3: ProseMirror format invariant** (FR-8, v0.31.0+)
Both `save_requirement()` and `save_blueprint()` serialize
`content_prosemirror` to a JSON string internally before sending the
request, ensuring a uniform contract with the API. The earlier
`_validate_prosemirror_format()` runtime guard was removed when the
formats unified — the mixin construction is the single source of truth.

**C-4: Version concurrency** (FR-8)
Requirements use optimistic concurrency. `save_requirement()` auto-resolves
`version_id` via `get_requirement_version_id()` if not provided. A 409
Conflict response means the document was modified since the last read.

**C-5: Allowed kwargs whitelist** (FR-8)
Work order updates filter through `ALLOWED_WO_KWARGS`; feature creates
filter through `ALLOWED_FEATURE_KWARGS`. Unrecognized kwargs are logged
and silently dropped — never forwarded to the API.

**C-6: Snapshot before write** (FR-7)
The push protocol requires `snapshot.take_snapshot()` before every API write.
Each snapshot records the SHA-256 content hash for integrity verification.

**C-7: Receipt append-only** (FR-9)
Push receipts are appended to `8090-push-receipts.json` after each
successful write. Receipts contain no tokens, emails, or credentials.

**C-8: State machine determinism** (FR-9)
`OperationStateTracker` enforces that state transitions are valid for the
operation type (push or pull). Invalid transitions raise `ValueError`.
The state file is deleted on COMPLETED or FAILED — stale files from
prior sessions are detected and the user is offered resume or fresh start.

**C-9: Token lifecycle** (FR-6)
`SoftwareFactoryClient.token_is_expired` checks expiry with a 300-second
buffer (`TOKEN_EXPIRY_BUFFER_SECONDS`). The push protocol must re-check
between artifacts for multi-artifact pushes and re-extract if remaining
time < 5 minutes. Estimated duration: `artifact_count * 3 + 30` seconds.

**C-10: Non-fatal collab sync** (FR-8)
`_sync_collab()` is wrapped in a try/except. Failure appends to
`SaveResult.detail` but `SaveResult.success` remains `True` — the REST
write already persisted the content.

### Integration Contracts

**IC-1: REST API surface** (all FR)
All 8090 writes use `SoftwareFactoryClient` methods via stdlib `urllib`.
No MCP tools, no browser automation. Auth is Cognito JWT via `Bearer`
header, resolved from `pass` via `PassProvider`.

**IC-2: Git dependency** (FR-1, FR-2)
Changeset analysis requires `git` CLI. Three-layer diff computes committed,
staged, and unstaged changes against `origin/{root}`. Root branch detected
via `git remote show origin | grep 'HEAD branch'` with `main` → `master`
fallback.

**IC-3: Error recovery** (FR-8)
| Status | Action | Retries |
|--------|--------|---------|
| 401/403 | Refresh Cognito token via `auth.py refresh` | 1 |
| 409 | Re-fetch `version_id`, retry | 1 |
| 4xx | Log, skip artifact, continue | 0 |
| 5xx | Wait 3s, retry | 1 |

A single artifact failure never aborts the entire push.

**IC-4: Inspect → Apply handoff** (FR-11, FR-12)
Inspect produces drift reports with `version_id` and `content_hash` in
YAML frontmatter. Apply validates freshness by re-fetching upstream and
comparing hashes. Stale reports trigger a warning with re-inspect offer.

---

## Architecture Decision Records

### ADR-001: ProseMirror Dual-Format Serialization

**Context:** The 8090 API requires ProseMirror JSON alongside markdown for
requirements and blueprints, but the wire format differs: requirements expect
`content_prosemirror` as a JSON **string** (double-serialized), while
blueprints expected `doc_prosemirror` as a JSON **object**. Sending the wrong
format returned HTTP 422. This asymmetry was discovered during the WO-4 session
and caused multiple failed pushes. (FR-8)

**Update (v0.31.0):** The API unified the contract — both modules now
expect `content_prosemirror` as a JSON string. The `_validate_prosemirror_format()`
runtime guard that previously caught mistakes was removed; the mixin
construction is now the single source of truth.

**Decision:** `ArtifactWriter` and the per-module mixins
(`save_requirement()`, `save_blueprint()`) handle serialization
transparently so callers pass markdown only. The legacy
`patch_blueprint()` method is retained as a deprecated shim that
delegates to `save_blueprint()` and emits a `DeprecationWarning`.

**Consequences:** Callers never need to know about the format details.
The `prosemirror.py` module always returns a dict; serialization to
string happens inside the mixins. The previous "if the API ever unifies
formats" optimism in this ADR is now realized — only the mixin code
needed updating.

### ADR-002: Two-Phase Write (REST + Yjs Collaborative Sync)

**Context:** The 8090 TipTap editor reads from a Yjs CRDT layer, not directly
from the document store. A REST-only write persists content but leaves it
invisible in the editor until page refresh. Users reported "missing content"
after API pushes. (FR-8)

**Decision:** `ArtifactWriter` performs a two-phase write: REST save to the
document store, then best-effort Yjs WebSocket sync via `collab_sync.py` →
`yjs_sync.py` (pure Python, no Node.js dependency). Sync failure is non-fatal.

**Consequences:** Content is always persisted regardless of WebSocket
availability. The Yjs sync adds ~1-15 seconds per artifact. If `pycrdt` /
`websockets` are not installed, sync is silently skipped with a log message.

### ADR-003: Pre-Push Snapshots for Rollback Safety

**Context:** Pushing updated content to 8090 overwrites the existing artifact.
There is no server-side undo or version history exposed via the API (requirements
have `version_id` for concurrency but not for rollback). An erroneous push
could corrupt upstream artifacts with no recovery path. (FR-7)

**Decision:** Before each API write, capture the current upstream content to
a timestamped markdown file in `.agents/work/` via `snapshot.take_snapshot()`.
Include a SHA-256 content hash for integrity verification.

**Consequences:** Rollback is manual (re-push the snapshot content) but the
data is preserved. Snapshot files accumulate in the git-ignored work directory
and must be cleaned up periodically.

### ADR-004: Validation as Soft-Block, Not Hard-Block

**Context:** The content validator checks against 8090 platform conventions
(required sections, REQ-ID formats, single-responsibility titles). A hard
block would prevent pushes for stylistic issues, while no validation risks
pushing malformed content. (FR-4)

**Decision:** Warning-level findings soft-block: `ArtifactWriter` returns
`SaveResult(success=False)` with the `ValidationResult` attached. The skill
presents warnings to the user who must explicitly acknowledge per artifact.
Info-level findings are shown in the summary but do not block.

**Consequences:** Users retain control over push decisions while being
informed of potential issues. The `validate` flag on `ArtifactWriter` can be
toggled for automated vs. interactive use cases.

### ADR-005: State Machine with Resume Capability

**Context:** Push operations involve multiple API calls and can be
interrupted by network failures, token expiry, or user cancellation.
Without state tracking, a partial push leaves no record of which artifacts
were written and which were not. (FR-9)

**Decision:** Track push state in `.agents/work/8090-operation-state.json`
using `OperationStateTracker` with a `PushState` enum. On activation, check
for interrupted operations and offer resume from the last non-terminal state.
Terminal states (COMPLETED, FAILED) trigger cleanup (state file deletion)
after persisting an audit record.

**Consequences:** Resume is possible for long-running multi-artifact pushes.
The state file is a single JSON document overwritten on each transition,
keeping I/O simple. Audit records persist in timestamped files for
post-mortem analysis.

### ADR-006: Inspect/Apply Separation for Safety

**Context:** A full push combines analysis and mutation in a single operation.
For critical projects, users want to review drift reports before any API
writes occur, potentially across sessions. (FR-11, FR-12)

**Decision:** Split the push into Inspect (analysis only, idempotent) and
Apply (writes only, from prior reports). Apply validates freshness by
comparing `content_hash` and `version_id` from the report's YAML frontmatter
against current upstream state, warning if either has changed.

**Consequences:** Users can inspect repeatedly without side effects, share
reports for review, and apply at a later time. Freshness validation prevents
pushing against a stale analysis. The trade-off is that Apply requires a
prior Inspect — there is no standalone Apply path.
