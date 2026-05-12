# Work Order Execution Discipline

## Overview

AI coding agents frequently lose focus during implementation. Without a
structured execution model, agents skip analysis, implement changes outside
the declared scope, ignore failing tests, and commit code that has drifted
from the original blueprint. The result is work that appears complete but
violates the specification, introduces regressions, or leaves the codebase
in an inconsistent state relative to its blueprints.

Work Order Execution Discipline provides a complete PDCA (Plan-Do-Check-Act)
cycle for every work order an agent executes. It enforces Think/Do separation
(PDLC Cap 5) so that analysis always precedes implementation, requires human
approval gates between phases, mandates test-first development, and runs a
deterministic verification battery before any commit. After implementation,
Sync Check (PDLC Cap 6) detects drift between the code and its governing
blueprint, ensuring the codebase remains coherent with its specifications.

Every decision the agent makes during execution must trace back to a locked
work order or approved blueprint. This anchor principle eliminates speculative
implementation and scope creep, giving the developer confidence that the
agent is building exactly what was specified.

## Terminology

- **PDCA Cycle**: Plan-Do-Check-Act — the four-phase execution loop that
  governs every work order from scope confirmation through commit.
- **Think/Do Separation**: PDLC Capability 5 — the requirement that explicit
  analysis precedes code changes, with a human review gate between the two
  phases.
- **Acceptance Gate**: A set of 7 deterministic verification checks that must
  all pass before a work order can be considered complete. No partial passes
  are allowed.
- **Sync Check**: PDLC Capability 6 — drift detection between implementation
  and governing blueprints, producing a coherence assessment.
- **Drift Category**: One of four classifications for a code-to-blueprint
  relationship: Aligned, Drifted, Unspecified, or Missing.
- **Coherence Gradient**: A four-level scale (Locked, Aligned, Drifting,
  Incoherent) measuring overall specification-to-implementation fidelity.
- **Anchor Principle**: The rule that every agent decision must trace to a
  locked work order or blueprint; unanchored decisions are scope violations.
- **Scope Confirmation**: The Plan phase step where the agent states its
  understanding of the work order and the human confirms before work begins.

## Requirements

---

### REQ-WOEX-001: PDCA Cycle Structure

**User Story:** As a developer, I want the agent to follow a structured
Plan-Do-Check-Act cycle for every work order, so that each phase has clear
entry and exit criteria and nothing is skipped.

**Acceptance Criteria:**

- **AC-WOEX-001.0:** Before entering the Plan phase, the system shall
  execute a Pre-Flight phase that validates the working environment is
  ready for implementation. Pre-Flight is the entry gate for the PDCA
  cycle — if any check fails, the system shall report the issue and
  shall not proceed to Plan.
- **AC-WOEX-001.0.1:** Pre-Flight shall run `git status` and flag any
  unrelated uncommitted changes that could interfere with the work order.
- **AC-WOEX-001.0.2:** Pre-Flight shall run `git diff --stat HEAD` to
  verify the working tree state and detect unexpected modifications.
- **AC-WOEX-001.0.3:** Pre-Flight shall verify that all files and
  directories listed as planned change targets in the work order exist
  (or that their parent directories exist for new files).
- **AC-WOEX-001.0.4:** Pre-Flight shall run the baseline test suite for
  the target module to establish the current pass/fail state before any
  changes are made.
- **AC-WOEX-001.0.5:** Pre-Flight shall check for other active agent
  sessions targeting the same files or modules to prevent subagent
  duplication and conflicting concurrent edits.
- **AC-WOEX-001.1:** When a work order is loaded, the system shall execute
  it through four sequential phases: Plan, Do, Check, Act — preceded by
  the Pre-Flight entry gate.
- **AC-WOEX-001.2:** When entering each phase, the system shall verify that
  the preceding phase has completed successfully before proceeding.
- **AC-WOEX-001.3:** When the Plan phase begins, the system shall confirm
  scope with the user, perform think-then-do analysis, and obtain human
  approval before entering the Do phase.
- **AC-WOEX-001.4:** When the Do phase begins, the system shall write a
  failing test before implementing production code.

---

### REQ-WOEX-002: Think/Do Separation

**User Story:** As a developer, I want the agent to analyze the problem and
present its approach before writing any code, so that I can catch
misunderstandings before they become implementation defects.

**Acceptance Criteria:**

- **AC-WOEX-002.1:** When a work order is loaded, the system shall produce
  a written analysis (the "Think" artifact) before writing any production
  code.
- **AC-WOEX-002.2:** When the Think artifact is produced, it shall include
  the agent's understanding of the requirement, its proposed approach,
  files to be modified, and identified risks.
- **AC-WOEX-002.3:** When the Think artifact is complete, the system shall
  present it to the user and wait for explicit approval before entering the
  Do phase.
- **AC-WOEX-002.4:** When the user rejects or modifies the Think artifact,
  the system shall revise the analysis and re-present it before proceeding.

---

### REQ-WOEX-003: Scope Discipline

**User Story:** As a developer, I want the agent to only implement what the
work order specifies and nothing more, so that I maintain control over the
codebase and avoid unplanned changes.

**Acceptance Criteria:**

- **AC-WOEX-003.1:** When implementing a work order, the system shall only
  modify files and behaviors explicitly covered by the work order scope.
- **AC-WOEX-003.2:** When the system identifies an improvement opportunity
  outside the work order scope, it shall note it as a recommendation but
  shall not implement it.
- **AC-WOEX-003.3:** When the system detects that an implementation change
  would affect components outside the declared scope, it shall pause and
  request scope expansion approval from the user.
- **AC-WOEX-003.4:** Every implementation decision the system makes shall
  trace to a locked work order or approved blueprint.

---

### REQ-WOEX-004: Test-First Development

**User Story:** As a developer, I want the agent to write a failing test
before implementing the production code, so that I know the test actually
validates the behavior and was not written after the fact.

**Acceptance Criteria:**

- **AC-WOEX-004.1:** When entering the Do phase, the system shall write at
  least one test that captures the expected behavior before writing
  production code.
- **AC-WOEX-004.2:** When the test is written, the system shall run it and
  verify that it fails for the expected reason before proceeding to
  implementation.
- **AC-WOEX-004.3:** When implementation is complete, the system shall re-run
  the test and verify that it passes.

---

### REQ-WOEX-005: Acceptance Gate

**User Story:** As a developer, I want a deterministic set of verification
checks to run after implementation, so that I know the code meets quality
standards before it is committed.

**Acceptance Criteria:**

- **AC-WOEX-005.1:** When the Do phase completes, the system shall run a
  7-gate verification battery: type-check, lint, test, build, secret scan,
  scope check, and blueprint alignment.
- **AC-WOEX-005.2:** When any single gate fails, the system shall report the
  failure and shall not proceed to the Act phase.
- **AC-WOEX-005.3:** When all 7 gates pass, the system shall report a passing
  result and proceed to the Act phase.
- **AC-WOEX-005.4:** The acceptance gate shall be user-invoked only; the
  system shall not run it automatically without the user's request.
- **AC-WOEX-005.5:** The acceptance gate shall not permit partial passes;
  all 7 gates must pass for the work order to be accepted.

---

### REQ-WOEX-006: Sync Check

**User Story:** As a developer, I want the agent to detect drift between my
implementation and the governing blueprint after completing work, so that I
can identify and resolve specification divergence before it compounds.

**Acceptance Criteria:**

- **AC-WOEX-006.1:** When invoked, the system shall compare the current
  implementation state against the governing blueprint and classify each
  element into one of four categories: Aligned, Drifted, Unspecified, or
  Missing.
- **AC-WOEX-006.2:** When drift is detected, the system shall produce a
  coherence gradient assessment using the scale: Locked, Aligned, Drifting,
  or Incoherent.
- **AC-WOEX-006.3:** When the coherence gradient is Drifting or Incoherent,
  the system shall list specific remediation actions needed to restore
  alignment.
- **AC-WOEX-006.4:** The sync check shall be user-invoked only; the system
  shall not run it automatically without the user's request.

---

### REQ-WOEX-007: Act Phase

**User Story:** As a developer, I want the agent to commit passing work or
fix failing checks rather than leaving work in a broken state, so that every
session ends with a clean, well-documented commit or a clear list of
remaining issues.

**Acceptance Criteria:**

- **AC-WOEX-007.1:** When all acceptance gates pass, the system shall prepare
  a commit with a descriptive message that references the work order.
- **AC-WOEX-007.2:** When any acceptance gate fails, the system shall attempt
  to fix the failure and re-run the gate.
- **AC-WOEX-007.3:** When a fix attempt fails after one retry, the system
  shall report the unresolved failure to the user rather than committing
  broken code.
- **AC-WOEX-007.4:** The system shall never commit code that has failing
  acceptance gates.

---

## Feature Behavior & Rules

**Phase Ordering Is Strict.** The PDCA phases (Plan, Do, Check, Act) execute
sequentially. The system shall never begin the Do phase before Plan is
approved, never begin Check before Do is complete, and never begin Act
before Check passes. Skipping or reordering phases violates the execution
discipline.

**Human Gates Are Blocking.** The human approval gate between Think and Do
(REQ-WOEX-002.3) is a hard block. The system shall not proceed on timeout,
infer approval from silence, or bypass the gate for "simple" tasks. Every
work order, regardless of perceived complexity, requires explicit human
approval of the analysis.

**Anchor Principle Is Universal.** The requirement that every decision traces
to a locked work order or blueprint (REQ-WOEX-003.4) applies to all
implementation decisions — file selection, API design, error handling
strategy, naming conventions. If the work order or blueprint does not
address a decision, the agent shall flag it as unspecified rather than
inventing an answer.

**Acceptance Gate Atomicity.** The 7-gate acceptance battery (REQ-WOEX-005)
is atomic. There is no "5 of 7 gates passed" state. Either all 7 pass and
the work order is accepted, or the work order remains in progress. This
prevents the accumulation of "mostly done" work that slowly degrades
quality.

**Sync Check Is Complementary.** Sync Check (REQ-WOEX-006) is independent
of the acceptance gate. The acceptance gate validates code quality; sync
check validates specification fidelity. Both may be invoked in the same
session, but neither substitutes for the other.

**User-Invoked Gates.** Both the acceptance gate (REQ-WOEX-005.4) and the
sync check (REQ-WOEX-006.4) are user-invoked. The system shall not run
them automatically or proactively. This keeps the developer in control
of when verification occurs, preventing unwanted interruptions during
exploratory or incremental work.
