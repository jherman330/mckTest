---
name: pdlc-atdd
description: >
  Acceptance Test Driven Development. Define behavior in Given/When/Then domain language before
  implementation, drive acceptance tests red first, implement with unit-test TDD, and verify with
  mutation testing. Use when starting any new behavior-driven feature or bug fix with non-trivial
  business impact.
disable-model-invocation: false
user-invocable: true
---

# Skill: Acceptance Test Driven Development (ATDD)

## Purpose

ATDD prevents the most expensive delivery failure: implementing the wrong behavior correctly.
This skill forces behavior-first development by locking acceptance scenarios *before* code,
then proving implementation against those scenarios.

Two streams are mandatory and complementary:

| Stream | Answers | Focus |
|---|---|---|
| Acceptance tests | Are we building the right behavior? | External outcomes, user/system perspective |
| Unit tests | Are we building it correctly? | Internal logic and component/module behavior |

Both streams MUST pass before a feature is complete.

---

## When to Use

- New feature, story, or behavior change
- Bug fix where expected behavior must be clarified
- Any work order mapped to blueprint acceptance scenarios

## Do Not Use For

- Pure refactors with no behavior change
- Dependency/tooling upgrades with no user-visible behavior change
- Documentation-only edits

---

## Inputs Required

- Feature/ticket description (intent)
- Blueprint or requirements section (if present)
- Existing acceptance criteria (if present)
- Domain vocabulary (business terms already in use)
- Explicit out-of-scope constraints

<!-- CUSTOMIZE: Add project-specific requirement sources (e.g., Jira project key, PRD folder, blueprint path) -->

---

## Non-Negotiable Rules

1. **Spec-first:** No implementation code before approved acceptance spec.
2. **Domain language only:** Specs MUST NOT include internal implementation details.
3. **Red-first acceptance:** Acceptance tests MUST fail before implementation begins.
4. **TDD inner loop:** Unit tests run Red → Green → Refactor for each new internal behavior.
5. **Traceability:** Every acceptance scenario links to tests, work order(s), and commit/PR evidence.
6. **Spec immutability during execution (Cap 6):** Once approved and locked, the spec is immutable until sync review.

---

## Required Workflow (Do Not Skip or Reorder)

### 1) Discover

1. Read intent artifacts completely.
2. Extract domain vocabulary and actors.
3. Identify:
   - happy path
   - at least two failure modes
   - at least one boundary/edge case
4. Produce a scenario outline for review.
5. Stop and confirm the outline before writing tests or implementation.

### 2) Spec

1. Write the acceptance spec in strict Given/When/Then format.
2. Include scenario IDs for traceability.
3. Validate for implementation leakage.
4. Lock the spec after review.

### 3) Acceptance Test Red

1. Map each scenario ID to one or more acceptance test cases.
2. Implement acceptance tests asserting observable behavior only.
3. Run acceptance tests and confirm failing status (red).
4. Record failure evidence per scenario.

### 4) Implementation TDD

1. For each failing scenario, implement minimal behavior to pass.
2. Use unit-test Red → Green → Refactor for internal logic.
3. Re-run acceptance tests frequently.
4. Continue until all scenarios pass.

### 5) Review

1. Re-read locked spec and compare to implementation/tests.
2. Confirm no spec leakage and no internal assertions in acceptance tests.
3. Confirm traceability matrix is complete and accurate.
4. Run all required quality gates.

### 6) Mutation Verification

1. Run mutation testing on new/changed code paths.
2. If survivors exist, add targeted tests to kill them.
3. Repeat until threshold is met.

<!-- CUSTOMIZE: Set mutation threshold (e.g., 80%, 90%) and policy by risk tier -->

---

## Spec Format (Required)

Load `../_references/pdlc-quality-gates/atdd-spec-format.md` before
drafting or revising acceptance specs.

### Spec Quality Gates

- Readable by non-technical stakeholders
- One primary outcome per scenario
- Separate scenarios for happy/failure/edge/authorization cases
- No class/method names, routes, SQL, schema fields, or internal error codes

---

## Spec Immutability Rule (Cap 6 Sync)

After spec approval, treat the spec as **locked** through implementation.

- If implementation diverges from locked spec, stop and run Cap 6 sync review.
- If intent changed, create a new approved spec revision before continuing.
- Never silently edit scenario meaning mid-implementation.
- Any accepted spec change requires:
  1. explicit rationale,
  2. updated scenario IDs/version note,
  3. re-run of impacted acceptance tests from red.

---

## Locator Hierarchy (Acceptance Tests)

Load `../_references/pdlc-quality-gates/atdd-test-architecture.md` before
drafting acceptance test architecture.

Use the most user-meaningful, stable locator first. Avoid selectors coupled
to styling or deep DOM traversal unless no stable alternative exists.

---

## POM Pattern (Page/Object Abstraction)

Acceptance tests SHOULD use thin Page/Object abstractions when they reduce
duplication and selector drift. Business actions belong on objects;
assertions stay in scenario tests unless a reusable domain assertion is
approved.

---

## Test Naming Conventions and Traceability

Use `SC-<DOMAIN>-<FEATURE>-NNN` scenario IDs and
`AT-<DOMAIN>-<FEATURE>-NNN` acceptance test IDs. Each scenario must trace
to tests, work orders, PR/commit reference, and unit-test evidence.

---

## Debugging Guidance (Acceptance Failures)

When an acceptance test fails, classify first: spec mismatch,
implementation defect, test/flakiness defect, or environment defect. Do
not mask flakiness, weaken assertions, or edit a locked spec to match
buggy implementation.

---

## Toolchain Configuration (Stack-Agnostic)

Use your project’s configured tooling for acceptance, unit, integration,
mutation, and full verification. Record exact commands in the work order
or PR.

---

## Escalation and Safety

- If acceptance criteria conflict: stop and escalate; do not guess.
- If required behavior spans service contracts: escalate and split cross-service work explicitly.
- If a scenario cannot be automated with current tooling: document manual evidence and escalation path.
- If data/privacy/security constraints block realistic tests: escalate before using synthetic alternatives.
- If mutation testing cannot run in current environment: escalate with blocker details and risk impact.

Never trade correctness for speed; unresolved contradictions or safety risks block completion.

---

## Completion Criteria (Definition of Done)

- Locked acceptance spec exists and is leakage-free
- All scenarios mapped to acceptance tests with traceability evidence
- Acceptance suite was red before implementation and green after
- Unit tests cover new internal logic and pass
- Mutation threshold met for changed paths
- Full verification gate passes
- No out-of-scope file changes

---

## Implementation Checklist

- [ ] Discover outline reviewed
- [ ] Spec written, reviewed, and locked
- [ ] Scenario IDs assigned and traceability started
- [ ] Acceptance tests written and confirmed red
- [ ] Implementation completed via unit-test TDD loop
- [ ] Acceptance tests green for all scenarios
- [ ] Review passed (leakage, traceability, determinism)
- [ ] Mutation verification passed
- [ ] Final verification gate passed
