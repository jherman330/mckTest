# Feature Blueprint: Architectural Review

**Feature:** Architectural Review
**Plugin:** `pdlc-quality-gates`
**Requirement:** `docs/pdlc/plugins/pdlc-quality-gates/requirements/engineering-standards/architectural-review.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

Architectural Review provides a comprehensive codebase quality assessment
modeled after the review a principal engineer would perform. It goes beyond
code correctness to evaluate developer experience, documentation,
architecture, testing, operations, and extensibility — six dimensions that
determine whether a codebase is production-ready or merely functional.

The design has three components:

1. **58-Check Quality Rubric** — Six quality gates with evidence-based
   pass/fail evaluation covering Developer Experience (10), Documentation
   (8), Code & Architecture (14), Testing (10), Deployment & Operations
   (10), and Extensibility (6) (REQ-AREV-001 through REQ-AREV-007).
2. **MinimumCD Baseline Audit** — A separate 14-gate audit verifying
   continuous delivery fundamentals (REQ-AREV-008).
3. **Level Disposition** — A maturity classification (Level 2-4) with
   gap analysis and prioritized improvement roadmap (REQ-AREV-009).

---

## Solution Design

### 58-Check Quality Rubric

Implements REQ-AREV-001 through REQ-AREV-007.

The rubric is organized into 6 independent gates. Each gate evaluates a
quality dimension with evidence-based checks.

#### Gate Architecture

```mermaid
flowchart TD
    A[Start Review] --> B[Gate 1: Developer Experience]
    A --> C[Gate 2: Documentation]
    A --> D[Gate 3: Code & Architecture]
    A --> E[Gate 4: Testing]
    A --> F[Gate 5: Deployment & Operations]
    A --> G[Gate 6: Extensibility]
    B --> H[Aggregate Results]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[Level Disposition]
```

Gates run independently (no gate depends on another's results). All 58
checks execute regardless of failures in other gates, providing a
complete quality picture (REQ-AREV-001.4).

#### Gate 1: Developer Experience (10 checks)

Implements REQ-AREV-002.

| # | Check | Evidence Source | Pass Criteria |
|---|-------|---------------|---------------|
| 1 | README quickstart | `README.md` | Functional quickstart with <5 steps to run |
| 2 | Dependency installation | Package manager config | Single command installs all dependencies |
| 3 | Local development setup | Dev scripts, docker-compose | `npm run dev` or equivalent works |
| 4 | Environment configuration | `.env.example`, config docs | All required env vars documented |
| 5 | Error message quality | Source code error handling | Errors include context and remediation |
| 6 | CLI help text | Command implementations | `--help` produces useful output |
| 7 | Onboarding time | README, setup scripts | New developer can run project in <15 min |
| 8 | Contribution guide | `CONTRIBUTING.md` | PR process, style guide, test requirements |
| 9 | IDE configuration | `.vscode/`, `.cursor/` | Editor settings committed and documented |
| 10 | Debugging documentation | Docs or README | Common debugging scenarios documented |

#### Gate 2: Documentation (8 checks)

Implements REQ-AREV-003.

| # | Check | Evidence Source | Pass Criteria |
|---|-------|---------------|---------------|
| 1 | API documentation | Inline docs, OpenAPI specs | Public APIs have parameter/return docs |
| 2 | Architecture decision records | `docs/`, ADR files | Key decisions recorded with rationale |
| 3 | Changelog | `CHANGELOG.md` or releases | Version history with meaningful entries |
| 4 | Complex logic comments | Source code | Non-obvious algorithms have explanatory comments |
| 5 | Configuration documentation | Config files, docs | All config options documented with defaults |
| 6 | Deployment guide | Docs | Step-by-step deployment instructions |
| 7 | Troubleshooting guide | Docs | Common issues with resolution steps |
| 8 | Glossary/terminology | Docs | Domain terms defined consistently |

#### Gate 3: Code & Architecture (14 checks)

Implements REQ-AREV-004.

| # | Check | Evidence Source | Pass Criteria |
|---|-------|---------------|---------------|
| 1 | Separation of concerns | Module structure | Clear boundaries between layers |
| 2 | Dependency management | Lock files, import graph | No circular dependencies, pinned versions |
| 3 | Error handling strategy | Source code | Consistent error handling pattern throughout |
| 4 | API design consistency | Endpoints, interfaces | Uniform naming, response formats, error codes |
| 5 | Configuration management | Config loading code | Centralized config, env-based overrides |
| 6 | Security practices | Auth, input handling | Input validation, auth checks, no hardcoded secrets |
| 7 | Performance considerations | Hot paths, queries | N+1 queries addressed, pagination, caching |
| 8 | Code duplication | Source analysis | No significant duplicated logic blocks |
| 9 | Naming conventions | Source code | Consistent, descriptive naming throughout |
| 10 | Type safety | Type annotations, generics | Strong typing with minimal `any` usage |
| 11 | Module boundaries | Import graph | Clean interfaces between modules |
| 12 | Abstraction levels | Function/class design | Consistent abstraction within each layer |
| 13 | Dependency injection | Constructor/factory patterns | Dependencies injected, not hardcoded |
| 14 | Tech debt documentation | TODOs, issue tracker | Known debt documented with remediation plan |

#### Gate 4: Testing (10 checks)

Implements REQ-AREV-005.

| # | Check | Evidence Source | Pass Criteria |
|---|-------|---------------|---------------|
| 1 | Test coverage | Coverage reports | Meets 80% floor for line and branch |
| 2 | Pyramid balance | Test file analysis | Unit > integration > e2e |
| 3 | Test determinism | Test execution | No flaky tests in recent runs |
| 4 | Test isolation | Test code review | No shared mutable state between tests |
| 5 | Test naming | Test file review | BDD-style names describing behavior |
| 6 | Assertion quality | Test assertions | Meaningful assertions, no assertion-free tests |
| 7 | Fixture management | Test setup code | Explicit setup/teardown, no global state |
| 8 | Edge case coverage | Test scenarios | Boundary conditions and error paths tested |
| 9 | Error path testing | Test scenarios | Failure modes explicitly tested |
| 10 | CI test execution | CI config | All tests run in CI on every push |

#### Gate 5: Deployment & Operations (10 checks)

Implements REQ-AREV-006.

| # | Check | Evidence Source | Pass Criteria |
|---|-------|---------------|---------------|
| 1 | CI/CD pipeline | CI config files | Automated build, test, deploy pipeline |
| 2 | Infrastructure as code | IaC files | Infrastructure defined declaratively |
| 3 | Health checks | Application endpoints | `/health` or equivalent endpoint exists |
| 4 | Logging strategy | Source code | Structured logging with appropriate levels |
| 5 | Monitoring and alerting | Config, dashboards | Key metrics tracked with alert thresholds |
| 6 | Backup and recovery | Ops docs | Data backup strategy documented and tested |
| 7 | Secret management | Config, env handling | Secrets via env vars or secrets manager |
| 8 | Environment parity | Deploy config | Dev/staging/prod environments consistent |
| 9 | Rollback capability | Deploy strategy | Automated rollback on failure |
| 10 | Incident response docs | Ops docs | Runbook for common incidents |

#### Gate 6: Extensibility (6 checks)

Implements REQ-AREV-007.

| # | Check | Evidence Source | Pass Criteria |
|---|-------|---------------|---------------|
| 1 | Plugin/extension points | Architecture | Defined extension mechanism |
| 2 | Configuration-driven behavior | Source code | Behavior controlled via config, not code changes |
| 3 | Feature flags | Feature flag system | Feature toggles for gradual rollout |
| 4 | API versioning | API design | Version strategy for backward compatibility |
| 5 | Backward compatibility | Interface design | Breaking changes documented, migration paths |
| 6 | Modular architecture | Module structure | New features addable without modifying core |

### MinimumCD Baseline Audit

Implements REQ-AREV-008.

The MinimumCD audit is separate from the 58-check rubric. It verifies
14 fundamental continuous delivery practices.

| # | MinimumCD Gate | Verification | Requirement |
|---|---------------|-------------|-------------|
| 1 | Trunk-based development | Branch strategy, PR policy | AC-AREV-008.1 |
| 2 | Automated build | CI config | AC-AREV-008.1 |
| 3 | Automated unit tests | Test execution in CI | AC-AREV-008.1 |
| 4 | Short-lived branches | Branch age analysis | AC-AREV-008.1 |
| 5 | No code freeze periods | Release process docs | AC-AREV-008.1 |
| 6 | Automated integration tests | CI integration test step | AC-AREV-008.1 |
| 7 | Continuous integration | CI trigger on every push | AC-AREV-008.1 |
| 8 | Automated deployment | CD pipeline config | AC-AREV-008.1 |
| 9 | Deploy from trunk | Deploy config, branch policy | AC-AREV-008.1 |
| 10 | No manual test gates | Pipeline stages | AC-AREV-008.1 |
| 11 | Version control everything | Repo contents | AC-AREV-008.1 |
| 12 | Monitoring in production | Monitoring config | AC-AREV-008.1 |
| 13 | Rollback capability | Deploy strategy | AC-AREV-008.1 |
| 14 | Database changes via migration | Migration files, schema management | AC-AREV-008.1 |

**Reporting (AC-AREV-008.2, AC-AREV-008.3):** Each failing gate
explains the CD principle violated, the risk of non-compliance, and
an overall CD readiness score (N/14 passing).

### Level Disposition

Implements REQ-AREV-009.

```mermaid
flowchart TD
    A[58-Check Rubric Results] --> D{Meets Level 4?}
    B[MinimumCD Audit Results] --> D
    D -->|Yes| E[Level 4: Solution Accelerator]
    D -->|No| F{Meets Level 3?}
    F -->|Yes| G[Level 3: Starter Kit]
    F -->|No| H[Level 2: Click-Through]
```

#### Level Criteria

| Level | Name | Criteria | Requirement |
|-------|------|---------|-------------|
| **Level 2** | Click-Through | Working code, basic README, some tests | AC-AREV-009.1 |
| **Level 3** | Starter Kit | Level 2 + good docs, solid testing, DX setup, contribution guide | AC-AREV-009.1 |
| **Level 4** | Solution Accelerator | Level 3 + operations readiness, security, extensibility, MinimumCD compliance | AC-AREV-009.1 |

**Cumulative criteria:** Each level includes all requirements of the
previous level. Level 4 cannot be achieved without Level 3 compliance.

**Gap analysis (AC-AREV-009.2, AC-AREV-009.3):** When a project does
not reach Level 4, the system produces a prioritized improvement list
showing which checks must pass and their estimated effort.

---

## System Contracts

### Contract: Gate Independence

**Parties:** Quality gate evaluator -> Review output
**Invariant:** Each of the 6 gates evaluates independently. Failure
in one gate does not skip or affect evaluation of other gates.
**Violation behavior:** If a gate evaluation is skipped, the system
re-runs it.
**Requirements:** REQ-AREV-001 (AC-001.1, AC-001.4)

### Contract: Evidence-Based Findings

**Parties:** Review evaluator -> Check results
**Invariant:** Every check result cites specific evidence from the
codebase (file paths, code snippets, configuration values).
**Violation behavior:** Generic findings without evidence are flagged
as incomplete and re-evaluated.
**Requirements:** REQ-AREV-001 (AC-001.2)

### Contract: Review Read-Only

**Parties:** Review skill -> Project filesystem
**Invariant:** The review process shall not modify any project files.
**Violation behavior:** If modifications are attempted during review,
they are blocked and reported as a review process violation.
**Requirements:** Feature Behavior (Review Is Read-Only)

### Contract: Level Cumulativity

**Parties:** Level disposition -> Level criteria
**Invariant:** Each level includes all criteria of the previous level.
Level N cannot be assigned if Level N-1 criteria are not met.
**Violation behavior:** If Level N is assigned without Level N-1
compliance, the disposition is recalculated.
**Requirements:** REQ-AREV-009 (AC-009.1)

---

## Architecture Decision Records

### ADR-AREV-01: Single Skill Over Per-Gate Skills

**Context:** The 58-check rubric could be implemented as one skill or
split into 6 gate-specific skills.

**Decision:** Implement as a single `pdlc-principal-engineer-review` skill
that runs all 6 gates.

**Rationale:** (1) Architectural review is a holistic activity — splitting
it by gate encourages running only "easy" gates and ignoring others.
(2) The level disposition requires results from all 6 gates; partial
runs cannot produce a disposition. (3) A single skill ensures the
complete rubric runs every time a review is requested.

**Trade-off:** The single skill consumes more context window than a
focused gate-specific skill would. This is acceptable because reviews
are infrequent, high-value activities.

**Grounding:** REQ-AREV-001

### ADR-AREV-02: MinimumCD as Separate Audit Over Integrated Checks

**Context:** MinimumCD practices could be integrated into the 6 gates
or run as a separate audit.

**Decision:** Run MinimumCD as a separate 14-gate audit alongside the
58-check rubric.

**Rationale:** (1) MinimumCD is a published, externally-defined standard;
integrating it into custom gates would obscure its origin and make
updates harder. (2) Some MinimumCD gates overlap with rubric checks
(e.g., automated tests) but assess them from a different perspective
(CD readiness vs code quality). (3) Separate reporting allows teams to
track MinimumCD compliance independently.

**Trade-off:** Some checks may produce redundant findings (e.g., both
the rubric and MinimumCD check for automated tests). The review output
deduplicates findings where overlap occurs.

**Grounding:** REQ-AREV-008

### ADR-AREV-03: Three Levels Over Continuous Score

**Context:** Project maturity could be expressed as a continuous score
(e.g., 73/100) or discrete levels.

**Decision:** Use three discrete levels: Level 2, 3, and 4.

**Rationale:** (1) Discrete levels communicate actionable maturity stages
— "you're a Starter Kit, here's what it takes to become a Solution
Accelerator" is more useful than "you're at 73%." (2) Levels align with
real project archetypes that teams recognize. (3) The gap analysis
between levels provides a natural improvement roadmap.

**Trade-off:** Discrete levels hide granularity within a level. A project
that passes 90% of Level 3 criteria and one that passes 51% both
receive Level 2. The gap analysis mitigates this by showing exactly
which criteria are missing.

**Grounding:** REQ-AREV-009

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-AREV-001 | 58-Check Quality Rubric (architecture, gate structure) | Full — all ACs addressed |
| REQ-AREV-002 | Gate 1: Developer Experience | Full — all ACs addressed |
| REQ-AREV-003 | Gate 2: Documentation | Full — all ACs addressed |
| REQ-AREV-004 | Gate 3: Code & Architecture | Full — all ACs addressed |
| REQ-AREV-005 | Gate 4: Testing | Full — all ACs addressed |
| REQ-AREV-006 | Gate 5: Deployment & Operations | Full — all ACs addressed |
| REQ-AREV-007 | Gate 6: Extensibility | Full — all ACs addressed |
| REQ-AREV-008 | MinimumCD Baseline Audit | Full — all ACs addressed |
| REQ-AREV-009 | Level Disposition | Full — all ACs addressed |
