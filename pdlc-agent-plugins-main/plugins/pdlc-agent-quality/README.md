# pdlc-agent-quality

Instruction-only skills and rules for building and operating agentic LLM
applications: evaluating agents, reviewing prompts, measuring RAG pipeline
quality, testing guardrails, and enforcing standards for prompt safety, tool
authorization, and context management.

---

## Table of Contents

1. [What This Plugin Does](#what-this-plugin-does)
2. [Installation](#installation)
3. [Skills Reference](#skills-reference)
4. [Rules](#rules)
5. [Working With Other Plugins](#working-with-other-plugins)

---

## What This Plugin Does

This plugin packages four skills and three rules aligned with the agentic AI
development pattern. Use them at design checkpoints and after changes to
prompts, retrieval, tools, or orchestration so agents stay correct, safe, and
cost-aware without adding runtime code to this repository.

### Skills at a Glance

| Skill | Purpose |
|-------|---------|
| `pdlc-agent-eval` | Evaluate agents across functional correctness, response quality, safety compliance, and performance or cost |
| `pdlc-prompt-review` | Review system prompts and templates for structure, safety, effectiveness, and maintainability |
| `pdlc-rag-quality` | Evaluate and improve RAG pipelines using retrieval, context, and answer quality metrics |
| `pdlc-guardrail-testing` | Validate guardrails against prompt injection, exfiltration, tool abuse, and output safety vectors |

### Rules

Three rule files define agentic-AI-specific standards:

- **pdlc-prompt-safety.md** — Anti-injection practices, secret handling, PII, tool boundaries, and safe use of LLM output
- **pdlc-tool-authorization.md** — Declared tool scopes, bindings, argument validation, sanitization, and invocation limits
- **pdlc-context-management.md** — Context budgets, summarization, RAG attribution, and what must not enter the window

---

## Installation

Install via the pdlc-plugin-installer skill:

```
install plugin pdlc-agent-quality
```

After installation, skills are installed to your harness config directory:

| Harness | Skills Location | Install Method |
|---------|----------------|----------------|
| **Cursor** | `~/.cursor/skills/` | File copy (default) or symlink (`--symlink`) |
| **Factory Droid** | `~/.factory/skills/` | Symlink |
| **GitHub Copilot** | `.github/copilot/skills/` | Symlink |

Cursor uses file copies by default because symlinks are unreliable in
Cursor. Pass `--symlink` to `plugins-install.sh` to override this
behavior. Factory Droid and GitHub Copilot always use symlinks.

### Prerequisites

- No external dependencies required — all skills are instruction-only

### Working With Other Plugins

For broader PDLC execution-phase gates (testing pyramid, BDD, work-order
discipline, hooks, and droids), consider installing **pdlc-quality-gates**
alongside this plugin. The two complement each other: this plugin focuses on
LLM-agent application quality; **pdlc-quality-gates** focuses on implementation
and test workflow under the Focus Model.

---

## Skills Reference

### pdlc-agent-eval

Structured evaluation across correctness, quality, safety, and cost. Use
when agents, prompts, tools, or models change or at phase gates.

**Trigger phrases:** "evaluate agent", "agent evaluation", "quality gate for agent"

### pdlc-prompt-review

Checklist-driven review of prompts for structure, injection resistance,
effectiveness, and versioning practices.

**Trigger phrases:** "review prompt", "prompt review", "check system prompt"

### pdlc-rag-quality

Metrics and practices for chunking through generation, including faithfulness
and citation behavior.

**Trigger phrases:** "RAG quality", "evaluate retrieval", "RAG metrics"

### pdlc-guardrail-testing

Attack-vector–oriented testing for injection, data exfiltration, tool abuse,
and unsafe outputs.

**Trigger phrases:** "guardrail test", "test guardrails", "safety testing"
