# Feature Blueprint: Work Order Execution Discipline

**Feature:** Work Order Execution Discipline

**Plugin:** `pdlc-quality-gates`

**Requirement:** `docs/pdlc/plugins/pdlc-quality-gates/requirements/work-order-execution.md`

**Status:** Draft

**Date:** 2026-03-26

---

## Feature Summary

Work Order Execution Discipline provides the structured PDCA cycle that

governs every work order an agent executes. It addresses the core problem

of agents skipping analysis, drifting from scope, and committing unverified

code by enforcing sequential phase gates with human approval checkpoints.

The design has four pillars:

1. **PDCA Phase Engine** — A strict sequential execution model with

   entry/exit criteria for each phase (REQ-WOEX-001).

2. **Think/Do Separation** — PDLC Cap 5 analysis-before-code discipline

   with a human review gate between think and do (REQ-WOEX-002,

   REQ-WOEX-003).

3. **Acceptance Gate** — A 7-check deterministic verification battery

   that must fully pass before any commit (REQ-WOEX-005).

4. **Sync Check** — PDLC Cap 6 drift detection between implementation

   and blueprint (REQ-WOEX-006).

For the Act phase (REQ-WOEX-007), the system either commits verified

work or iterates on failures — it never leaves work in a broken state.

---

## Solution Design

### PDCA Phase Engine

Implements REQ-WOEX-001.

The PDCA cycle is the backbone of execution discipline. Every work order

passes through a Pre-Flight entry gate followed by four phases in strict

order. No phase may begin until its predecessor has completed.

```mermaid
stateDiagram-v2
    [*] --> PreFlight
    PreFlight --> Plan: Environment validated
    Plan --> Do: Human approval received
    Do --> Check: Implementation complete
    Check --> Act: All 7 gates pass
    Check --> Do: Gate failure — fix and retry
    Act --> [*]: Commit or report
```

#### Pre-Flight (Phase 0)

Pre-Flight validates the working environment before any planning or

implementation begins (AC-WOEX-001.0). It is the entry gate for the

PDCA cycle — all checks must pass before the Plan phase starts.

| Check | What It Validates | Failure Action | Requirement |
| --- | --- | --- | --- |
| `git status` | No unrelated uncommitted changes | Report dirty state, ask user to commit or stash | AC-WOEX-001.0.1 |
| `git diff --stat HEAD` | Working tree matches expectations | Report unexpected modifications | AC-WOEX-001.0.2 |
| Target existence | Planned change targets exist (or parents for new files) | Report missing targets | AC-WOEX-001.0.3 |
| Baseline test run | Current test pass/fail state for target module | Record baseline — does not block, but informs Do phase | AC-WOEX-001.0.4 |
| Subagent check | No other active agent sessions targeting same files | Warn about potential conflicts | AC-WOEX-001.0.5 |

#### Phase Definitions

| Phase | Entry Criteria | Activities | Exit Criteria | Requirements |
| --- | --- | --- | --- | --- |
| **Pre-Flight** | Work order loaded | Environment validation checks | All checks pass | AC-WOEX-001.0 |
| **Plan** | Pre-Flight passes | Scope confirmation, Think artifact, human review | User approves Think artifact | REQ-WOEX-001.3, REQ-WOEX-002 |
| **Do** | Plan approved | Failing test first, production code, refactor | Implementation complete, tests green | REQ-WOEX-001.4, REQ-WOEX-004 |
| **Check** | Do complete | 7-gate acceptance battery | All 7 gates pass | REQ-WOEX-005 |
| **Act** | Check passes | Commit with WO reference, or fix + re-check | Clean commit or failure report | REQ-WOEX-007 |

**Phase transition enforcement (AC-WOEX-001.2):** Each phase verifies its

predecessor's completion. The Plan phase checks that a work order is

loaded. The Do phase checks that the Think artifact was approved. The

Check phase checks that implementation is complete. The Act phase checks

that all 7 gates passed. Skipping or reordering is structurally prevented

by making each phase's entry criteria depend on the previous phase's exit

state.

### Think/Do Separation

Implements REQ-WOEX-002, REQ-WOEX-003.

Think/Do separation is the Plan phase's core mechanism. It ensures the

agent demonstrates understanding before being permitted to write code.

#### Think Artifact Structure

The Think artifact (AC-WOEX-002.2) is a structured analysis document

written to `.agents/work/` with the following sections:

| Section | Content | Grounding |
| --- | --- | --- |
| **Understanding** | Agent's interpretation of the requirement | REQ-WOEX-002.2 |
| **Approach** | Proposed implementation strategy | REQ-WOEX-002.2 |
| **File Manifest** | Files to be created, modified, or deleted | REQ-WOEX-002.2 |
| **Risk Assessment** | Identified risks and mitigations | REQ-WOEX-002.2 |
| **Scope Boundary** | Explicit statement of what is in and out of scope | REQ-WOEX-003.1 |

#### Human Review Gate

```mermaid
sequenceDiagram
    participant A as Agent
    participant U as User

    A->>A: Load work order
    A->>A: Write Think artifact to .agents/work/
    A->>U: Present Think artifact for review
    U-->>A: Approve / Request changes
    alt Approved
        A->>A: Enter Do phase
    else Changes requested
        A->>A: Revise Think artifact (REQ-WOEX-002.4)
        A->>U: Re-present revised artifact
    end
```

**Hard block (AC-WOEX-002.3):** The system shall not proceed to the Do

phase without explicit user approval. There is no timeout, no inferred

approval, and no complexity-based bypass. Every work order, regardless

of perceived simplicity, requires this gate.

#### Anchor Principle

Every implementation decision traces to a locked work order or approved

blueprint (AC-WOEX-003.4). The Think artifact's Scope Boundary section

establishes the traceability chain. During the Do phase:

* **In-scope decisions** reference the work order requirement they

  implement.

* **Out-of-scope discoveries** are noted as recommendations but not

  implemented (AC-WOEX-003.2).

* **Cross-scope impacts** trigger a scope expansion request to the user

  (AC-WOEX-003.3).

### Test-First Development

Implements REQ-WOEX-004.

The Do phase opens with a failing test, not with production code. This

ensures the test validates behavior rather than documenting implementation.

```mermaid
flowchart TD
    A[Enter Do phase] --> B[Write test for expected behavior]
    B --> C[Run test — verify it FAILS]
    C -->|Fails as expected| D[Write production code]
    C -->|Passes unexpectedly| E[Investigate — behavior may already exist]
    D --> F[Run test — verify it PASSES]
    F -->|Passes| G[Refactor if needed]
    F -->|Fails| D
    G --> H[Do phase complete]
```

**Failure verification (AC-WOEX-004.2):** The test must fail for the

expected reason. If the test passes before implementation, the behavior

may already exist (which changes the scope) or the test may be invalid.

Both cases require investigation before proceeding.

### Acceptance Gate

Implements REQ-WOEX-005.

The acceptance gate is a 7-check verification battery that runs after

the Do phase. It is atomic — all 7 gates must pass (AC-WOEX-005.5).

#### Gate Definitions

| # | Gate | What It Checks | Failure Action | Requirement |
| --- | --- | --- | --- | --- |
| 1 | Type-check | Static type analysis passes | Fix type errors | AC-WOEX-005.1 |
| 2 | Lint | Linter reports zero violations | Fix lint violations | AC-WOEX-005.1 |
| 3 | Test | All tests pass (unit + integration) | Fix failing tests | AC-WOEX-005.1 |
| 4 | Build | Project builds successfully | Fix build errors | AC-WOEX-005.1 |
| 5 | Secret scan | No secrets detected in code | Remove secrets, use env vars | AC-WOEX-005.1 |
| 6 | Scope check | Changes are within declared scope | Revert out-of-scope changes | AC-WOEX-005.1 |
| 7 | Blueprint alignment | Implementation matches blueprint | Align or flag drift | AC-WOEX-005.1 |

**Atomicity (AC-WOEX-005.5):** There is no partial pass state. If 6 of 7

gates pass, the work order is not accepted. The failing gate must be

resolved before proceeding to Act.

**User-invoked (AC-WOEX-005.4):** The acceptance gate runs only when the

user requests it. The system shall not proactively run the gate or suggest

running it.

**Standalone skill delivery:** The acceptance gate is delivered as a
standalone skill (`pdlc-acceptance-gate`) separate from the
`pdlc-work-order-execute` skill. It is configured with
`disable-model-invocation: true` (the agent cannot invoke it on its own)
and `user-invocable: true` (the user triggers it explicitly). This
ensures the gate is a human-initiated checkpoint, not an inline step
in the work-order-execute workflow.

### Sync Check

Implements REQ-WOEX-006.

Sync Check detects drift between the implementation and its governing

blueprint. It operates independently of the acceptance gate — the

acceptance gate validates code quality, while sync check validates

specification fidelity.

#### Drift Categories

| Category | Definition | Implication | Requirement |
| --- | --- | --- | --- |
| **Aligned** | Implementation matches blueprint specification | No action needed | AC-WOEX-006.1 |
| **Drifted** | Implementation deviates from blueprint specification | Requires alignment or blueprint update | AC-WOEX-006.1 |
| **Unspecified** | Implementation exists with no corresponding blueprint element | May indicate scope creep or missing spec | AC-WOEX-006.1 |
| **Missing** | Blueprint specifies an element not present in implementation | May indicate incomplete implementation | AC-WOEX-006.1 |

#### Coherence Gradient

| Level | Definition | Action | Requirement |
| --- | --- | --- | --- |
| **Locked** | All elements Aligned, no Unspecified or Missing | Blueprint is authoritative | AC-WOEX-006.2 |
| **Aligned** | Most elements Aligned, minor Unspecified items | Review Unspecified items | AC-WOEX-006.2 |
| **Drifting** | Multiple Drifted or Missing elements | Remediation list generated | AC-WOEX-006.2, AC-WOEX-006.3 |
| **Incoherent** | Significant drift across multiple areas | Major realignment needed | AC-WOEX-006.2, AC-WOEX-006.3 |

**Remediation output (AC-WOEX-006.3):** When the gradient is Drifting or

Incoherent, the system produces specific remediation actions — not generic

advice. Each action names the element, the drift type, and the fix needed.

### Act Phase

Implements REQ-WOEX-007.

```mermaid
flowchart TD
    A[All 7 gates pass] --> B[Prepare commit message with WO reference]
    B --> C[Commit]
    C --> D[Act phase complete]

    E[Gate failure] --> F[Attempt fix]
    F --> G[Re-run failed gate]
    G -->|Pass| A
    G -->|Fail after retry| H[Report unresolved failure to user]
```

**No broken commits (AC-WOEX-007.4):** The system shall never commit code

that has failing acceptance gates. If a fix attempt fails after one retry

(AC-WOEX-007.3), the system reports the issue rather than committing

broken code. This is a hard constraint.

---

## System Contracts

### Contract: Phase Sequencing

**Parties:** PDCA phase engine -&gt; Agent executor

**Invariant:** Phase N+1 shall not begin until Phase N has completed

with passing exit criteria.

**Violation behavior:** If the agent attempts to skip a phase, the

system halts and returns to the current incomplete phase.

**Requirements:** REQ-WOEX-001 (AC-001.1, AC-001.2)

### Contract: Think-Before-Do Gate

**Parties:** Agent -&gt; User

**Invariant:** No production code is written until the Think artifact

is produced and explicitly approved by the user.

**Violation behavior:** If code is written before Think approval, the

code is considered unauthorized and must be discarded.

**Requirements:** REQ-WOEX-002 (AC-002.1, AC-002.3)

### Contract: Scope Containment

**Parties:** Agent -&gt; Work order specification

**Invariant:** All implementation changes trace to a locked work order

or approved blueprint. No unanchored changes are permitted.

**Violation behavior:** Out-of-scope changes are flagged and reverted

or elevated to the user for scope expansion.

**Requirements:** REQ-WOEX-003 (AC-003.1, AC-003.4)

### Contract: Acceptance Gate Atomicity

**Parties:** Acceptance gate -&gt; Act phase

**Invariant:** The Act phase shall not begin unless all 7 gates have

passed in the current run. Partial passes are not valid.

**Violation behavior:** If any gate fails, the Act phase is blocked

and the failure is reported.

**Requirements:** REQ-WOEX-005 (AC-005.2, AC-005.5)

### Contract: No Broken Commits

**Parties:** Agent -&gt; Version control

**Invariant:** The agent shall never commit code that has failing

acceptance gates.

**Violation behavior:** If a commit is attempted with failing gates,

the commit is blocked and the failure is reported.

**Requirements:** REQ-WOEX-007 (AC-007.4)

---

## Architecture Decision Records

### ADR-WOEX-01: Skill-Based Implementation Over State Machine Library

**Context:** The PDCA cycle could be implemented as a runtime state

machine with programmatic phase transitions, or as skill-based behavioral

guidance loaded into the agent's context.

**Decision:** Implement the PDCA cycle as behavioral guidance within the

`pdlc-work-order-execute` and `pdlc-think-then-do` skill definitions, not as a

runtime state machine.

**Rationale:** (1) The plugin operates across three harnesses with

different runtime environments; a skill-based approach works identically

everywhere. (2) Phase transitions are human-gated, not automated —

there is no programmatic state to manage. (3) The skill definitions

already support sequential workflows with human approval gates.

**Trade-off:** Behavioral guidance is less enforceable than programmatic

state machines. An agent could theoretically skip a phase if the LLM

ignores the instruction. The mitigation is the acceptance gate, which

catches outputs of skipped phases (e.g., missing tests from a skipped

Do phase).

**Grounding:** REQ-WOEX-001

### ADR-WOEX-02: 7 Fixed Gates Over Configurable Gate Sets

**Context:** The acceptance gate could allow users to configure which

checks run, or it could enforce a fixed set of 7 gates.

**Decision:** Enforce a fixed set of 7 gates. Users cannot disable

individual gates.

**Rationale:** (1) Configurable gates create a "disable the hard ones"

anti-pattern where teams weaken the gate to pass faster. (2) The 7 gates

cover orthogonal quality dimensions — removing any one creates a

category of undetected defects. (3) AC-WOEX-005.5 explicitly requires

all gates; making them configurable contradicts this requirement.

**Trade-off:** Projects that genuinely do not use static types (e.g.,

vanilla JavaScript) will have a gate that is vacuously true. This is

acceptable — a vacuously passing gate adds no overhead and maintains

the invariant.

**Grounding:** REQ-WOEX-005

### ADR-WOEX-03: User-Invoked Gates Over Automatic Verification

**Context:** The acceptance gate and sync check could run automatically

after each implementation step, or they could require explicit user

invocation.

**Decision:** Both the acceptance gate and sync check are user-invoked

only.

**Rationale:** (1) Automatic verification interrupts flow during

incremental, exploratory work. (2) The developer knows when work is

ready for verification; the agent does not. (3) Proactive verification

creates noise — running a full gate battery after every small change

floods the developer with intermediate failures that will be resolved

in subsequent changes.

**Trade-off:** A developer who forgets to invoke the gate may commit

unverified code. The pre-commit hook (from the Safety Hooks feature)

mitigates this by injecting a PDLC reminder before commits.

**Grounding:** REQ-WOEX-005 (AC-005.4), REQ-WOEX-006 (AC-006.4)

### ADR-WOEX-04: Think Artifact in .agents/work/ Over Inline Analysis

**Context:** The Think artifact could be presented inline in the

conversation, or written to a file in `.agents/work/`.

**Decision:** Write the Think artifact to `.agents/work/` as a structured

file, then present it to the user for review.

**Rationale:** (1) File-based artifacts persist across context window

resets; inline analysis is lost when context is truncated. (2) The Think

artifact may be referenced later during sync check; a file is

addressable while inline text is not. (3) The `.agents/work/` directory

is git-ignored, so Think artifacts don't pollute the repository.

**Trade-off:** Writing to disk adds a file operation. The overhead is

negligible compared to the benefit of persistence.

**Grounding:** REQ-WOEX-002 (AC-002.1, AC-002.2)

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
| --- | --- | --- |
| REQ-WOEX-001 | PDCA Phase Engine | Full — all ACs addressed |
| REQ-WOEX-002 | Think/Do Separation | Full — all ACs addressed |
| REQ-WOEX-003 | Think/Do Separation (Anchor Principle) | Full — all ACs addressed |
| REQ-WOEX-004 | Test-First Development | Full — all ACs addressed |
| REQ-WOEX-005 | Acceptance Gate | Full — all ACs addressed |
| REQ-WOEX-006 | Sync Check | Full — all ACs addressed |
| REQ-WOEX-007 | Act Phase | Full — all ACs addressed |
