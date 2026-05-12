# Feature Blueprint: Testing Pyramid

**Feature:** Testing Pyramid
**Plugin:** `pdlc-quality-gates`
**Requirement:** `docs/pdlc/plugins/pdlc-quality-gates/requirements/engineering-standards/testing-pyramid.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

The Testing Pyramid provides a multi-layer testing strategy that ensures
each test level catches a distinct category of defects while maintaining
proper proportions. It addresses the problem of AI-generated test suites
that achieve high coverage metrics without genuine protective value.

The design has five layers:

1. **Unit Testing** — Red-Green-Refactor with AAA structure, 80% coverage
   floor, disciplined mocking at external boundaries only
   (REQ-TPYR-001, REQ-TPYR-002).
2. **Integration Testing** — Real infrastructure via Testcontainers,
   network simulation via WireMock/MSW, strict data isolation
   (REQ-TPYR-003).
3. **Contract Testing** — Consumer-driven Pact workflow with
   can-i-deploy gate for API compatibility verification
   (REQ-TPYR-004).
4. **Mutation Testing** — Risk-based kill thresholds validating that
   tests actually detect code changes (REQ-TPYR-005).
5. **Test Review** — 42-check rubric across 7 dimensions with a
   10-pattern anti-pattern catalog (REQ-TPYR-006, REQ-TPYR-007).

---

## Solution Design

### Unit Testing Layer

Implements REQ-TPYR-001, REQ-TPYR-002.

Unit tests form the pyramid's base. They are fast, isolated, and focused
on single behaviors.

#### Red-Green-Refactor Cycle

```mermaid
flowchart LR
    A["RED: Write failing test"] --> B["GREEN: Minimal passing code"]
    B --> C["REFACTOR: Improve without changing behavior"]
    C --> A
```

**Cycle discipline (AC-TPYR-001.1):**

| Step | Rule | Verification | Requirement |
|------|------|-------------|-------------|
| Red | Test must fail before implementation | Run test, confirm failure | AC-TPYR-001.1 |
| Green | Write minimal code to pass — no speculative generalization | Run test, confirm pass | AC-TPYR-001.1 |
| Refactor | Improve structure without changing behavior | Run test, confirm still passes | AC-TPYR-001.1 |

#### AAA Structure

Each test follows Arrange-Act-Assert (AC-TPYR-001.2):

```
Arrange: Set up the test context (inputs, dependencies, state)
Act:     Execute the single operation under test
Assert:  Verify the expected outcome
```

**Structural rules:**

- One Act section per test — if multiple Acts are needed, split into
  separate tests (AC-TPYR-001.3).
- Assert verifies observable behavior, not implementation internals.
- Arrange uses explicit construction, not shared mutable state.

#### Mocking Discipline

Implements AC-TPYR-001.4.

| Mock Target | Permitted | Rationale |
|-------------|-----------|-----------|
| Network calls (HTTP, gRPC) | Yes | External boundary |
| Filesystem operations | Yes | External boundary |
| Time/clock | Yes | External boundary |
| Database queries | Yes (unit) / No (integration) | External boundary for units |
| Internal collaborators (same module) | No | Couples test to implementation |
| The component under test | No | Defeats the purpose of testing |

Mocking internal collaborators is prohibited because it creates tests that
pass even when the internal structure changes in a way that breaks the
component's behavior. Only external boundaries — where the unit's
responsibility ends — are mocked.

#### Coverage Floor

Implements REQ-TPYR-002.

| Metric | Floor | Action on Breach | Requirement |
|--------|-------|-----------------|-------------|
| Line coverage | 80% | Report gap, identify uncovered paths | AC-TPYR-002.2 |
| Branch coverage | 80% | Report gap, identify uncovered branches | AC-TPYR-002.2 |

**Coverage enforcement (AC-TPYR-002.3):** When coverage falls below 80%
after implementation, the system writes additional tests targeting the
uncovered paths before marking the work order complete. Coverage is a
floor, not a target — the goal is behavior coverage, not metric gaming.

### Integration Testing Layer

Implements REQ-TPYR-003.

Integration tests validate behavior at real component boundaries. They
are slower than unit tests and sit in the middle of the pyramid.

#### Infrastructure Strategy

| Infrastructure Need | Tool | Rationale | Requirement |
|--------------------|------|-----------|-------------|
| Databases (Postgres, MySQL, Mongo) | Testcontainers | Real engine, disposable instance | AC-TPYR-003.1 |
| Message brokers (Kafka, RabbitMQ) | Testcontainers | Real broker, isolated topic/queue | AC-TPYR-003.1 |
| HTTP services | WireMock (JVM) / MSW (Node.js) | Realistic responses, network simulation | AC-TPYR-003.2 |
| Cache (Redis) | Testcontainers | Real cache, isolated keyspace | AC-TPYR-003.1 |

**Real over fake (AC-TPYR-003.1):** Integration tests use real
infrastructure, not in-memory substitutes. SQLite is not a substitute
for PostgreSQL. An in-memory map is not a substitute for Redis.
Testcontainers provides lightweight, disposable instances of real
infrastructure.

#### Data State Discipline

Implements AC-TPYR-003.3.

```mermaid
flowchart TD
    A[Test begins] --> B[Set up test data explicitly]
    B --> C[Execute operation under test]
    C --> D[Assert boundary outputs]
    D --> E[Clean up test data]
    E --> F[Test ends]
```

**Isolation rules:**

- Each test creates its own data; no test depends on data from another
  test.
- Shared mutable state between tests is prohibited.
- Cleanup runs even if the test fails (teardown in finally/afterEach).

#### Boundary Assertions

Implements AC-TPYR-003.4.

Integration tests assert on boundary outputs, not internal state:

| Boundary | Assert On | Do Not Assert On |
|----------|----------|-----------------|
| HTTP endpoint | Response status, body, headers | Internal service method calls |
| Database | Persisted records, query results | ORM internal state |
| Message queue | Published message content | Producer internal logic |
| Cache | Cached values after operation | Cache driver internals |

### Contract Testing Layer

Implements REQ-TPYR-004.

Contract tests verify API compatibility between services without
requiring them to run simultaneously.

#### Consumer-Driven Pact Workflow

```mermaid
sequenceDiagram
    participant C as Consumer
    participant B as Pact Broker
    participant P as Provider

    C->>C: Define consumer contract (request/response pairs)
    C->>B: Publish contract
    P->>B: Fetch consumer contracts
    P->>P: Verify contracts against implementation
    P->>B: Publish verification results
    Note over C,P: Before deployment
    C->>B: can-i-deploy check
    B->>C: Compatible / Incompatible
```

| Step | Activity | Requirement |
|------|---------|-------------|
| Define | Consumer specifies expected request/response pairs | AC-TPYR-004.1 |
| Publish | Consumer contract pushed to Pact broker | AC-TPYR-004.2 |
| Verify | Provider runs all consumer contracts against real implementation | AC-TPYR-004.3 |
| Gate | can-i-deploy checks all consumer compatibility before deploy | AC-TPYR-004.4 |
| Report | Verification failures identify specific mismatches and affected consumers | AC-TPYR-004.5 |

**Contract scope:** Contracts test the API contract (request shape,
response shape, status codes), not business logic. Business logic is
validated by unit and integration tests.

### Mutation Testing Layer

Implements REQ-TPYR-005.

Mutation testing validates test effectiveness by introducing small code
changes and checking whether tests detect them.

#### 5-Phase Workflow

```mermaid
flowchart TD
    A[Phase 1: Select target code] --> B[Phase 2: Generate mutations]
    B --> C[Phase 3: Run tests against each mutation]
    C --> D[Phase 4: Analyze surviving mutations]
    D --> E[Phase 5: Report results with recommendations]
```

| Phase | Activity | Requirement |
|-------|---------|-------------|
| Select | Identify target code based on risk tier | AC-TPYR-005.1 |
| Generate | Create mutations (value changes, condition flips, statement removal) | AC-TPYR-005.1 |
| Run | Execute test suite against each mutation | AC-TPYR-005.1 |
| Analyze | Classify mutations as killed or surviving | AC-TPYR-005.1 |
| Report | List survivors with location, mutation type, and test recommendation | AC-TPYR-005.3 |

#### Risk-Based Kill Thresholds

Implements AC-TPYR-005.2.

| Risk Tier | Examples | Kill Threshold | Requirement |
|-----------|---------|---------------|-------------|
| Critical | Auth, payment, data integrity | 90% | AC-TPYR-005.2 |
| Core Business | Domain logic, workflow engines | 80% | AC-TPYR-005.2 |
| Standard | CRUD operations, data transformations | 70% | AC-TPYR-005.2 |
| Utility | Helpers, formatters, adapters | 60% | AC-TPYR-005.2 |

**User-invoked (AC-TPYR-005.4):** Mutation testing is computationally
expensive. The system runs it only when the user explicitly requests it.

### Test Review

Implements REQ-TPYR-006, REQ-TPYR-007.

The test review provides holistic quality assessment of the test suite.

#### 42-Check Rubric

The 7 dimensions and their check counts:

| Dimension | Checks | Focus | Requirement |
|-----------|--------|-------|-------------|
| Structure | 6 | AAA, naming, single assertion, setup/teardown | AC-TPYR-006.1 |
| Isolation | 6 | No shared state, no order dependence, mock discipline | AC-TPYR-006.1 |
| Determinism | 6 | No random data, no time dependence, no network flakiness | AC-TPYR-006.1 |
| Coverage | 6 | Line/branch coverage, error paths, edge cases | AC-TPYR-006.1 |
| Assertions | 6 | Meaningful assertions, no assertion-free tests, behavior focus | AC-TPYR-006.1 |
| Maintainability | 6 | DRY fixtures, readable setup, change resilience | AC-TPYR-006.1 |
| Pyramid Balance | 6 | Unit > integration > e2e proportions, level appropriateness | AC-TPYR-006.1, REQ-TPYR-007 |

#### 10 Anti-Pattern Catalog

| # | Anti-Pattern | Risk | Requirement |
|---|-------------|------|-------------|
| 1 | Test interdependence | Cascade failures, non-deterministic results | AC-TPYR-006.3 |
| 2 | Non-deterministic data | Flaky tests, false negatives | AC-TPYR-006.3 |
| 3 | Missing failure path tests | Unhandled errors in production | AC-TPYR-006.3 |
| 4 | Assertion-free tests | Tests that prove nothing | AC-TPYR-006.3 |
| 5 | Implementation-coupled assertions | Brittle tests that break on refactoring | AC-TPYR-006.3 |
| 6 | Shared mutable fixtures | Hidden state coupling between tests | AC-TPYR-006.3 |
| 7 | Over-mocking | Tests that verify mock behavior, not real behavior | AC-TPYR-006.3 |
| 8 | Test logic duplication | Maintenance burden, divergent test copies | AC-TPYR-006.3 |
| 9 | Sleeping for async | Flaky timing, slow tests | AC-TPYR-006.3 |
| 10 | God test (too many assertions) | Hard to diagnose, tests multiple behaviors | AC-TPYR-006.3 |

---

## System Contracts

### Contract: Coverage Floor Enforcement

**Parties:** Unit test runner -> Work order completion gate
**Invariant:** Line and branch coverage shall not fall below 80% for
code under test.
**Violation behavior:** Coverage gap is reported; additional tests are
written to close the gap before work order completion.
**Requirements:** REQ-TPYR-002 (AC-002.2, AC-002.3)

### Contract: Data State Isolation

**Parties:** Integration test -> Test infrastructure
**Invariant:** Each integration test creates its own data and cleans up
after execution. No test depends on state created by another test.
**Violation behavior:** Tests with shared state dependencies are flagged
as anti-patterns during test review.
**Requirements:** REQ-TPYR-003 (AC-003.3)

### Contract: Can-I-Deploy Gate

**Parties:** Deployment pipeline -> Pact broker
**Invariant:** A service shall not deploy if any consumer contract
verification fails.
**Violation behavior:** Deployment is blocked; specific contract
mismatches are reported with affected consumers.
**Requirements:** REQ-TPYR-004 (AC-004.4, AC-004.5)

### Contract: Pyramid Proportionality

**Parties:** Test suite -> Test review rubric
**Invariant:** Unit tests shall outnumber integration tests, which shall
outnumber end-to-end tests.
**Violation behavior:** Inverted pyramids are flagged with
recommendations for extracting unit-testable logic.
**Requirements:** REQ-TPYR-007 (AC-007.1, AC-007.2)

---

## Architecture Decision Records

### ADR-TPYR-01: Five Separate Skills Over Unified Testing Skill

**Context:** Testing functionality could be implemented as one
comprehensive skill or split across specialized skills.

**Decision:** Split into four skills: `pdlc-testing` (unit and integration scopes),
`pdlc-contract-testing`, `pdlc-mutation-testing` (within ATDD), and `pdlc-test-review`.

**Rationale:** (1) Each skill addresses a distinct testing level with
its own methodology and tooling. (2) Loading all testing guidance for
a unit test task wastes context window. (3) Developers invoke testing
at specific levels — "write unit tests" vs "run mutation testing" —
making skill-per-level a natural mapping.

**Trade-off:** Cross-cutting concerns like pyramid balance span multiple
skills. The `pdlc-test-review` skill handles this by evaluating the suite
holistically.

**Grounding:** REQ-TPYR-001, REQ-TPYR-003, REQ-TPYR-004, REQ-TPYR-005, REQ-TPYR-006

### ADR-TPYR-02: 80% Coverage Floor Over Higher/Lower Thresholds

**Context:** The coverage floor could be set at various levels: 60%
(minimal), 80% (moderate), or 95% (aggressive).

**Decision:** Set the coverage floor at 80% for both line and branch
coverage.

**Rationale:** (1) 80% catches the majority of untested paths without
incentivizing coverage-gaming behavior that occurs at higher thresholds.
(2) Below 80%, significant code paths are untested; above 90%,
diminishing returns drive trivial test padding. (3) The coverage floor
is complemented by mutation testing, which validates test effectiveness
beyond simple coverage.

**Trade-off:** Some code paths below the 80% line may be genuinely
untestable (generated code, framework boilerplate). These are acceptable
as long as the overall percentage meets the floor.

**Grounding:** REQ-TPYR-002

### ADR-TPYR-03: Risk-Tiered Kill Thresholds Over Uniform Threshold

**Context:** Mutation testing kill thresholds could be uniform (e.g.,
80% everywhere) or tiered by code criticality.

**Decision:** Apply risk-based tiers: 90% critical, 80% core, 70%
standard, 60% utility.

**Rationale:** (1) Not all code carries equal risk — authentication
bypass is more dangerous than a formatter bug. (2) Uniform high
thresholds on utility code waste effort. (3) Uniform low thresholds
on critical code miss dangerous surviving mutations. (4) Risk tiering
focuses mutation testing effort where it matters most.

**Trade-off:** Determining which tier a module belongs to is a judgment
call. The system uses the module's domain (auth, payment, etc.) and
usage frequency as classification heuristics.

**Grounding:** REQ-TPYR-005 (AC-005.2)

### ADR-TPYR-04: Testcontainers Over In-Memory Fakes

**Context:** Integration tests could use in-memory fakes (SQLite for
Postgres, in-memory maps for Redis) or real infrastructure via
Testcontainers.

**Decision:** Use Testcontainers for all infrastructure dependencies.

**Rationale:** (1) In-memory fakes have different behavior than real
infrastructure — SQLite does not enforce Postgres constraints, in-memory
maps do not have Redis eviction policies. (2) Integration tests exist
specifically to validate boundary behavior with real components. (3)
Testcontainers provide lightweight, disposable instances that start in
seconds and clean up automatically.

**Trade-off:** Testcontainers require Docker, which adds a setup
requirement. This is acceptable for integration tests, which are not
meant to run in constrained environments.

**Grounding:** REQ-TPYR-003 (AC-003.1)

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-TPYR-001 | Unit Testing Layer (RGR, AAA, Mocking) | Full — all ACs addressed |
| REQ-TPYR-002 | Unit Testing Layer (Coverage Floor) | Full — all ACs addressed |
| REQ-TPYR-003 | Integration Testing Layer | Full — all ACs addressed |
| REQ-TPYR-004 | Contract Testing Layer | Full — all ACs addressed |
| REQ-TPYR-005 | Mutation Testing Layer | Full — all ACs addressed |
| REQ-TPYR-006 | Test Review (Rubric, Anti-Patterns) | Full — all ACs addressed |
| REQ-TPYR-007 | Test Review (Pyramid Balance) | Full — all ACs addressed |
