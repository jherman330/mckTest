# Behavioral Specification (BDD/ATDD)

## Overview

Requirements written as prose or user stories leave significant ambiguity
about expected system behavior. Developers and AI agents interpret vague
requirements differently, leading to implementations that technically
satisfy the story but miss the intended behavior. Without a disciplined
specification process, acceptance criteria are written after the code,
tests validate implementation details rather than business outcomes, and
edge cases are discovered in production.

Behavioral Specification provides a rigorous BDD/ATDD workflow that
transforms requirements into executable Given/When/Then scenarios before
any implementation begins. The ATDD skill enforces a 6-phase lifecycle
where acceptance tests are written and approved before code, ensuring
specifications drive implementation rather than documenting it. The BDD
Expansion skill uses a 5-phase protocol with explicit user stop points
to expand requirements into high-quality scenarios via Example Mapping.
The BDD Review skill provides a 52-check rubric that evaluates scenario
quality across 8 dimensions, catching anti-patterns and vocabulary
inconsistencies before they reach implementation.

Together these components ensure that behavioral specifications are
complete, unambiguous, domain-aligned, and immutable after approval --
providing a stable contract between the user's intent and the agent's
implementation.

## Terminology

- **ATDD (Acceptance Test Driven Development)**: A development methodology
  where acceptance tests are written from behavioral specifications before
  implementation begins, then driven to green through TDD.
- **BDD (Behavior Driven Development)**: A specification technique that
  uses structured Given/When/Then language to describe system behavior in
  domain terms.
- **Example Mapping**: A structured discovery technique that decomposes a
  user story into rules, examples, and questions to surface edge cases
  and missing requirements.
- **Spec Immutability**: The principle that approved behavioral
  specifications shall not be modified during implementation; changes
  require a new approval cycle.
- **Stop Point**: A defined moment in the BDD expansion protocol where
  the system pauses and waits for explicit user review before continuing.
- **Quality Gate (BDD)**: A 10-point checklist that each scenario must
  pass before it is considered expansion-complete.
- **Anti-Pattern**: A recognized bad practice in scenario authoring that
  the system detects and flags for correction.
- **Rubric Dimension**: One of 8 quality categories in the BDD Review
  rubric, each containing multiple individual checks.

## Requirements

---

### REQ-BSPC-001: ATDD Lifecycle

**User Story:** As a developer, I want the agent to follow a structured
6-phase ATDD lifecycle when implementing behavioral features, so that
acceptance tests are written before code and specifications drive the
implementation.

**Acceptance Criteria:**

- **AC-BSPC-001.1:** When implementing a behavioral feature, the system
  shall follow six phases in order: Discover, Spec, Acceptance Test Red,
  Implementation TDD, Review, Mutation Verification.
- **AC-BSPC-001.2:** When entering each phase, the system shall verify
  that the preceding phase has completed successfully.
- **AC-BSPC-001.3:** When the Spec phase completes, the system shall not
  proceed to Acceptance Test Red until the user has approved the
  behavioral specification.
- **AC-BSPC-001.4:** When the Acceptance Test Red phase begins, the system
  shall write acceptance tests that fail, confirming they validate
  unimplemented behavior.

---

### REQ-BSPC-002: Spec Immutability

**User Story:** As a developer, I want behavioral specifications to be
locked after approval, so that implementation cannot silently change what
was agreed upon.

**Acceptance Criteria:**

- **AC-BSPC-002.1:** When a behavioral specification has been approved by
  the user, the system shall treat it as immutable for the duration of
  the implementation cycle.
- **AC-BSPC-002.2:** When the system identifies a need to change an
  approved specification during implementation, it shall pause and request
  a new approval cycle rather than modifying the spec directly.
- **AC-BSPC-002.3:** When a specification change is approved, the system
  shall update all affected acceptance tests before resuming
  implementation.

---

### REQ-BSPC-003: BDD Expansion Protocol

**User Story:** As a developer, I want the agent to expand my requirements
into well-structured BDD scenarios through a guided protocol with review
checkpoints, so that I maintain control over the specification quality
and can catch issues before they propagate.

**Acceptance Criteria:**

- **AC-BSPC-003.1:** When expanding a requirement into BDD scenarios, the
  system shall follow a 5-phase protocol: Story Analysis, Example Mapping,
  Scenario Drafting, Quality Gate, Refinement.
- **AC-BSPC-003.2:** When the protocol reaches a stop point, the system
  shall pause and present its work for user review before continuing.
- **AC-BSPC-003.3:** The protocol shall include exactly 3 user stop points:
  after Example Mapping, after Scenario Drafting, and after Quality Gate.
- **AC-BSPC-003.4:** When the user provides feedback at a stop point, the
  system shall incorporate the feedback before proceeding to the next phase.

---

### REQ-BSPC-004: BDD Quality Gate

**User Story:** As a developer, I want each BDD scenario to pass a
deterministic quality checklist, so that I can trust the scenarios are
well-formed before they become acceptance tests.

**Acceptance Criteria:**

- **AC-BSPC-004.1:** When a scenario is drafted, the system shall evaluate
  it against a 10-point quality gate before marking it as expansion-complete.
- **AC-BSPC-004.2:** When any quality gate check fails, the system shall
  flag the specific failure and suggest a correction.
- **AC-BSPC-004.3:** When all 10 quality gate checks pass, the system shall
  mark the scenario as expansion-complete and ready for acceptance test
  authoring.

---

### REQ-BSPC-005: Anti-Pattern Detection

**User Story:** As a developer, I want the agent to detect and flag common
BDD anti-patterns in my scenarios, so that bad practices are caught during
specification rather than discovered during implementation or maintenance.

**Acceptance Criteria:**

- **AC-BSPC-005.1:** When drafting or reviewing scenarios, the system shall
  check for recognized anti-patterns including: incidental details,
  imperative steps, conjunction steps, missing Given context, outcome-free
  scenarios, and implementation leakage.
- **AC-BSPC-005.2:** When an anti-pattern is detected, the system shall
  name the anti-pattern, explain why it is harmful, and suggest a
  corrected version.
- **AC-BSPC-005.3:** When multiple anti-patterns are detected in a single
  scenario, the system shall report all of them rather than stopping at
  the first.

---

### REQ-BSPC-006: BDD Review Rubric

**User Story:** As a developer, I want a comprehensive review of my BDD
scenarios across multiple quality dimensions, so that I get a thorough
assessment rather than a superficial pass/fail.

**Acceptance Criteria:**

- **AC-BSPC-006.1:** When reviewing BDD scenarios, the system shall
  evaluate them against a 52-check rubric organized into 8 dimensions:
  Intent Clarity, Abstraction Level, Domain Language, Structural Integrity,
  Behavioral Coverage, Automation Readiness, Maintainability, and
  Spec-Implementation Sync.
- **AC-BSPC-006.2:** When a rubric check fails, the system shall report
  the dimension, the specific check, and a concrete recommendation.
- **AC-BSPC-006.3:** When reviewing scenarios, the system shall assess
  vocabulary consistency across the entire scenario set, not just
  individual scenarios.
- **AC-BSPC-006.4:** When reviewing scenarios, the system shall identify
  behavioral coverage gaps — behaviors implied by the requirements but
  not covered by any scenario.

---

### REQ-BSPC-007: Domain Language Consistency

**User Story:** As a developer, I want the agent to enforce consistent
domain vocabulary across all BDD scenarios, so that the specification
uses a ubiquitous language that maps cleanly to the implementation.

**Acceptance Criteria:**

- **AC-BSPC-007.1:** When multiple scenarios use different terms for the
  same domain concept, the system shall flag the inconsistency and
  recommend a canonical term.
- **AC-BSPC-007.2:** When a scenario introduces a new domain term not
  present in existing scenarios or the project glossary, the system shall
  flag it for review.
- **AC-BSPC-007.3:** When reviewing vocabulary consistency, the system
  shall check both step definitions and scenario names.

---

## Feature Behavior & Rules

**Discover Before Specify.** The ATDD lifecycle (REQ-BSPC-001) requires
the Discover phase before the Spec phase. Example Mapping is the primary
discovery technique. The agent shall not jump directly from a user story
to scenario authoring without structured discovery.

**Stop Points Are Blocking.** The 3 stop points in the BDD expansion
protocol (REQ-BSPC-003.3) are hard blocks. The system shall not infer
approval from silence, proceed on timeout, or skip stop points for
"simple" requirements. This ensures the user maintains authorial control
over the specification.

**Quality Gate Before Acceptance Test.** A scenario must pass the 10-point
quality gate (REQ-BSPC-004) before it becomes an acceptance test. Writing
acceptance tests from unvetted scenarios propagates specification defects
into the test suite.

**Immutability Window.** Spec immutability (REQ-BSPC-002) begins at
approval and ends when the implementation cycle completes (all phases
through Mutation Verification). After the cycle completes, specifications
may be revised through a new cycle. This prevents mid-implementation
specification churn while allowing evolution between cycles.

**Review Scope.** The BDD Review rubric (REQ-BSPC-006) evaluates scenarios
as a set, not just individually. Cross-scenario concerns like vocabulary
consistency (REQ-BSPC-007) and behavioral coverage gaps (REQ-BSPC-006.4)
require set-level analysis. Individual scenario quality is necessary but
not sufficient.

**Anti-Pattern Catalog Is Extensible.** The anti-patterns listed in
REQ-BSPC-005.1 are the baseline catalog. The system may detect additional
anti-patterns beyond this list, but shall always include at minimum the
six named patterns.
