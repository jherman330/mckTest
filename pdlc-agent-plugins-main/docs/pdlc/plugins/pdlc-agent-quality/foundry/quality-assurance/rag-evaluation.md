# Feature Blueprint: RAG Evaluation

**Feature:** RAG Evaluation
**Plugin:** `pdlc-agent-quality`
**Requirement:** `docs/pdlc/plugins/pdlc-agent-quality/requirements/quality-assurance/rag-evaluation.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

RAG Evaluation is a metrics-driven quality framework for
Retrieval-Augmented Generation pipelines, delivered through the
`pdlc-rag-quality` skill and the `pdlc-context-management` rule. The skill defines
14 metrics across three quality tiers -- Retrieval Quality (5 metrics),
Context Quality (4 metrics), and Answer Quality (5 metrics) -- each with
concrete thresholds and pass/fail gates (REQ-REVAL-001 through
REQ-REVAL-003). The framework requires a labeled evaluation dataset of at
least 50 triples (REQ-REVAL-004), performs structured failure-mode
analysis that traces failures to specific pipeline stages (REQ-REVAL-005),
and enforces runtime context constraints via the `pdlc-context-management` rule
(REQ-REVAL-006).

The design maps directly to the RAG pipeline stages: Documents, Chunking,
Embedding, Index, Query, Retrieve, Rerank, Augment, Generate. Each metric
targets a specific stage, enabling precise diagnosis when quality
degrades.

---

## Solution Design

### Architecture

The feature consists of two components: a skill for on-demand evaluation
and a rule for continuous runtime enforcement.

| Component | Type | Scope | Source File |
|-----------|------|-------|-------------|
| RAG Quality Skill | Skill (on-demand) | 14 metrics, failure analysis, report | `skills/pdlc-rag-quality/SKILL.md` |
| Context Management Rule | Rule (always-on) | 14 constraints (5 MUST, 4 MUST NOT, 5 SHOULD) | `rules/pdlc-context-management.md` |

```mermaid
flowchart LR
    subgraph Pipeline
        A[Documents] --> B[Chunking] --> C[Embedding] --> D[Index]
        E[Query] --> F[Retrieve] --> G[Rerank] --> H[Augment] --> I[Generate]
    end

    subgraph Metrics
        J[R-1..R-5: Retrieval Quality]
        K[C-1..C-4: Context Quality]
        L[A-1..A-5: Answer Quality]
    end

    F -.->|measured by| J
    H -.->|measured by| K
    I -.->|measured by| L
```

**Evaluation flow (REQ-REVAL-001 through REQ-REVAL-003):**

```mermaid
sequenceDiagram
    participant E as Evaluator
    participant D as Eval Dataset
    participant P as RAG Pipeline

    E->>D: Load eval_dataset.jsonl (>= 50 triples)
    loop Each triple (query, expected_answer, sources)
        E->>P: Submit query
        P->>E: Return (retrieved_docs, context, answer)
        E->>E: Compute R-1..R-5 (retrieval vs. sources)
        E->>E: Compute C-1..C-4 (context quality)
        E->>E: Compute A-1..A-5 (answer vs. expected)
    end
    E->>E: Aggregate metrics
    E->>E: Run failure-mode analysis
    E->>E: Generate report with verdict
```

### Retrieval Quality Metrics

Implements REQ-REVAL-001.

| Metric | ID | Formula | Target | Pipeline Stage | AC |
|--------|----|---------|--------|----------------|-----|
| Recall@k | R-1 | relevant_retrieved / total_relevant at k=10 | > 0.85 | Retrieve | AC-001.1 |
| Precision@k | R-2 | relevant_retrieved / k at k=10 | > 0.70 | Retrieve | AC-001.2 |
| MRR | R-3 | mean(1/rank_of_first_relevant) | > 0.75 | Retrieve + Rerank | AC-001.3 |
| P95 Latency | R-4 | 95th percentile retrieval time | < 500ms | Retrieve | AC-001.4 |
| Empty Retrieval Rate | R-5 | queries_with_no_results / total_queries | < 5% | Retrieve + Index | AC-001.5 |

**R-1 and R-2 tradeoff:** Increasing retrieval k improves recall but
degrades precision (more noise). R-5 captures the edge case where
retrieval returns nothing -- a different failure mode from low recall.

**R-3 (MRR) and reranking:** MRR measures whether the most relevant
document is ranked first. If MRR is low but Recall is high, the retrieval
stage is finding relevant documents but ranking them poorly -- the fix is
to add or tune a reranker, not to change the embedding model.

### Context Quality Metrics

Implements REQ-REVAL-002.

| Metric | ID | Measurement | Target | Pipeline Stage | AC |
|--------|----|-------------|--------|----------------|-----|
| Context Relevance | C-1 | LLM-as-judge score | > 3.5/5 | Augment | AC-002.1 |
| Context Completeness | C-2 | Sufficient info to answer? | > 80% | Augment | AC-002.2 |
| Context Noise | C-3 | Irrelevant chunks / total chunks | < 20% | Retrieve + Rerank | AC-002.3 |
| Chunk Boundary Quality | C-4 | No mid-sentence/mid-concept splits | Pass/Fail | Chunking | AC-002.4 |

**C-1 LLM-as-judge protocol (AC-REVAL-002.1):**

The judge model receives the query and retrieved context, then scores
relevance on a 1-5 scale. The judge model should be calibrated against
human ratings on a held-out set before first use. Recalibration is
required when the judge model is upgraded.

**C-4 Chunk boundary quality (AC-REVAL-002.4):**

Chunk boundary issues are root causes for C-1 and C-2 failures. A chunk
that splits mid-sentence loses coherence; a chunk that splits mid-concept
forces the model to reason across chunk boundaries. C-4 evaluates the
chunking stage independently.

### Answer Quality Metrics

Implements REQ-REVAL-003.

| Metric | ID | Measurement | Target | Pipeline Stage | AC |
|--------|----|-------------|--------|----------------|-----|
| Faithfulness | A-1 | Grounded in context, no hallucination | > 95% | Generate | AC-003.1 |
| Answer Relevance | A-2 | Addresses user's actual question | > 90% | Generate | AC-003.2 |
| Completeness | A-3 | Covers all aspects when context allows | > 85% | Generate | AC-003.3 |
| Citation Accuracy | A-4 | Sources point to actual retrieved docs | 100% | Generate | AC-003.4 |
| Abstention Rate | A-5 | Says "I don't know" when appropriate | > 80% | Generate | AC-003.5 |

**A-1 Faithfulness (AC-REVAL-003.1):**

Faithfulness measures whether every factual claim in the answer is
supported by the retrieved context. A claim that extends beyond context --
even if factually correct -- is counted as unfaithful, because the model
cannot verify it from the provided evidence.

**A-4 Citation Accuracy (AC-REVAL-003.4):**

Citation accuracy requires 100% -- every cited source must correspond to
an actually retrieved document. This threshold is non-negotiable because
fabricated citations undermine the entire trust model of RAG. If the model
attributes information to a source that was not retrieved, users cannot
verify the claim.

**A-5 Abstention (AC-REVAL-003.5):**

Abstention is measured only on queries labeled as unanswerable in the
evaluation dataset. The 80% target acknowledges that abstention detection
is imperfect, but a model that fabricates answers to unanswerable
questions more than 20% of the time represents a hallucination risk.

### Evaluation Dataset

Implements REQ-REVAL-004.

| Requirement | Constraint | AC |
|-------------|-----------|-----|
| Minimum size | >= 50 labeled triples | AC-004.1 |
| Coverage | All document types and topic areas | AC-004.2 |
| Adversarial queries | Out-of-scope, ambiguous, unanswerable | AC-004.3 |
| Storage and lifecycle | `tests/rag/eval_dataset.jsonl`, updated quarterly | AC-004.4 |

**Dataset schema:**

```json
{
  "query": "string — the test query",
  "expected_answer": "string — the reference answer",
  "sources": ["string — source document identifiers"],
  "category": "string — normal | adversarial | unanswerable",
  "topic": "string — topic area for coverage analysis"
}
```

Adversarial queries should comprise at least 20% of the dataset to ensure
edge-case coverage. The dataset grows proportionally with the document
collection -- 50 is a floor, not a ceiling.

### Failure Mode Analysis

Implements REQ-REVAL-005.

When a metric falls below its threshold, the system traces the failure to
a specific pipeline stage and recommends a targeted fix:

| Failure Mode | Trigger Metric | Pipeline Stage | Root Cause | Recommended Fix | AC |
|-------------|---------------|---------------|-----------|-----------------|-----|
| Low Recall | R-1 < 0.85 | Retrieve | Embedding mismatch, poor chunking | Adjust embedding model, tune chunk size/overlap | AC-005.1 |
| Low Precision | R-2 < 0.70 | Retrieve | k too high, no reranking | Add reranker, reduce k, improve query | AC-005.2 |
| Hallucination | A-1 < 95% | Generate | Model generates beyond context | Add "only use provided context" instruction, lower temperature | AC-005.3 |
| Citation Error | A-4 < 100% | Generate | Chunk metadata lost | Preserve source metadata through pipeline | AC-005.4 |
| Empty Retrieval | R-5 > 5% | Retrieve + Index | Index stale, embedding drift | Reindex, verify collection, check query embedding | AC-005.5 |

```mermaid
flowchart TD
    A[Metric Below Threshold] --> B{Which metric?}
    B -->|R-1 low| C[Diagnose: Low Recall]
    B -->|R-2 low| D[Diagnose: Low Precision]
    B -->|A-1 low| E[Diagnose: Hallucination]
    B -->|A-4 < 100%| F[Diagnose: Citation Error]
    B -->|R-5 high| G[Diagnose: Empty Retrieval]
    C --> H[Fix: Embedding model / chunk size]
    D --> I[Fix: Reranker / reduce k]
    E --> J[Fix: Context-only instruction / temperature]
    F --> K[Fix: Preserve source metadata]
    G --> L[Fix: Reindex / verify collection]
```

### Context Management Rule Design

Implements REQ-REVAL-006.

The `pdlc-context-management` rule enforces runtime constraints that prevent
context-related failures before they reach evaluation.

**MUST constraints (AC-REVAL-006.1):**

| # | Constraint | Prevents |
|---|-----------|----------|
| 1 | Context window utilization monitored per request | Silent truncation |
| 2 | Summarize when context exceeds 80% of model limit | Context overflow |
| 3 | No secrets, API keys, or connection strings in context | Data exposure |
| 4 | System prompt token count budgeted separately | Prompt crowding |
| 5 | RAG-retrieved content includes source attribution | Citation failures |

**MUST NOT constraints (AC-REVAL-006.2):**

| # | Constraint | Prevents |
|---|-----------|----------|
| 1 | No full conversation history when summary suffices | Wasted context |
| 2 | No verbatim large document embedding | Context overflow |
| 3 | No context-window-as-state reliance | State loss |
| 4 | No debug/trace information in production context | Noise, exposure |

**SHOULD practices (AC-REVAL-006.3):**

| # | Practice | Benefit |
|---|----------|---------|
| 1 | Per-conversation token tracking | Cost visibility |
| 2 | Priority-ordered context assembly | Quality prioritization |
| 3 | Matching embedding models (index vs. query) | Retrieval accuracy |
| 4 | Context slot reclamation | Efficiency |
| 5 | Quarterly compression technique evaluation | Continuous improvement |

---

## System Contracts

### Contract: Metric Independence

**Parties:** Evaluation orchestrator → Per-metric evaluators
**Invariant:** Each of the 14 metrics is evaluated independently. A
failure in Retrieval Quality does not prevent Answer Quality evaluation.
The full report is always produced.
**Violation behavior:** If a metric evaluator errors, the metric is
recorded as "unable to evaluate" and does not affect other metrics.
**Requirements:** REQ-REVAL-001 through REQ-REVAL-003

### Contract: Citation Accuracy Threshold Immutability

**Parties:** Configuration → Metric thresholds
**Invariant:** The Citation Accuracy (A-4) threshold is 100% and shall
never be configured to a lower value.
**Violation behavior:** If configuration attempts to set A-4 below 100%,
the system ignores the override and uses 100%.
**Requirements:** REQ-REVAL-003 (AC-003.4)

### Contract: Evaluation Dataset Minimum

**Parties:** Evaluation orchestrator → Dataset loader
**Invariant:** The evaluation dataset must contain at least 50 labeled
triples. If fewer are present, the evaluation refuses to run.
**Violation behavior:** If the dataset contains fewer than 50 triples,
the evaluation reports an error and does not produce metrics.
**Requirements:** REQ-REVAL-004 (AC-004.1)

### Contract: Failure-Mode Traceability

**Parties:** Failure analyzer → Pipeline stage map
**Invariant:** Every metric failure is traced to a specific pipeline stage
with a root cause and recommended fix. The report never contains a failure
without diagnosis.
**Violation behavior:** If tracing fails, the report includes the metric
failure with a "unable to diagnose" note.
**Requirements:** REQ-REVAL-005

---

## Architecture Decision Records

### ADR-REVAL-01: Stage-Mapped Metrics Over End-to-End Scoring

**Context:** RAG pipeline quality can be measured end-to-end (answer
quality only) or per-stage (retrieval, context, answer separately).

**Decision:** Map each metric to a specific pipeline stage rather than
using aggregate end-to-end scores.

**Rationale:** (1) Per-stage metrics enable targeted diagnosis -- a low
faithfulness score points to the generation stage, not the retrieval stage.
(2) End-to-end scores obscure root causes -- a low answer quality score
could be caused by bad retrieval, bad context assembly, or bad generation.
(3) The failure-mode analysis (REQ-REVAL-005) requires stage-level
attribution, which is only possible with stage-mapped metrics.

**Trade-off:** More metrics to compute and maintain. The 14-metric set
balances comprehensiveness with manageability.

**Grounding:** REQ-REVAL-001, REQ-REVAL-002, REQ-REVAL-003, REQ-REVAL-005

### ADR-REVAL-02: LLM-as-Judge for Context Relevance

**Context:** Context relevance cannot be measured by deterministic string
matching. It requires semantic judgment about whether retrieved content is
useful for answering a specific query.

**Decision:** Use LLM-as-judge scoring for Context Relevance (C-1), with
calibration against human ratings before first use.

**Rationale:** (1) LLM-as-judge provides scalable semantic evaluation
that correlates with human judgment when properly calibrated. (2) Human
evaluation at this scale (50+ queries x multiple chunks) is impractical
for regular evaluation cycles. (3) Calibration against human ratings
provides a reliability baseline; recalibration on model upgrade maintains
accuracy.

**Trade-off:** LLM-as-judge scores are model-dependent. A model upgrade
could shift scores, requiring recalibration. The calibration protocol
mitigates this risk.

**Grounding:** REQ-REVAL-002 (AC-002.1)

### ADR-REVAL-03: 100% Citation Accuracy as Non-Negotiable

**Context:** Most quality thresholds allow some margin (e.g., Recall > 0.85).
The question is whether Citation Accuracy should also have margin.

**Decision:** Citation Accuracy requires 100%. No margin is acceptable.

**Rationale:** (1) A fabricated citation is worse than no citation -- it
gives users false confidence in an unverifiable claim. (2) Citation errors
are deterministic failures in metadata handling, not probabilistic model
behavior. They indicate a pipeline bug, not a quality tradeoff. (3) The
fix is always to preserve source metadata through the pipeline, which is a
one-time infrastructure fix, not an ongoing tuning problem.

**Trade-off:** Strict enforcement may cause FAILs during pipeline
development when metadata propagation is not yet complete. This is the
intended behavior -- it forces the pipeline to be built correctly from the
start.

**Grounding:** REQ-REVAL-003 (AC-003.4)

### ADR-REVAL-04: Minimum 50-Triple Evaluation Dataset

**Context:** Smaller datasets produce unreliable metrics due to high
variance. Larger datasets are expensive to label and maintain.

**Decision:** Require a minimum of 50 labeled triples, with at least 20%
adversarial queries.

**Rationale:** (1) 50 triples provide sufficient statistical power for the
14 metrics at the configured thresholds. (2) The 20% adversarial minimum
ensures edge cases (out-of-scope, ambiguous, unanswerable) are
represented. (3) The quarterly update cadence (AC-004.4) keeps the dataset
aligned with the evolving document collection.

**Trade-off:** 50 triples may be insufficient for very diverse document
collections. The requirement specifies 50 as a floor, not a ceiling --
datasets should grow proportionally with collection size.

**Grounding:** REQ-REVAL-004

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-REVAL-001 | Retrieval Quality Metrics | Full -- all ACs addressed |
| REQ-REVAL-002 | Context Quality Metrics | Full -- all ACs addressed |
| REQ-REVAL-003 | Answer Quality Metrics | Full -- all ACs addressed |
| REQ-REVAL-004 | Evaluation Dataset | Full -- all ACs addressed |
| REQ-REVAL-005 | Failure Mode Analysis | Full -- all ACs addressed |
| REQ-REVAL-006 | Context Management Rule Design | Full -- all ACs addressed |
