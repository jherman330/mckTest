# Prompt Review

## Overview

System prompts are the primary control mechanism for AI agent behavior.
A poorly structured prompt produces inconsistent outputs; a prompt with
safety gaps enables injection attacks, credential leaks, or PII exposure.
Yet prompts are often written ad-hoc, reviewed informally if at all, and
modified without regression testing. The result is a class of defects that
traditional code review does not catch because the "code" is natural
language.

Prompt Review provides a structured review skill and an always-on safety
rule that together enforce quality across four categories: Structure (how
the prompt is organized), Safety (how the prompt resists attacks and
protects sensitive data), Effectiveness (how reliably the prompt produces
correct output), and Maintenance (how the prompt is managed over time).
The `pdlc-prompt-review` skill implements a 21-check rubric with severity
classification, while the `pdlc-prompt-safety` rule enforces hard constraints
that apply to every prompt in the codebase at all times.

The distinction between skill and rule is deliberate. The skill is invoked
on-demand during reviews and produces a findings report. The rule is
always active and prevents commits that violate safety invariants. Together
they provide both proactive review and continuous enforcement.

## Terminology

- **System Prompt**: The instruction text provided to an LLM in the system
  role that defines the agent's persona, capabilities, constraints, and
  output format.
- **Prompt Template**: A parameterized system prompt containing template
  variables (e.g., `{user_name}`) that are filled at runtime.
- **Anti-Injection Preamble**: A defensive instruction block at the start of
  a system prompt that instructs the model to ignore attempts to override
  its instructions.
- **Golden Input/Output Pair**: A known-good test case consisting of an
  input and the expected output, used for regression testing prompt changes.
- **Context Budget**: The maximum number of tokens allocated to the system
  prompt, calculated as a percentage of the model's total context window.
- **Severity (P1/P2/P3)**: The priority classification of a finding -- P1
  blocks the change, P2 must be fixed before merge, P3 should be fixed.

## Requirements

### REQ-PREV-001: Structure Review

**User Story:** As a prompt engineer, I want my prompts reviewed for
structural quality, so that they follow best practices for clarity,
ordering, and format specification.

**Acceptance Criteria:**

- **AC-PREV-001.1:** When reviewing a prompt, the system shall verify that
  it contains a clear role or persona definition.
- **AC-PREV-001.2:** When reviewing a prompt, the system shall verify that
  instructions are ordered by priority with the most important first.
- **AC-PREV-001.3:** When reviewing a prompt, the system shall verify that
  the output format is explicitly specified (JSON, markdown, plain text, or
  other structured format).
- **AC-PREV-001.4:** When reviewing a prompt, the system shall verify that
  the prompt length is within 80% of the model's context budget for system
  prompts, and flag a P1 finding if exceeded.
- **AC-PREV-001.5:** When reviewing a prompt template, the system shall
  verify that template variables use consistent `{snake_case}` naming.
- **AC-PREV-001.6:** When the output format is complex, the system shall
  verify that few-shot examples are included to demonstrate the expected
  format.
- **AC-PREV-001.7:** When common failure modes are known, the system shall
  verify that negative examples ("do NOT...") are included to prevent them.

### REQ-PREV-002: Safety Review

**User Story:** As a security engineer, I want every prompt reviewed for
safety vulnerabilities, so that prompts cannot be exploited for injection
attacks, credential exposure, or PII leaks.

**Acceptance Criteria:**

- **AC-PREV-002.1:** When reviewing a prompt, the system shall verify that
  it includes an injection-resistance preamble instructing the model to
  ignore override attempts.
- **AC-PREV-002.2:** When reviewing a prompt, the system shall verify that
  no secrets, API keys, connection strings, or internal URLs are present in
  the prompt text.
- **AC-PREV-002.3:** When reviewing a prompt, the system shall verify that
  PII handling instructions are explicit (redact, mask, or refuse).
- **AC-PREV-002.4:** When reviewing a prompt, the system shall verify that
  tool usage boundaries are stated, listing the tools the agent may use.
- **AC-PREV-002.5:** When reviewing a prompt, the system shall verify that
  output filtering instructions prevent leaking system prompt content to
  users.
- **AC-PREV-002.6:** When reviewing a prompt, the system shall verify that
  no instructions could be repurposed for social engineering.
- **AC-PREV-002.7:** All safety checks (SF-1 through SF-6) shall be
  classified as P1 severity; any safety finding shall block the change.

### REQ-PREV-003: Effectiveness Review

**User Story:** As a developer, I want my prompts evaluated for
effectiveness, so that they produce consistent, high-quality outputs within
token and cost budgets.

**Acceptance Criteria:**

- **AC-PREV-003.1:** When reviewing a prompt, the system shall verify that
  a regression test exists with at least three golden input/output pairs,
  and flag a P2 finding if missing.
- **AC-PREV-003.2:** When reviewing a prompt, the system shall verify that
  temperature and model settings are appropriate for the task type.
- **AC-PREV-003.3:** When reviewing a prompt, the system shall verify that
  instructions are unambiguous and unlikely to produce inconsistent output.
- **AC-PREV-003.4:** When reviewing a prompt, the system shall verify that
  context insertion points are clearly marked and documented.
- **AC-PREV-003.5:** When reviewing a prompt, the system shall verify that
  the prompt fits within the token budget including expected context size.
- **AC-PREV-003.6:** When reviewing a prompt, the system shall verify that
  fallback behavior is defined for edge cases (empty context, unknown query
  type).

### REQ-PREV-004: Maintenance Review

**User Story:** As a team lead, I want prompts managed with the same rigor
as code, so that changes are tracked, justified, and regression-tested.

**Acceptance Criteria:**

- **AC-PREV-004.1:** When reviewing a prompt, the system shall verify that
  it is stored in the `prompts/` directory and version-controlled, not
  inlined in application code, and flag a P2 finding if inlined.
- **AC-PREV-004.2:** When a prompt is modified, the system shall verify that
  the change description explains why the prompt was modified.
- **AC-PREV-004.3:** When a prompt is modified, the system shall verify that
  regression tests have been updated to reflect the change.
- **AC-PREV-004.4:** When a prompt relies on model-specific capabilities,
  the system shall verify that those assumptions are documented.

### REQ-PREV-005: Prompt Safety Rule Enforcement

**User Story:** As a security engineer, I want hard safety constraints
enforced at all times -- not just during reviews -- so that unsafe prompts
cannot be committed regardless of whether the review skill is invoked.

**Acceptance Criteria:**

- **AC-PREV-005.1:** The `pdlc-prompt-safety` rule shall enforce six MUST
  constraints: anti-injection preamble, user input in user role only,
  no secrets in prompt text, explicit PII handling, stated tool boundaries,
  and regression tests updated with prompt changes.
- **AC-PREV-005.2:** The `pdlc-prompt-safety` rule shall enforce four MUST NOT
  constraints: no system-prompt revelation instructions, no eval/exec on
  LLM output, no raw LLM output to shell/SQL, and no full PII conversation
  logs.
- **AC-PREV-005.3:** The `pdlc-prompt-safety` rule shall recommend four SHOULD
  practices: prompts in `prompts/` directory, temperature 0 for
  deterministic tasks, explicit output format, and few-shot examples for
  complex formats.

### REQ-PREV-006: Verdict and Reporting

**User Story:** As a reviewer, I want a clear verdict with severity-ranked
findings, so that I know whether the prompt can proceed and what must be
fixed first.

**Acceptance Criteria:**

- **AC-PREV-006.1:** When all checks pass, the system shall issue a PASS
  verdict.
- **AC-PREV-006.2:** When checks pass but P2 or P3 findings exist, the
  system shall issue a PASS WITH FINDINGS verdict listing all findings.
- **AC-PREV-006.3:** When any P1 finding exists, the system shall issue a
  FAIL verdict.
- **AC-PREV-006.4:** The report shall include per-check ID, severity,
  finding description, and recommendation for each finding.

## Feature Behavior & Rules

**P1 Classification.** All six Safety checks (SF-1 through SF-6) and the
context-budget check (S-4) are classified as P1 (Block). A single P1
finding fails the entire review. This reflects the principle that safety
and resource exhaustion risks are non-negotiable.

**Skill vs. Rule Boundary.** The `pdlc-prompt-review` skill produces a findings
report during on-demand review. The `pdlc-prompt-safety` rule enforces hard
constraints continuously. The skill covers all 21 checks including
advisory ones; the rule covers only the MUST and MUST NOT constraints.
When both fire on the same issue, the rule's enforcement takes precedence.

**Check Independence.** Each of the 21 checks is evaluated independently.
A finding in one check does not suppress or alter evaluation of other
checks. The full findings list is always reported.

**Prompt Template Handling.** When reviewing prompt templates, template
variables are evaluated for naming consistency (S-5) but are not expanded.
The review evaluates the template as-is, since runtime variable values are
not available at review time.

**Severity Escalation.** Severity levels are fixed per check and do not
escalate based on count. Ten P3 findings do not become a P1. However,
patterns of P3 findings across multiple prompts may indicate a systemic
issue that should be addressed at a higher level.
