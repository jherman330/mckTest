---
name: pdlc-mutation-testing
description: Run risk-based mutation testing to measure test suite effectiveness and close assertion gaps before release decisions.
disable-model-invocation: true
user-invocable: true
---

# Mutation Testing Skill

Use mutation testing to verify test quality, not just coverage quantity.

## Invocation Policy

This skill is **user-invoked only** (`disable-model-invocation: true`).
It can be compute-intensive and should run intentionally.

## Supported Tooling (Framework-Agnostic)

<!-- CUSTOMIZE: choose the one already used by your stack. -->
- **Stryker** (JS/TS/.NET)
- **mutmut** (Python)
- **PIT** (JVM)

Do not add new mutation tooling unless explicitly requested.

## Risk-Based Kill Rate Thresholds

Apply thresholds by code criticality:

- **Business-critical logic:** ≥ 90%
- **Core domain/services:** ≥ 80%
- **Infrastructure/adapters:** ≥ 70%
- **Utility/helpers:** ≥ 60%

If a module spans multiple risk levels, use the stricter threshold.

## 5-Phase Workflow

### Phase 1: Scope

1. Select target modules (changed code first, then high-risk hot spots).
2. Exclude generated code, trivial DTOs, and third-party wrappers.
3. Confirm baseline tests pass before mutation run.

### Phase 2: Baseline

1. Run mutation tool for scoped targets.
2. Capture raw metrics:
   - Mutation score (killed/total)
   - Survived mutants by file/type
   - Timeout/no-coverage mutants

### Phase 3: Survivor Analysis

Classify survivors:

- Missing assertion
- Missing scenario/branch coverage
- Equivalent mutant (no semantic behavior change)
- Flaky/timing-related weakness

Prioritize by risk and defect impact.

### Phase 4: Kill

1. Add or tighten tests to kill non-equivalent survivors.
2. Improve assertions (outcome-focused, not structural).
3. Refactor for testability only when justified.
4. Re-run mutation analysis on affected scope.

### Phase 5: Threshold Gate

1. Compare module scores against risk thresholds.
2. Fail gate when below threshold.
3. Record justified equivalent mutants explicitly.
4. Publish report artifact in CI.

## CI Integration Example

```yaml
# <!-- CUSTOMIZE: example pipeline step -->
steps:
  - run: <install-dependencies>
  - run: <run-unit-tests>
  - run: <run-mutation-tests-on-changed-or-risk-modules>
  - run: <enforce-threshold-gates>
  - run: <publish-mutation-report-artifact>
```

Recommended strategy:
- PR: run scoped mutation analysis on changed modules.
- Nightly/main: run broader mutation suite.

## Equivalent Mutant Handling

Equivalent mutants MAY be excluded only with documented justification:

- Mutant ID/location
- Why behavior is semantically identical
- Reviewer approval reference

Never hide survivors by widening exclusions without justification.

## Anti-Patterns

- Treating mutation score as vanity metric
- Running mutation tests before baseline unit tests pass
- Ignoring timeout mutants without root-cause analysis
- Blanket suppression rules to force a pass

## Output Format

Report:

1. Scope and tool used (Stryker/mutmut/PIT)
2. Baseline mutation score
3. Top survivors and root causes
4. Test improvements made
5. Final score vs threshold per risk category
6. Gate verdict: PASS / CONDITIONAL / FAIL
