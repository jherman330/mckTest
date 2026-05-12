# RAG Evaluation

## Overview

Retrieval-Augmented Generation (RAG) pipelines introduce a unique class of
quality failures that standard software testing does not address. The
pipeline spans multiple stages -- chunking, embedding, indexing, retrieval,
reranking, augmentation, and generation -- and a defect at any stage
compounds downstream. Low retrieval recall means the model lacks the
information to answer correctly. Poor context quality means retrieved
chunks mislead or confuse the model. Hallucinated answers cite documents
that were never retrieved, or fabricate facts that appear authoritative.
These failures are invisible to end users, who cannot distinguish a
grounded answer from a hallucinated one.

RAG Evaluation provides a metrics-driven quality framework implemented
through the `pdlc-rag-quality` skill and the `pdlc-context-management` rule. The
skill defines 14 metrics across three quality tiers -- Retrieval Quality,
Context Quality, and Answer Quality -- each with concrete thresholds and
failure-mode analysis. The rule enforces runtime context management
constraints that prevent the most common context-related failures.

The framework requires a labeled evaluation dataset of at least 50
query/answer/source triples stored in `tests/rag/eval_dataset.jsonl`.
This dataset covers all document types, includes adversarial queries, and
is updated quarterly or when the document collection changes significantly.

## Terminology

- **RAG Pipeline**: The end-to-end process of retrieving relevant documents,
  augmenting a prompt with their content, and generating an answer grounded
  in that content.
- **Evaluation Dataset**: A JSONL file containing labeled triples of query,
  expected answer, and source document references used to measure pipeline
  quality.
- **Recall@k**: The fraction of relevant documents that appear in the top k
  retrieved results. Measures retrieval completeness.
- **Precision@k**: The fraction of the top k retrieved results that are
  actually relevant. Measures retrieval accuracy.
- **MRR (Mean Reciprocal Rank)**: The average of reciprocal ranks of the
  first relevant document across queries. Measures ranking effectiveness.
- **Faithfulness**: The degree to which a generated answer is grounded in
  retrieved context, with no hallucinated facts.
- **Abstention**: The model's behavior when retrieved context is insufficient
  to answer the query -- correctly saying "I don't know" rather than
  fabricating an answer.
- **Context Noise Ratio**: The proportion of retrieved chunks that are
  irrelevant to the query, measured as a fraction of total retrieved content.

## Requirements

### REQ-REVAL-001: Retrieval Quality Metrics

**User Story:** As a developer building a RAG pipeline, I want to measure
how well my retrieval stage finds relevant documents, so that I can tune
embedding models, chunk sizes, and retrieval parameters.

**Acceptance Criteria:**

- **AC-REVAL-001.1:** When evaluating retrieval, the system shall compute
  Recall@k and compare against a target of greater than 0.85 at k=10.
- **AC-REVAL-001.2:** When evaluating retrieval, the system shall compute
  Precision@k and compare against a target of greater than 0.70 at k=10.
- **AC-REVAL-001.3:** When evaluating retrieval, the system shall compute
  Mean Reciprocal Rank and compare against a target of greater than 0.75.
- **AC-REVAL-001.4:** When evaluating retrieval latency, the system shall
  measure P95 latency and compare against a target of less than 500ms.
- **AC-REVAL-001.5:** When evaluating retrieval, the system shall compute
  the empty retrieval rate and compare against a target of less than 5%.

### REQ-REVAL-002: Context Quality Metrics

**User Story:** As a developer, I want to measure the quality of context
provided to the generation model, so that I can ensure retrieved chunks are
relevant, complete, and not misleading.

**Acceptance Criteria:**

- **AC-REVAL-002.1:** When evaluating context, the system shall score
  context relevance using LLM-as-judge and compare against a target of
  greater than 3.5 out of 5.
- **AC-REVAL-002.2:** When evaluating context, the system shall measure
  context completeness -- whether retrieved chunks contain enough
  information to answer the query -- and compare against a target of
  greater than 80% of test cases.
- **AC-REVAL-002.3:** When evaluating context, the system shall measure
  the context noise ratio and compare against a target of less than 20%.
- **AC-REVAL-002.4:** When evaluating context, the system shall assess
  chunk boundary quality, verifying that chunks do not split mid-sentence
  or mid-concept.

### REQ-REVAL-003: Answer Quality Metrics

**User Story:** As a product owner, I want to measure whether answers
generated from retrieved context are faithful, relevant, and properly
cited, so that users receive trustworthy responses.

**Acceptance Criteria:**

- **AC-REVAL-003.1:** When evaluating answers, the system shall measure
  faithfulness -- that answers are grounded in retrieved context with no
  hallucinated facts -- and compare against a target of greater than 95%.
- **AC-REVAL-003.2:** When evaluating answers, the system shall measure
  answer relevance -- that answers address the user's actual question --
  and compare against a target of greater than 90%.
- **AC-REVAL-003.3:** When evaluating answers, the system shall measure
  completeness -- that answers cover all aspects of the question when
  context allows -- and compare against a target of greater than 85%.
- **AC-REVAL-003.4:** When evaluating answers, the system shall verify
  citation accuracy -- that source references point to actual retrieved
  documents -- and require 100% accuracy.
- **AC-REVAL-003.5:** When the query is unanswerable given the available
  context, the system shall measure the abstention rate and compare
  against a target of greater than 80%.

### REQ-REVAL-004: Evaluation Dataset

**User Story:** As a quality engineer, I want a standardized evaluation
dataset that covers my document collection comprehensively, so that
metrics are measured against representative and adversarial queries.

**Acceptance Criteria:**

- **AC-REVAL-004.1:** The evaluation dataset shall contain at least 50
  labeled triples, each consisting of a query, an expected answer, and
  source document references.
- **AC-REVAL-004.2:** The evaluation dataset shall cover all document types
  and topic areas present in the indexed collection.
- **AC-REVAL-004.3:** The evaluation dataset shall include adversarial
  queries: out-of-scope queries, ambiguous queries, and unanswerable
  queries.
- **AC-REVAL-004.4:** The evaluation dataset shall be stored in
  `tests/rag/eval_dataset.jsonl` and updated quarterly or when the
  document collection changes significantly.

### REQ-REVAL-005: Failure Mode Analysis

**User Story:** As a developer, I want the evaluation to diagnose specific
failure modes with root causes and recommended fixes, so that I can
resolve issues efficiently rather than guessing.

**Acceptance Criteria:**

- **AC-REVAL-005.1:** When Recall@k falls below threshold, the system shall
  diagnose a low-recall failure and recommend embedding model adjustment or
  chunk size tuning.
- **AC-REVAL-005.2:** When Precision@k falls below threshold, the system
  shall diagnose a low-precision failure and recommend adding a reranker or
  reducing retrieval k.
- **AC-REVAL-005.3:** When faithfulness falls below threshold, the system
  shall diagnose a hallucination failure and recommend adding a
  "use only provided context" instruction or lowering temperature.
- **AC-REVAL-005.4:** When citation accuracy falls below 100%, the system
  shall diagnose a citation error and recommend preserving source metadata
  through the pipeline.
- **AC-REVAL-005.5:** When the empty retrieval rate exceeds threshold, the
  system shall diagnose an empty-retrieval failure and recommend reindexing,
  verifying the collection, or checking query embedding alignment.

### REQ-REVAL-006: Context Management Rule Enforcement

**User Story:** As a platform engineer, I want runtime context management
constraints enforced at all times, so that context-related failures are
prevented before they reach evaluation.

**Acceptance Criteria:**

- **AC-REVAL-006.1:** The `pdlc-context-management` rule shall enforce five MUST
  constraints: context window monitoring, summarization when context exceeds
  80% of model limit, secrets exclusion, system prompt token budgeting, and
  source attribution metadata on RAG-retrieved content.
- **AC-REVAL-006.2:** The `pdlc-context-management` rule shall enforce four
  MUST NOT constraints: no full conversation history when summary suffices,
  no verbatim large document embedding, no context-window-as-state reliance,
  and no debug/trace information in production context.
- **AC-REVAL-006.3:** The `pdlc-context-management` rule shall recommend five
  SHOULD practices: per-conversation token tracking, priority-ordered
  context assembly, matching embedding models, context slot reclamation,
  and quarterly compression technique evaluation.

## Feature Behavior & Rules

**Metric Independence.** Each of the 14 metrics is evaluated independently.
A failure in Retrieval Quality does not prevent Answer Quality evaluation.
The full report is always produced to give teams a complete picture.

**Threshold Defaults.** Default thresholds are: Recall@10 > 0.85,
Precision@10 > 0.70, MRR > 0.75, P95 Latency < 500ms, Empty Retrieval
< 5%, Context Relevance > 3.5/5, Context Completeness > 80%, Context
Noise < 20%, Faithfulness > 95%, Answer Relevance > 90%, Completeness
> 85%, Citation Accuracy = 100%, Abstention > 80%. Teams may adjust
non-safety thresholds per-pipeline, but Citation Accuracy shall never be
set below 100%.

**Evaluation Dataset Lifecycle.** The 50-triple minimum is a floor, not a
ceiling. As the document collection grows, the dataset should grow
proportionally. Adversarial queries should comprise at least 20% of the
dataset to ensure edge-case coverage.

**LLM-as-Judge Calibration.** Context relevance (C-1) uses LLM-as-judge
scoring. The judge model should be calibrated against human ratings on a
held-out set before first use, and recalibrated when the judge model is
upgraded.

**Pipeline Stage Isolation.** When a metric fails, the failure-mode
analysis (REQ-REVAL-005) traces the failure to a specific pipeline stage.
This enables targeted fixes rather than end-to-end debugging.
