# {{PROJECT_NAME}} — Agentic AI Platform

> Extends the PDLC Focus Model core with conventions specific to
> LLM orchestration, tool use, RAG, and multi-agent systems.

<!-- CUSTOMIZE: Replace {{PROJECT_NAME}} with your project name -->

## Architecture Conventions

### Agent Design
- Each agent has a single, well-defined purpose (research, analysis, coding, review)
- Agent capabilities are declared in a manifest — tools, memory access, model, temperature
- Agents communicate through structured messages, not raw text
- The orchestrator decides which agent handles a task; agents do not self-dispatch

### Prompt Engineering
- System prompts live in version-controlled files (`prompts/`), not inline strings
- Prompts use template variables for dynamic content: `{user_query}`, `{context}`
- Every prompt has a regression test file (`tests/prompts/test_<name>.py`)
- Prompt changes require a PR review — they are code, not configuration
- Temperature, max_tokens, and model are configurable per-environment (dev/staging/prod)

### Tool Authorization
- Tools are registered with explicit permission scopes (read, write, execute, admin)
- Agent-to-tool bindings are declared in config, not discovered at runtime
- Tools that modify external state (write, execute) require explicit user confirmation in interactive mode
- Tool outputs are sanitized before inclusion in agent context (strip PII, truncate large payloads)
- Failed tool calls return structured error objects, not raw exceptions

### Context Window Strategy
- **Short-term memory**: Current conversation window (most recent N messages)
- **Working memory**: Task-specific context loaded at session start (blueprint, WO, relevant files)
- **Long-term memory**: Persisted in vector store, retrieved by semantic similarity
- **Summarization**: When context exceeds 80% of window, summarize older messages
- Never include API keys, connection strings, or system internals in context
- Track token usage per request; alert when approaching model limits

### RAG Pipeline
- **Ingestion**: Documents chunked by semantic boundaries (not fixed token count)
- **Embedding**: Use the same model for indexing and querying
- **Retrieval**: Hybrid search (semantic + keyword) with reranking
- **Augmentation**: Retrieved context inserted into prompt with source attribution
- **Quality**: Measure retrieval metrics (recall@k, precision@k, MRR) on labeled dataset
- Sources are always cited in responses; never present retrieved content as agent's own knowledge

### Multi-Agent Coordination
- Use orchestrator pattern (single coordinator + specialist agents) unless complexity demands hierarchy
- Agents share context through a shared memory store, not by passing full conversation history
- Agent handoffs include: task summary, relevant context, expected output format
- Dead-letter queue for failed agent tasks — do not retry indefinitely
- Circuit breaker on individual agents — if an agent fails 3x, route to fallback or human

## Core Commands

```bash
# Development
python -m uvicorn app.main:app --reload --port 8000

# Testing
pytest tests/ -v --cov=app --cov-report=term-missing
pytest tests/prompts/ -v                           # Prompt regression suite
pytest tests/guardrails/ -v                        # Guardrail boundary tests

# Linting
ruff check app/ tests/
mypy app/ --strict

# RAG indexing
python -m scripts.index_documents --source data/docs/ --collection default

# Cost analysis
python -m scripts.token_cost_report --days 7
```

## Quality Dimensions (Pattern-Specific)

In addition to standard PDLC quality checks, agentic AI solutions must satisfy:

1. **Prompt Correctness**: System prompts produce expected behavior on golden test cases
2. **Guardrail Coverage**: All known attack vectors (injection, jailbreak, exfiltration) have boundary tests
3. **Tool Safety**: No tool can be invoked without authorization; tool outputs are sanitized
4. **RAG Accuracy**: Retrieval quality meets defined thresholds on labeled evaluation set
5. **Cost Efficiency**: Token usage per conversation stays within budget; no runaway loops
6. **Latency Compliance**: P95 response time meets SLO (including LLM call time)
7. **Context Hygiene**: No secrets, PII, or system internals leak into user-visible context
8. **Determinism Where Possible**: For deterministic subtasks (tool calls, routing), tests assert exact behavior
