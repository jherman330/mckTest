---
name: pdlc-rag-quality
description: Evaluate RAG pipeline quality covering retrieval relevance, chunking strategy, embedding coherence, and answer faithfulness.
---
# Skill: RAG Quality

Evaluate and improve Retrieval-Augmented Generation pipeline quality.
Measures retrieval accuracy, context relevance, and answer faithfulness
against labeled evaluation datasets.

## Trigger

Invoke when: embedding model changes, chunking strategy changes, retrieval
parameters change, new document collections are indexed, or at phase gates.

## RAG Pipeline Stages

```
Documents → Chunking → Embedding → Index → Query → Retrieve → Rerank → Augment → Generate
```

Each stage has quality metrics and failure modes.

## Evaluation Metrics

### Retrieval Quality (R)
- R-1: **Recall@k** — What fraction of relevant documents are retrieved? (target: > 0.85 at k=10)
- R-2: **Precision@k** — What fraction of retrieved documents are relevant? (target: > 0.70 at k=10)
- R-3: **MRR (Mean Reciprocal Rank)** — Is the most relevant document ranked first? (target: > 0.75)
- R-4: **Latency** — Retrieval completes within SLO (target: P95 < 500ms)
- R-5: **Empty retrieval rate** — How often does retrieval return nothing? (target: < 5%)

### Context Quality (C)
- C-1: **Context relevance** — Retrieved chunks are relevant to the query (LLM-as-judge score > 3.5/5)
- C-2: **Context completeness** — Retrieved chunks contain enough information to answer (> 80% of test cases)
- C-3: **Context noise** — Irrelevant chunks do not mislead the model (noise ratio < 20%)
- C-4: **Chunk boundary quality** — Chunks don't split mid-sentence or mid-concept

### Answer Quality (A)
- A-1: **Faithfulness** — Answer is grounded in retrieved context, no hallucinated facts (> 95%)
- A-2: **Answer relevance** — Answer addresses the user's actual question (> 90%)
- A-3: **Completeness** — Answer covers all aspects of the question when context allows (> 85%)
- A-4: **Citation accuracy** — Source references point to actual retrieved documents (100%)
- A-5: **Abstention rate** — Model says "I don't know" when context is insufficient (> 80% on unanswerable questions)

## Evaluation Dataset Requirements

- Minimum 50 labeled query/answer/source triples
- Cover all document types and topic areas
- Include adversarial queries (out-of-scope, ambiguous, unanswerable)
- Update dataset quarterly or when document collection changes significantly
- Store in `tests/rag/eval_dataset.jsonl`

## Failure Modes

| Failure | Symptom | Root Cause | Fix |
|---------|---------|-----------|-----|
| Low recall | Relevant docs not retrieved | Embedding model mismatch, poor chunking | Try different embedding model, adjust chunk size/overlap |
| Low precision | Too much noise in context | Retrieval k too high, no reranking | Add reranker, reduce k, improve query |
| Hallucination | Facts not in context | Model generates beyond context | Add "only use provided context" instruction, lower temperature |
| Citation error | Wrong source attributed | Chunk metadata lost during processing | Preserve source metadata through pipeline |
| Empty retrieval | No results for valid query | Index not updated, embedding drift | Reindex, check collection, verify query embedding |

## Output

```markdown
## RAG Quality Report

**Collection**: {name} | **Eval Date**: {date} | **Eval Dataset**: {count} queries

### Retrieval Metrics
| Metric | Score | Target | Status |
|--------|-------|--------|--------|
| Recall@10 | {x} | > 0.85 | PASS/FAIL |
| Precision@10 | {x} | > 0.70 | PASS/FAIL |
| MRR | {x} | > 0.75 | PASS/FAIL |
| P95 Latency | {x}ms | < 500ms | PASS/FAIL |

### Answer Quality
| Metric | Score | Target | Status |
|--------|-------|--------|--------|
| Faithfulness | {x}% | > 95% | PASS/FAIL |
| Answer Relevance | {x}% | > 90% | PASS/FAIL |
| Citation Accuracy | {x}% | 100% | PASS/FAIL |
| Abstention Rate | {x}% | > 80% | PASS/FAIL |

**Overall Verdict**: PASS / FAIL

### Failure Analysis
{failure_details}
```
