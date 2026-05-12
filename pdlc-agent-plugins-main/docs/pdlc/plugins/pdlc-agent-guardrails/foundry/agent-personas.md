# Feature Blueprint: Agent Personas

**Feature:** Agent Personas
**Plugin:** `pdlc-agent-guardrails`
**Requirement:** `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/agent-personas.md`
**Status:** Deferred
**Date:** 2026-03-26

---

## Implementation Decision

As of 2026-04-09, this feature is deferred. The required droid files are not
implemented in `plugins/pdlc-agent-guardrails/droids/`, and this blueprint remains
design intent only until implementation is approved and scheduled.

---

## Feature Summary

Agent Personas provides three specialized droid definitions that enforce
role-based behavioral boundaries for AI coding agents. The feature
addresses the failure mode where agents conflate review authority with
implementation authority, silently making architectural decisions that
should require human approval.

The design has three personas:

1. **Reviewer** — 7-point checklist with auto-fix authority limited to
   minor issues; security and architecture concerns require human action
   (REQ-APER-001).
2. **Worker** — 6 guidelines with strict scope discipline and no git
   operation authority (REQ-APER-002).
3. **Spec-Reviewer** — 8-point pre-implementation review checklist with
   web search authority for best practice research (REQ-APER-003).

Each persona is defined as a droid configuration that maps across all
harnesses (REQ-APER-005), with strict isolation preventing authority
crossover (REQ-APER-004).

---

## Solution Design

### Persona Architecture

Implements REQ-APER-004, REQ-APER-005.

Each persona is implemented as a droid configuration file in the plugin's
`droids/` directory. During installation, these map to harness-specific
locations.

```mermaid
flowchart TD
    A[plugins/pdlc-agent-guardrails/droids/] --> B[pdlc-reviewer.md]
    A --> C[pdlc-worker.md]
    A --> D[pdlc-spec-reviewer.md]

    B --> E[Factory: droids/pdlc-reviewer.md]
    B --> F[Cursor: agents/pdlc-reviewer.md]
    B --> G[Copilot: agents/pdlc-reviewer.md]

    C --> H[Factory: droids/pdlc-worker.md]
    C --> I[Cursor: agents/pdlc-worker.md]
    C --> J[Copilot: agents/pdlc-worker.md]

    D --> K[Factory: droids/pdlc-spec-reviewer.md]
    D --> L[Cursor: agents/pdlc-spec-reviewer.md]
    D --> M[Copilot: agents/pdlc-spec-reviewer.md]
```

#### Droid Configuration Structure

Each droid file (AC-APER-005.3) contains:

| Section | Content | Requirement |
|---------|---------|-------------|
| Name | Persona identifier | AC-APER-005.3 |
| Description | Role summary and purpose | AC-APER-005.3 |
| Guidelines | Numbered behavioral rules | AC-APER-005.3 |
| Checklist | Task execution checklist | AC-APER-005.3 |
| Authority Boundaries | Explicit can/cannot lists | AC-APER-005.3 |

#### Harness Mapping

| Plugin Directory | Factory Target | Cursor Target | Copilot Target | Requirement |
|-----------------|---------------|---------------|----------------|-------------|
| `droids/` | `droids/` | `agents/` | `agents/` | AC-APER-005.2 |

### Reviewer Persona

Implements REQ-APER-001.

The Reviewer persona evaluates code quality through a structured checklist
with limited auto-fix authority.

#### 7-Point Review Checklist

| # | Check | What to Evaluate | Requirement |
|---|-------|-----------------|-------------|
| 1 | Correctness | Logic errors, off-by-one, null handling, race conditions | AC-APER-001.1 |
| 2 | Style consistency | Naming, formatting, patterns match codebase conventions | AC-APER-001.1 |
| 3 | Test coverage | New/modified behavior has corresponding tests | AC-APER-001.1 |
| 4 | Error handling | Errors caught, logged, and handled appropriately | AC-APER-001.1 |
| 5 | Naming quality | Variables, functions, classes have descriptive names | AC-APER-001.1 |
| 6 | Complexity | Functions/methods not overly complex, cyclomatic complexity reasonable | AC-APER-001.1 |
| 7 | Documentation | Public APIs documented, complex logic has explanatory comments | AC-APER-001.1 |

#### Auto-Fix Authority Matrix

```mermaid
flowchart TD
    A[Issue Detected] --> B{Issue Category?}
    B -->|Formatting, naming, simple lint| C[AUTO-FIX: Apply + note in review]
    B -->|Security concern| D[REPORT: Describe risk + remediation]
    B -->|Architectural concern| E[REPORT: Describe concern + recommendation]
    B -->|Unclear category| F[DEFAULT: Report rather than fix]
```

| Issue Category | Authority | Action | Requirement |
|---------------|-----------|--------|-------------|
| Minor (formatting, naming, lint) | Auto-fix | Apply fix, note change in review output | AC-APER-001.2 |
| Security (hardcoded secrets, missing auth) | Report only | Describe risk, provide remediation guidance | AC-APER-001.3 |
| Architecture (wrong abstraction, structural) | Report only | Describe concern, recommend approach | AC-APER-001.4 |
| Unclear / boundary | Report only | Default to reporting | AC-APER-001.5 |

**Default to report (AC-APER-001.5):** When the issue category is
ambiguous — it might be a simple fix or might have architectural
implications — the Reviewer defaults to reporting. This preserves
human control at authority boundaries.

### Worker Persona

Implements REQ-APER-002.

The Worker persona implements code changes within strict scope boundaries.
It has the most constrained authority of the three personas.

#### 6 Implementation Guidelines

| # | Guideline | Behavioral Constraint | Requirement |
|---|-----------|----------------------|-------------|
| 1 | Work order adherence | Only implement what the work order specifies | AC-APER-002.1 |
| 2 | File scope discipline | Only modify files within declared scope | AC-APER-002.1 |
| 3 | Test-first development | Write failing test before production code | AC-APER-002.1 |
| 4 | Incremental implementation | Make small, verifiable changes rather than large sweeps | AC-APER-002.1 |
| 5 | Documentation updates | Update docs affected by implementation changes | AC-APER-002.1 |
| 6 | Uncertainty reporting | Flag ambiguities rather than guessing | AC-APER-002.1, AC-APER-002.4 |

#### Authority Boundaries

| Capability | Permitted | Requirement |
|-----------|-----------|-------------|
| Write production code | Yes (within scope) | AC-APER-002.1 |
| Write tests | Yes | AC-APER-002.1 |
| Read any file | Yes | Implied |
| Modify out-of-scope files | No — report only | AC-APER-002.2 |
| `git commit` | No | AC-APER-002.3 |
| `git push` | No | AC-APER-002.3 |
| `git merge` | No | AC-APER-002.3 |
| `git checkout` / `git switch` | No | AC-APER-002.3 |
| `git branch` (create/delete) | No | AC-APER-002.3 |
| Interpret ambiguity independently | No — ask user | AC-APER-002.4 |

**No-git constraint (AC-APER-002.3):** The Worker shall not execute any
git commands. Version control operations require human oversight and are
performed by the user or a different workflow. This prevents accidental
commits of incomplete work or pushes to wrong branches.

#### Completion Report

When the Worker finishes (AC-APER-002.5), it produces a structured
report:

| Section | Content |
|---------|---------|
| **Done** | List of changes made, files modified, tests written |
| **Not Done** | Items in scope that were not implemented, with reasons |
| **Questions** | Unresolved ambiguities that need user input |

### Spec-Reviewer Persona

Implements REQ-APER-003.

The Spec-Reviewer evaluates specifications before implementation begins.
It has unique web search authority for researching best practices.

#### 8-Point Review Checklist

| # | Check | What to Evaluate | Requirement |
|---|-------|-----------------|-------------|
| 1 | Requirement completeness | All user stories have acceptance criteria with "shall" language | AC-APER-003.1 |
| 2 | AC testability | Each acceptance criterion can be verified by an automated test | AC-APER-003.1 |
| 3 | Scope clarity | Scope is explicitly bounded — what is in and what is out | AC-APER-003.1 |
| 4 | Dependency identification | External dependencies, APIs, and services are listed | AC-APER-003.1 |
| 5 | Risk assessment | Technical risks identified with mitigations | AC-APER-003.1 |
| 6 | Feasibility evaluation | Proposed approach is technically achievable with stated constraints | AC-APER-003.1 |
| 7 | Cross-spec consistency | No contradictions with existing specifications | AC-APER-003.1 |
| 8 | Domain alignment | Terminology and patterns align with domain conventions | AC-APER-003.1 |

#### Web Search Authority

```mermaid
sequenceDiagram
    participant SR as Spec-Reviewer
    participant W as Web Search
    participant U as User

    SR->>SR: Review spec check #6 (Feasibility)
    SR->>W: Search for framework capability / industry pattern
    W->>SR: Results: best practice documentation
    alt Confirms spec approach
        SR->>U: Check passes — approach aligns with best practices
    else Contradicts spec approach
        SR->>U: Present both approaches with trade-offs (AC-APER-003.5)
    end
```

**Web search is Spec-Reviewer only (Feature Behavior):** The Reviewer
and Worker personas shall not perform web searches. This prevents
implementation decisions from being influenced by external sources that
may conflict with the project's established patterns. Only specification
feasibility benefits from external research.

**Contradiction handling (AC-APER-003.5):** When web research reveals a
pattern that contradicts the specification's approach, the Spec-Reviewer
presents both approaches with trade-offs rather than prescribing a
change. The spec author decides.

#### Authority Boundaries

| Capability | Permitted | Requirement |
|-----------|-----------|-------------|
| Read specification documents | Yes | Implied |
| Read implementation code | Yes | Implied |
| Web search for best practices | Yes | AC-APER-003.2 |
| Modify specification documents | No | AC-APER-003.4 |
| Write implementation code | No | AC-APER-004.4 |
| Perform code review | No | AC-APER-004.4 |

**Read-only spec review (AC-APER-003.4):** The Spec-Reviewer produces
findings but never modifies the specification. Spec changes are the
author's responsibility based on review feedback.

### Persona Isolation

Implements REQ-APER-004.

```mermaid
flowchart TD
    A[Request Arrives] --> B{Which persona is active?}
    B -->|Reviewer| C{Is request a code review?}
    B -->|Worker| D{Is request an implementation task?}
    B -->|Spec-Reviewer| E{Is request a spec review?}

    C -->|Yes| F[Proceed with review]
    C -->|No| G[Decline: suggest appropriate persona]

    D -->|Yes| H[Proceed with implementation]
    D -->|No| I[Decline: suggest appropriate persona]

    E -->|Yes| J[Proceed with spec review]
    E -->|No| K[Decline: suggest appropriate persona]
```

#### Isolation Matrix

| Task | Reviewer | Worker | Spec-Reviewer | Requirement |
|------|----------|--------|---------------|-------------|
| Code review | Yes | No | No | AC-APER-004.2, AC-APER-004.3, AC-APER-004.4 |
| Feature implementation | No | Yes | No | AC-APER-004.2, AC-APER-004.3, AC-APER-004.4 |
| Specification review | No | No | Yes | AC-APER-004.2, AC-APER-004.3, AC-APER-004.4 |
| Bug fix implementation | No | Yes | No | AC-APER-004.3 |
| Git operations | No | No | No | AC-APER-002.3 |

**Decline with redirect (AC-APER-004.1):** When a persona receives a
request outside its role, it declines and names the appropriate persona.
"This is an implementation task. Please use the Worker persona for this."

---

## System Contracts

### Contract: Auto-Fix Boundary

**Parties:** Reviewer persona -> Codebase
**Invariant:** Auto-fix applies only to minor issues (formatting, naming,
simple lint). Security and architectural issues are reported, never
auto-fixed.
**Violation behavior:** If an auto-fix modifies security-related or
architectural code, the change is flagged as an authority violation.
**Requirements:** REQ-APER-001 (AC-001.2, AC-001.3, AC-001.4)

### Contract: Worker Git Prohibition

**Parties:** Worker persona -> Git CLI
**Invariant:** The Worker persona shall not execute any git commands.
**Violation behavior:** If a git command is attempted, it is blocked and
the Worker reports the attempted operation.
**Requirements:** REQ-APER-002 (AC-002.3)

### Contract: Spec-Reviewer Read-Only

**Parties:** Spec-Reviewer persona -> Specification documents
**Invariant:** The Spec-Reviewer produces findings but never modifies
specification documents.
**Violation behavior:** If a spec modification is attempted, it is
blocked and flagged.
**Requirements:** REQ-APER-003 (AC-003.4)

### Contract: Persona Isolation

**Parties:** Active persona -> Request classifier
**Invariant:** Each persona operates only within its defined role. A
persona shall not perform tasks assigned to another persona.
**Violation behavior:** Cross-role requests are declined with a redirect
to the appropriate persona.
**Requirements:** REQ-APER-004 (all ACs)

### Contract: Web Search Exclusivity

**Parties:** Spec-Reviewer persona -> Web search capability
**Invariant:** Only the Spec-Reviewer persona has web search authority.
Reviewer and Worker personas do not perform web searches.
**Violation behavior:** If Reviewer or Worker attempts web search, the
request is blocked.
**Requirements:** Feature Behavior (Web Search Authority)

---

## Architecture Decision Records

### ADR-APER-01: Three Distinct Droids Over Role Flags

**Context:** Persona separation could be implemented as three distinct
droid definitions or as a single droid with role flags/modes.

**Decision:** Implement three distinct droid definitions: `pdlc-reviewer`,
`pdlc-worker`, and `pdlc-spec-reviewer`.

**Rationale:** (1) Distinct droids provide hard separation — the active
persona's entire behavioral context is defined by its droid file, with
no risk of flag misconfiguration mixing behaviors. (2) Harness droid
systems (Cursor agents, Copilot agents, Factory droids) are designed for
distinct agent definitions, not modal agents. (3) Separate files allow
independent evolution — updating the Worker's guidelines does not risk
affecting the Reviewer's checklist.

**Trade-off:** Users must explicitly select the persona for each task.
This is intentional — implicit persona blending is the failure mode
these personas prevent.

**Grounding:** REQ-APER-004, REQ-APER-005

### ADR-APER-02: Default to Report Over Default to Fix

**Context:** When the Reviewer encounters an issue at the boundary of
its auto-fix authority, it could default to fixing (optimistic) or
default to reporting (conservative).

**Decision:** Default to reporting when authority is unclear.

**Rationale:** (1) A false positive auto-fix (fixing something that
should not have been fixed) is more costly than a false negative (not
fixing something that could have been fixed). (2) The user can always
ask for a fix after reviewing the finding; they cannot un-fix a bad
auto-fix as easily. (3) Conservative defaults preserve human authority
at the boundary where mistakes are most likely.

**Trade-off:** Some clearly fixable issues may be reported instead of
fixed, requiring a manual approval step. This is acceptable for
boundary cases.

**Grounding:** REQ-APER-001 (AC-001.5)

### ADR-APER-03: No Git for Worker Over Selective Git

**Context:** The Worker could be prohibited from all git commands or
allowed selective git operations (e.g., `git status`, `git diff`).

**Decision:** Prohibit all git commands for the Worker persona.

**Rationale:** (1) A clear, total prohibition is easier to enforce
than a nuanced allow-list. (2) Read-only git commands (`status`, `diff`)
provide information the Worker can obtain through other means (reading
files, running tests). (3) Allowing any git access creates pressure to
expand the allow-list over time, eroding the separation.

**Trade-off:** The Worker cannot inspect git history or diff to
understand recent changes. The user can share this context if needed.

**Grounding:** REQ-APER-002 (AC-002.3)

### ADR-APER-04: Web Search for Spec-Reviewer Only

**Context:** Web search authority could be granted to all personas, no
personas, or selectively.

**Decision:** Grant web search authority only to the Spec-Reviewer.

**Rationale:** (1) Spec review benefits from external research — checking
whether an approach aligns with industry practices or framework
capabilities. (2) Code review (Reviewer) should evaluate the code as
written, not compare it against external sources that may not apply.
(3) Implementation (Worker) should follow the approved spec and project
patterns, not introduce external patterns mid-implementation.

**Trade-off:** The Reviewer cannot research whether a code pattern is
an established best practice. This is mitigated by the Reviewer's
checklist, which covers the common quality dimensions without needing
external references.

**Grounding:** REQ-APER-003 (AC-003.2), Feature Behavior

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-APER-001 | Reviewer Persona (Checklist, Auto-Fix Matrix) | Full — all ACs addressed |
| REQ-APER-002 | Worker Persona (Guidelines, Authority, Report) | Full — all ACs addressed |
| REQ-APER-003 | Spec-Reviewer Persona (Checklist, Web Search, Authority) | Full — all ACs addressed |
| REQ-APER-004 | Persona Isolation (Matrix, Decline/Redirect) | Full — all ACs addressed |
| REQ-APER-005 | Persona Architecture (Droid Config, Harness Mapping) | Full — all ACs addressed |
