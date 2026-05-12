# Project-Wide Standards

## Overview

AI coding agents operating without explicit coding standards produce
inconsistent output. Each session may use different naming conventions,
error handling patterns, testing approaches, and security practices. Over
time this inconsistency makes the codebase harder to read, review, and
maintain. Worse, agents may introduce security vulnerabilities — hardcoded
secrets, missing input validation, or unauthenticated endpoints — because
no rule explicitly prohibits these practices.

Project-Wide Standards provides four rule sets that govern every code
change an agent makes: Conventions (6 rules for code consistency and
readability), Security (5 rules for secure coding practices), Testing
(6 rules for test quality and reliability), and Drift Awareness (always
check PDLC artifacts before changing related code). These rules are
loaded as persistent behavioral constraints via the agent's rule system,
ensuring they apply to every interaction regardless of the specific task
or skill being used.

Unlike skills that are invoked for specific tasks, standards are always
active. They form the baseline behavioral contract between the developer
and the agent, ensuring that every line of code the agent writes meets
minimum quality and security expectations.

## Terminology

- **Rule**: A persistent behavioral constraint loaded into the agent's
  context for every interaction, unlike skills which are loaded on demand.
- **Convention**: A coding standard that governs style, structure, and
  readability of production code.
- **Security Rule**: A coding standard that prevents the introduction of
  security vulnerabilities.
- **Testing Rule**: A coding standard that governs test quality, structure,
  and reliability.
- **Match Style**: The convention of following existing codebase patterns
  for formatting, naming, and structure rather than imposing external
  standards.
- **SRP (Single Responsibility Principle)**: The design principle that
  each module, class, or function should have exactly one reason to change.

## Requirements

---

### REQ-PSTD-001: Convention Rules

**User Story:** As a developer, I want the agent to follow a defined set
of coding conventions for every code change, so that the codebase remains
consistent and readable regardless of which task the agent is performing.

**Acceptance Criteria:**

- **AC-PSTD-001.1:** When writing or modifying code, the system shall
  match the existing codebase style for formatting, naming, and structure
  rather than imposing external conventions.
- **AC-PSTD-001.2:** When choosing between implicit and explicit patterns,
  the system shall prefer explicit patterns — explicit imports, explicit
  type annotations, explicit error handling.
- **AC-PSTD-001.3:** When designing components, the system shall prefer
  composition over inheritance for combining behaviors.
- **AC-PSTD-001.4:** When creating modules, classes, or functions, each
  shall have a single responsibility; the system shall not combine
  unrelated concerns in a single unit. If a file exceeds ~300 lines,
  consider splitting.
- **AC-PSTD-001.5:** When using numeric or string constants, the system
  shall define named constants rather than using magic numbers or magic
  strings inline.
- **AC-PSTD-001.6:** When creating public APIs, the system shall document
  them with parameter descriptions, return types, and usage examples.

---

### REQ-PSTD-002: Security Rules

**User Story:** As a developer, I want the agent to follow security best
practices for every code change, so that the codebase does not accumulate
security vulnerabilities through agent-authored code.

**Acceptance Criteria:**

- **AC-PSTD-002.1a:** When writing code, the system shall never hardcode
  secrets, API keys, tokens, or credentials in source code.
- **AC-PSTD-002.1b:** When writing code, the system shall never log
  secrets, API keys, tokens, or credentials in log output.
- **AC-PSTD-002.2:** When handling user input, the system shall validate
  and sanitize all inputs at the boundary before processing.
- **AC-PSTD-002.3:** When implementing endpoints or operations that access
  protected resources, the system shall require authentication.
- **AC-PSTD-002.4:** When assigning permissions or access scopes, the
  system shall follow the principle of least privilege — granting only
  the minimum access required for the operation.
- **AC-PSTD-002.5:** When the system detects a potential security issue in
  existing code during modification, it shall flag the issue to the user
  rather than silently ignoring it. *(Enforced by the
  `pdlc-agent-guardrails` plugin.)*

---

### REQ-PSTD-003: Testing Rules

**User Story:** As a developer, I want the agent to follow testing standards
for every test it writes, so that the test suite remains reliable,
maintainable, and genuinely protective.

**Acceptance Criteria:**

- **AC-PSTD-003.1:** When implementing code changes, the system shall write
  or update tests for all modified behavior; no behavioral change shall be
  committed without corresponding test coverage.
- **AC-PSTD-003.2:** When naming tests, the system shall use BDD-style
  names that describe the expected behavior, not the implementation method
  being tested.
- **AC-PSTD-003.3:** When writing tests, each test shall be independent;
  tests shall not depend on execution order or state produced by other
  tests.
- **AC-PSTD-003.4:** When tests require external dependencies (network,
  database, filesystem), the system shall mock those dependencies rather
  than making real calls.
- **AC-PSTD-003.5:** When tests require data, the system shall use
  deterministic, explicitly constructed test data rather than random or
  environment-dependent values.
- **AC-PSTD-003.6:** When writing tests, the system shall verify the test
  fails first (before the implementation fix) to confirm the test actually
  validates the intended behavior.

---

### REQ-PSTD-004: Rule Persistence

**User Story:** As a developer, I want these standards to be always active
rather than requiring manual invocation, so that they apply uniformly
to every interaction without me having to remember to enable them.

**Acceptance Criteria:**

- **AC-PSTD-004.1:** The convention, security, and testing rules shall be
  loaded as persistent rules in the agent's configuration, not as
  on-demand skills.
- **AC-PSTD-004.2:** When a persistent rule conflicts with a task-specific
  skill instruction, the system shall follow the more restrictive
  constraint.
- **AC-PSTD-004.3:** When rules are installed, they shall apply to all
  harnesses that support the rule mechanism (Cursor, Copilot, Factory).

---

## Feature Behavior & Rules

**Standards Are Non-Negotiable.** Unlike skills that provide guidance,
standards (rules) represent hard constraints. The agent shall follow
them in every interaction. If a user request conflicts with a security
rule, the agent shall flag the conflict rather than silently violating
the rule.

**Match Style Is Context-Sensitive.** The "match existing style" convention
(REQ-PSTD-001.1) means the agent reads the surrounding code before writing
new code. If the codebase uses camelCase, the agent uses camelCase. If the
codebase uses tabs, the agent uses tabs. The agent shall not impose its
own formatting preferences.

**Security Rules Are Absolute.** The security rules (REQ-PSTD-002) have
no exceptions. The agent shall never hardcode secrets regardless of the
user's request. If the user explicitly asks the agent to hardcode a secret,
the agent shall refuse and suggest environment variables or a secrets
manager.

**Testing Rules Apply to All Test Levels.** The testing rules
(REQ-PSTD-003) apply to unit tests, integration tests, and acceptance
tests equally. BDD naming, test independence, and deterministic data are
universal test quality requirements.

---

### REQ-PSTD-005: Drift Awareness Rule

**User Story:** As a developer, I want the agent to check PDLC artifacts
before changing related code, so that implementation stays aligned with
blueprints and requirements without manual reminders.

**Acceptance Criteria:**

- **AC-PSTD-005.1:** Before modifying code in a module or feature area,
  the system shall check `docs/pdlc/` for relevant requirements and
  blueprints and flag any divergence from the documented design.
- **AC-PSTD-005.2:** When the agent discovers that implementation has
  drifted from a blueprint or requirement, it shall flag the divergence
  to the user before proceeding with the change.
- **AC-PSTD-005.3:** The system shall use `.agents/work/` for scratch
  notes and investigation artifacts. When findings are valuable enough
  to preserve, they shall be moved to the appropriate `docs/pdlc/`
  location.
- **AC-PSTD-005.4:** The drift awareness rule shall be installed as a
  persistent, always-active rule alongside the Conventions, Security,
  and Testing rule sets.

---

## Feature Behavior & Rules

**Rule Conflict Resolution.** When a convention rule and a security rule
conflict, security wins. When a convention rule and a testing rule
conflict, the more restrictive rule wins. This hierarchy is fixed:
Security > Testing > Conventions.
