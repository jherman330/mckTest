# Principal Engineer Review Rubric

Use with `pdlc-principal-engineer-review` when scoring a full review.

## 58-Check Quality Bar

| ID | Gate | Check | Pass Criteria |
|---|---|---|---|
| PE-01 | Developer Experience | Local setup clarity | New engineer can run locally from documented steps in <= 30 minutes. |
| PE-02 | Developer Experience | Reproducible environment | Dev environment is deterministic with pinned versions, lockfiles, or toolchain. |
| PE-03 | Developer Experience | Command ergonomics | Standard run/test/lint/type-check commands exist and behave consistently. |
| PE-04 | Developer Experience | Fast feedback loop | Incremental checks are fast enough for inner-loop development. |
| PE-05 | Developer Experience | Error discoverability | Common setup/runtime errors provide actionable diagnostics. |
| PE-06 | Developer Experience | IDE/editor support | Formatting, linting, and type hints are integrated or documented. |
| PE-07 | Developer Experience | Dependency hygiene | Dependency update policy and ownership are defined. |
| PE-08 | Developer Experience | Branch workflow clarity | Contribution workflow and PR expectations are unambiguous. |
| PE-09 | Developer Experience | Onboarding assets | Starter examples or templates exist for core workflows. |
| PE-10 | Developer Experience | Cognitive load control | Project structure and naming minimize navigation friction. |
| PE-11 | Documentation | Purpose clarity | System purpose, users, and value proposition are documented. |
| PE-12 | Documentation | Architecture overview | High-level component/data-flow diagram exists and matches implementation. |
| PE-13 | Documentation | API/contract docs | Public interfaces have versioned, consumable docs/examples. |
| PE-14 | Documentation | Operational runbook | Runbook covers startup, restart, rollback, and incident-first actions. |
| PE-15 | Documentation | Decision records | Major architecture trade-offs are captured in ADR/RFC form. |
| PE-16 | Documentation | Security guidance | Threat assumptions, authn/authz model, and secret handling are documented. |
| PE-17 | Documentation | Change log discipline | Meaningful release/change history is maintained and attributable. |
| PE-18 | Documentation | Documentation freshness | Docs contain ownership/review cadence; stale sections are flagged. |
| PE-19 | Code and Architecture | Module boundaries | Responsibilities are cohesive with low coupling across modules/services. |
| PE-20 | Code and Architecture | Dependency direction | Dependencies point toward domain rules; no cyclical architecture drift. |
| PE-21 | Code and Architecture | Domain modeling | Core entities/rules are explicit and not leaked into transport concerns. |
| PE-22 | Code and Architecture | Error handling strategy | Errors are typed/categorized and handled consistently across layers. |
| PE-23 | Code and Architecture | Input validation | External inputs are validated at trust boundaries with clear failure semantics. |
| PE-24 | Code and Architecture | Configuration safety | Config is environment-driven, validated at startup, and has sane defaults. |
| PE-25 | Code and Architecture | Secret management | Secrets are never hardcoded and are sourced from secure mechanisms. |
| PE-26 | Code and Architecture | Data access patterns | Queries/transactions are explicit, efficient, and avoid hidden side effects. |
| PE-27 | Code and Architecture | Concurrency correctness | Shared-state and concurrency risks are controlled and tested. |
| PE-28 | Code and Architecture | Performance posture | Hot paths, latency risks, and scalability constraints are identified and measured. |
| PE-29 | Code and Architecture | Observability hooks | Logs/metrics/traces are structured and correlated at key boundaries. |
| PE-30 | Code and Architecture | Resilience patterns | Timeouts, retries, circuit breaking, and fallbacks are explicit where needed. |
| PE-31 | Code and Architecture | Security hardening | OWASP-relevant controls are addressed in code. |
| PE-32 | Code and Architecture | Maintainability | Code readability, naming, and abstraction quality support safe change. |
| PE-33 | Testing | Testing strategy coherence | Unit/integration/contract/e2e scope is intentional and documented. |
| PE-34 | Testing | Deterministic tests | Tests are repeatable locally and in CI; flake risk is controlled. |
| PE-35 | Testing | Behavioral coverage | Critical happy and failure paths are exercised. |
| PE-36 | Testing | Boundary validation | Integration/contract tests verify external boundaries and data shape. |
| PE-37 | Testing | Regression protection | Historical defects include regression tests. |
| PE-38 | Testing | Test data discipline | Fixtures/seeding are explicit, minimal, and isolated. |
| PE-39 | Testing | Coverage governance | Coverage thresholds exist and are interpreted for quality. |
| PE-40 | Testing | Mutation/falsification signal | Test quality is periodically pressure-tested. |
| PE-41 | Testing | CI test gating | Failing required tests block merge/release. |
| PE-42 | Testing | Test maintainability | Tests are readable, intention-revealing, and avoid brittle internals. |
| PE-43 | Deployment and Operations | Build reproducibility | Build artifacts are reproducible with immutable inputs. |
| PE-44 | Deployment and Operations | Release process control | Promotion path is defined with approval policy. |
| PE-45 | Deployment and Operations | Rollback readiness | Rollback strategy is tested, documented, and feasible. |
| PE-46 | Deployment and Operations | Health signaling | Liveness/readiness/startup checks are meaningful and monitored. |
| PE-47 | Deployment and Operations | SLO/SLA definition | SLOs and alerts are defined for key user outcomes. |
| PE-48 | Deployment and Operations | Alert quality | Alerts are actionable with low noise and runbook linkage. |
| PE-49 | Deployment and Operations | Incident response | On-call/incident process exists with severity and escalation rules. |
| PE-50 | Deployment and Operations | Data migration safety | Schema/data migrations are reversible or safely forward-compatible. |
| PE-51 | Deployment and Operations | Supply-chain integrity | Dependency provenance/scanning/signing controls are in place. |
| PE-52 | Deployment and Operations | Environment parity | Non-prod environments mirror prod risk characteristics enough for validation. |
| PE-53 | Extensibility | Extension seams | Clear extension points exist without core rewrites. |
| PE-54 | Extensibility | Versioning strategy | API/schema/event versioning supports backward compatibility. |
| PE-55 | Extensibility | Plug-in adaptability | New integrations can be added through stable adapters/interfaces. |
| PE-56 | Extensibility | Multi-tenant/readiness | Tenant/isolation model is explicit where applicable. |
| PE-57 | Extensibility | Productization readiness | Packaging/reuse story supports deployment across contexts. |
| PE-58 | Extensibility | Technical debt governance | Debt is tracked, prioritized, and linked to quality risk. |

Each row needs concrete evidence. Security, data safety, rollback, CI
gating, and deterministic testing failures are critical by default.

## MinimumCD 14-Gate Baseline

Source control hygiene, reproducible build, automated tests in CI,
lint/type/static analysis, security scanning, artifact versioning,
deployment automation, environment configuration, health checks,
observability baseline, rollback, dependency governance, documentation
minimums, and operational ownership/runbook.

Each gate/check requires objective evidence and a `PASS`, `PARTIAL`, or
`FAIL` disposition.
