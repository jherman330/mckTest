# Feature Blueprint: Behavioral Specification (BDD/ATDD)

**Feature:** Behavioral Specification (BDD/ATDD)
**Plugin:** `pdlc-quality-gates`
**Requirement:** `docs/pdlc/plugins/pdlc-quality-gates/requirements/engineering-standards/behavioral-specification.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

Behavioral Specification provides the structured workflow for transforming
requirements into executable Given/When/Then scenarios before
implementation begins. It addresses the problem of ambiguous requirements
by enforcing a disciplined specification pipeline where discovery precedes
drafting, quality gates filter weak scenarios, and approved specifications
are immutable during implementation.

The design has three components:

1. **ATDD Lifecycle** — A 6-phase workflow from discovery through mutation
   verification, with spec immutability enforced after approval
   (REQ-BSPC-001, REQ-BSPC-002).
2. **BDD Expansion Protocol** — A 5-phase guided expansion with 3 user
   stop points and a 10-point quality gate per scenario
   (REQ-BSPC-003, REQ-BSPC-004, REQ-BSPC-005).
3. **BDD Review Rubric** — A 52-check rubric across 8 dimensions for
   comprehensive scenario quality assessment, including cross-scenario
   vocabulary and coverage analysis (REQ-BSPC-006, REQ-BSPC-007).

---

## Solution Design

### ATDD Lifecycle

Implements REQ-BSPC-001, REQ-BSPC-002.

The ATDD lifecycle governs the full journey from requirement to verified
implementation. It ensures that behavioral specifications drive code,
not the reverse.

#### Phase Flow

```mermaid
stateDiagram-v2
    [*] --> Discover
    Discover --> Spec: Examples mapped
    Spec --> AcceptanceTestRed: User approves spec
    AcceptanceTestRed --> ImplementationTDD: Tests fail as expected
    ImplementationTDD --> Review: Tests pass, code refactored
    Review --> MutationVerification: Review findings addressed
    MutationVerification --> [*]: Kill thresholds met
```

#### Phase Definitions

| Phase | Purpose | Entry Criteria | Exit Criteria | Requirements |
|-------|---------|---------------|---------------|--------------|
| **Discover** | Surface requirements, edge cases, and domain rules via Example Mapping | Requirement loaded | Example map with rules, examples, and questions | REQ-BSPC-001.1 |
| **Spec** | Author Given/When/Then scenarios from discovered examples | Example map complete | User approves scenario set | REQ-BSPC-001.1, REQ-BSPC-001.3 |
| **Acceptance Test Red** | Write acceptance tests from approved specs; verify they fail | Spec approved and locked | All acceptance tests fail for expected reasons | REQ-BSPC-001.4 |
| **Implementation TDD** | Drive production code via unit-test TDD until acceptance tests pass | Acceptance tests failing | All acceptance tests pass | REQ-BSPC-001.1 |
| **Review** | Assess implementation against spec and code quality | Tests passing | Review findings resolved | REQ-BSPC-001.1 |
| **Mutation Verification** | Validate test effectiveness via mutation analysis | Review complete | Kill thresholds met | REQ-BSPC-001.1 |

#### Spec Immutability Protocol

Implements REQ-BSPC-002.

```mermaid
sequenceDiagram
    participant A as Agent
    participant U as User
    participant S as Spec Document

    A->>U: Present scenario set for approval
    U->>A: Approve
    A->>S: Lock spec (immutable)
    Note over S: Immutability window begins

    A->>A: Write acceptance tests from locked spec
    A->>A: Implement via TDD

    alt Spec change needed during implementation
        A->>U: Request new approval cycle
        U->>A: Approve revised spec
        A->>S: Update spec, re-lock
        A->>A: Update acceptance tests (AC-BSPC-002.3)
    end

    A->>A: Complete mutation verification
    Note over S: Immutability window ends
```

**Immutability window (AC-BSPC-002.1):** The specification is immutable
from user approval through the end of the implementation cycle (Mutation
Verification complete). The agent cannot modify the spec during this
window. If a change is needed, a new approval cycle is required
(AC-BSPC-002.2), and affected acceptance tests must be updated before
resuming (AC-BSPC-002.3).

### BDD Expansion Protocol

Implements REQ-BSPC-003, REQ-BSPC-004, REQ-BSPC-005.

The expansion protocol transforms a requirement into well-formed BDD
scenarios through a guided 5-phase process with explicit user review
checkpoints.

#### Protocol Phases

```mermaid
flowchart TD
    A[Phase 1: Story Analysis] --> B[Phase 2: Example Mapping]
    B --> SP1{Stop Point 1: User Review}
    SP1 -->|Approved| C[Phase 3: Scenario Drafting]
    SP1 -->|Feedback| B
    C --> SP2{Stop Point 2: User Review}
    SP2 -->|Approved| D[Phase 4: Quality Gate]
    SP2 -->|Feedback| C
    D --> SP3{Stop Point 3: User Review}
    SP3 -->|Approved| E[Phase 5: Refinement]
    SP3 -->|Feedback| C
    E --> F[Expansion Complete]
```

| Phase | Activities | Output | Requirements |
|-------|-----------|--------|--------------|
| **Story Analysis** | Parse user story, identify actors, actions, outcomes | Structured story breakdown | AC-BSPC-003.1 |
| **Example Mapping** | Decompose into rules, examples, and questions | Example map with edge cases surfaced | AC-BSPC-003.1 |
| **Scenario Drafting** | Write Given/When/Then scenarios from examples | Draft scenario set | AC-BSPC-003.1 |
| **Quality Gate** | Evaluate each scenario against 10-point checklist | Gate results per scenario | AC-BSPC-003.1, REQ-BSPC-004 |
| **Refinement** | Apply user feedback and fix gate failures | Final scenario set | AC-BSPC-003.1 |

#### Stop Points

The protocol includes exactly 3 stop points (AC-BSPC-003.3):

| Stop Point | After Phase | User Reviews | Requirement |
|------------|------------|--------------|-------------|
| SP1 | Example Mapping | Completeness of rules, examples, and questions | AC-BSPC-003.2, AC-BSPC-003.3 |
| SP2 | Scenario Drafting | Scenario quality, domain accuracy, coverage | AC-BSPC-003.2, AC-BSPC-003.3 |
| SP3 | Quality Gate | Gate results, anti-pattern findings | AC-BSPC-003.2, AC-BSPC-003.3 |

Stop points are hard blocks (AC-BSPC-003.2). The system shall not
continue past a stop point without explicit user review. Feedback at
any stop point is incorporated before proceeding (AC-BSPC-003.4).

#### 10-Point Quality Gate

Implements REQ-BSPC-004.

Each scenario is evaluated against 10 checks before marking it as
expansion-complete:

| # | Check | Failure Indicates | Requirement |
|---|-------|-------------------|-------------|
| 1 | Single behavior per scenario | Scenario tests multiple things | AC-BSPC-004.1 |
| 2 | Declarative steps (no imperative) | UI mechanics instead of intent | AC-BSPC-004.1 |
| 3 | Given establishes context | Missing precondition setup | AC-BSPC-004.1 |
| 4 | When triggers exactly one action | Multiple actions conflated | AC-BSPC-004.1 |
| 5 | Then verifies observable outcome | Missing or weak assertion | AC-BSPC-004.1 |
| 6 | Domain language used consistently | Technical jargon or inconsistent terms | AC-BSPC-004.1 |
| 7 | No implementation details | Leaking internal mechanics | AC-BSPC-004.1 |
| 8 | No incidental details | Irrelevant specifics that obscure intent | AC-BSPC-004.1 |
| 9 | No conjunction steps (and/or splitting) | Step doing too much | AC-BSPC-004.1 |
| 10 | Scenario name describes behavior | Name describes implementation, not behavior | AC-BSPC-004.1 |

**Gate outcome (AC-BSPC-004.2, AC-BSPC-004.3):** Each failing check
produces a specific recommendation. A scenario passes the gate only
when all 10 checks pass.

#### Anti-Pattern Detection

Implements REQ-BSPC-005.

The system detects anti-patterns during both expansion (Phase 3) and
review. The baseline catalog includes 6 named patterns:

| Anti-Pattern | Description | Risk | Requirement |
|-------------|------------|------|-------------|
| Incidental Details | Irrelevant specifics (exact dates, names) that obscure intent | Brittle scenarios that break on unrelated changes | AC-BSPC-005.1 |
| Imperative Steps | UI mechanics ("click button", "enter text") instead of intent | Scenarios coupled to UI implementation | AC-BSPC-005.1 |
| Conjunction Steps | Steps joined with "and" that test multiple things | Hidden behaviors, hard to diagnose failures | AC-BSPC-005.1 |
| Missing Given | No context setup; action happens in a vacuum | Undefined preconditions, non-deterministic outcomes | AC-BSPC-005.1 |
| Outcome-Free Scenario | No Then step or weak Then that doesn't verify | Scenario proves nothing | AC-BSPC-005.1 |
| Implementation Leakage | References to classes, methods, or database tables | Scenarios coupled to implementation structure | AC-BSPC-005.1 |

**Reporting (AC-BSPC-005.2, AC-BSPC-005.3):** Each detection names the
anti-pattern, explains the harm, and suggests a corrected version. All
anti-patterns in a scenario are reported, not just the first.

### BDD Review Rubric

Implements REQ-BSPC-006, REQ-BSPC-007.

The review rubric provides comprehensive quality assessment across 8
dimensions with 52 total checks.

#### Rubric Dimensions

| Dimension | Check Count | Focus | Requirements |
|-----------|------------|-------|--------------|
| **Intent Clarity** | 7 | Scenario names, step readability, business value visibility | AC-BSPC-006.1 |
| **Abstraction Level** | 6 | Declarative vs imperative, implementation independence | AC-BSPC-006.1 |
| **Domain Language** | 7 | Ubiquitous language consistency, glossary alignment | AC-BSPC-006.1, REQ-BSPC-007 |
| **Structural Integrity** | 7 | Given/When/Then well-formedness, step reusability | AC-BSPC-006.1 |
| **Behavioral Coverage** | 7 | Happy path, error paths, edge cases, boundary conditions | AC-BSPC-006.1, AC-BSPC-006.4 |
| **Automation Readiness** | 6 | Parameterization, determinism, environment independence | AC-BSPC-006.1 |
| **Maintainability** | 6 | DRY steps, scenario independence, change resilience | AC-BSPC-006.1 |
| **Spec-Implementation Sync** | 6 | Spec-to-code traceability, step definition coverage | AC-BSPC-006.1 |

#### Cross-Scenario Analysis

The rubric includes two set-level analysis capabilities that go beyond
individual scenario quality:

**Vocabulary Consistency (REQ-BSPC-007):**

The system scans all scenarios for domain term usage and flags:
- Different terms for the same concept across scenarios (AC-BSPC-007.1)
- New terms not in the project glossary or existing scenarios
  (AC-BSPC-007.2)
- Inconsistencies in both step definitions and scenario names
  (AC-BSPC-007.3)

**Behavioral Coverage Gap Analysis (AC-BSPC-006.4):**

The system compares the scenario set against the requirement to identify:
- Error paths implied but not covered
- Boundary conditions mentioned but not tested
- State transitions described but not specified as scenarios

---

## System Contracts

### Contract: Spec Immutability Window

**Parties:** Agent -> Approved specification document
**Invariant:** Between user approval and implementation cycle completion,
the specification document shall not be modified without a new approval
cycle.
**Violation behavior:** If the agent detects it needs to change an
approved spec, it halts implementation and requests a new approval cycle.
**Requirements:** REQ-BSPC-002 (AC-002.1, AC-002.2)

### Contract: Stop Point Blocking

**Parties:** BDD expansion protocol -> User
**Invariant:** The expansion protocol shall not advance past a stop
point without explicit user review.
**Violation behavior:** If the system attempts to skip a stop point,
it halts and presents the current phase output for review.
**Requirements:** REQ-BSPC-003 (AC-003.2, AC-003.3)

### Contract: Quality Gate Completeness

**Parties:** Scenario quality gate -> Scenario expansion status
**Invariant:** A scenario shall not be marked expansion-complete unless
all 10 quality gate checks pass.
**Violation behavior:** Failing checks are reported with recommendations;
the scenario remains in draft status.
**Requirements:** REQ-BSPC-004 (AC-004.1, AC-004.3)

### Contract: Anti-Pattern Full Reporting

**Parties:** Anti-pattern detector -> Review output
**Invariant:** All detected anti-patterns in a scenario are reported,
not just the first.
**Violation behavior:** If reporting stops at the first anti-pattern,
the system re-scans and reports remaining patterns.
**Requirements:** REQ-BSPC-005 (AC-005.3)

---

## Architecture Decision Records

### ADR-BSPC-01: Three Separate Skills Over Monolithic BDD Skill

**Context:** The BDD/ATDD functionality could be implemented as a single
comprehensive skill or split across specialized skills.

**Decision:** Split into two skills: `pdlc-atdd` (lifecycle) and `pdlc-bdd`
(scenario authoring via expand mode, quality assessment via review mode).

**Rationale:** (1) Each skill serves a distinct purpose and is invoked at
different times — expansion during specification, review during quality
assessment, ATDD during implementation. (2) A monolithic skill would
consume excessive context window when only one capability is needed.
(3) Separation follows the single-responsibility principle that the
plugin itself enforces via project standards.

**Trade-off:** Users must know which skill to invoke for which task.
The skill trigger words mitigate this — each skill has distinct
activation language.

**Grounding:** REQ-BSPC-001, REQ-BSPC-003, REQ-BSPC-006

### ADR-BSPC-02: 3 Stop Points Over Continuous Review

**Context:** The expansion protocol could present every intermediate
result for review (continuous review) or define fixed checkpoints
(stop points).

**Decision:** Define exactly 3 stop points: after Example Mapping, after
Scenario Drafting, and after Quality Gate.

**Rationale:** (1) Continuous review creates excessive back-and-forth that
slows the expansion process. (2) Three stop points cover the three
critical decision moments: "Did we discover the right examples?", "Are
these scenarios well-formed?", and "Do they pass quality checks?"
(3) Fewer stop points (e.g., only one at the end) would reduce user
control too much; more would create fatigue.

**Trade-off:** Intermediate phases (Story Analysis, Refinement) produce
no stop point. If these phases go wrong, the error is caught at the
next stop point, potentially requiring rework.

**Grounding:** REQ-BSPC-003 (AC-003.3)

### ADR-BSPC-03: 10-Point Gate Over Pass/Fail Heuristic

**Context:** Scenario quality could be assessed via a simple pass/fail
heuristic or a structured multi-point gate.

**Decision:** Use a 10-point quality gate with individual check results.

**Rationale:** (1) A simple pass/fail gives no diagnostic information when
a scenario fails. (2) The 10 checks cover orthogonal quality dimensions;
knowing which specific check failed directs the fix. (3) The checks are
concrete and deterministic — they can be evaluated consistently across
LLM versions.

**Trade-off:** 10 checks per scenario is more work than a quick heuristic.
For large scenario sets, this scales linearly. The benefit of actionable
diagnostic output justifies the cost.

**Grounding:** REQ-BSPC-004

### ADR-BSPC-04: Immutability Window Scoped to Implementation Cycle

**Context:** Spec immutability could be permanent (specs never change) or
scoped to a time window.

**Decision:** Scope immutability to the implementation cycle — from user
approval through Mutation Verification completion.

**Rationale:** (1) Permanent immutability prevents legitimate evolution of
specifications as understanding deepens. (2) The implementation cycle is
the window where spec changes are most dangerous because they invalidate
in-progress work. (3) Between cycles, specifications should be revisable
through a new approval process.

**Trade-off:** Specs can change between implementation cycles, which may
cause confusion if teams do not track which version is current. The
approval gate mitigates this by requiring explicit sign-off on each
version.

**Grounding:** REQ-BSPC-002

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-BSPC-001 | ATDD Lifecycle | Full — all ACs addressed |
| REQ-BSPC-002 | Spec Immutability Protocol | Full — all ACs addressed |
| REQ-BSPC-003 | BDD Expansion Protocol, Stop Points | Full — all ACs addressed |
| REQ-BSPC-004 | 10-Point Quality Gate | Full — all ACs addressed |
| REQ-BSPC-005 | Anti-Pattern Detection | Full — all ACs addressed |
| REQ-BSPC-006 | BDD Review Rubric | Full — all ACs addressed |
| REQ-BSPC-007 | Cross-Scenario Analysis (Vocabulary) | Full — all ACs addressed |
