---
name: pdlc-bdd
description: |
  BDD lifecycle skill — expand requirements into scenarios and review
  existing scenarios for quality. Two modes: expand and review.
  Triggers: "expand to BDD", "write BDD scenarios", "Given When Then",
  "BDD expand", "review BDD", "check scenarios", "BDD review",
  "BDD expansion", "BDD scenarios".
---

# BDD — Behavioral Specification Lifecycle

Two modes for the full BDD specification lifecycle:

| Mode | Purpose |
|------|---------|
| `expand` | Convert requirements into executable BDD scenarios |
| `review` | Evaluate existing BDD scenarios against a 52-check rubric |

## Mode Detection

| Keywords | Mode |
|----------|------|
| "expand", "write scenarios", "PRD to BDD", "Given When Then", "create BDD" | `expand` |
| "review BDD", "check scenarios", "BDD review", "evaluate scenarios" | `review` |

If ambiguous, ask which mode. If the user says "full BDD pass", run expand
then review sequentially.

---

# Mode: expand

Convert requirements into executable, reviewable behavior specifications.

> **Canonical Socratic implementation:** The Story → Rules →
> Examples → Questions sequence with three Stop Points is cited as
> the canonical worked example of the Socratic method overlay in
> `../_references/pdlc-agent-guardrails/socratic-method.md`. The
> Stop Points map to elenchus refinement boundaries — places where
> the agent must pause for the user to validate or refine the
> emerging understanding before proceeding.

## Core Method: Example Mapping

Follow this sequence strictly:

1. **Story** (who needs what and why)
2. **Rules** (business constraints/decision logic)
3. **Examples** (concrete cases proving each rule)
4. **Questions** (unknowns/ambiguities requiring clarification)

This method prevents jumping from vague requirements directly into brittle tests.

## Inputs

- PRD section(s) or feature narrative
- Business goals and acceptance intent
- Domain vocabulary (if available)

## 5-Phase Protocol (with explicit stop points)

### Phase 1 — Intent Extraction

Actions:
- Parse PRD into user stories and expected outcomes.
- Identify actors, goals, constraints, and success metrics.

Deliverable:
- Story inventory with assumptions.

**STOP POINT A (User Review Required):**
Confirm story list and intent before deriving rules.

### Phase 2 — Rule Mining

Actions:
- Derive business rules from policy text and implicit constraints.
- Classify rules: validation, authorization, calculation, workflow, exception.

Deliverable:
- Rule catalog with rationale and source trace.

### Phase 3 — Example Synthesis

Actions:
- Create concrete examples for each rule (happy, error, boundary, alternate path).
- Map examples to observable outcomes.

Deliverable:
- Story→Rule→Example mapping table.

**STOP POINT B (User Review Required):**
Approve examples and edge-case completeness before writing scenarios.

### Phase 4 — Scenario Authoring

Actions:
- Write Given/When/Then scenarios from approved examples.
- Keep behavior at domain level; avoid implementation detail.
- Tag scenarios for risk/priority/component as needed.

Deliverable:
- Draft BDD scenario set.

### Phase 5 — Quality Gate + Readiness Assessment

Actions:
- Run 10-point quality gate.
- Detect anti-patterns.
- Produce coverage matrix and automation readiness report.

Deliverable:
- Final reviewed BDD package with gaps and follow-ups.

**STOP POINT C (User Review Required):**
Approve final scenario package before automation implementation.

## 10-Point Quality Gate

A scenario set passes when all points are satisfied:

1. Stories clearly express actor + goal + value.
2. Rules are explicit, non-contradictory, and traceable.
3. Each critical rule has at least one happy-path and one non-happy-path example.
4. Boundaries/limits are represented where decisions change.
5. Domain vocabulary is consistent and unambiguous.
6. Scenarios are behavior-focused (not implementation scripts).
7. Expected outcomes are observable and testable.
8. Scenario structure is coherent (single intent, clear G/W/T flow).
9. Coverage gaps and open questions are explicitly listed.
10. Automation feasibility is rated with blockers identified.

## Anti-Pattern Detection

Flag and remediate:

- Requirement paraphrase without concrete examples
- Scenario explosion with duplicate behavior
- UI click-path scripting disguised as BDD
- Vague assertions ("successful", "works")
- Missing negative/boundary examples
- Inconsistent terminology for same concept

## Coverage Matrix Output (Mandatory)

Produce matrix:

| Story | Rule | Scenario IDs | Coverage Type (Happy/Error/Boundary/Alt) | Gaps | Risk |
|---|---|---|---|---|---|

Use this matrix to highlight untested rules and over-tested duplicates.

## Automation Readiness Assessment (Mandatory)

Rate each scenario:

- **Ready**: deterministic, observable, data/setup clear
- **Needs Work**: ambiguity or setup uncertainty
- **Blocked**: unresolved question or missing system seam

For non-ready scenarios include:
- blocker description
- owner
- recommended next action

## Expand Output Template

```markdown
## BDD Expansion Report

- Source PRD Scope: <sections>
- Stories Identified: <count>
- Rules Identified: <count>
- Scenarios Drafted: <count>

### Stop Point Outcomes
- A: Approved / Rework
- B: Approved / Rework
- C: Approved / Rework

### Open Questions
1. <question>

### Coverage Matrix
<table>

### Automation Readiness
- Ready: <n>
- Needs Work: <n>
- Blocked: <n>
```

---

# Mode: review

Evaluate the quality of existing BDD scenarios as executable specifications.

## Dual-Lens Review Model

Review each scenario from two perspectives:

1. **Business Lens** — does this reflect user/business intent clearly?
2. **Technical Lens** — is this precise, automatable, and maintainable?

A scenario passes only when both lenses are satisfied.

## Framework-Agnostic Scope

Applicable with Gherkin/Cucumber/Behave/SpecFlow or equivalent specification style.

## Scoring Model

- Load `../_references/pdlc-quality-gates/bdd-review-rubric.md` before
  scoring.
- **52 checks total** across 8 dimensions.
- Each check: `PASS`, `PARTIAL`, `FAIL`.
- Disposition:
  - `PASS` (Ready): no critical fails and >= 85% checks pass — high clarity + automation readiness
  - `CONDITIONAL` (Rework): some gaps, remediation required — useful but ambiguous or incomplete
  - `FAIL` (Blocked): critical integrity/intent failures or < 70% checks pass

---

## Review Dimensions

Use the rubric dimensions from the reference: Intent Clarity, Abstraction
Level, Domain Language, Structural Integrity, Behavioral Coverage,
Automation Readiness, Maintainability, and Spec-Implementation Sync. See
`pdlc-sync-check` for full Cap 6 drift analysis.

---

## Vocabulary Consistency Report (Mandatory)

Produce a vocabulary audit:

- Canonical term list
- Detected synonyms/variants
- Potential ambiguities
- Recommended standard term replacements

## Coverage Gap Analysis (Mandatory)

For each feature/rule, report:

- Covered scenarios
- Missing scenario classes (happy, error, boundary, authorization, state transition)
- Risk level of each gap (High/Medium/Low)
- Recommendation and owner

## Anti-Patterns to Flag

- Implementation-script scenarios
- Multi-intent scenarios
- Vague Then assertions ("works", "is correct")
- Hidden data assumptions
- Duplicated scenario outlines with little behavioral variance

## Review Output Template

```markdown
## BDD Review Report

- Scope: <features/scenarios>
- Disposition: PASS | CONDITIONAL | FAIL
- Score: <passed>/52

### Dimension Scores
- Intent Clarity: <x>/7
- Abstraction Level: <x>/7
- Domain Language: <x>/7
- Structural Integrity: <x>/6
- Behavioral Coverage: <x>/7
- Automation Readiness: <x>/6
- Maintainability: <x>/6
- Spec-Implementation Sync: <x>/6

### Vocabulary Consistency
- Canonical terms: ...
- Variants detected: ...

### Coverage Gaps
1. <gap + risk + recommendation>
```
