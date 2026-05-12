# Bidirectional Sync Architecture

Blueprint for the 8090 Software Factory bidirectional sync system.
Covers forward sync (pull), backward sync (push), drift detection, and the
manifest-driven context selection model.

---

## Overview

The 8090 skill synchronizes PDLC artifacts between the IDE coding environment
and the 8090 Software Factory platform. Sync operates in two directions:

| Direction | Operation | Data Flow | Auth |
|-----------|-----------|-----------|------|
| **Forward** (Pull) | Read upstream artifacts into agent context | 8090 → IDE | REST API (Cognito JWT) |
| **Backward** (Push) | Write implementation drift back to platform | IDE → 8090 | REST API (Cognito JWT) |

---

## Forward Sync (Pull)

Pull fetches the PDLC knowledge chain for a work order in dependency order:
Requirement → Blueprint → Work Order.

### Data Flow

```
8090 Platform                         IDE Agent
┌──────────────┐                      ┌──────────────┐
│  Refinery    │  ──REST get_requirement──→   │  Agent       │
│  (Reqs)      │                      │  Context     │
├──────────────┤                      │              │
│  Foundry     │  ──REST get_blueprint──→    │  Primed with │
│  (Blueprints)│                      │  full PDLC   │
├──────────────┤                      │  chain       │
│  Planner     │  ──REST get_work_order──→    │              │
│  (Work Orders)│                     └──────────────┘
└──────────────┘
```

### Read-Only Guarantees

Pull never modifies upstream state. All reads go through the REST client using
read-only operations. A Cognito JWT is required — the REST client sends
`Authorization: Bearer {token}` on all API calls, including reads.

### Context Selection with Staleness Detection

On pull, the agent fetches live content from 8090 and optionally compares
against push receipts (`.agents/work/8090-push-receipts.json`) to detect
whether upstream content was modified by other contributors since the last push.

If a receipt exists for the artifact and the content hash differs, the agent
warns: "Upstream modified since last push." This is informational — it does
not block the pull.

### Conditional Context Injection

After fetching base artifacts, the pull protocol scans content for domain
keywords and conditionally injects supplementary references:

1. **Platform constraints** — triggered by infrastructure keywords (Lambda,
   ECS, SQS, etc.)
2. **Extended references** — triggered by subsystem keywords (observability,
   event workflow, framework selection)

This keeps context lean for UI-only work orders while providing deep
infrastructure context when needed.

---

## Backward Sync (Push)

Push detects implementation drift (code vs. PDLC artifacts) and writes
approved changes back to 8090 via the REST client.

### Data Flow

```
IDE Agent                              8090 Platform
┌──────────────┐                       ┌──────────────┐
│  Git diff    │                       │  Refinery    │
│  (changeset) │  ──API POST──→        │  (Reqs)      │
│              │                       ├──────────────┤
│  Gap analysis│  ──API PATCH──→       │  Foundry     │
│  (drift)     │                       │  (Blueprints)│
│              │                       ├──────────────┤
│  Approved    │  ──REST update_work_order──→     │  Planner     │
│  changes     │                       │  (Work Orders)│
└──────────────┘                       └──────────────┘
```

### Write Channel Routing

Different artifact types use different write channels due to 8090 API design:

| Artifact | Write Method | Auth | Format |
|----------|-------------|------|--------|
| Requirement | REST POST `/v2/project/.../document/save` + Yjs WebSocket sync | Cognito JWT | `content_prosemirror` as JSON **string** |
| Blueprint | REST POST `/v2/project/.../blueprints/document/save` + Yjs WebSocket sync | Cognito JWT | `content_prosemirror` as JSON **string** (v0.31.0+) |
| Work Order | REST `update_work_order` | Cognito JWT | Plain markdown |
| Feature | REST POST `.../feature-node/create` | Cognito JWT | JSON body |
| Artifact (file) | REST POST `/common/artifacts` + S3 PUT | Cognito JWT | Raw binary (presigned) |
| Artifact (text) | REST POST `/common/artifacts` + S3 PUT | Cognito JWT | Plain text (presigned) |

The `ArtifactWriter` class in `lib/artifact_writer.py` abstracts this routing.

### ProseMirror Format Asymmetry

As of API v0.31.0, requirements and blueprints share a unified
ProseMirror serialization contract:

- **Requirements** and **blueprints**: `content_prosemirror` must be a
  **JSON string** (double-serialized via `json.dumps(prosemirror_dict)`)

Sending the wrong format returns HTTP 422. Serialization happens inside
`save_requirement()` and `save_blueprint()`; callers pass markdown only.

> **Obsolete**: blueprints previously used `doc_prosemirror` as a dict;
> the `_validate_prosemirror_format()` runtime guard that enforced the
> asymmetry was removed when the formats unified.

---

## Drift Detection Philosophy

Drift is the delta between what the code implements and what PDLC artifacts
describe. The push protocol uses a three-layer diff:

1. **Committed changes**: `git diff merge-base...HEAD`
2. **Staged changes**: `git diff --cached`
3. **Unstaged changes**: `git diff`

This captures the full working tree state, not just committed work.

### Gap Analysis Structure

For each artifact, drift is classified into:

- **Contradictions**: Artifact states X, implementation does Y
- **Missing reflections**: Implementation details not captured in artifacts
- **Obsolete sections**: Artifact describes features no longer present

### Approval Gate

All proposed changes require explicit user approval per artifact. The push
protocol never writes to 8090 without consent. Role advisory prompts inform
the user which PDLC role conventionally owns each artifact type.

---

## Manifest Sync

The push receipt system (`.agents/work/8090-push-receipts.json`) provides a
lightweight manifest for tracking what was pushed and when.

### Receipt Structure

Each push appends a receipt with:
- Artifact type and ID
- Content hash (SHA-256) of pushed content
- Timestamp and push method

### Staleness Detection

On subsequent pulls, receipts enable detection of upstream modifications:
- Content hash match → no upstream changes since last push
- Content hash mismatch → other contributors modified the artifact

This is advisory — it informs the user but does not block operations.

---

## Safety Mechanisms

### Pre-Push Snapshots

Before each API write, the current upstream content is snapshotted to
`.agents/work/`. If a push fails partway through a multi-artifact update,
rollback instructions reference these snapshots.

### Operation State Machine

Push and pull operations track state in `8090-operation-state.json` for
resume capability. If an operation is interrupted (token expiry, network
failure), the agent can resume from the last completed state rather than
restarting from scratch.

### Token Lifecycle Management

Cognito JWTs have limited validity. The push protocol:
1. Checks token expiry before starting
2. Estimates push duration based on artifact count
3. Re-checks between artifacts during multi-artifact pushes
4. Triggers re-extraction if the token will expire mid-push

### Content Validation

Before pushing, content is validated against 8090 platform templates.
Warning-level findings require user acknowledgment (soft-block). Info-level
findings are shown but do not gate the push.

---

## Module Map

| Module | Purpose | Used By |
|--------|---------|---------|
| `lib/api_client_8090.py` | HTTP client for 8090 REST API | Push (direct writes) |
| `lib/artifact_writer.py` | Unified write interface with format routing | Push, Apply |
| `lib/prosemirror.py` | Markdown → ProseMirror conversion | API client |
| `lib/content_validator.py` | Template conformance validation | Push (Step 5a) |
| `lib/preflight.py` | Dependency readiness probes | Pull, Push (Step 1) |
| `lib/changelog_monitor.py` | API change detection | Session activation |
| `lib/state_tracker.py` | Operation state tracking | Push, Pull |
| `lib/snapshot.py` | Pre-push content snapshots | Push (Step 8), Apply |
| `lib/secret_provider.py` | Pluggable secret resolution | API client construction |
| `lib/workflows.py` | Composition layer for push/pull workflows | Push, Apply |

---

## Protocol Interactions

```
Session Start
  └── Changelog Monitor (check for API changes)
       └── Preflight (verify dependencies)
            ├── Pull ──→ Read artifacts ──→ Receipt comparison
            │
            └── Push ──→ State Machine tracks progress
                  ├── Compute changeset (git diff)
                  ├── Gap analysis (drift reports)
                  ├── Content validation
                  ├── Approval gate (with role advisory)
                  ├── Snapshot current content
                  ├── Write via ArtifactWriter
                  ├── Write push receipts
                  └── Generate summary
```
