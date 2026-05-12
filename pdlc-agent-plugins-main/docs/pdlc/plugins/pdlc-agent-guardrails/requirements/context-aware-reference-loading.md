# Context-Aware Reference Loading

## Overview

AI coding agents benefit from behavioral guardrails — structured guidance
that helps them detect ambiguity, avoid harmful actions, verify their own
output, and maintain session continuity. However, loading every guardrail
reference into context on every request wastes token budget, dilutes
relevance, and slows down straightforward tasks that need no guardrails at
all. Context-aware reference loading solves this by examining what the
agent is about to do and activating only the guardrail references that
apply to the current situation.

Users need this feature because guardrail value is proportional to
relevance. A guardrail about git commit permissions is noise during a code
review; a code review scoping guide is noise during a session handoff. By
matching references to context signals, the system delivers the right
guidance at the right moment — keeping agents safe without burdening them
with irrelevant rules or consuming context window on material that does
not apply.

## Terminology

- **Reference**: A self-contained document describing a single behavioral
  guardrail (e.g., when to push back, how to classify intent, what to
  check before producing output).
- **Context signal**: An observable characteristic of the current request
  or situation that indicates which references are relevant (e.g., the
  request involves git operations, the agent is about to produce output,
  the request is ambiguous).
- **Universal reference**: A reference that applies broadly across many
  types of tasks (e.g., intent detection, push-back principles, output
  verification).
- **Domain-specific reference**: A reference that applies only when the
  context involves a particular domain (e.g., git operations, code
  review, session lifecycle).
- **Loading priority**: The defined order in which matched references are
  sequenced when more than one is relevant.
- **Baseline set**: The minimum set of references loaded when a request is
  complex or ambiguous but no domain-specific signals are detected.
- **Caller**: Any agent, skill, or automation that invokes the guardrails
  loader to obtain context-appropriate references.

## Requirements

### REQ-CXLD-001: Context Signal Detection

**User Story:** As an agent plugin consumer, I want the guardrails system
to detect relevant context signals in the current request, so that
references are selected based on what the agent is actually doing rather
than loaded indiscriminately.

**Acceptance Criteria:**

- **AC-CXLD-001.1:** When a request involves ambiguity or risk, the system
  shall identify a context signal for ambiguity/risk.
- **AC-CXLD-001.2:** When a request requires distinguishing between
  action and analysis intent, the system shall identify a context signal
  for intent classification.
- **AC-CXLD-001.3:** When the agent is about to produce implementation
  output, the system shall identify a context signal for output
  production.
- **AC-CXLD-001.4:** When the agent has performed multi-step analysis,
  the system shall identify a context signal for artifact persistence.
- **AC-CXLD-001.5:** When the context involves git operations, the system
  shall identify a context signal for version control.
- **AC-CXLD-001.6:** When a session is starting or ending, the system
  shall identify a context signal for session lifecycle.
- **AC-CXLD-001.7:** When the context involves code review, the system
  shall identify a context signal for code review.
- **AC-CXLD-001.8:** When the request involves dependency addition, API
  contract change, or multi-file scope, the system shall identify a
  context signal for operational risk.
- **AC-CXLD-001.9:** When the agent is claiming task completion or
  presenting implementation results, the system shall identify a context
  signal for completion claims.

---

### REQ-CXLD-002: Selective Reference Activation

**User Story:** As an agent plugin consumer, I want only the guardrail
references that match the current context to be loaded, so that irrelevant
guidance does not consume context budget or distract from the task.

**Acceptance Criteria:**

- **AC-CXLD-002.1:** When one or more context signals are detected, the
  system shall load only the references mapped to those signals.
- **AC-CXLD-002.2:** When no context signals are detected and the request
  is simple and unambiguous, the system shall load no references.
- **AC-CXLD-002.3:** When a context signal maps to a universal reference,
  the system shall load that universal reference.
- **AC-CXLD-002.4:** When a context signal maps to a domain-specific
  reference, the system shall load that domain-specific reference.
- **AC-CXLD-002.5:** The system shall not load references for which no
  matching context signal was detected.

---

### REQ-CXLD-003: Baseline Loading for Ambiguous Requests

**User Story:** As an agent plugin consumer, I want the system to apply a
baseline set of guardrails whenever a request is complex or ambiguous, so
that the agent has foundational safety guidance even when no
domain-specific signals are present.

**Acceptance Criteria:**

- **AC-CXLD-003.1:** When a request is complex or ambiguous and no
  domain-specific context signals are present, the system shall load the
  baseline set of references.
- **AC-CXLD-003.2:** The baseline set shall include guidance for
  push-back principles and intent detection.
- **AC-CXLD-003.3:** When a request is complex and domain-specific
  signals are also present, the baseline references shall be included
  alongside the domain-specific references.

---

### REQ-CXLD-004: Loading Priority

**User Story:** As an agent plugin consumer, I want matched references to
be loaded in a consistent, defined order, so that higher-priority
guardrails are applied before lower-priority ones when multiple references
are active.

**Acceptance Criteria:**

- **AC-CXLD-004.1:** When multiple references are matched, the system
  shall load them in priority order with intent detection first,
  followed by push-back principles, then output verification, then
  artifact persistence, then domain-specific references.
- **AC-CXLD-004.2:** When only one reference is matched, the system
  shall load it without applying priority ordering logic.
- **AC-CXLD-004.3:** The priority order shall be deterministic — the same
  set of matched references shall always produce the same loading
  sequence.

---

### REQ-CXLD-005: Zero-Load for Simple Requests

**User Story:** As an agent plugin consumer, I want simple, unambiguous
requests to proceed without loading any guardrail references, so that
clear tasks are not slowed down by unnecessary overhead.

**Acceptance Criteria:**

- **AC-CXLD-005.1:** When a request is simple and unambiguous and does
  not match any context signal, the system shall load zero references.
- **AC-CXLD-005.2:** When zero references are loaded, the system shall
  return an empty result to the caller rather than an error.

---

### REQ-CXLD-006: Caller Integration

**User Story:** As a skill or agent author, I want to invoke the
guardrails loader from my own skill or agent configuration, so that my
automation receives context-appropriate references without needing to
duplicate the loading logic.

**Acceptance Criteria:**

- **AC-CXLD-006.1:** The system shall provide a defined invocation
  interface that callers can use to request context-aware reference
  loading.
- **AC-CXLD-006.2:** When invoked by a caller, the system shall return
  the loaded reference content to the caller for the caller to apply.
- **AC-CXLD-006.3:** The system shall not apply the loaded references
  itself — application is the caller's responsibility.
- **AC-CXLD-006.4:** When invoked explicitly by a user (via trigger
  phrases such as "apply guardrails" or "check intent"), the system
  shall perform the same context classification and loading as when
  invoked by another skill.

---

### REQ-CXLD-007: Reference Extensibility

**User Story:** As a plugin maintainer, I want to be able to add new
guardrail references and context signals without modifying existing ones,
so that the reference library can grow without breaking current behavior.

**Acceptance Criteria:**

- **AC-CXLD-007.1:** When a new reference is added with a corresponding
  context signal mapping, the system shall load it when that signal is
  detected without affecting existing reference-to-signal mappings.
- **AC-CXLD-007.2:** When a new domain-specific reference is added, it
  should appear after universal references in the loading priority.

## Feature Behavior & Rules

- **Defaults:** If the system cannot determine whether a request is simple
  or complex, it shall treat the request as complex and load the baseline
  set. Failing safe toward more guidance is preferable to failing silent.
- **No duplication:** If the same reference is matched by multiple context
  signals, it shall be loaded only once, in its priority-determined
  position.
- **Idempotency:** Invoking the loader multiple times against the same
  unchanged context shall produce the same set of loaded references.
- **Independence from reference content:** The loader's responsibility
  ends at selecting and sequencing references. It has no opinion on
  what the references say or how the caller uses them.
- **Graceful degradation:** If a mapped reference is unavailable (e.g.,
  the document is missing), the system should skip it and continue
  loading the remaining matched references rather than failing entirely.
