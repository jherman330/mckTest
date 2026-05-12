# Testing Rules

> Standards for all test code in this project.

## Tests Are Mandatory

**Applies to:** Every work order that adds or modifies behavior

**Rule:** Every work order MUST include tests that prove the acceptance criteria.
Minimum: 1 test file with 3+ test cases per WO.

**Exception:** Tests may be waived only when the human explicitly instructs the agent
to skip them (e.g., documentation-only changes, trivial config). The waiver must be
stated in the work order or conversation — never inferred.

**Rationale:** Tests are proof of correctness, not decoration. Code without tests is
unverifiable.

## BDD-Style Naming

**Applies to:** All test files

**Rule:** Use GIVEN/WHEN/THEN naming in test descriptions. Adapt the convention
to your framework.

```typescript
// Jest / Vitest
describe("AlertsFilter", () => {
  describe("GIVEN alerts with mixed severities", () => {
    it("WHEN filtering by critical THEN shows only critical alerts", () => {});
  });
});
```

```python
# pytest
def test_alerts_filter_GIVEN_mixed_severities_WHEN_filter_critical_THEN_shows_only_critical():
    ...

# or with a class
class TestAlertsFilter:
    def test_GIVEN_mixed_severities_WHEN_filter_critical_THEN_shows_only_critical(self):
        ...
```

```go
// Go
func TestAlertsFilter_GIVEN_MixedSeverities_WHEN_FilterCritical_THEN_ShowsOnlyCritical(t *testing.T) {
    ...
}
```

## No Test Interdependence

**Applies to:** All tests

**Rule:** Each test must pass in isolation and in any order. No shared mutable state
between tests. Use setup/teardown, not test ordering.

## No Real External Services

**Applies to:** Unit and integration tests

**Rule:** Mock all external HTTP calls, database connections (in unit tests), and
third-party services. Use MSW, WireMock, Testcontainers, or equivalent.

## Deterministic Data

**Applies to:** All test data

**Rule:** Use hard-coded or factory-generated test data. Never use `Math.random()`,
`Date.now()`, or real-time data in tests.

## Tests Must Fail First

**Applies to:** New test development

**Rule:** When writing a new test, confirm it fails before writing the implementation.
This proves the test actually verifies the behavior.
