# Engineering Standards

## Overview

Engineering Standards defines the quality dimensions and review frameworks
that ensure codebases meet professional engineering standards beyond
functional correctness. AI-generated code often achieves "it works" while
accumulating structural debt in architecture, testing, documentation, and
operational readiness. This feature area provides structured review rubrics,
testing methodology, behavioral specification patterns, safety enforcement
hooks, and project convention governance that together establish a
comprehensive engineering quality bar.

These standards operate at two levels: proactive enforcement during
development (safety hooks, project conventions, testing methodology) and
retrospective assessment after implementation (architectural review,
behavioral specification review). Together they create a quality discipline
where standards are both built into the workflow and verified after the fact.

## Terminology

- **Quality Gate**: A category of related checks within a review rubric,
  each addressing a specific engineering quality dimension.
- **Level Disposition**: A maturity classification (Level 2 Click-Through,
  Level 3 Starter Kit, Level 4 Solution Accelerator) assigned after
  architectural review.
- **Testing Pyramid**: A multi-layer testing strategy with unit tests at the
  base, integration tests in the middle, and contract/end-to-end tests at
  the top, each layer catching different defect categories.
- **Safety Hook**: A pre-commit or pre-save automation that enforces
  specific safety constraints before code is committed or persisted.
- **BDD Scenario**: A behavioral specification written in Given/When/Then
  format that defines expected system behavior from the user's perspective.

## Feature Composition

This feature area comprises five child features:

| Feature | Description |
|---------|-------------|
| [Architectural Review](engineering-standards/architectural-review.md) | 58-check quality rubric across 6 gates plus MinimumCD baseline audit with level disposition |
| [Behavioral Specification](engineering-standards/behavioral-specification.md) | BDD scenario expansion and review with Example Mapping and multi-dimensional quality rubrics |
| [Project Standards](engineering-standards/project-standards.md) | Coding conventions, naming rules, and structural consistency enforcement across the codebase |
| [Safety Hooks](engineering-standards/safety-hooks.md) | Pre-commit and pre-save hooks that enforce safety constraints before code reaches the repository |
| [Testing Pyramid](engineering-standards/testing-pyramid.md) | Multi-layer testing strategy spanning unit, integration, contract, and mutation testing with review rubrics |

## Requirements

---

### REQ-ESTD-001: Layered Quality Enforcement

**User Story:** As a development team lead, I want engineering standards
enforced both during development and through post-implementation review,
so that quality issues are caught early by hooks and conventions, and
comprehensively by structured reviews.

**Acceptance Criteria:**

- **AC-ESTD-001.1:** When code is committed, safety hooks shall enforce
  applicable constraints before the commit is accepted.
- **AC-ESTD-001.2:** When a review is requested, the architectural review
  rubric shall evaluate all 6 quality gates independently, producing
  findings for every gate regardless of failures in other gates.
- **AC-ESTD-001.3:** When tests are written, they shall follow the testing
  pyramid methodology appropriate to the behavior being validated, with
  unit tests preferred over higher-level tests when sufficient.
- **AC-ESTD-001.4:** When behavioral specifications are authored, they
  shall follow structured BDD patterns that define expected behavior
  from the user's perspective, not implementation internals.

---

### REQ-ESTD-002: Evidence-Based Quality Assessment

**User Story:** As a developer, I want every quality finding to cite
specific evidence from the codebase, so that I can act on concrete issues
rather than generic recommendations.

**Acceptance Criteria:**

- **AC-ESTD-002.1:** When a review check fails, the system shall cite
  specific file paths, code snippets, or configuration values as evidence.
- **AC-ESTD-002.2:** When a test review identifies anti-patterns, the
  system shall provide a concrete remediation recommendation with a
  refactored alternative.
- **AC-ESTD-002.3:** When the architectural review produces a level
  disposition, it shall list the specific criteria met and not met for
  that level.

---

## Feature Behavior & Rules

**Standards Are Composable.** Each child feature operates independently.
A project may use the testing pyramid without architectural review, or
safety hooks without behavioral specification. However, the architectural
review rubric evaluates testing practices, so projects using both get
cross-validated assessments.

**Review Is Observation, Not Mutation.** Architectural review and test
review are read-only operations. They observe and report but do not modify
code. Remediation is a separate action initiated by the user after
reviewing findings.

**Hooks Enforce, Reviews Assess.** Safety hooks prevent specific violations
at commit time (proactive). Reviews evaluate broader quality dimensions
across the full codebase (retrospective). These are complementary, not
redundant — hooks catch known patterns in real time; reviews catch
structural and architectural concerns that require holistic analysis.
