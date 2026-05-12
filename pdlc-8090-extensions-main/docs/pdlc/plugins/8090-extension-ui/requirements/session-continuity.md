# Session Continuity

**Status**: Specified but not yet implemented in the 8090-extension-ui plugin.

## Overview

AI agent sessions are ephemeral — when a session ends, all accumulated context about in-flight tasks, recent decisions, and known blockers disappears. A new session starts with no awareness of what came before, leading to duplicated effort, contradictory decisions, and lost progress. This is especially costly during multi-session work where tasks span hours or days and involve numerous artifacts.

Session Continuity ensures that agents leave behind a structured summary of their work and, upon starting a new session, automatically recover that context so they can resume seamlessly. The feature covers three concerns: capturing the right information at session close, recovering it at session open, and keeping the handoff record lean enough to be useful within the agent's limited context window.

## Terminology

- **Handoff**: A structured summary of session state written at the end of one session and consumed at the start of the next.
- **Context Recovery**: The process by which a new session ingests the prior session's handoff to restore awareness of task status, artifacts, blockers, and decisions.
- **Session Boundary**: The point at which one agent session ends and a subsequent session begins, representing a complete loss of in-memory context.
- **Stale Content**: Handoff information from prior sessions that is no longer relevant to the current state of work.

## Requirements

### REQ-SESS-001: Context Recovery on Session Start

**User Story:** As a user starting a new agent session, I want the agent to automatically pick up where the last session left off, so that I do not have to re-explain prior work, decisions, or outstanding tasks.

**Acceptance Criteria:**

- **AC-SESS-001.1:** When a new session begins and a prior handoff exists, the agent shall load the handoff and use it to restore awareness of task status, recent artifacts, blockers, and prior decisions.
- **AC-SESS-001.2:** When a new session begins and no prior handoff exists, the agent shall proceed normally without error or interruption.
- **AC-SESS-001.3:** When a new session begins and no prior handoff exists, the agent shall initialize an empty handoff so that one is available at session close.

### REQ-SESS-002: Handoff Documentation on Session End

**User Story:** As a user ending an agent session, I want the agent to record a summary of what happened during the session, so that the next session can continue the work without loss of context.

**Acceptance Criteria:**

- **AC-SESS-002.1:** When a session ends, the agent shall update the handoff with the current task status, including what was completed and what remains in progress.
- **AC-SESS-002.2:** When a session ends, the agent shall record the paths and descriptions of any artifacts created or significantly modified during the session.
- **AC-SESS-002.3:** When a session ends, the agent shall document any blockers that prevented progress or require external input.
- **AC-SESS-002.4:** When a session ends, the agent shall capture key decisions, assumptions, or state that the next session needs in order to resume work correctly.
- **AC-SESS-002.5:** When a session ends, the handoff shall include a timestamp indicating when it was last updated.

### REQ-SESS-003: Handoff Freshness

**User Story:** As a user working across many sessions, I want the handoff to reflect only the current state of work, so that the agent is not confused by outdated information from earlier sessions.

**Acceptance Criteria:**

- **AC-SESS-003.1:** When the agent updates the handoff, it shall replace stale content rather than appending to it.
- **AC-SESS-003.2:** When the agent updates the handoff, completed tasks from prior sessions that have no bearing on current work should be removed.

### REQ-SESS-004: Handoff Conciseness

**User Story:** As a user, I want the handoff to be brief and focused, so that the next session's agent can consume it quickly without exceeding its context limits.

**Acceptance Criteria:**

- **AC-SESS-004.1:** The handoff shall not contain conversation transcripts or verbose logs.
- **AC-SESS-004.2:** When detailed information needs to be preserved, the handoff shall reference the artifact by location rather than inlining the content.
- **AC-SESS-004.3:** The handoff shall contain only information necessary for the next session to resume work.

### REQ-SESS-005: Structured Handoff Format

**User Story:** As a user, I want the handoff to follow a consistent structure, so that both agents and humans can quickly locate the information they need.

**Acceptance Criteria:**

- **AC-SESS-005.1:** The handoff shall contain distinct sections for task status, recent artifacts, blockers, and context for the next session.
- **AC-SESS-005.2:** Task status entries shall distinguish between completed and in-progress items.
- **AC-SESS-005.3:** Artifact entries shall include both the artifact location and a brief description of its purpose.

## Feature Behavior & Rules

- **Single source of truth.** There is exactly one handoff per workspace. It is a living document, not an append-only log.
- **Idempotent recovery.** Loading the handoff multiple times within the same session shall not produce duplicate context or side effects.
- **Graceful degradation.** If the handoff is missing or malformed, the agent shall start a fresh session rather than failing. No user intervention should be required.
- **Artifact references over inline content.** Large analysis, investigation notes, or detailed logs belong in dedicated working files. The handoff links to them but does not reproduce them.
- **No mandatory user action.** Handoff creation and recovery are automatic. The user should not need to explicitly trigger either operation under normal usage.
- **Timestamp ordering.** The handoff timestamp enables users and agents to judge the recency of the information. A handoff without a timestamp should be treated as potentially stale.
