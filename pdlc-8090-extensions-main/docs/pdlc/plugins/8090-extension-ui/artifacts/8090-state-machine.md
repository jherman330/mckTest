# Operation State Machine

Every Push and Pull operation tracks its state in
`.agents/work/8090-operation-state.json` for resume and audit purposes.

## Push States

```
PREFLIGHT → FETCHING_UPSTREAM → COMPUTING_CHANGESET → GENERATING_DRIFT
  → AWAITING_APPROVAL → SNAPSHOTTING → PUSHING → SUMMARIZING → COMPLETED

Any state may transition to FAILED on unrecoverable error.
```

For Inspect-only operations, the terminal state is COMPLETED after
GENERATING_DRIFT (approval and pushing are skipped).

## Pull States

```
PREFLIGHT → DISPATCHING_SUBAGENT → AWAITING_SUBAGENT
  → LOADING_CONTEXT → PRESENTING_SUMMARY → COMPLETED
```

## State File Format

```json
{
  "operation_type": "push",
  "current_state": "GENERATING_DRIFT",
  "work_order_number": 42,
  "timestamp": "<ISO 8601>",
  "artifacts_processed": [
    {"id": "abc-123", "type": "requirement", "status": "success"},
    {"id": "def-456", "type": "blueprint", "status": "pending"}
  ],
  "error": null,
  "state_history": [
    {"state": "PREFLIGHT", "entered_at": "<ISO 8601>"},
    {"state": "FETCHING_UPSTREAM", "entered_at": "<ISO 8601>"}
  ]
}
```

## State Transitions

Write the state file on each transition using the Create tool (overwrites).
Include the full `state_history` array with timestamps.

## Resume Logic

On skill activation, check for `.agents/work/8090-operation-state.json`:

- **If state file exists with non-terminal state**: Present to user:
  "A previous {operation_type} for WO-{N} was interrupted at {current_state}.
  Resume from {current_state} or start fresh?"
  - **Resume**: Skip already-completed states. Continue from `current_state`.
  - **Start fresh**: Delete state file, begin from PREFLIGHT.

- **If state file exists with terminal state**: Should not happen (cleanup
  runs on COMPLETED/FAILED). Delete stale file and proceed normally.

- **If no state file**: Proceed normally (new operation).

## Cleanup

Delete `.agents/work/8090-operation-state.json` immediately upon reaching
COMPLETED or FAILED. State transition history is preserved in the push/pull
summary report (written before cleanup).
