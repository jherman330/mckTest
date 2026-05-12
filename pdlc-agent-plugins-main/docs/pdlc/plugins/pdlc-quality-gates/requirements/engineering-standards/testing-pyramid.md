# Testing Pyramid

## Overview

AI coding agents generate tests that superficially increase coverage but
fail to validate real behavior. Common failure modes include: tests that
pass by accident because they mirror implementation rather than specifying
behavior, mocking strategies that hide integration defects, missing contract
tests that allow services to drift apart silently, and test suites where
mutating production code produces no test failures. Without a structured
testing strategy, the test suite becomes a false confidence signal rather
than a genuine safety net.

The Testing Pyramid provides a multi-layer testing strategy spanning unit
tests, integration tests, contract tests, and mutation testing, each with
explicit methodology, tooling guidance, and quality thresholds. Unit tests
follow Red-Green-Refactor with Arrange-Act-Assert structure and an 80%
coverage floor. Integration tests use real infrastructure (Testcontainers)
and network simulators (WireMock/MSW) with strict data state discipline.
Contract tests follow a consumer-driven Pact workflow with a can-i-deploy
gate. Mutation testing validates test suite effectiveness with risk-based
kill thresholds. The Test Review skill provides a 42-check rubric across
7 dimensions to catch test anti-patterns.

Together these layers create a testing strategy where each level catches
different categories of defects, and the mutation testing layer validates
that the other layers are actually doing their job.

## Terminology

- **Red-Green-Refactor**: The TDD cycle — write a failing test (Red),
  make it pass with minimal code (Green), improve the code without changing
  behavior (Refactor).
- **Arrange-Act-Assert (AAA)**: A test structure pattern where setup
  (Arrange), execution (Act), and verification (Assert) are clearly
  separated.
- **Coverage Floor**: The minimum line/branch coverage percentage that
  must be maintained; coverage below this level is a gate failure.
- **Testcontainers**: A library that provides lightweight, disposable
  containers for integration testing with real databases, message brokers,
  and other infrastructure.
- **Consumer-Driven Contracts**: A contract testing approach where the
  consumer defines the expected API behavior, and the provider verifies
  compliance.
- **Can-I-Deploy Gate**: A Pact verification step that checks whether a
  service version is compatible with all its consumers before deployment.
- **Kill Threshold**: The minimum percentage of mutations that must be
  detected (killed) by the test suite for a given risk tier.
- **Mutation Testing**: A technique that introduces small code changes
  (mutations) to verify that tests detect them; surviving mutations
  indicate weak tests.
- **Test Anti-Pattern**: A recognized bad practice in test authoring that
  reduces test value or reliability.

## Requirements

---

### REQ-TPYR-001: Unit Testing Methodology

**User Story:** As a developer, I want the agent to write unit tests
following Red-Green-Refactor with AAA structure, so that tests are
behavior-focused, well-structured, and written before the implementation
they validate.

**Acceptance Criteria:**

- **AC-TPYR-001.1:** When writing unit tests, the system shall follow the
  Red-Green-Refactor cycle: write a failing test first, implement minimal
  passing code, then refactor.
- **AC-TPYR-001.2:** When structuring unit tests, the system shall use the
  Arrange-Act-Assert pattern with clear separation between setup, execution,
  and verification.
- **AC-TPYR-001.3:** When a unit test is written, it shall test a single
  behavior or code path, not multiple unrelated assertions.
- **AC-TPYR-001.4:** When mocking dependencies in unit tests, the system
  shall mock only external boundaries (network, filesystem, time), not
  internal collaborators within the same module.

---

### REQ-TPYR-002: Coverage Floor

**User Story:** As a developer, I want unit test coverage to meet a minimum
threshold, so that untested code paths are identified and addressed before
they become production defects.

**Acceptance Criteria:**

- **AC-TPYR-002.1:** When running unit tests, the system shall measure line
  and branch coverage for the code under test.
- **AC-TPYR-002.2:** When coverage falls below 80%, the system shall report
  the coverage gap and identify uncovered code paths.
- **AC-TPYR-002.3:** When coverage is below the floor after implementation,
  the system shall write additional tests to close the gap before marking
  the work order complete.

---

### REQ-TPYR-003: Integration Testing

**User Story:** As a developer, I want the agent to write integration tests
that use real infrastructure components, so that boundary interactions are
validated with production-like fidelity rather than hidden behind mocks.

**Acceptance Criteria:**

- **AC-TPYR-003.1:** When writing integration tests that require databases,
  the system shall use Testcontainers to provision real database instances
  rather than in-memory substitutes.
- **AC-TPYR-003.2:** When writing integration tests that require external
  HTTP services, the system shall use WireMock (JVM) or MSW (Node.js) to
  simulate network responses with realistic payloads.
- **AC-TPYR-003.3:** When writing integration tests, the system shall
  manage test data state explicitly — each test shall set up its own data
  and clean up after execution.
- **AC-TPYR-003.4:** When writing integration tests, the system shall
  assert on boundary outputs (HTTP responses, database state, message
  payloads), not internal implementation details.

---

### REQ-TPYR-004: Contract Testing

**User Story:** As a developer, I want the agent to implement consumer-driven
contract tests using Pact, so that API compatibility between services is
verified without requiring a full end-to-end environment.

**Acceptance Criteria:**

- **AC-TPYR-004.1:** When a service consumes an API, the system shall define
  a Pact consumer contract specifying the expected request/response pairs.
- **AC-TPYR-004.2:** When a consumer contract is defined, the system shall
  publish it to the Pact broker for provider verification.
- **AC-TPYR-004.3:** When a provider implementation changes, the system
  shall verify all registered consumer contracts against the new
  implementation.
- **AC-TPYR-004.4:** When deploying a service, the system shall run the
  can-i-deploy gate to verify compatibility with all consumers before
  proceeding.
- **AC-TPYR-004.5:** When a contract verification fails, the system shall
  report the specific expectation mismatch and the affected consumer.

---

### REQ-TPYR-005: Mutation Testing

**User Story:** As a developer, I want the agent to run mutation testing to
validate that my test suite actually detects code changes, so that I know
my tests are genuinely protective rather than superficially passing.

**Acceptance Criteria:**

- **AC-TPYR-005.1:** When performing mutation testing, the system shall
  follow a 5-phase workflow: select target code, generate mutations, run
  tests against mutations, analyze survivors, and report results.
- **AC-TPYR-005.2:** When evaluating mutation kill rates, the system shall
  apply risk-based thresholds: 90% for critical paths, 80% for core
  business logic, 70% for standard modules, and 60% for utilities.
- **AC-TPYR-005.3:** When mutations survive, the system shall report each
  survivor with its location, the mutation applied, and a recommendation
  for a test that would kill it.
- **AC-TPYR-005.4:** Mutation testing shall be user-invoked only; the
  system shall not run it automatically without the user's request.

---

### REQ-TPYR-006: Test Review

**User Story:** As a developer, I want a structured review of my test suite
quality, so that test anti-patterns and weaknesses are identified before
they undermine the safety net.

**Acceptance Criteria:**

- **AC-TPYR-006.1:** When reviewing tests, the system shall evaluate them
  against a 42-check rubric organized into 7 dimensions.
- **AC-TPYR-006.2:** When a rubric check fails, the system shall report the
  dimension, the specific check, and a concrete remediation recommendation.
- **AC-TPYR-006.3:** When reviewing tests, the system shall check for 10
  cataloged anti-patterns including: test interdependence, non-deterministic
  data, missing failure path tests, assertion-free tests, and
  implementation-coupled assertions.
- **AC-TPYR-006.4:** When anti-patterns are detected, the system shall
  explain the risk each anti-pattern introduces and suggest a refactored
  alternative.

---

### REQ-TPYR-007: Pyramid Balance

**User Story:** As a developer, I want the test suite to maintain proper
pyramid proportions, so that fast unit tests form the base while slower
integration and contract tests are used judiciously at boundaries.

**Acceptance Criteria:**

- **AC-TPYR-007.1:** When reviewing test suite composition, the system
  shall assess whether unit tests outnumber integration tests, and
  integration tests outnumber end-to-end tests.
- **AC-TPYR-007.2:** When the test pyramid is inverted (more integration
  tests than unit tests), the system shall flag the imbalance and recommend
  extracting unit-testable logic from integration test paths.
- **AC-TPYR-007.3:** When writing new tests, the system shall default to
  the lowest pyramid level that can validate the behavior, escalating to
  higher levels only when lower levels are insufficient.

---

## Feature Behavior & Rules

**Pyramid Order of Preference.** When deciding what type of test to write,
the system shall prefer unit tests over integration tests, integration tests
over contract tests, and contract tests over end-to-end tests. Higher pyramid
levels are used only when the behavior under test cannot be validated at a
lower level (e.g., database query correctness requires integration tests,
not unit tests).

**Mocking Discipline.** Unit tests mock external boundaries; integration
tests use real infrastructure. The system shall never mock the component
under test. Mocking internal collaborators within the same module is
prohibited in unit tests (REQ-TPYR-001.4) because it couples tests to
implementation structure.

**Data State Isolation.** Every integration test (REQ-TPYR-003.3) owns its
data lifecycle. Tests shall not depend on data created by other tests, shall
not share mutable state, and shall clean up after execution. This prevents
test interdependence, which is the most common cause of non-deterministic
test suites.

**Risk-Based Thresholds.** Mutation testing thresholds (REQ-TPYR-005.2) are
risk-tiered, not uniform. Critical paths (authentication, payment, data
integrity) require 90% kill rates. Utility code requires only 60%. This
focuses mutation testing effort where it matters most.

**User-Invoked Verification.** Mutation testing (REQ-TPYR-005.4) is
user-invoked because it is computationally expensive and not needed for
every change. The system shall not run mutation testing proactively.

**Test Review Is Holistic.** The 42-check rubric (REQ-TPYR-006) evaluates
the test suite as a whole, not just individual tests. Suite-level concerns
like pyramid balance (REQ-TPYR-007), coverage distribution, and
cross-test data dependencies require set-level analysis.
