---
name: pdlc-testing
description: |
  Write unit and integration tests following project conventions. Two
  scopes: unit (fast, isolated, deterministic) and integration (real
  infrastructure boundaries). Contract testing is handled separately
  by pdlc-contract-testing.
  Triggers: "unit test", "write unit tests", "test this function",
  "integration test", "test integration", "service test",
  "write tests", "add tests".
---

# Testing Skill

Author tests at the appropriate scope — unit or integration — following
project conventions and mandatory quality standards.

| Scope | Purpose | Infrastructure |
|-------|---------|----------------|
| `unit` | Fast, isolated, deterministic tests for business logic | None (mocked) |
| `integration` | Boundary validation with real infrastructure | Testcontainers / real DB / queue |

## Scope Detection

| Keywords | Scope |
|----------|-------|
| "unit test", "test this function", "mock", "isolated test" | `unit` |
| "integration test", "service test", "API test", "database test", "boundary test" | `integration` |
| "write tests", "add tests" (unqualified) | Infer from context: if code under test has no external boundaries, use `unit`; otherwise ask |

For cross-team API compatibility, use `pdlc-contract-testing` instead.

## Framework-Agnostic Execution

Use the test framework already present in the repo. Do not introduce a new
framework unless explicitly requested.

<!-- CUSTOMIZE: Replace with your actual framework(s) and commands. -->
- Python: `pytest`, `unittest`
- JavaScript/TypeScript: `vitest`, `jest`
- JVM: `JUnit`, `TestNG`
- .NET: `xUnit`, `NUnit`
- Go: `go test`

---

# Scope: unit

Create high-signal unit tests that falsify behavior quickly and safely.

## Outcomes

- New/changed behavior is proven by failing-then-passing tests.
- Tests are deterministic, isolated, and fast.
- Coverage stays above baseline with an **80% floor** for line/branch coverage unless policy is stricter.

## Use This Scope When

- Adding or changing business rules, pure functions, validators, mappers, policies, state reducers, or internal service logic.
- The behavior can be tested without real DB/network/queue/filesystem dependencies.

## Mandatory Method: Red -> Green -> Refactor

1. **Red**: Write a failing test for one behavior slice.
2. **Green**: Implement the smallest code change to pass.
3. **Refactor**: Improve readability/structure without changing behavior.
4. Re-run tests after every step.

## Test Design Standard: AAA

Every test should be structured as:

1. **Arrange**: Build input/state and collaborators.
2. **Act**: Execute exactly one behavior under test.
3. **Assert**: Verify externally visible outcome(s).

Rules:
- One reason to fail per test.
- Prefer precise assertions over broad snapshots.
- Avoid asserting internal implementation details unless behavior depends on them.

## Determinism and Isolation Requirements

Each unit test MUST:

- Be order-independent (passes alone and in suite).
- Avoid real clock/time randomness unless controlled.
- Avoid real network/DB/queue calls.
- Reset global/static/shared state between tests.
- Use per-test fixtures; no mutable cross-test fixtures.

Control nondeterminism by dependency injection:
- Clock provider
- Random provider
- ID generator
- External adapters behind interfaces

## Coverage Policy

Coverage is a guardrail, not the goal.

- **Minimum floor: 80%** line + branch coverage for changed scope.
- Critical decision logic SHOULD exceed 90% branch coverage.
- Do not add trivial tests solely to inflate coverage.
- Prioritize mutation-resistant assertions and edge-case falsification.

If coverage drops below floor:
1. Add focused tests for uncovered branches.
2. Remove dead/unreachable code if appropriate.
3. Re-run coverage and record final percentage.

## Minimal Unit Test Checklist

- Happy path
- Boundary conditions
- Invalid input / error path
- Null/empty/zero variants where applicable
- Idempotency/retry semantics where applicable

## Mocking and Stubbing Guidance

- Mock only true external collaborators.
- Prefer fakes/stubs over deep interaction mocks.
- Verify outputs/state first; interaction assertions second.
- Do not mock language/runtime primitives.

## Escalation for Untestable Design

If a unit is hard to test (tight coupling, static globals, hidden side effects), escalate early.

### Escalation Protocol

1. Attempt minimal seam creation (constructor/function injection).
2. If still untestable, stop adding brittle tests.
3. Report a **Testability Blocker** with:
   - Component name
   - Why untestable (specific coupling/side effect)
   - Risk if left untested
   - Smallest safe refactor proposal
4. Implement only approved refactor needed for testability.

### Testability Blocker Template

```markdown
## Testability Blocker
- Component: <name>
- Blocker: <why deterministic isolation is impossible>
- Risk: <defect classes likely to escape>
- Proposed seam/refactor: <minimal change>
- Estimated impact: <files/modules>
```

---

# Scope: integration

Validate that components work correctly when wired together across real
boundaries.

## Outcomes

- Critical boundaries are validated with realistic infrastructure.
- Test data/state is explicit and isolated per test.
- Assertions prove both business outcome and boundary contract behavior.

## Use This Scope When

- Testing API endpoints with real persistence.
- Testing message flows through broker/queue layers.
- Testing data access against real DB engines.
- Testing adapter behavior with HTTP dependencies.

## Core Principle: Real Infra, Controlled Scope

Integration tests SHOULD use real infrastructure in controlled scope. Load
`../_references/pdlc-quality-gates/testing-integration-patterns.md` before
drafting framework-specific setup.

## Infrastructure Pattern: Testcontainers

Use Testcontainers or equivalent ephemeral dependencies when available.
Detailed infrastructure patterns live in the integration reference.

## External HTTP Dependency Patterns

For inbound/outbound HTTP boundaries, use controlled simulators. Stub only
external systems outside the current service boundary and keep stubs
contract-shaped.

## Data State Discipline

Every test MUST define and own its starting state. Use explicit seeding and
deterministic cleanup; no hidden dependence on pre-existing data.

## Boundary Assertions (Mandatory)

Each test should assert behavioral outcome and boundary correctness. Avoid
status-code-only assertions.

## Recommended Test Structure

Start infrastructure, apply schema/migrations, seed minimal data, execute
through a public boundary, assert outcome plus boundary effects, then reset.

## Integration Test Matrix

Cover happy path, validation/error path, dependency failure, timeout/retry,
serialization edge cases, and idempotency where relevant.

## Anti-Patterns to Reject

Reject shared mutable data, sleep-based timing, over-mocked internals, and
implicit global fixtures.

---

# Output Format

When this skill runs, report:

1. Scope used (unit / integration)
2. Behaviors tested
3. Test files added/updated
4. Infrastructure used (integration only: Testcontainers/WireMock/MSW)
5. Coverage before/after (unit scope, if available)
6. Determinism/isolation checks performed
7. Remaining risks or blockers
