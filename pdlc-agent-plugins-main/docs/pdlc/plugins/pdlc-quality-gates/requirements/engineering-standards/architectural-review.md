# Architectural Review

## Overview

Codebases built by AI agents often achieve functional correctness while
neglecting architectural quality. Without structured review, projects
accumulate technical debt in areas that are invisible to automated tests:
missing documentation, inconsistent developer experience, inadequate
deployment configuration, poor extensibility, and deviation from continuous
delivery best practices. These issues compound over time, making the
codebase progressively harder to maintain, deploy, and extend.

Architectural Review provides a comprehensive quality assessment through
the Principal Engineer Review skill. The review evaluates the codebase
against 58 checks organized across 6 quality gates: Developer Experience,
Documentation, Code & Architecture, Testing, Deployment & Operations, and
Extensibility. Additionally, a 14-gate MinimumCD baseline audit verifies
adherence to continuous delivery fundamentals. The review produces a level
disposition that classifies the project's maturity: Level 2
(Click-Through), Level 3 (Starter Kit), or Level 4 (Solution Accelerator).

This feature ensures that codebases meet a professional engineering
standard beyond "it works" — covering the full spectrum of concerns that
a principal engineer would evaluate in a real code review.

## Terminology

- **Principal Engineer Review**: A structured quality assessment modeled
  after the review a senior technical leader would perform, covering
  architecture, operations, documentation, and developer experience.
- **Quality Gate**: A category of related checks within the review rubric.
  All checks within a gate address a specific quality dimension.
- **MinimumCD**: Minimum Continuous Delivery — a baseline set of practices
  that any software project should follow, regardless of maturity level.
- **Level Disposition**: A maturity classification assigned to the project
  after review, indicating its readiness for different use cases.
- **Click-Through (Level 2)**: A project that demonstrates a concept with
  working code but lacks production-readiness in operations, docs, or DX.
- **Starter Kit (Level 3)**: A project that provides a solid foundation
  with good documentation, testing, and developer experience, suitable
  for teams to adopt and extend.
- **Solution Accelerator (Level 4)**: A project that meets enterprise
  production standards with comprehensive operations, security, and
  extensibility.

## Requirements

---

### REQ-AREV-001: 58-Check Quality Rubric

**User Story:** As a developer, I want the agent to evaluate my codebase
against a comprehensive quality rubric, so that I get a thorough assessment
covering all dimensions of engineering quality, not just code correctness.

**Acceptance Criteria:**

- **AC-AREV-001.1:** When performing a review, the system shall evaluate
  the codebase against 58 checks organized into 6 quality gates.
- **AC-AREV-001.2:** When evaluating each check, the system shall produce
  a pass/fail/partial result with evidence from the codebase.
- **AC-AREV-001.3:** When a check fails, the system shall provide a
  concrete recommendation for remediation.
- **AC-AREV-001.4:** When the review completes, the system shall produce
  a summary showing pass/fail counts per gate and an overall assessment.

---

### REQ-AREV-002: Developer Experience Gate

**User Story:** As a developer, I want the review to evaluate developer
experience quality, so that the project is easy to set up, run, and
contribute to.

**Acceptance Criteria:**

- **AC-AREV-002.1:** The Developer Experience gate shall include 10 checks
  covering: README quickstart, dependency installation, local development
  setup, environment configuration, error message quality, CLI help text,
  onboarding time, contribution guide, IDE configuration, and debugging
  documentation.
- **AC-AREV-002.2:** When a DX check fails, the system shall explain the
  impact on developer productivity and suggest a fix.

---

### REQ-AREV-003: Documentation Gate

**User Story:** As a developer, I want the review to evaluate documentation
quality, so that the project is understandable to new contributors and
future maintainers.

**Acceptance Criteria:**

- **AC-AREV-003.1:** The Documentation gate shall include 8 checks
  covering: API documentation, architecture decision records, changelog,
  inline code comments for complex logic, configuration documentation,
  deployment guide, troubleshooting guide, and glossary/terminology.
- **AC-AREV-003.2:** When a documentation check fails, the system shall
  identify the specific gap and suggest what content should be added.

---

### REQ-AREV-004: Code & Architecture Gate

**User Story:** As a developer, I want the review to evaluate code
structure and architectural decisions, so that the codebase follows
sound engineering principles and is maintainable long-term.

**Acceptance Criteria:**

- **AC-AREV-004.1:** The Code & Architecture gate shall include 14 checks
  covering: separation of concerns, dependency management, error handling
  strategy, API design consistency, configuration management, security
  practices, performance considerations, code duplication, naming
  conventions, type safety, module boundaries, abstraction levels,
  dependency injection, and tech debt documentation.
- **AC-AREV-004.2:** When an architecture check fails, the system shall
  explain the structural risk and provide a refactoring strategy.

---

### REQ-AREV-005: Testing Gate

**User Story:** As a developer, I want the review to evaluate testing
practices, so that the test suite provides genuine protection against
regressions.

**Acceptance Criteria:**

- **AC-AREV-005.1:** The Testing gate shall include 10 checks covering:
  test coverage, test pyramid balance, test determinism, test isolation,
  test naming, assertion quality, fixture management, edge case coverage,
  error path testing, and CI test execution.
- **AC-AREV-005.2:** When a testing check fails, the system shall
  identify the specific weakness and suggest how to strengthen the test
  suite.

---

### REQ-AREV-006: Deployment & Operations Gate

**User Story:** As a developer, I want the review to evaluate deployment
and operational readiness, so that the project can be deployed, monitored,
and maintained in a production environment.

**Acceptance Criteria:**

- **AC-AREV-006.1:** The Deployment & Operations gate shall include 10
  checks covering: CI/CD pipeline, infrastructure as code, health checks,
  logging strategy, monitoring and alerting, backup and recovery,
  secret management, environment parity, rollback capability, and
  incident response documentation.
- **AC-AREV-006.2:** When an operations check fails, the system shall
  explain the production risk and suggest an implementation approach.

---

### REQ-AREV-007: Extensibility Gate

**User Story:** As a developer, I want the review to evaluate how easily
the project can be extended, so that future features and integrations
can be added without major refactoring.

**Acceptance Criteria:**

- **AC-AREV-007.1:** The Extensibility gate shall include 6 checks
  covering: plugin/extension points, configuration-driven behavior,
  feature flags, API versioning, backward compatibility, and
  modular architecture.
- **AC-AREV-007.2:** When an extensibility check fails, the system shall
  explain the limitation and suggest a design pattern to improve it.

---

### REQ-AREV-008: MinimumCD Baseline Audit

**User Story:** As a developer, I want the review to verify adherence to
MinimumCD practices, so that the project meets a universally recognized
baseline for continuous delivery.

**Acceptance Criteria:**

- **AC-AREV-008.1:** When performing a review, the system shall audit the
  project against 14 MinimumCD gates in addition to the 58-check rubric.
- **AC-AREV-008.2:** When a MinimumCD gate fails, the system shall
  explain the continuous delivery principle violated and the risk of
  non-compliance.
- **AC-AREV-008.3:** When the MinimumCD audit completes, the system shall
  report the count of passing and failing gates with an overall CD
  readiness assessment.

---

### REQ-AREV-009: Level Disposition

**User Story:** As a developer, I want the review to classify my project's
maturity level, so that I know where it stands and what it takes to
reach the next level.

**Acceptance Criteria:**

- **AC-AREV-009.1:** When the review completes, the system shall assign
  the project a level disposition: Level 2 (Click-Through), Level 3
  (Starter Kit), or Level 4 (Solution Accelerator).
- **AC-AREV-009.2:** When assigning a level, the system shall state the
  criteria that were met and the criteria that were not met.
- **AC-AREV-009.3:** When a project does not reach Level 4, the system
  shall produce a prioritized list of improvements needed to reach the
  next level.

---

## Feature Behavior & Rules

**Review Is Read-Only.** The architectural review observes and reports. It
shall not modify code, configuration, or documentation during the review.
Remediation is a separate action initiated by the user after reviewing the
findings.

**Gates Are Independent.** Each quality gate is evaluated independently.
Failure in one gate does not skip evaluation of other gates. The full 58
checks run regardless of early failures, providing a complete picture.

**Evidence-Based Findings.** Every check result (REQ-AREV-001.2) must cite
specific evidence from the codebase — file paths, code snippets, or
configuration values. Generic findings like "documentation could be better"
are not acceptable.

**MinimumCD Complements the Rubric.** The 14-gate MinimumCD audit
(REQ-AREV-008) is separate from the 58-check rubric. A project can pass
all 58 checks but fail MinimumCD gates (e.g., no trunk-based development).
Both assessments contribute to the level disposition but are reported
independently.

**Level Thresholds Are Cumulative.** Each level includes all requirements
of the previous level. Level 3 includes all Level 2 requirements plus
additional quality criteria. Level 4 includes all Level 3 requirements
plus enterprise-readiness criteria. A project cannot achieve Level 4
without first satisfying all Level 2 and Level 3 criteria.
