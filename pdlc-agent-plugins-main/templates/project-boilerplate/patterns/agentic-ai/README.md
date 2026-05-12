# Agentic AI pattern

Overlay for systems built around LLM orchestration: tool use, RAG, guardrails, and multi-agent coordination. Extends the [base template](../../README.md) with agent-specific conventions and CI checks.

Skills and rules for this pattern are sourced from the **`pdlc-agent-quality`** plugin (`plugins/pdlc-agent-quality/`). The template provides the AGENTS.md overlay, architecture doc, and CI workflows.

## Contents

| Component | Path | Source |
|-----------|------|--------|
| Agent guardrails | `AGENTS.md` | Template (appended to project AGENTS.md) |
| Architecture | `docs/ARCHITECTURE.md` | Template |

## Skills (from `pdlc-agent-quality` plugin)

| Skill | Description |
|-------|-------------|
| pdlc-agent-eval | Agent evaluation across correctness, quality, safety, cost, reliability |
| pdlc-guardrail-testing | Adversarial testing for injection, exfiltration, tool abuse |
| pdlc-prompt-review | Checklist-driven prompt review with P1-P3 severities |
| pdlc-rag-quality | RAG evaluation metrics (recall@k, faithfulness, abstention) |

## Rules (from `pdlc-agent-quality` plugin)

| Rule | Description |
|------|-------------|
| pdlc-context-management | Context window monitoring, RAG attribution, cost tracking |
| pdlc-prompt-safety | Injection resistance, secrets, PII, tool boundaries |
| pdlc-tool-authorization | Tool scopes, confirmation for writes, schema validation |

## CI workflows

| Workflow | Path |
|----------|------|
| guardrail-validation | `workflows/guardrail-validation.yml` |
| prompt-regression | `workflows/prompt-regression.yml` |
| token-cost | `workflows/token-cost.yml` |

## How to apply

**Via template installer:**

```bash
template-install.sh --harness factory --pattern agentic-ai
```

**Manual setup:**

1. Install the `pdlc-agent-quality` plugin for skills and rules.
2. Merge `AGENTS.md` into your project's agent instructions.
3. Copy `docs/ARCHITECTURE.md` into your project docs.
4. Add the three workflow files under `.github/workflows/`.

See the [patterns index](../README.md) for an overview of all patterns.
