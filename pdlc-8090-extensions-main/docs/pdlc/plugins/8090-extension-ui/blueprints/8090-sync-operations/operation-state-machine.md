# Operation State Machine — Feature Blueprint

## Feature Summary

The Operation State Machine provides durable progress tracking for
multi-step synchronization operations between the local development
environment and 8090 Software Factory. `#OperationStateTracker` records
the current stage, transition history, and per-artifact status of every
push and pull operation to a JSON state file, enabling resume after
interruption and post-operation audit reporting. It satisfies
@Operation State Machine Requirements (REQ-OSM-001 through REQ-OSM-010).

## Component Blueprint Composition

### @8090 Sync Operations

`#OperationStateTracker` is the shared progress backbone for both
`#DocSyncPipeline` (push) and the pull workflow. The pipeline calls
`transition()` at each stage boundary; on failure it calls `fail()` which
persists the audit record and cleans up the state file.

### @Session/Auth Management

`#OperationStateTracker` itself has no auth dependency, but it records
`work_order_number` context that originates from authenticated API calls
made by `#SoftwareFactoryClient` during the containing operation.

## Solution Design

### State Definitions

```mermaid
stateDiagram-v2
    direction LR

    state "Push States" as push {
        [*] --> PREFLIGHT
        PREFLIGHT --> FETCHING_UPSTREAM
        FETCHING_UPSTREAM --> COMPUTING_CHANGESET
        COMPUTING_CHANGESET --> GENERATING_DRIFT
        GENERATING_DRIFT --> AWAITING_APPROVAL
        AWAITING_APPROVAL --> SNAPSHOTTING
        SNAPSHOTTING --> PUSHING
        PUSHING --> SUMMARIZING
        SUMMARIZING --> COMPLETED
        PREFLIGHT --> FAILED
        FETCHING_UPSTREAM --> FAILED
        COMPUTING_CHANGESET --> FAILED
        GENERATING_DRIFT --> FAILED
        AWAITING_APPROVAL --> FAILED
        SNAPSHOTTING --> FAILED
        PUSHING --> FAILED
    }

    state "Pull States" as pull {
        [*] --> PREFLIGHT_P: PREFLIGHT
        PREFLIGHT_P --> DISPATCHING_SUBAGENT
        DISPATCHING_SUBAGENT --> AWAITING_SUBAGENT
        AWAITING_SUBAGENT --> LOADING_CONTEXT
        LOADING_CONTEXT --> PRESENTING_SUMMARY
        PRESENTING_SUMMARY --> COMPLETED_P: COMPLETED
        PREFLIGHT_P --> FAILED_P: FAILED
        DISPATCHING_SUBAGENT --> FAILED_P: FAILED
    }
```

### Class Design

```mermaid
classDiagram
    class OperationStateTracker {
        +operation_type: str
        +work_order_number: int?
        +current_state: str
        +state_history: list
        +artifacts_processed: list
        +error: str?
        +is_terminal: bool
        +is_resumable: bool
        +state_file_path: Path
        +start()
        +transition(new_state)
        +complete()
        +fail(error_message)
        +add_artifact(id, type, status)
        +update_artifact(id, status): bool
        +save()
        +load(state_dir): OperationStateTracker?
    }

    class PushState {
        <<enum>>
        PREFLIGHT
        FETCHING_UPSTREAM
        COMPUTING_CHANGESET
        GENERATING_DRIFT
        AWAITING_APPROVAL
        SNAPSHOTTING
        PUSHING
        SUMMARIZING
        COMPLETED
        FAILED
    }

    class PullState {
        <<enum>>
        PREFLIGHT
        DISPATCHING_SUBAGENT
        AWAITING_SUBAGENT
        LOADING_CONTEXT
        PRESENTING_SUMMARY
        COMPLETED
        FAILED
    }

    OperationStateTracker --> PushState
    OperationStateTracker --> PullState
```

### Persistence

State is persisted to `.agents/work/8090-operation-state.json` via
atomic write (write to `.tmp`, then `replace()`):

```json
{
  "operation_type": "push",
  "current_state": "PUSHING",
  "work_order_number": 42,
  "timestamp": "2026-03-20T14:30:00+00:00",
  "artifacts_processed": [
    {"id": "abc-123", "type": "blueprint", "status": "success"},
    {"id": "def-456", "type": "requirement", "status": "pending"}
  ],
  "error": null,
  "state_history": [
    {"state": "PREFLIGHT", "entered_at": "2026-03-20T14:29:00+00:00"},
    {"state": "PUSHING", "entered_at": "2026-03-20T14:30:00+00:00"}
  ]
}
```

### Lifecycle

1. **Start** — Creates state file at `PREFLIGHT`, records first history entry
2. **Transition** — Validates new state against the operation's enum,
   appends to history, persists atomically
3. **Complete** — Transitions to `COMPLETED`, writes audit record to a
   timestamped file (`YYYYMMDDTHHMMSSZ-{op}-completed.json`), deletes
   the active state file
4. **Fail** — Records error message, transitions to `FAILED`, writes
   audit record, deletes active state file
5. **Resume** — `load()` reads state file; returns `None` if missing or
   corrupt. `is_resumable` is `True` when file exists and state is
   non-terminal

### Artifact Tracking

Each artifact processed during an operation is tracked with:

- `id` — artifact UUID
- `type` — `"requirement"`, `"blueprint"`, or `"work_order"`
- `status` — `"pending"`, `"success"`, or `"failed"`

`update_artifact()` changes the status in place and persists. Returns
`False` with a warning if the artifact ID is not found.

### Error Handling

| Condition | Behavior |
|-----------|----------|
| Invalid `operation_type` (not "push"/"pull") | `ValueError` at construction |
| Invalid state for operation type | `ValueError` from `transition()` |
| Corrupt or missing state file on `load()` | Returns `None` |
| JSON decode error on `load()` | Caught, returns `None` |
| `update_artifact()` with unknown ID | Returns `False`, logs warning |
| State file directory missing | Created by `save()` via `mkdir(parents=True)` |

## System Contracts

### Key Contracts

| ID | Contract | Enforcement |
|----|----------|-------------|
| SC-OSM-K1 | **Single active operation.** Only one state file may exist at a time. Presence of `8090-operation-state.json` signals an in-progress or interrupted operation. | Convention enforced by callers; `load()` + `is_resumable` check before `start()` |
| SC-OSM-K2 | **Atomic persistence.** Every `save()` writes to a `.tmp` file then atomically replaces the state file, preventing partial writes on crash. | `tmp.replace(state_file_path)` in `save()` |
| SC-OSM-K3 | **Terminal states are irreversible.** Once `COMPLETED` or `FAILED`, no further transitions are permitted; the state file is deleted. | `complete()` and `fail()` delete state file after audit record |
| SC-OSM-K4 | **Audit before cleanup.** The audit record (timestamped JSON) is written before the active state file is deleted, ensuring no data loss. | `_persist_audit_record()` called before `_cleanup_state_file()` |
| SC-OSM-K5 | **Corrupt state is non-blocking.** Unreadable or malformed state files are treated as absent — they never block new operations. | `load()` catches `JSONDecodeError`, `OSError`, `KeyError`, `TypeError`, `ValueError` |

### Integration Contracts

| ID | Contract | Consumer |
|----|----------|----------|
| SC-OSM-I1 | `#DocSyncPipeline` calls `transition()` at each stage boundary during push operations. | `#DocSyncPipeline` |
| SC-OSM-I2 | `#DocSyncPipeline` calls `add_artifact()` when beginning to process an artifact and `update_artifact()` when the outcome is known. | `#DocSyncPipeline` |
| SC-OSM-I3 | Pull workflows call `start()`, `transition()`, and `complete()`/`fail()` following the `PullState` enum sequence. | Pull skill orchestration |
| SC-OSM-I4 | Resume detection uses `load()` + `is_resumable` at operation start to offer continuation to the user. | `#DocSyncPipeline`, pull skill |

## Architecture Decision Records

### ADR-001: JSON File Persistence Over Database

**Context:** The state tracker needs durable storage that survives process
crashes. Options: SQLite, a key-value store, or a plain JSON file.

**Decision:** Use a single JSON file in `.agents/work/`. The state
tracker is single-writer, single-reader, and the data fits in a few KB.

**Consequences:** No database dependency. Atomic writes via
`tmp.replace()` prevent corruption. Trade-off: no concurrent access
safety, which is acceptable given the single-operation constraint
(SC-OSM-K1).

### ADR-002: Delete State File on Terminal States

**Context:** Completed and failed operations could leave their state file
on disk for inspection, or clean it up to avoid stale resume detection.

**Decision:** Delete the active state file after writing a separate
timestamped audit record. The audit file preserves the full operation
history; the active state file's absence signals "no operation in
progress."

**Consequences:** Resume detection is a simple file-existence check.
Audit records accumulate in `.agents/work/` (git-ignored). Trade-off:
audit files are not automatically pruned.

### ADR-003: Enum-Based State Validation

**Context:** State names could be open strings (flexible) or enum members
(strict).

**Decision:** Use Python `Enum` classes (`PushState`, `PullState`) with
`transition()` validating against the enum.

**Consequences:** Typos in state names fail fast. Adding a new state
requires updating the enum. Trade-off: the current implementation
validates membership but not sequential ordering (AC-OSM-001.3 and
AC-OSM-002.3 are not yet enforced — see open items).

### ADR-004: Audit Record as Separate File

**Context:** Operation results could be logged, appended to a single
audit log, or written as individual files.

**Decision:** Write each terminal operation as a standalone JSON file
with a timestamp-based filename (e.g., `20260320T143000Z-push-completed.json`).

**Consequences:** Easy to inspect individual operations. File-per-operation
avoids append-corruption risks. Trade-off: directory may accumulate many
small files over time.

## Requirement Traceability

| Requirement | Coverage | Implementation |
|-------------|----------|----------------|
| REQ-OSM-001 (Push tracking) | AC-001.1 ✓, AC-001.2 ✓, AC-001.3 partial | `PushState` enum, `start()`, `transition()` |
| REQ-OSM-002 (Pull tracking) | AC-002.1 ✓, AC-002.2 ✓, AC-002.3 partial | `PullState` enum, `start()`, `transition()` |
| REQ-OSM-003 (Failure handling) | AC-003.1 ✓, AC-003.2 ✓, AC-003.3 ✓ | `fail()`, terminal state check |
| REQ-OSM-004 (Resume) | AC-004.1 ✓, AC-004.2 ✓, AC-004.3 ✓, AC-004.4 ✓ | `load()`, `is_resumable` |
| REQ-OSM-005 (Persistence) | AC-005.1 ✓, AC-005.2 ✓, AC-005.3 ✓ | `save()`, `load()` |
| REQ-OSM-006 (History) | AC-006.1 ✓, AC-006.2 ✓, AC-006.3 ✓ | `_record_state()`, `_persist_audit_record()` |
| REQ-OSM-007 (Artifact tracking) | AC-007.1 ✓, AC-007.2 ✓, AC-007.3 ✓ | `add_artifact()`, `update_artifact()` |
| REQ-OSM-008 (Cleanup) | AC-008.1 ✓, AC-008.2 ✓, AC-008.3 ✓ | `complete()`, `fail()` |
| REQ-OSM-009 (Type validation) | AC-009.1 ✓, AC-009.2 ✓ | `__init__()` validation |
| REQ-OSM-010 (Inspect-only) | AC-010.1 ✗, AC-010.2 ✗ | Not yet implemented |

### Open Items

- **Sequential transition enforcement** (AC-OSM-001.3, AC-OSM-002.3):
  `transition()` currently accepts any valid enum value, not only the
  next in sequence. Needs a predecessor check.
- **Inspect-only push** (REQ-OSM-010): Not yet implemented. Requires a
  `mode` parameter on `OperationStateTracker` or a short-circuit in the
  push pipeline after `GENERATING_DRIFT`.
