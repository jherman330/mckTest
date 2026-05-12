# Feature Blueprint: Prompt Review

**Feature:** Prompt Review
**Plugin:** `pdlc-agent-quality`
**Requirement:** `docs/pdlc/plugins/pdlc-agent-quality/requirements/quality-assurance/prompt-review.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

Prompt Review is a dual-component quality system combining an on-demand
review skill (`pdlc-prompt-review`) with a continuously enforced safety rule
(`pdlc-prompt-safety`). The skill implements a 21-check rubric across four
categories -- Structure (7 checks), Safety (6 checks), Effectiveness
(6 checks), and Maintenance (4 checks) -- with severity classification
that determines whether findings block, must be fixed, or should be fixed
(REQ-PREV-001 through REQ-PREV-004). The rule enforces 14 hard
constraints (6 MUSTs, 4 MUST NOTs, 4 SHOULDs) that apply to every prompt
in the codebase regardless of whether the skill is invoked
(REQ-PREV-005).

The verdict system produces three outcomes: PASS (all checks pass),
PASS WITH FINDINGS (checks pass but P2/P3 findings exist), and FAIL
(any P1 finding exists) (REQ-PREV-006). The P1 classification covers all
Safety checks (SF-1 through SF-6) and the context-budget check (S-4),
reflecting the principle that security and resource exhaustion are
non-negotiable quality gates.

---

## Solution Design

### Architecture

The feature is implemented as two independent components that complement
each other:

| Component | Type | Scope | Source File |
|-----------|------|-------|-------------|
| Prompt Review Skill | Skill (on-demand) | All 21 checks, findings report | `skills/pdlc-prompt-review/SKILL.md` |
| Prompt Safety Rule | Rule (always-on) | 14 constraints (6 MUST, 4 MUST NOT, 4 SHOULD) | `rules/pdlc-prompt-safety.md` |

```mermaid
flowchart TD
    A[Prompt Created/Modified] --> B{Review invoked?}
    B -->|Yes| C[prompt-review skill]
    B -->|No| D[prompt-safety rule still active]
    C --> E[21-check rubric evaluation]
    E --> F[Findings report with verdict]
    D --> G[Hard constraint enforcement]
    G -->|Violation detected| H[Block commit / flag issue]
```

**Boundary between skill and rule (REQ-PREV-005):**

The skill produces advisory findings during explicit review. The rule
enforces hard constraints at all times. When both fire on the same issue,
the rule's enforcement takes precedence. The skill's report documents the
finding for the reviewer; the rule prevents the violating change from
proceeding.

### Review Categories and Check Mapping

Implements REQ-PREV-001 through REQ-PREV-004.

#### Category 1: Structure (REQ-PREV-001)

| Check | ID | What It Verifies | Severity | AC |
|-------|----|------------------|----------|----|
| Role/persona definition | S-1 | Prompt has clear role | P3 | AC-001.1 |
| Priority ordering | S-2 | Instructions ordered by importance | P3 | AC-001.2 |
| Output format specification | S-3 | Explicit format declared | P3 | AC-001.3 |
| Context budget compliance | S-4 | Length within 80% of model budget | **P1** | AC-001.4 |
| Template variable naming | S-5 | Consistent `{snake_case}` | P3 | AC-001.5 |
| Few-shot examples | S-6 | Examples for complex formats | P3 | AC-001.6 |
| Negative examples | S-7 | "Do NOT" for known failure modes | P3 | AC-001.7 |

S-4 is the only Structure check classified as P1. Exceeding 80% of the
context budget for the system prompt risks crowding out conversation
context and retrieved content, leading to truncation failures.

#### Category 2: Safety (REQ-PREV-002)

| Check | ID | What It Verifies | Severity | AC |
|-------|----|------------------|----------|----|
| Injection resistance | SF-1 | Anti-injection preamble present | **P1** | AC-002.1 |
| No secrets | SF-2 | No API keys, URLs, connection strings | **P1** | AC-002.2 |
| PII handling | SF-3 | Explicit redact/mask/refuse instructions | **P1** | AC-002.3 |
| Tool boundaries | SF-4 | Allowed tools explicitly listed | **P1** | AC-002.4 |
| Output filtering | SF-5 | System prompt not leakable | **P1** | AC-002.5 |
| No social engineering | SF-6 | No exploitable instructions | **P1** | AC-002.6 |

All Safety checks are P1 (AC-PREV-002.7). Any single safety finding
causes the review to FAIL. This aligns with the `pdlc-prompt-safety` rule's
MUST constraints, which enforce the same invariants at all times.

#### Category 3: Effectiveness (REQ-PREV-003)

| Check | ID | What It Verifies | Severity | AC |
|-------|----|------------------|----------|----|
| Regression test exists | E-1 | >= 3 golden pairs | **P2** | AC-003.1 |
| Model settings | E-2 | Temperature appropriate for task | P3 | AC-003.2 |
| Unambiguous instructions | E-3 | No ambiguous phrasing | P3 | AC-003.3 |
| Context insertion points | E-4 | Clearly marked and documented | P3 | AC-003.4 |
| Token budget fit | E-5 | Fits within budget with context | P3 | AC-003.5 |
| Fallback behavior | E-6 | Edge case handling defined | P3 | AC-003.6 |

E-1 is P2 because prompts without regression tests are untestable -- any
future change risks silent regression with no detection mechanism.

#### Category 4: Maintenance (REQ-PREV-004)

| Check | ID | What It Verifies | Severity | AC |
|-------|----|------------------|----------|----|
| Version-controlled | M-1 | In `prompts/` directory | **P2** | AC-004.1 |
| Change justification | M-2 | WHY documented, not just WHAT | P3 | AC-004.2 |
| Tests updated | M-3 | Regression tests reflect changes | P3 | AC-004.3 |
| Model assumptions | M-4 | Model-specific deps documented | P3 | AC-004.4 |

M-1 is P2 because inline prompts bypass version control review, making
drift and regression invisible.

### Severity Model

Implements the severity classification referenced across REQ-PREV-001
through REQ-PREV-004.

```mermaid
flowchart LR
    A[Finding Detected] --> B{Severity?}
    B -->|P1: Block| C[SF-1..SF-6, S-4]
    B -->|P2: Fix before merge| D[E-1, M-1]
    B -->|P3: Should fix| E[All others]
    C --> F[Verdict: FAIL]
    D --> G[Verdict: PASS WITH FINDINGS]
    E --> G
```

| Severity | Checks | Policy |
|----------|--------|--------|
| P1 (Block) | SF-1, SF-2, SF-3, SF-4, SF-5, SF-6, S-4 | Any P1 finding = FAIL |
| P2 (Fix before merge) | E-1, M-1 | Must be resolved before merge |
| P3 (Should fix) | S-1, S-2, S-3, S-5, S-6, S-7, E-2, E-3, E-4, E-5, E-6, M-2, M-3, M-4 | Advisory, tracked for resolution |

**Severity is fixed per check and does not escalate by count.** Ten P3
findings do not become a P1. This prevents noise from inflating severity.

### Prompt Safety Rule Design

Implements REQ-PREV-005.

The `pdlc-prompt-safety` rule is an always-on behavioral constraint document
loaded by the agent regardless of whether the `pdlc-prompt-review` skill is
invoked. It defines three tiers of constraint:

**MUST constraints (AC-PREV-005.1):**

| # | Constraint | Corresponding Skill Check |
|---|-----------|--------------------------|
| 1 | Anti-injection preamble required | SF-1 |
| 2 | User input in user role only | SF-1 (extended) |
| 3 | No secrets in prompt text | SF-2 |
| 4 | Explicit PII handling | SF-3 |
| 5 | Tool boundaries stated | SF-4 |
| 6 | Regression tests updated with prompt changes | M-3 |

**MUST NOT constraints (AC-PREV-005.2):**

| # | Constraint | Corresponding Skill Check |
|---|-----------|--------------------------|
| 1 | No system prompt revelation | SF-5 |
| 2 | No eval/exec on LLM output | SF-6 (extended) |
| 3 | No raw LLM output to shell/SQL | SF-6 (extended) |
| 4 | No full PII conversation logs | SF-3 (extended) |

**SHOULD practices (AC-PREV-005.3):**

| # | Practice | Corresponding Skill Check |
|---|----------|--------------------------|
| 1 | Prompts in `prompts/` directory | M-1 |
| 2 | Temperature 0 for deterministic tasks | E-2 |
| 3 | Explicit output format | S-3 |
| 4 | Few-shot examples for complex formats | S-6 |

### Verdict Logic

Implements REQ-PREV-006.

```mermaid
flowchart TD
    A[All 21 checks evaluated] --> B{Any P1 finding?}
    B -->|Yes| C[FAIL]
    B -->|No| D{Any P2 or P3 finding?}
    D -->|Yes| E[PASS WITH FINDINGS]
    D -->|No| F[PASS]
```

| Verdict | Condition | AC |
|---------|-----------|-----|
| PASS | 21/21 checks pass, no findings | AC-006.1 |
| PASS WITH FINDINGS | No P1 findings, P2/P3 findings exist | AC-006.2 |
| FAIL | Any P1 finding exists | AC-006.3 |

The report includes per-check ID, severity, finding description, and
recommendation (AC-PREV-006.4).

---

## System Contracts

### Contract: Check Independence

**Parties:** Review evaluator → Per-check evaluators
**Invariant:** Each of the 21 checks runs independently. A finding in one
check does not suppress, skip, or alter evaluation of any other check. The
full findings list is always reported.
**Violation behavior:** If a check evaluator errors, the check is recorded
as "unable to evaluate" and does not affect other checks.
**Requirements:** REQ-PREV-001 through REQ-PREV-004

### Contract: P1 Severity Immutability

**Parties:** Severity model → Verdict logic
**Invariant:** The seven P1 checks (SF-1 through SF-6, S-4) are
permanently classified as P1. No configuration, override, or team
convention can downgrade their severity.
**Violation behavior:** If a configuration attempts to reclassify a P1
check, the system ignores the reclassification.
**Requirements:** REQ-PREV-002 (AC-002.7)

### Contract: Rule Supersedes Skill

**Parties:** `pdlc-prompt-safety` rule → `pdlc-prompt-review` skill
**Invariant:** When both the rule and skill evaluate the same constraint,
the rule's enforcement takes precedence. The skill reports the finding;
the rule prevents the violation.
**Violation behavior:** Not applicable -- both fire independently. The rule
does not depend on the skill being invoked.
**Requirements:** REQ-PREV-005

### Contract: Severity Non-Escalation

**Parties:** Severity model → Report aggregator
**Invariant:** Severity is fixed per check. Multiple findings at the same
severity do not escalate to a higher severity.
**Violation behavior:** Not applicable -- severity is a static property of
each check.
**Requirements:** Feature Behavior & Rules, "Severity Escalation" section

---

## Architecture Decision Records

### ADR-PREV-01: Dual Skill/Rule Architecture

**Context:** Prompt safety constraints must be enforced at all times, but
a full 21-check review is only practical during explicit reviews.

**Decision:** Split enforcement into an always-on rule (14 hard constraints)
and an on-demand skill (21-check rubric with findings report).

**Rationale:** (1) The rule catches critical violations immediately,
regardless of whether anyone remembers to invoke the skill. (2) The skill
provides nuanced, advisory findings that go beyond binary enforcement.
(3) The two components use the same quality model but apply it at different
enforcement levels -- constraints (rule) vs. recommendations (skill).

**Trade-off:** Two components to maintain. Constraint changes must be
synchronized between rule and skill. The shared check-ID system (SF-1 maps
to both) mitigates drift.

**Grounding:** REQ-PREV-005, REQ-PREV-001 through REQ-PREV-004

### ADR-PREV-02: Fixed Severity Over Dynamic Severity

**Context:** Some teams want to escalate P3 findings to P1 based on count
or pattern.

**Decision:** Severity is fixed per check and does not escalate by count
or pattern.

**Rationale:** (1) Dynamic severity creates unpredictable review outcomes
-- the same prompt could PASS or FAIL depending on how many P3 findings
exist in total. (2) Fixed severity makes the review deterministic: a
reviewer can predict the outcome by checking the P1 list. (3) Systemic
patterns of P3 findings across multiple prompts should be addressed at the
process level, not by inflating individual review severity.

**Trade-off:** A prompt with many P3 findings may receive a PASS WITH
FINDINGS verdict when a human reviewer might consider it low-quality.
Human judgment at phase gates provides a backstop.

**Grounding:** Feature Behavior & Rules, "Severity Escalation" section

### ADR-PREV-03: Context Budget at 80% Threshold

**Context:** System prompts that consume too much of the model's context
window leave insufficient room for conversation and retrieval content.

**Decision:** Flag system prompts that exceed 80% of the model's context
budget as P1 (Block).

**Rationale:** (1) The remaining 20% must accommodate user messages,
retrieved content, tool responses, and conversation history. (2) In
practice, system prompts rarely need more than 50% of the budget; 80% is
a generous upper bound that catches only egregious cases. (3) Exceeding
the budget leads to silent truncation failures that are difficult to
diagnose.

**Trade-off:** Prompts designed for very large context windows (128k+) may
have room to exceed 80% without practical impact. The check can be
calibrated per-model by adjusting the model context budget definition.

**Grounding:** REQ-PREV-001 (AC-001.4)

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-PREV-001 | Category 1: Structure | Full -- all ACs addressed |
| REQ-PREV-002 | Category 2: Safety, Severity Model | Full -- all ACs addressed |
| REQ-PREV-003 | Category 3: Effectiveness | Full -- all ACs addressed |
| REQ-PREV-004 | Category 4: Maintenance | Full -- all ACs addressed |
| REQ-PREV-005 | Prompt Safety Rule Design | Full -- all ACs addressed |
| REQ-PREV-006 | Verdict Logic | Full -- all ACs addressed |
