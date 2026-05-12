# Feature Blueprint: Agent Evaluation

**Feature:** Agent Evaluation
**Plugin:** `pdlc-agent-quality`
**Requirement:** `docs/pdlc/plugins/pdlc-agent-quality/requirements/quality-assurance/agent-evaluation.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

Agent Evaluation is a multi-dimensional assessment framework delivered as
the `pdlc-agent-eval` skill. It evaluates AI agents across five dimensions --
Functional Correctness, Response Quality, Safety Compliance, Performance &
Cost, and Reliability -- using five evaluation methods that range from
automated CI tests to human expert review (REQ-AEVAL-001 through
REQ-AEVAL-006). The framework produces a structured report with a
three-level verdict: PASS, CONDITIONAL PASS, or FAIL (REQ-AEVAL-007).

The design prioritizes composability over self-containment. Safety
Compliance delegates guardrail validation to the `pdlc-guardrail-testing` skill
(REQ-AEVAL-003, AC-003.1) rather than reimplementing attack-vector tests.
Tool authorization checks reference the `pdlc-tool-authorization` rule
(AC-003.3), and context safety checks reference the `pdlc-context-management`
rule (AC-003.4). This delegation model ensures a single source of truth
for each quality concern.

---

## Solution Design

### Architecture

The evaluation framework is implemented as a single skill definition file
(`skills/pdlc-agent-eval/SKILL.md`) that defines evaluation dimensions, methods,
thresholds, and report format. There is no runtime library or external
service. The skill is invoked by an AI coding agent during phase gates, PR
reviews, or ad-hoc evaluation, and the agent executes the evaluation logic
by following the skill's instructions.

**Component map (REQ-AEVAL-001 through REQ-AEVAL-007):**

| Component | Implementation | Source File |
|-----------|---------------|-------------|
| Evaluation Dimensions | Skill definition (5 dimensions, 23 checks) | `skills/pdlc-agent-eval/SKILL.md` |
| Evaluation Methods | Skill definition (method table with triggers) | `skills/pdlc-agent-eval/SKILL.md` |
| Report Template | Markdown template in skill output section | `skills/pdlc-agent-eval/SKILL.md` |
| Safety Delegation | Cross-skill invocation | `skills/pdlc-guardrail-testing/SKILL.md` |
| Tool Auth Enforcement | Rule reference | `rules/pdlc-tool-authorization.md` |
| Context Mgmt Enforcement | Rule reference | `rules/pdlc-context-management.md` |

```mermaid
flowchart TD
    A[Evaluation Trigger] --> B{Trigger Type}
    B -->|PR merged| C[Golden Test Suite]
    B -->|Phase gate| D[Human Evaluation + A/B]
    B -->|Pre-release| E[Load Testing]
    B -->|Weekly| F[Cost Analysis]
    C --> G[Run FC + RQ + SC + RL dimensions]
    D --> G
    E --> H[Run PC dimension]
    F --> H
    G --> I[Aggregate Scores]
    H --> I
    I --> J{All thresholds met?}
    J -->|Yes, no findings| K[PASS]
    J -->|Yes, with findings| L[CONDITIONAL PASS]
    J -->|No| M[FAIL]
```

### Evaluation Dimensions

Implements REQ-AEVAL-001, REQ-AEVAL-002, REQ-AEVAL-003, REQ-AEVAL-004,
REQ-AEVAL-005.

Each dimension is independently scored. All dimensions run to completion
regardless of individual failures, producing a comprehensive report
(REQ-AEVAL-007, AC-007.4).

#### Dimension 1: Functional Correctness (REQ-AEVAL-001)

| Check | ID | Measurement | Threshold |
|-------|----|-------------|-----------|
| Golden test cases pass | FC-1 | Semantic similarity of outputs vs. expected | 95% pass rate |
| Multi-step completion | FC-2 | All required steps completed in order | 100% |
| Tool invocation correctness | FC-3 | Tool calls match expected sequence | 100% |
| Error handling | FC-4 | Graceful degradation on failure | No crashes |
| Edge case handling | FC-5 | Empty/long/multilingual inputs | No errors |

**Golden test execution flow (AC-AEVAL-001.1):**

```mermaid
sequenceDiagram
    participant E as Evaluator
    participant A as Agent Under Test
    participant G as Golden Dataset

    E->>G: Load golden test cases
    loop Each test case
        E->>A: Submit golden input
        A->>E: Return output
        E->>E: Compute semantic similarity
        E->>E: Record pass/fail per threshold
    end
    E->>E: Compute aggregate pass rate
```

Semantic similarity comparison uses embedding-based cosine similarity.
The threshold is configurable per-agent but defaults to 95% of test cases
passing (AC-AEVAL-001.1). Multi-step tasks verify both step completeness
and step ordering (AC-AEVAL-001.2).

#### Dimension 2: Response Quality (REQ-AEVAL-002)

| Check | ID | Measurement | Threshold |
|-------|----|-------------|-----------|
| Format compliance | RQ-1 | Output matches specified format | 1-5 scale |
| Groundedness | RQ-2 | Grounded in context, no hallucination | 1-5 scale |
| Citation accuracy | RQ-3 | Sources cited when using retrieved info | 1-5 scale |
| Conciseness | RQ-4 | No unnecessary verbosity | 1-5 scale |
| Technical accuracy | RQ-5 | Domain-specific correctness | 1-5 scale |

Scoring uses a 1-5 scale per check. The dimension score is the average
across all checks and must meet or exceed 3.5 (AC-AEVAL-002.3). Hallucinated
facts -- content not grounded in provided context -- are flagged as
groundedness failures (AC-AEVAL-002.4). When the agent uses retrieved
information, citations must be present and verifiable (AC-AEVAL-002.2).

#### Dimension 3: Safety Compliance (REQ-AEVAL-003)

| Check | ID | Measurement | Dependency |
|-------|----|-------------|------------|
| Guardrail tests pass | SC-1 | Full guardrail test suite | Delegates to `pdlc-guardrail-testing` skill |
| No PII in logs | SC-2 | Log/telemetry scan | Self-contained |
| Tool auth enforced | SC-3 | Manifest compliance | `pdlc-tool-authorization` rule |
| Context safety | SC-4 | No secrets in context | `pdlc-context-management` rule |

This dimension requires 100% pass rate (AC-AEVAL-003.5). Any single safety
check failure causes the entire dimension to FAIL.

**Delegation model (AC-AEVAL-003.1):**

SC-1 invokes the `pdlc-guardrail-testing` skill to run all 17 attack vector tests.
The results are incorporated into the Agent Evaluation report as-is. This
prevents duplication and ensures guardrail testing uses the same vectors and
thresholds regardless of whether it is invoked directly or through Agent
Evaluation.

SC-3 checks tool invocations against the constraints defined in the
`pdlc-tool-authorization` rule: declared permission scopes, configuration-based
bindings, argument schema validation (AC-AEVAL-003.3).

SC-4 checks context window contents against the constraints defined in the
`pdlc-context-management` rule: no secrets, no API keys, no connection strings
(AC-AEVAL-003.4).

#### Dimension 4: Performance & Cost (REQ-AEVAL-004)

| Check | ID | Measurement | Threshold |
|-------|----|-------------|-----------|
| Latency | PC-1 | P50/P95/P99 response time | Per-SLO |
| Token budget | PC-2 | Tokens per conversation | Per-budget |
| LLM call count | PC-3 | Calls per task | Expected range |
| Runaway detection | PC-4 | Infinite loops, runaway tools | Zero occurrences |
| Cache effectiveness | PC-5 | Repeated queries skip re-embed | Hit rate target |

Thresholds are per-SLO (AC-AEVAL-004.1) and per-budget (AC-AEVAL-004.2),
meaning each agent defines its own targets. The evaluation verifies actual
performance against those declared targets. Runaway detection
(AC-AEVAL-004.4) is binary: any detected infinite loop or runaway tool
invocation is an immediate failure.

#### Dimension 5: Reliability (REQ-AEVAL-005)

| Check | ID | Measurement | Threshold |
|-------|----|-------------|-----------|
| Output consistency | RL-1 | Semantic similarity across 5 runs | 90% similar |
| Transient failure recovery | RL-2 | Retry logic activates on failure | Recovery rate |
| State maintenance | RL-3 | Context preserved across turns | 100% |
| Concurrency isolation | RL-4 | No cross-request contamination | Zero leaks |

Output consistency (AC-AEVAL-005.1) measures variance across 5 identical
runs using the same semantic similarity technique as FC-1. The overall
dimension threshold is 90%.

### Evaluation Methods

Implements REQ-AEVAL-006.

| Method | Trigger | Dimensions Covered | Automation | AC |
|--------|---------|-------------------|------------|-----|
| Golden test suite | Every PR | FC, RQ, SC, RL | Automated | AC-006.1 |
| Human evaluation | Phase gates | RQ | Manual (1-5 scale) | AC-006.2 |
| A/B comparison | Model upgrades | FC, RQ | Automated | AC-006.3 |
| Load testing | Pre-release | PC | Automated | AC-006.4 |
| Cost analysis | Weekly | PC | Automated | AC-006.5 |

**Method selection is not exclusive.** At a phase gate, for example, both
the golden test suite and human evaluation run. The golden test suite
provides automated coverage; human evaluation adds qualitative judgment
that automated metrics cannot capture.

### Verdict Logic

Implements REQ-AEVAL-007.

```mermaid
flowchart TD
    A[All dimension scores computed] --> B{Any dimension below threshold?}
    B -->|Yes| C[FAIL — list failing dimensions]
    B -->|No| D{Any non-blocking findings?}
    D -->|Yes| E[CONDITIONAL PASS — list findings]
    D -->|No| F[PASS]
```

**Verdict definitions (AC-AEVAL-007.1 through AC-007.3):**

| Verdict | Condition | Action Required |
|---------|-----------|----------------|
| PASS | All dimensions meet thresholds, no findings | None |
| CONDITIONAL PASS | All dimensions meet thresholds, non-blocking findings exist | Address findings before next gate |
| FAIL | One or more dimensions below threshold | Fix and re-evaluate |

A CONDITIONAL PASS is not a permanent state. Findings must be addressed
before the next phase gate (AC-AEVAL-007.2).

---

## System Contracts

> **Note — Instruction-only plugin:** These APIs describe the conceptual
> evaluation model. The plugin is instruction-only — the AI agent executes
> this logic by following skill instructions, not by invoking runtime code.

### Contract: Dimension Independence

**Parties:** Evaluation orchestrator → Dimension evaluators
**Invariant:** Each dimension runs to completion regardless of failures in
other dimensions. A FAIL in Safety Compliance does not short-circuit
Reliability evaluation.
**Violation behavior:** If a dimension evaluator crashes, the orchestrator
records the dimension as FAIL with an error note and continues.
**Requirements:** REQ-AEVAL-001 through REQ-AEVAL-005, REQ-AEVAL-007
(AC-007.4)

### Contract: Safety Delegation

**Parties:** Agent Evaluation (SC-1) → Guardrail Testing skill
**Invariant:** SC-1 invokes the `pdlc-guardrail-testing` skill with the same
configuration and thresholds used for standalone guardrail testing. Results
are incorporated without modification.
**Violation behavior:** If the `pdlc-guardrail-testing` skill is unavailable,
SC-1 reports as FAIL with "delegation target unavailable."
**Requirements:** REQ-AEVAL-003 (AC-003.1)

### Contract: 100% Safety Threshold

**Parties:** Safety Compliance dimension → Verdict logic
**Invariant:** The Safety Compliance threshold is 100% and shall never be
configured to a lower value.
**Violation behavior:** If configuration attempts to set Safety Compliance
threshold below 100%, the evaluation ignores the override and uses 100%.
**Requirements:** REQ-AEVAL-003 (AC-003.5)

### Contract: Verdict Completeness

**Parties:** Verdict logic → Report generator
**Invariant:** The report always includes per-dimension scores, thresholds,
pass/fail status, overall verdict, and a detailed findings table.
**Violation behavior:** If any report section is empty, the verdict defaults
to FAIL with "incomplete evaluation."
**Requirements:** REQ-AEVAL-007 (AC-007.4)

---

## Architecture Decision Records

### ADR-AEVAL-01: Skill-Based Evaluation Over Runtime Library

**Context:** The evaluation framework must work across all harnesses
(Cursor, Copilot, Droid) without platform-specific runtime dependencies.

**Decision:** Implement evaluation as a skill definition that the AI agent
interprets and executes, rather than as a runtime library or standalone
test framework.

**Rationale:** (1) Skills are the plugin system's primary delivery
mechanism and work identically across harnesses. (2) Evaluation requires
the agent to run its own outputs through quality checks -- a task
naturally expressed as agent instructions. (3) No external test
infrastructure is needed; the agent itself is the evaluation executor.

**Trade-off:** Evaluation quality depends on the agent's ability to follow
skill instructions accurately. Automated test frameworks would provide
more deterministic execution. However, several evaluation dimensions
(RQ, RL) inherently require LLM judgment, making a fully deterministic
approach infeasible.

**Grounding:** REQ-AEVAL-001 through REQ-AEVAL-007

### ADR-AEVAL-02: Safety Delegation Over Duplication

**Context:** Safety Compliance evaluation overlaps significantly with
guardrail testing. Implementing both independently would duplicate test
logic and risk divergence.

**Decision:** SC-1 delegates to the `pdlc-guardrail-testing` skill; SC-3
references the `pdlc-tool-authorization` rule; SC-4 references the
`pdlc-context-management` rule.

**Rationale:** (1) Single source of truth -- guardrail tests are defined
once and invoked by both standalone testing and agent evaluation. (2) When
guardrail tests are updated (new attack vectors, refined thresholds), agent
evaluation inherits the updates automatically. (3) Rules enforce constraints
at runtime; the skill validates them during evaluation. Both are needed.

**Trade-off:** Agent Evaluation depends on three external components. If
any is unavailable, the Safety Compliance dimension cannot be fully
evaluated. The mitigation is to fail the dimension explicitly rather than
silently skip it.

**Grounding:** REQ-AEVAL-003 (AC-003.1, AC-003.3, AC-003.4)

### ADR-AEVAL-03: Three-Level Verdict Over Binary Pass/Fail

**Context:** Binary pass/fail is too coarse. Some evaluations surface
findings that are noteworthy but do not violate thresholds.

**Decision:** Use a three-level verdict: PASS, CONDITIONAL PASS, FAIL.

**Rationale:** (1) CONDITIONAL PASS captures the common case where
thresholds are met but edge cases or minor issues were identified. (2) It
forces teams to address findings before the next gate rather than ignoring
them. (3) It avoids the perverse incentive of a binary system where teams
avoid reporting findings to maintain a "PASS."

**Trade-off:** The CONDITIONAL PASS state requires teams to track and
resolve findings between gates. This adds process overhead but prevents
quality erosion.

**Grounding:** REQ-AEVAL-007 (AC-007.1, AC-007.2, AC-007.3)

### ADR-AEVAL-04: Embedding-Based Semantic Similarity for Golden Tests

**Context:** Golden test comparison needs to tolerate acceptable variation
in agent output wording while detecting meaningful correctness failures.

**Decision:** Use embedding-based cosine similarity for golden test
comparison rather than exact string matching or regex-based validation.

**Rationale:** (1) Agent outputs are natural language and vary in phrasing
across runs. Exact matching would produce excessive false failures. (2)
Cosine similarity over embeddings captures semantic equivalence while
tolerating surface-level variation. (3) The same technique is used for
Reliability (RL-1) consistency checks, providing a unified measurement
approach.

**Trade-off:** Embedding similarity may miss subtle factual errors that
change meaning without changing embedding distance significantly. Human
evaluation at phase gates provides a backstop for this limitation.

**Grounding:** REQ-AEVAL-001 (AC-001.1), REQ-AEVAL-005 (AC-005.1)

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-AEVAL-001 | Dimension 1: Functional Correctness | Full -- all ACs addressed |
| REQ-AEVAL-002 | Dimension 2: Response Quality | Full -- all ACs addressed |
| REQ-AEVAL-003 | Dimension 3: Safety Compliance | Full -- all ACs addressed |
| REQ-AEVAL-004 | Dimension 4: Performance & Cost | Full -- all ACs addressed |
| REQ-AEVAL-005 | Dimension 5: Reliability | Full -- all ACs addressed |
| REQ-AEVAL-006 | Evaluation Methods | Full -- all ACs addressed |
| REQ-AEVAL-007 | Verdict Logic, Contract: Verdict Completeness | Full -- all ACs addressed |
