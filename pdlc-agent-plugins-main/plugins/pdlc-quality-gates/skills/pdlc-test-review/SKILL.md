---
name: pdlc-test-review
description: Perform a framework-agnostic, falsification-first review of automated tests using a 42-check rubric across seven quality dimensions.
---

# Test Review Skill

Review test suites for evidence quality, not just test count.

## Core Philosophy (Dave Farley)

Tests exist to **falsify assumptions** and expose defects early.

- Prefer tests that can fail for meaningful reasons.
- Optimize for fast, trustworthy feedback.
- Value behavioral evidence over implementation coupling.

## Framework-Agnostic Applicability

Use with any stack.

<!-- CUSTOMIZE: map to your actual tools. -->
- Runners: `pytest`, `unittest`, `jest`, `vitest`, `JUnit`, `xUnit`, `go test`
- Mocks/stubs: language-native mocks, Mockito, sinon, unittest.mock, etc.
- Coverage: coverage.py, nyc/istanbul, JaCoCo, dotCover, etc.

## Scoring Model

- **42 checks total** across 7 dimensions (6 checks each).
- Each check: `PASS`, `PARTIAL`, or `FAIL`.
- Overall disposition:
  - `PASS`: no critical fails and ≥ 85% checks pass
  - `CONDITIONAL`: some gaps, remediation required
  - `FAIL`: critical reliability/evidence issues

---

## Dimension 1 — Falsification Power (6)

1. Tests would fail if core logic is inverted.
2. Assertions verify domain outcomes, not just execution success.
3. Negative/error paths are explicitly tested.
4. Boundary values are covered where rules change.
5. Assertions are specific enough to catch subtle regressions.
6. Equivalent implementation changes do not cause false failures.

## Dimension 2 — Determinism & Isolation (6)

7. Tests are order-independent.
8. No uncontrolled clock/random/network dependencies.
9. Shared mutable state is reset between tests.
10. External systems are isolated or explicitly provisioned.
11. No flaky timing assertions without deterministic synchronization.
12. Parallel execution does not change outcomes.

## Dimension 3 — Test Architecture (6)

13. Test pyramid balance is sensible (unit/integration/e2e).
14. Test helpers reduce duplication without hiding intent.
15. Fixtures/builders are explicit and minimal.
16. Setup complexity is proportional to behavior tested.
17. Naming reflects behavior and expected outcome.
18. Tests are organized by behavior, not implementation file alone.

## Dimension 4 — Behavioral Focus (6)

19. Tests target externally observable behavior.
20. Over-mocking internal collaborators is avoided.
21. Interaction assertions are used only when behaviorally relevant.
22. Tests avoid brittle assertions on private internals.
23. Domain language appears in test names and assertions.
24. Refactors that preserve behavior do not require mass test rewrites.

## Dimension 5 — Evidence Completeness (6)

25. Happy path is covered.
26. Failure path is covered.
27. Validation/constraint scenarios are covered.
28. Side effects (DB/event/cache/log) are asserted when relevant.
29. Regression tests exist for previously fixed defects.
30. Coverage metrics are reviewed as a floor, not a proxy for quality.

## Dimension 6 — Speed & Feedback (6)

31. Unit tests are fast enough for inner-loop development.
32. Slow tests are labeled/segregated appropriately.
33. CI feedback is timely and actionable.
34. Failures point clearly to behavior, not opaque harness errors.
35. Retries are not masking deterministic failures.
36. Local and CI execution produce consistent results.

## Dimension 7 — Suite Hygiene (6)

37. Duplicate/redundant tests are minimized.
38. Dead tests and obsolete fixtures are removed.
39. Snapshot/golden tests are reviewed for meaningful signal.
40. Flaky tests are tracked and fixed, not ignored.
41. Test data management avoids hidden coupling.
42. Review comments and remediation tasks are recorded with owners.

---

## Anti-Pattern Catalog

Flag and classify occurrences:

1. **Tautology Test** — asserts what setup already guarantees.
2. **The Mockery** — excessive mocks that mirror implementation.
3. **The Inspector** — asserting internal/private structure over behavior.
4. **Assertion-Light Test** — executes path with weak/no meaningful assert.
5. **Sleepy Test** — timing via arbitrary sleeps.
6. **Fixture Jungle** — overgrown setup obscuring behavior intent.
7. **Brittle Snapshot** — giant snapshots with low behavioral signal.
8. **Happy-Path Monopoly** — no negative or boundary tests.
9. **Order-Dependent Test** — passes/fails based on run sequence.
10. **Coverage Theater** — high coverage with low defect-detection power.

## Review Workflow

1. Select scope (changed tests + impacted modules).
2. Apply 42-check rubric.
3. Log anti-pattern findings with examples.
4. Assign severity and remediation actions.
5. Re-review after fixes.

## Output Format

```markdown
## Test Review Report

- Scope: <files/modules>
- Overall Disposition: PASS | CONDITIONAL | FAIL
- Score: <passed>/42

### Dimension Scores
- Falsification Power: <x>/6
- Determinism & Isolation: <x>/6
- Test Architecture: <x>/6
- Behavioral Focus: <x>/6
- Evidence Completeness: <x>/6
- Speed & Feedback: <x>/6
- Suite Hygiene: <x>/6

### Critical Findings
- <finding + evidence + impact>

### Anti-Patterns Detected
- <name>: <locations>

### Required Remediation
1. <action>
2. <action>
```
