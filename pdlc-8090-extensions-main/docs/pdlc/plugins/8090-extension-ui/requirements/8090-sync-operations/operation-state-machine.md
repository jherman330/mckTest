# Operation State Machine

## Overview

The Operation State Machine provides reliable progress tracking for multi-step synchronization operations between a local development environment and an upstream platform. Push operations (sending local changes upstream) and pull operations (fetching upstream context locally) each involve a sequence of discrete stages that may take significant time, interact with external services, or require user approval. Without structured progress tracking, an interruption at any point — network failure, timeout, or user cancellation — leaves the operation in an unknown state with no way to recover.

This feature gives agents a durable record of where an operation stands at every moment. When an interruption occurs, the agent can detect the incomplete operation, determine exactly which stage it reached, and offer to resume from that point rather than restarting from scratch. The feature also tracks the individual artifacts involved in an operation and maintains a timestamped history of every state transition, providing an audit trail that supports post-operation reporting.

## Terminology

- **Operation**: A complete push or pull synchronization workflow, progressing through a defined sequence of stages from initiation to completion.
- **State**: A named stage within an operation's lifecycle, representing a distinct phase of work (e.g., preflight checks, awaiting approval).
- **Terminal State**: A state from which no further transitions are possible; the operation is finished (successfully or not).
- **State Transition**: The act of moving from one state to the next in the defined sequence.
- **State File**: A persistent record of an in-progress operation, used for resume detection and audit.
- **Artifact**: A discrete item (requirement, blueprint, or work order) being processed within an operation.
- **Resume**: The ability to continue an interrupted operation from its last recorded state rather than starting over.

## Requirements

### REQ-OSM-001: Push Operation Progress Tracking
**User Story:** As a PDLC agent performing a push operation, I want each stage of the push to be tracked as a distinct state, so that I always know how far the operation has progressed.

**Acceptance Criteria:**
- [x] **AC-OSM-001.1:** When a push operation begins, the system shall record the operation as being in the initial preflight state.
- [x] **AC-OSM-001.2:** A push operation shall progress through the following ordered stages: preflight, fetching upstream data, computing the changeset, generating drift, awaiting approval, snapshotting, pushing, summarizing, and completed.
- [ ] **AC-OSM-001.3:** Each state transition shall advance forward in the defined sequence; the system may skip intermediate states when the operation's mode requires it, but reordering or backward transitions shall be rejected.

### REQ-OSM-002: Pull Operation Progress Tracking
**User Story:** As a PDLC agent performing a pull operation, I want each stage of the pull to be tracked as a distinct state, so that I always know how far the operation has progressed.

**Acceptance Criteria:**
- [x] **AC-OSM-002.1:** When a pull operation begins, the system shall record the operation as being in the initial preflight state.
- [x] **AC-OSM-002.2:** A pull operation shall progress through the following ordered stages: preflight, dispatching subagent, awaiting subagent, loading context, presenting summary, and completed.
- [ ] **AC-OSM-002.3:** Each state transition shall advance forward in the defined sequence; the system may skip intermediate states when the operation's mode requires it, but reordering or backward transitions shall be rejected.

### REQ-OSM-003: Failure Handling
**User Story:** As a PDLC agent, I want any in-progress operation to be recordable as failed with a reason, so that I can diagnose what went wrong.

**Acceptance Criteria:**
- [x] **AC-OSM-003.1:** When a failure occurs, the system shall accept a transition to the failed state from any non-terminal state, regardless of operation type.
- [x] **AC-OSM-003.2:** When an operation transitions to the failed state, the system shall record an error description explaining the cause of the failure.
- [ ] **AC-OSM-003.3:** The failed state shall be terminal; no further state transitions shall be permitted after failure.

### REQ-OSM-004: Resume After Interruption
**User Story:** As a PDLC agent, I want to detect and resume an interrupted operation, so that I do not lose work already completed in earlier stages.

**Acceptance Criteria:**
- [x] **AC-OSM-004.1:** When a new operation is initiated and a state file from a previous operation exists in a non-terminal state, the system shall report the operation type, associated work order, and the state at which it was interrupted.
- [x] **AC-OSM-004.2:** When resuming, the system shall allow the operation to continue from the last recorded non-terminal state without replaying completed states.
- [x] **AC-OSM-004.3:** When the user chooses not to resume, the system shall discard the previous state and begin a fresh operation from preflight.
- [ ] **AC-OSM-004.4:** When a state file exists but contains a terminal state, the system shall treat it as stale, discard it, and proceed as a new operation.

### REQ-OSM-005: State Persistence
**User Story:** As a PDLC agent, I want operation state to survive process restarts, so that resume detection works even after a crash or forced termination.

**Acceptance Criteria:**
- [x] **AC-OSM-005.1:** When a state transition occurs, the system shall persist the current operation state to durable storage before proceeding.
- [x] **AC-OSM-005.2:** The persisted state shall include the operation type, current state, associated work order identifier, list of tracked artifacts, error information (if any), and the full state transition history.
- [x] **AC-OSM-005.3:** When the persisted state cannot be read or is corrupt, the system shall treat it as absent and allow a new operation to proceed.

### REQ-OSM-006: State Transition History
**User Story:** As a PDLC agent, I want a timestamped log of every state transition, so that I can produce an audit trail in post-operation reports.

**Acceptance Criteria:**
- [x] **AC-OSM-006.1:** When a state transition occurs, the system shall append an entry recording the new state and the time the transition occurred.
- [x] **AC-OSM-006.2:** The transition history shall be preserved in chronological order for the lifetime of the operation.
- [x] **AC-OSM-006.3:** The transition history shall be available for inclusion in the operation's summary report before cleanup occurs.

### REQ-OSM-007: Per-Artifact Tracking
**User Story:** As a PDLC agent processing multiple artifacts in a single operation, I want the status of each artifact tracked individually, so that I know which items succeeded, which failed, and which are still pending.

**Acceptance Criteria:**
- [x] **AC-OSM-007.1:** When an artifact is registered with an operation, the system shall record its identifier, its type (requirement, blueprint, or work order), and set its status to pending.
- [x] **AC-OSM-007.2:** When an artifact's processing outcome is known, the system shall update that artifact's status to success or failed without affecting other artifacts.
- [x] **AC-OSM-007.3:** The system shall persist artifact status changes as part of the operation state so they survive interruptions.

### REQ-OSM-008: Automatic Cleanup
**User Story:** As a PDLC agent, I want the state file removed when an operation finishes, so that completed or failed operations do not interfere with future operations.

**Acceptance Criteria:**
- [x] **AC-OSM-008.1:** When an operation reaches the completed state, the system shall delete the persisted state file.
- [x] **AC-OSM-008.2:** When an operation reaches the failed state, the system shall delete the persisted state file.
- [x] **AC-OSM-008.3:** Cleanup shall occur only after the transition history and artifact statuses have been captured for reporting purposes.

### REQ-OSM-009: Operation Type Validation
**User Story:** As a PDLC agent, I want the system to reject unrecognized operation types, so that only well-defined push and pull workflows are tracked.

**Acceptance Criteria:**
- [x] **AC-OSM-009.1:** When an operation is initiated, the system shall accept only "push" and "pull" as valid operation types.
- [x] **AC-OSM-009.2:** When an unrecognized operation type is provided, the system shall reject it with a descriptive error before any state is created.

### REQ-OSM-010: Inspect-Only Push Operations
**User Story:** As a PDLC agent performing a dry-run inspection, I want the push operation to complete after generating drift without proceeding to approval and push stages, so that I can preview changes without modifying upstream data.

**Acceptance Criteria:**
- [ ] **AC-OSM-010.1:** When a push operation is designated as inspect-only, the system shall treat the state after drift generation as the terminal completed state.
- [ ] **AC-OSM-010.2:** An inspect-only push operation shall not transition into the approval, snapshotting, pushing, or summarizing states.

## Feature Behavior & Rules

**Single Operation Constraint:** Only one operation may be active at a time. The presence of a state file indicates an in-progress (or interrupted) operation. A new operation shall not begin while a non-terminal state file exists unless the user explicitly chooses to discard it.

**Work Order Association:** An operation may optionally be associated with a specific work order. When present, the work order identifier shall be recorded in the state and included in resume prompts so the user can identify which work was interrupted.

**State Progression is Forward-Only:** States within each operation type follow a fixed linear order. Forward skipping of intermediate states is permitted when the operation's mode requires it (e.g., inspect-only short-circuits after drift generation). Backward transitions and reordering are never allowed. This ensures predictability and simplifies resume logic.

**Failure Supersedes Normal Flow:** A transition to the failed state is always valid from any non-terminal state, regardless of position in the sequence. This ensures failures are never silently ignored due to transition validation.

**Cleanup Timing:** The state file is deleted only after all reporting data (transition history, artifact statuses) has been captured. This prevents data loss when the operation ends.

**Corrupt State Tolerance:** If the persisted state cannot be loaded (missing, unreadable, or malformed), the system shall treat it as if no prior operation exists. This avoids blocking new operations due to filesystem errors or data corruption from a previous crash.
