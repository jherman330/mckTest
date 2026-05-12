# 8090 Sync Operations

## Overview

8090 Sync Operations provides the bidirectional synchronization pipeline
between local PDLC documentation and 8090 Software Factory. The pipeline
handles pulling upstream artifacts into agent context (forward sync),
pushing local changes back to the platform (backward sync), converting
between markdown and ProseMirror document formats, validating content
before writes, checking API staleness, and orchestrating multi-step sync
workflows through a state machine.

Without this feature area, keeping local `docs/pdlc/` files and their 8090
counterparts in sync would require manual copy-paste from the browser UI.
The sync pipeline ensures every read and write goes through the same safety
gates — changelog checks, content validation, pre-write snapshots, and
post-write receipts — creating an auditable, repeatable synchronization
workflow.

## Terminology

- **Forward Sync (Pull)**: Fetching work orders and their upstream PDLC
  knowledge chain (requirement → blueprint → work order → artifacts) from
  8090 into the agent's conversation context.
- **Backward Sync (Push)**: Writing local documentation changes back to
  8090 Software Factory with full guardrail enforcement.
- **ProseMirror**: The rich-text document format used by 8090 Software
  Factory's editor. Local markdown must be converted to ProseMirror JSON
  before push and from ProseMirror to markdown after pull.
- **Sync Manifest**: A `sync-manifest.json` at the plugin root declaring
  the mapping between local file paths and 8090 entities (features,
  artifacts, exclusions).
- **API Staleness Gate**: A preflight check that detects whether the 8090
  API has changed since the last sync, preventing operations against a
  stale API contract.
- **Operation State Machine**: A workflow controller that sequences
  multi-step sync operations with checkpoints, rollback, and retry.

## Feature Composition

This feature area comprises seven child features:

| Feature | Description |
|---------|-------------|
| [API Staleness Gate](8090-sync-operations/api-staleness-gate.md) | Preflight check that detects API changes and blocks operations against stale API contracts |
| [Backward Sync (Push)](8090-sync-operations/backward-sync-push.md) | Push local documentation changes to 8090 with pre-write snapshots, content validation, and post-write receipts |
| [Content Validation](8090-sync-operations/content-validation.md) | Pre-write validation ensuring content meets structural and quality requirements before being sent to 8090 |
| [Doc Sync Pipeline](8090-sync-operations/doc-sync-pipeline.md) | Manifest-driven synchronization of local PDLC files to 8090 with full guardrail enforcement |
| [Forward Sync (Pull)](8090-sync-operations/forward-sync-pull.md) | Fetch work orders and upstream PDLC knowledge chains into agent context with dependency ordering |
| [Operation State Machine](8090-sync-operations/operation-state-machine.md) | Workflow orchestration for multi-step sync operations with checkpoints, rollback, and retry semantics |
| [ProseMirror Conversion](8090-sync-operations/prosemirror-conversion.md) | Bidirectional conversion between local markdown and 8090's ProseMirror rich-text format |

## Requirements

---

### REQ-SYNC-001: Guardrailed Write Path

**User Story:** As a developer, I want every write to 8090 Software Factory
to pass through the same safety gates, so that no content is pushed without
validation, snapshotting, and receipt confirmation.

**Acceptance Criteria:**

- **AC-SYNC-001.1:** When content is pushed to 8090, the system shall
  validate it against content requirements before the write is attempted.
- **AC-SYNC-001.2:** When a write operation begins, the system shall
  capture a pre-write snapshot of the existing 8090 content so that
  changes can be compared or rolled back.
- **AC-SYNC-001.3:** When a write operation completes, the system shall
  produce a receipt confirming what was written, to which entity, and
  whether the operation succeeded.
- **AC-SYNC-001.4:** When the API staleness gate detects a changed API
  contract, the system shall block the operation and report the detected
  change.

---

### REQ-SYNC-002: Lossless Format Conversion

**User Story:** As a developer, I want markdown-to-ProseMirror conversion
to be lossless in both directions, so that content round-trips between
local files and 8090 without structural or semantic degradation.

**Acceptance Criteria:**

- **AC-SYNC-002.1:** When markdown is converted to ProseMirror for push,
  all structural elements (headings, lists, code blocks, tables, links)
  shall be preserved in the output.
- **AC-SYNC-002.2:** When ProseMirror content is converted to markdown for
  pull, the output shall be valid markdown that renders equivalently to
  the original 8090 content.
- **AC-SYNC-002.3:** When content is round-tripped (push then pull, or
  pull then push), the semantic content shall be identical to the original
  within the supported element set.

---

## Feature Behavior & Rules

**Pull Is Read-Only Context Loading.** Forward sync pulls content into the
agent's conversation context for reference during implementation. It does
not modify local files unless explicitly directed. The pulled content
establishes the PDLC knowledge chain that guides implementation.

**Push Goes Through the Full Gate Sequence.** Every backward sync operation
follows the same sequence: staleness check → content validation →
pre-write snapshot → API write → post-write receipt. Skipping any gate
requires explicit user override.

**Manifest-Driven Discovery.** The sync pipeline uses `sync-manifest.json`
to map local files to 8090 entities. Files not declared in the manifest
are not synced. This prevents accidental pushes of work-in-progress or
unrelated content.

**State Machine Enables Recovery.** Multi-step sync operations (e.g.,
syncing an entire feature's requirements, blueprints, and artifacts) use
the operation state machine to checkpoint progress. If a step fails, the
operation can resume from the last successful checkpoint rather than
restarting from scratch.
