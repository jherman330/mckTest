# Feature Blueprint: Session Continuity

**Plugin:** `8090-extension-ui`  
**Requirement:** `docs/pdlc/plugins/8090-extension-ui/requirements/session-continuity.md`  
**Status:** Draft

## Feature Summary

Session Continuity preserves enough local 8090 integration state for a new
agent session to resume safely without guessing project context, sync status,
or unresolved drift. The feature is scoped to the UI backend API integration
and complements, but does not replace, the plugin's existing bootstrapping,
project configuration, and state tracking modules.

## Solution Design

The implementation should use existing local primitives:

| Component | Responsibility |
|-----------|----------------|
| `project_config.py` | Resolve and persist the active 8090 project identity. |
| `boot.py` | Rehydrate project context at session start. |
| `state_tracker.py` | Preserve in-progress sync operation state and failure audit records. |
| `.agents/work/` | Store human-readable session handoff notes when useful. |

Session continuity is not a global agent memory feature. It is a bounded
recovery layer for the 8090 integration plugin.

## Runtime Flow

### Session Start

1. Resolve the active project using `boot.py` and `project_config.py`.
2. Check `state_tracker.py` for in-progress or failed sync operations.
3. If resumable operation state exists, summarize it and ask the user whether
   to resume, inspect, or discard the pending operation.
4. If no state exists, proceed normally with the resolved project context.

### Session End

1. If a sync operation is active, ensure `state_tracker.py` has the latest
   operation snapshot.
2. If implementation drift or manual follow-up remains, write a concise
   handoff note under `.agents/work/`.
3. Do not write transcripts or large generated logs into the handoff.

## Data Model

```component
name: SessionContinuityState
container: 8090-extension-ui
responsibilities:
  - Active 8090 project identifier and URL
  - Last sync operation identifier and status
  - Resumable operation state path, when one exists
  - Optional handoff note path for human-readable context
```

The state should reference existing files rather than duplicating their
contents. `state_tracker.py` remains the authoritative source for operation
resume data.

## Failure Modes

| Failure | Handling |
|---------|----------|
| Missing project config | Run normal bootstrapping and ask for project URL or UUID. |
| Corrupt state file | Report the file path and offer to discard it; do not auto-delete. |
| Stale handoff note | Treat as advisory context only; confirm before acting on it. |
| Conflicting integration plugin | Warn that MCP, OpenAPI external API, and UI backend API integrations are mutually exclusive unless explicitly accepted. |

## Verification

- Unit tests should cover detection of resumable state, missing state, and
  corrupt state handling.
- Integration smoke tests should verify that session start does not perform
  write operations without explicit user approval.
- Existing sync operation tests should continue to own durable operation
  state behavior.
