# Engineering Standards — Feature Blueprint

## Feature Summary

Engineering Standards provides a unified quality enforcement layer for AI coding agents, covering code review, behavioral specification, project conventions, safety hooks, and multi-layer testing. Delivered through the `pdlc-quality-gates` plugin, this feature group ensures that every agent interaction — from writing a single function to reviewing an entire codebase — is governed by evidence-based rubrics, always-active rules, harness-level safety hooks, and a structured testing methodology. It addresses the full spectrum of quality requirements from REQ-AREV through REQ-TPYR, serving engineers, tech leads, and quality reviewers who need confidence that agent-generated code meets production standards.

## Component Blueprint Composition

- **@Architectural Review** — Comprehensive codebase quality assessment via a 58-check rubric across 6 gates (Developer Experience, Documentation, Code & Architecture, Testing, Deployment & Operations, Extensibility), a 14-gate MinimumCD baseline audit, and a Level 2–4 maturity disposition with gap analysis.
- **@Behavioral Specification** — Structured BDD/ATDD workflow spanning a 6-phase ATDD lifecycle with spec immutability, a 5-phase BDD expansion protocol with 3 user stop points and a 10-point quality gate, and a 52-check review rubric across 8 dimensions including cross-scenario vocabulary and coverage analysis.
- **@Project Standards** — Four always-active rule sets (Conventions: 6 rules, Security: 5 rules, Testing: 6 rules, Drift Awareness) installed as harness-native rule files that load automatically for every agent interaction, with a fixed conflict hierarchy of Security > Testing > Conventions.
- **@Safety Hooks** — Five hook categories (pdlc-block-unsafe-git, pdlc-pre-commit-verify, pdlc-format-on-save, pdlc-session-context, pdlc-update-check) registered across 3 harnesses (11 total registrations), providing structural enforcement at the harness level independent of agent behavioral compliance.
- **@Testing Pyramid** — Five-layer testing strategy (unit, integration, contract, mutation, test review) with an 80% coverage floor, Testcontainers for real infrastructure, consumer-driven Pact contracts, risk-tiered mutation kill thresholds, and a 42-check test review rubric with 10 anti-patterns.

### Role-Separated Droids

The plugin ships three pre-configured droid (agent) definitions in `droids/`
that enforce role separation via distinct permission boundaries:

| Droid | Role | Permissions |
|-------|------|------------|
| `pdlc-worker` | Implementation agent | Can read/write code and run tests, but cannot `git push` — all pushes require human action |
| `pdlc-reviewer` | Code review agent | Can auto-fix minor issues (formatting, imports), reports serious findings for human review |
| `pdlc-spec-reviewer` | Specification review agent | Fully read-only on the codebase, can search the web for reference material |

Role separation ensures no single agent has both write and publish
authority. The worker produces changes; the reviewer evaluates them;
the spec-reviewer validates alignment with upstream specifications.

### Skill Fragments Pattern

The `skills/_fragments/` directory contains reusable instruction blocks
that are not standalone skills but are referenced when authoring new
skills:

- **`scope-discipline.md`** — Adds the "pre-existing red pipeline"
  exception: when the test suite was already failing before the agent
  started, the agent is not required to fix unrelated failures as a
  precondition to its work.
- **`output-contract.md`** — Defines the standard output format and
  handoff protocol for skill results.

Fragments reduce duplication across skills and ensure consistent
behavioral constraints without loading the full text of every skill
into context.

## Cross-Cutting Concerns

**Skill-as-reviewer pattern.** Architectural review, BDD review, and test review all implement the same pattern: a structured rubric loaded as a skill that evaluates existing artifacts without modifying them. Each rubric produces evidence-based findings with specific recommendations.

**Testing pyramid feeds safety hooks and architectural review.** The testing rules in Project Standards establish baseline expectations (tests mandatory, BDD naming, mock externals) that the Testing Pyramid children elaborate into layered methodology. Safety hooks reinforce these via the pre-commit verification checklist, and Architectural Review's Gate 4 (Testing) evaluates the result.

**Behavioral specification drives project standards.** The BDD naming convention in Project Standards' testing rules (rule #2: BDD-style test names) originates from the Behavioral Specification feature's emphasis on Given/When/Then language. The ATDD lifecycle's mutation verification phase connects directly to the Testing Pyramid's mutation testing layer.

**Shared conflict resolution.** Project Standards establishes a fixed rule conflict hierarchy (Security > Testing > Conventions) that governs all agent behavior. Safety hooks enforce the security tier structurally via harness-level command blocking, while rules enforce it behaviorally.

## System Contracts

### Key Contracts

- **Always-active enforcement.** Project Standards rules and Safety Hooks load automatically for every agent interaction. No explicit invocation is required, and coverage cannot be bypassed by omitting a skill call.
- **Review read-only invariant.** Architectural Review, BDD Review, and Test Review never modify project files — they evaluate and report only.
- **Security rule absoluteness.** Security rules have no exceptions across any child. The agent refuses conflicting user requests and proposes secure alternatives.

### Integration Contracts

- **With PDLC Authoring.** Behavioral Specification provides the scenario quality that Requirements Authoring's downstream cascade validates against. Testing Pyramid layers validate implementations driven by work orders from the PDLC Authoring group.
- **With Plugin Infrastructure.** Project Standards rules and Safety Hooks are installed via the cross-harness plugin installation mechanism, using harness-native rule files and per-harness hook layouts respectively.

## Architecture Decision Records

### ADR-001: Separate Skills Per Quality Dimension Over Monolithic Quality Skill

**Context:** The engineering standards features span code review, BDD, testing, and safety — each with distinct rubrics, lifecycles, and invocation patterns. A single monolithic skill would load all rubrics into context regardless of the task.

**Decision:** Each quality dimension is implemented as one or more focused skills (pdlc-principal-engineer-review, pdlc-atdd, pdlc-bdd, pdlc-testing, pdlc-contract-testing, pdlc-test-review) while shared baseline constraints are always-active rules. Safety enforcement uses harness-level hooks rather than behavioral rules.

**Consequences:** Context window usage is proportional to the task. The trade-off is that cross-cutting concerns (e.g., testing pyramid balance spanning unit and integration skills) require the holistic test-review skill to evaluate the suite as a whole.
