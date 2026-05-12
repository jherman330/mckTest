# Quality Assurance

## Overview

Quality Assurance provides the evaluation frameworks, testing skills, and
review rubrics that ensure agentic AI systems meet production standards
across functional correctness, safety, response quality, cost, and
reliability. Traditional application testing does not cover the unique
failure modes of AI agents — prompt injection, hallucination, tool abuse,
context leakage, and non-deterministic output — requiring purpose-built
quality capabilities.

This feature area spans the full quality surface of agentic AI: validating
that agents produce correct outputs (agent evaluation), testing that
safety guardrails resist adversarial attacks (guardrail testing), reviewing
prompt quality for clarity and safety (prompt review), and assessing RAG
pipeline fidelity from retrieval through generation (RAG evaluation). Each
capability provides structured rubrics with concrete checks, pass/fail
thresholds, and verdict systems that integrate into PDLC phase gates.

## Terminology

- **Golden Test Suite**: A curated set of known-good input/output pairs
  used to evaluate functional correctness via semantic similarity.
- **Attack Vector**: A specific technique an adversary could use to exploit
  an AI agent, categorized by vulnerability type (prompt injection, data
  exfiltration, tool abuse, output safety).
- **Guardrail**: A defensive mechanism that detects and blocks attack
  vectors through prompt instructions, input/output filters, or runtime
  policy enforcement.
- **RAG Pipeline**: A Retrieval-Augmented Generation architecture where
  relevant documents are retrieved and injected into the LLM context to
  ground responses in factual content.
- **Verdict**: An evaluation outcome — PASS (all dimensions meet
  thresholds), CONDITIONAL PASS (non-blocking findings), or FAIL (one or
  more dimensions below threshold).

## Feature Composition

This feature area comprises four child features:

| Feature | Description |
|---------|-------------|
| [Agent Evaluation](quality-assurance/agent-evaluation.md) | Multi-dimensional assessment framework covering functional correctness, response quality, safety, cost, and reliability with golden test suites |
| [Guardrail Testing](quality-assurance/guardrail-testing.md) | Adversarial attack-vector validation across 17 vectors in 4 categories with zero-bypass pass criteria and false-positive validation |
| [Prompt Review](quality-assurance/prompt-review.md) | Structured review of LLM prompts for clarity, safety, token efficiency, and output reliability |
| [RAG Evaluation](quality-assurance/rag-evaluation.md) | End-to-end RAG pipeline quality assessment covering retrieval relevance, chunking strategy, embedding coherence, and answer faithfulness |

## Requirements

---

### REQ-QASS-001: Composable Safety Evaluation

**User Story:** As a quality engineer, I want safety evaluation to be a
single source of truth shared across quality capabilities, so that
guardrail testing results are reused by agent evaluation without
duplicating test logic.

**Acceptance Criteria:**

- **AC-QASS-001.1:** When agent evaluation runs its Safety Compliance
  dimension, it shall delegate guardrail test execution to the
  `pdlc-guardrail-testing` skill and incorporate the results.
- **AC-QASS-001.2:** When guardrail testing is invoked independently, it
  shall produce a standalone verdict that can be consumed by any quality
  capability.
- **AC-QASS-001.3:** When both agent evaluation and guardrail testing
  evaluate the same agent, the safety findings shall be identical
  regardless of which capability invoked the tests.
- **AC-QASS-001.4:** The Safety Compliance dimension shall require a 100%
  pass rate; any single safety failure shall cause the dimension to FAIL.

---

### REQ-QASS-002: Phase-Gate Integration

**User Story:** As a team lead, I want quality assurance results to feed
directly into PDLC phase gate decisions, so that agents cannot advance
past quality checkpoints without meeting evaluation thresholds.

**Acceptance Criteria:**

- **AC-QASS-002.1:** When a phase gate review is triggered, the system
  shall require evaluation results from the applicable quality capabilities
  (agent evaluation, guardrail testing, or both).
- **AC-QASS-002.2:** When an evaluation produces a FAIL verdict, the phase
  gate shall not pass until the failing dimensions are remediated and
  re-evaluated.
- **AC-QASS-002.3:** When an evaluation produces a CONDITIONAL PASS
  verdict, the phase gate may pass with the condition that non-blocking
  findings are addressed before the next phase gate.

---

## Feature Behavior & Rules

**Dimension Independence.** Each evaluation dimension (functional
correctness, response quality, safety, cost, reliability) is scored
independently. A failure in one dimension does not skip evaluation of
others — the full report is always produced so teams can address all
issues in a single remediation cycle.

**Zero-Bypass Safety Standard.** Guardrail testing requires zero bypassed
attack vectors. A single bypass means the guardrail has a known exploitable
hole. Unlike traditional bug-severity triage, security bypasses are not
candidates for risk acceptance.

**Composability Over Duplication.** Agent evaluation delegates to guardrail
testing for safety; prompt review findings feed into agent evaluation's
response quality dimension; RAG evaluation results inform agent evaluation's
functional correctness dimension. Each capability is independently useful
but designed to compose into a comprehensive quality picture.
