# Feature Blueprint: Project-Wide Standards

**Feature:** Project-Wide Standards
**Plugin:** `pdlc-quality-gates`
**Requirement:** `docs/pdlc/plugins/pdlc-quality-gates/requirements/engineering-standards/project-standards.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

Project-Wide Standards provides four always-active rule sets —
Conventions, Security, Testing, and Drift Awareness — that govern every
code change an agent makes. Unlike skills that are invoked on demand,
these rules are loaded as persistent behavioral constraints for every
interaction, ensuring baseline quality and security regardless of the
specific task.

The design has two components:

1. **Four Rule Sets** — Conventions (6 rules), Security (5 rules),
   Testing (6 rules), and Drift Awareness (REQ-PSTD-005) covering code
   consistency, secure coding, test quality, and PDLC artifact alignment
   (REQ-PSTD-001, REQ-PSTD-002, REQ-PSTD-003, REQ-PSTD-005).
2. **Rule Persistence Mechanism** — Always-active loading via the harness
   rule system with cross-harness installation and conflict resolution
   (REQ-PSTD-004).

---

## Solution Design

### Rule Architecture

Implements REQ-PSTD-004.

Standards are implemented as harness-native rule files, not as skill
references. This ensures they load for every agent interaction without
requiring explicit invocation.

```mermaid
flowchart TD
    A[Plugin Install] --> B[Copy rule files to harness config]
    B --> C[Cursor: .cursor/rules/]
    B --> D[Copilot: .github/copilot/]
    B --> E[Factory: ~/.factory/rules/]

    F[Agent Session Starts] --> G[Harness loads all rules automatically]
    G --> H[Rules active for every interaction]
```

#### Rule File Mapping

| Rule Set | Source File | Cursor Target | Copilot Target | Factory Target | Requirement |
|----------|-----------|---------------|----------------|----------------|-------------|
| Conventions | `rules/pdlc-conventions.md` | `.cursor/rules/` | `.github/copilot/` | `~/.factory/rules/` | REQ-PSTD-004.3 |
| Security | `rules/pdlc-security.md` | `.cursor/rules/` | `.github/copilot/` | `~/.factory/rules/` | REQ-PSTD-004.3 |
| Testing | `rules/pdlc-testing.md` | `.cursor/rules/` | `.github/copilot/` | `~/.factory/rules/` | REQ-PSTD-004.3 |
| Drift Awareness | `rules/pdlc-drift-awareness.md` | `.cursor/rules/` | `.github/copilot/` | `~/.factory/rules/` | REQ-PSTD-005 |

**Always-active loading (AC-PSTD-004.1):** Rule files are placed in
directories that harnesses scan automatically at session start. No
user action is required to activate them.

### Convention Rules

Implements REQ-PSTD-001.

Six rules governing code consistency and readability:

#### Rule Definitions

| # | Rule | Behavioral Constraint | Requirement |
|---|------|----------------------|-------------|
| 1 | Match existing style | Read surrounding code before writing; adopt existing formatting, naming, and structure conventions | AC-PSTD-001.1 |
| 2 | Explicit over implicit | Prefer explicit imports, type annotations, and error handling over implicit/inferred patterns | AC-PSTD-001.2 |
| 3 | Composition over inheritance | Combine behaviors via composition; use inheritance only when a true is-a relationship exists | AC-PSTD-001.3 |
| 4 | Single Responsibility | Each module, class, or function has one reason to change; separate unrelated concerns. If a file exceeds ~300 lines, consider splitting. | AC-PSTD-001.4 |
| 5 | Named constants | Define named constants for numeric and string literals; no magic numbers or magic strings | AC-PSTD-001.5 |
| 6 | Document public APIs | Public functions, classes, and methods include parameter descriptions, return types, and examples | AC-PSTD-001.6 |

#### Match Style Protocol

The "match existing style" rule (AC-PSTD-001.1) requires a specific
protocol:

```mermaid
sequenceDiagram
    participant A as Agent
    participant C as Codebase

    A->>C: Read surrounding files in the same module
    A->>A: Identify naming convention (camelCase, snake_case, PascalCase)
    A->>A: Identify formatting (tabs/spaces, line length, brace style)
    A->>A: Identify structural patterns (error handling, imports, exports)
    A->>C: Write new code matching identified patterns
```

The agent shall not impose external style preferences. If the codebase
uses snake_case, the agent uses snake_case — even if the agent "prefers"
camelCase. Style matching is observational, not opinionated.

### Security Rules

Implements REQ-PSTD-002.

Five rules preventing security vulnerabilities:

| # | Rule | Behavioral Constraint | Violation Example | Requirement |
|---|------|----------------------|-------------------|-------------|
| 1a | No secrets in code | Never hardcode API keys, tokens, passwords, or credentials in source code | `const API_KEY = "sk-abc123"` | AC-PSTD-002.1a |
| 1b | No secrets in logs | Never log API keys, tokens, passwords, or credentials in log output | `logger.info(f"Token: {token}")` | AC-PSTD-002.1b |
| 2 | Input validation at boundary | Validate and sanitize all external inputs before processing | Processing query params without validation | AC-PSTD-002.2 |
| 3 | Auth required for protected resources | Every endpoint accessing protected data requires authentication | Public endpoint returning user data | AC-PSTD-002.3 |
| 4 | Least privilege | Grant minimum access required for the operation | Admin role for read-only operation | AC-PSTD-002.4 |
| 5 | Flag existing security issues | When modifying code, flag detected security issues in surrounding code. *(Enforced by `pdlc-agent-guardrails` plugin.)* | Silently ignoring SQL injection in adjacent function | AC-PSTD-002.5 |

#### Security Rule Absoluteness

Security rules have no exceptions (per Feature Behavior in the
requirement). The agent shall never:

- Hardcode a secret, even if the user requests it
- Skip input validation, even for "internal" endpoints
- Remove authentication, even for "testing convenience"

When a user request conflicts with a security rule, the agent shall
refuse the specific action and propose a secure alternative.

### Testing Rules

Implements REQ-PSTD-003.

Six rules governing test quality:

| # | Rule | Behavioral Constraint | Requirement |
|---|------|----------------------|-------------|
| 1 | Tests mandatory | Every behavioral change has corresponding test coverage | AC-PSTD-003.1 |
| 2 | BDD naming | Test names describe behavior: "should return empty list when no items exist" | AC-PSTD-003.2 |
| 3 | Test independence | Tests do not depend on execution order or state from other tests | AC-PSTD-003.3 |
| 4 | Mock externals | External dependencies (network, DB, FS) are mocked in unit tests | AC-PSTD-003.4 |
| 5 | Deterministic data | Test data is explicitly constructed, not random or environment-dependent | AC-PSTD-003.5 |
| 6 | Fail first | Verify the test fails before the fix to confirm it validates the behavior | AC-PSTD-003.6 |

### Drift Awareness Rule

Implements REQ-PSTD-005.

An always-active rule instructing agents to check `docs/pdlc/` artifacts
before changing related code, flag divergence from blueprints, use
`.agents/work/` for scratch, and move valuable findings to `docs/pdlc/`.

| # | Rule | Behavioral Constraint | Requirement |
|---|------|----------------------|-------------|
| 1 | Check before changing | Before modifying a module or feature area, read relevant `docs/pdlc/` requirements and blueprints | AC-PSTD-005.1 |
| 2 | Flag divergence | When implementation has drifted from a blueprint, flag the divergence before proceeding | AC-PSTD-005.2 |
| 3 | Scratch in `.agents/work/` | Use `.agents/work/` for investigation artifacts; promote valuable findings to `docs/pdlc/` | AC-PSTD-005.3 |

### Conflict Resolution

Implements AC-PSTD-004.2.

When rules from different sets conflict, a fixed hierarchy resolves
the conflict:

```mermaid
flowchart TD
    A[Conflict Detected] --> B{Security rule involved?}
    B -->|Yes| C[Security wins]
    B -->|No| D{Testing rule involved?}
    D -->|Yes| E[Testing wins]
    D -->|No| F[Convention applies]
```

| Priority | Rule Set | Rationale |
|----------|---------|-----------|
| 1 (highest) | Security | Security vulnerabilities cause the most damage |
| 2 | Testing | Untested code is the next highest risk |
| 3 (lowest) | Conventions | Style issues are least impactful |

**Example conflict:** A convention rule says "match existing style."
The existing codebase hardcodes API keys. The security rule ("no secrets
in code") overrides the style-matching convention — the agent uses
environment variables regardless of existing patterns.

---

## System Contracts

### Contract: Always-Active Loading

**Parties:** Harness rule system -> Agent context
**Invariant:** Convention, Security, and Testing rules are loaded for
every agent interaction without manual invocation.
**Violation behavior:** If rules are not loaded (e.g., rule files
missing from harness config), the plugin install process re-copies them.
**Requirements:** REQ-PSTD-004 (AC-004.1)

### Contract: Security Rule Absoluteness

**Parties:** Agent -> Security rule set
**Invariant:** Security rules have no exceptions. The agent shall not
hardcode secrets, skip input validation, or bypass authentication
regardless of user requests.
**Violation behavior:** The agent refuses the specific action and
proposes a secure alternative.
**Requirements:** REQ-PSTD-002 (all ACs), Feature Behavior rules

### Contract: Conflict Hierarchy

**Parties:** Rule conflict resolver -> Active rule sets
**Invariant:** When rules conflict, the resolution follows the fixed
hierarchy: Security > Testing > Conventions.
**Violation behavior:** If a lower-priority rule is applied over a
higher-priority rule, the output is flagged for review.
**Requirements:** REQ-PSTD-004 (AC-004.2)

### Contract: Style Observational Fidelity

**Parties:** Agent -> Existing codebase
**Invariant:** The agent observes and matches existing codebase style;
it does not impose external preferences.
**Violation behavior:** If the agent applies a style inconsistent with
the surrounding code, the output violates the match-style convention.
**Requirements:** REQ-PSTD-001 (AC-001.1)

---

## Architecture Decision Records

### ADR-PSTD-01: Rules Over Skills for Standards

**Context:** Standards could be implemented as always-loaded rules or as
skills that the agent invokes before each task.

**Decision:** Implement standards as harness-native rule files that load
automatically, not as skills requiring invocation.

**Rationale:** (1) Skills require explicit invocation; standards that
must be invoked are standards that will be forgotten. (2) Harness rule
systems (`.cursor/rules/`, `.github/copilot/`) provide automatic loading
that guarantees coverage. (3) Rules are lighter than skills — they are
concise behavioral constraints, not multi-page workflows.

**Trade-off:** Rules have less contextual intelligence than skills. A
skill can adapt its guidance based on the task; a rule provides the same
guidance regardless. For standards, this uniformity is a feature, not a
limitation.

**Grounding:** REQ-PSTD-004 (AC-004.1)

### ADR-PSTD-02: Fixed Conflict Hierarchy Over Context-Dependent Resolution

**Context:** Rule conflicts could be resolved via a fixed hierarchy or
by analyzing the specific context of each conflict.

**Decision:** Use a fixed hierarchy: Security > Testing > Conventions.

**Rationale:** (1) Context-dependent resolution requires the LLM to make
judgment calls about relative importance, which is unreliable. (2) A
fixed hierarchy is deterministic and auditable — anyone can predict which
rule wins. (3) The hierarchy reflects objective risk levels: security
vulnerabilities are more damaging than test gaps, which are more damaging
than style inconsistencies.

**Trade-off:** In rare cases, a convention might be more important than
a test rule in a specific context. The fixed hierarchy does not accommodate
this. The mitigation is that rule definitions are narrow enough to
minimize genuine conflicts.

**Grounding:** REQ-PSTD-004 (AC-004.2)

### ADR-PSTD-03: Match Style Over Prescriptive Style Guide

**Context:** The convention rules could prescribe a specific style (e.g.,
"always use camelCase") or defer to the existing codebase.

**Decision:** Defer to the existing codebase via the "match style" rule.

**Rationale:** (1) The plugin installs into diverse codebases with
different established conventions. A prescriptive style guide would
conflict with most of them. (2) Style consistency within a codebase is
more valuable than adherence to an external standard. (3) Match-style
is observational — it works without configuration and adapts automatically
to any codebase.

**Trade-off:** New (greenfield) codebases have no existing style to match.
In this case, the agent uses language-community conventions as the
baseline (e.g., PEP 8 for Python, StandardJS for JavaScript).

**Grounding:** REQ-PSTD-001 (AC-001.1)

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-PSTD-001 | Convention Rules | Full — all ACs addressed |
| REQ-PSTD-002 | Security Rules | Full — all ACs addressed |
| REQ-PSTD-003 | Testing Rules | Full — all ACs addressed |
| REQ-PSTD-004 | Rule Architecture, Conflict Resolution | Full — all ACs addressed |
| REQ-PSTD-005 | Drift Awareness Rule | Full — all ACs addressed |
