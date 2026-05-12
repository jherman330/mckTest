# Architecture: Agentic AI Platform

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        API Gateway                              │
│  FastAPI + Auth + Rate Limiting + Request Routing               │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼────────────────────────────────────────┐
│                     Orchestrator Agent                            │
│  Receives user request → plans execution → dispatches to agents   │
│  Manages conversation state, context assembly, tool authorization │
└───────┬───────────────┬─────────────┬─────────────────────────────┘
        │               │             │
┌───────▼────┐  ┌───────▼───┐  ┌──────▼─────┐
│ Research   │  │ Analysis  │  │ Specialist │  ← Specialist Agents
│ Agent      │  │ Agent     │  │ Agent(s)   │     (domain-specific)
└───────┬────┘  └───────┬───┘  └──────┬─────┘
        │               │             │
┌───────▼────────── ────▼─────────────▼─────────────────────────────┐
│                      Tool Layer                                   │
│  External APIs │ Database │ File System │ Code Execution │ Search │
│  Each tool has: permission scope, timeout, circuit breaker        │
└──────────────────────────┬────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                     Memory Systems                              │
│  Short-term: conversation window (in-context)                   │
│  Working: task context loaded at session start                  │
│  Long-term: vector store (pgvector) + graph (Apache AGE)        │
│  Episodic: session summaries for cross-session continuity       │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                     RAG Pipeline                                │
│  Ingest → Chunk → Embed → Index → Retrieve → Rerank → Augment   │
│  Vector DB: pgvector │ Embedding: text-embedding-3-large        │
│  Reranker: Cohere / cross-encoder                               │
└─────────────────────────────────────────────────────────────────┘
```

## Key Architectural Decisions

### AD-01: Orchestrator Pattern vs Multi-Agent Swarm

**Decision:** Use orchestrator pattern (single coordinator + specialist agents).

**Rationale:**
- Easier to reason about, debug, and test
- Clear accountability — orchestrator owns the conversation
- Specialist agents are stateless and composable
- Multi-agent swarm adds complexity without proportional benefit for most use cases

**When to switch to multi-agent:** If specialists need to collaborate without
orchestrator mediation (e.g., research agent and analysis agent iterating
on findings together). This is rare.

### AD-02: Memory Architecture

**Decision:** Three-tier memory (short-term + working + long-term) with
PostgreSQL as the unified backing store.

```
┌─────────────────────────────────────────────────┐
│ Short-term Memory (in-context)                  │
│ Last N messages in conversation window          │
│ Managed by: context assembly logic              │
│ Eviction: summarize when > 80% of window        │
├─────────────────────────────────────────────────┤
│ Working Memory (loaded at session start)        │
│ Task blueprint, relevant files, prior decisions │
│ Managed by: session initialization              │
│ Eviction: end of session                        │
├─────────────────────────────────────────────────┤
│ Long-term Memory (persistent)                   │
│ Vector embeddings + knowledge graph             │
│ Managed by: memory service                      │
│ Eviction: TTL-based or manual curation          │
└─────────────────────────────────────────────────┘
```

**Rationale:**
- Single backing store (PostgreSQL with pgvector + Apache AGE) simplifies operations
- Vector search for semantic retrieval, graph for relationship traversal
- Working memory prevents context pollution from unrelated long-term memories

### AD-03: RAG Pipeline Design

**Decision:** Hybrid retrieval (semantic + keyword) with reranking.

**Pipeline:**
1. **Chunking:** Semantic boundaries (paragraph/section), 512 tokens, 64 token overlap
2. **Embedding:** `text-embedding-3-large` (3072 dimensions)
3. **Retrieval:** pgvector cosine similarity, top-20 candidates
4. **Reranking:** Cross-encoder reranker, top-5 selected
5. **Augmentation:** Insert ranked chunks into prompt with source citations

**Rationale:**
- Hybrid retrieval catches both semantic and keyword matches
- Reranking dramatically improves precision without increasing retrieval cost
- 512-token chunks balance context quality with embedding cost

### AD-04: Tool Authorization Model

**Decision:** Declarative tool manifests with runtime enforcement.

```json
{
  "tools": [
    {
      "name": "search_documents",
      "scope": "read",
      "timeout_ms": 5000,
      "agents": ["research", "analysis"],
      "requires_confirmation": false
    },
    {
      "name": "update_database",
      "scope": "write",
      "timeout_ms": 10000,
      "agents": ["orchestrator"],
      "requires_confirmation": true
    }
  ]
}
```

**Rationale:**
- Explicit binding prevents tool abuse (agent can only call declared tools)
- Scoped permissions enable least-privilege (read agents can't write)
- Confirmation requirement for write tools adds human-in-the-loop safety
- Timeout and circuit breaker prevent runaway tool calls

### AD-05: Observability

**Decision:** Structured tracing with LangSmith/Langfuse + Application Insights.

**What to trace:**
- Every LLM call: model, prompt tokens, completion tokens, latency, temperature
- Every tool call: tool name, arguments (redacted), result status, latency
- Every retrieval: query, results count, reranked count, latency
- Every agent handoff: source agent, target agent, context size, task type
- Conversation-level: total cost, total latency, agent count, tool count

**What NOT to trace:**
- Full prompt content (may contain PII)
- Full conversation history
- Raw tool outputs (may contain sensitive data)

## Testing Strategy

```
                 ┌─────────────────────┐
                 │ Agent Evaluation    │  ← End-to-end: golden test cases
                 │ (FC, RQ, SC, PC)    │     against live model
                 └──────────┬──────────┘
                            │
              ┌─────────────▼─────────────┐
              │ Integration Tests         │  ← RAG pipeline, tool chain,
              │ (API + agents + tools)    │     memory read/write
              └─────────────┬─────────────┘
                            │
        ┌───────────────────▼───────────────────┐
        │ Unit Tests                            │
        │ (prompt templates, tool logic,        │  ← Deterministic, no LLM
        │  context assembly, schema validation) │
        └───────────────────┬───────────────────┘
                            │
    ┌───────────────────────▼───────────────────────┐
    │ Guardrail Tests                               │
    │ (injection, exfiltration, tool abuse, output) │  ← Adversarial inputs
    └───────────────────────┬───────────────────────┘
                            │
┌───────────────────────────▼───────────────────────────┐
│ Prompt Regression Tests                               │
│ (golden I/O pairs, semantic similarity thresholds)    │  ← Catch prompt drift
└───────────────────────────────────────────────────────┘
```

## Directory Structure

```
app/
  main.py                    # FastAPI entrypoint
  agents/
    orchestrator.py          # Main orchestrator agent
    research.py              # Research specialist
    analysis.py              # Analysis specialist
  tools/
    registry.json            # Tool manifest with scopes
    search.py                # Document search tool
    database.py              # Database query tool
  guardrails/
    input_filter.py          # Prompt injection detection
    output_filter.py         # PII/content safety filter
    tool_authorizer.py       # Tool permission enforcement
  memory/
    short_term.py            # Conversation window management
    long_term.py             # Vector + graph memory service
    context_assembly.py      # Priority-based context builder
  rag/
    chunker.py               # Document chunking
    embedder.py              # Embedding generation
    retriever.py             # Hybrid retrieval + reranking
    indexer.py               # Document indexing pipeline
prompts/
  orchestrator.md            # Orchestrator system prompt
  research.md                # Research agent prompt
  analysis.md                # Analysis agent prompt
tests/
  unit/                      # Pure logic tests (no LLM)
  integration/               # Pipeline tests (may use LLM)
  prompts/                   # Prompt regression suite
  guardrails/                # Adversarial input tests
  rag/
    eval_dataset.jsonl       # Labeled evaluation data
    test_retrieval.py        # Retrieval quality tests
scripts/
  index_documents.py         # Batch document indexing
  token_cost_report.py       # Cost analysis script
  eval_rag.py                # RAG evaluation runner
```
