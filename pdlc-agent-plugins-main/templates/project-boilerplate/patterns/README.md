# Pattern overlays

Patterns are optional stack-specific overlays on the [PDLC Agent Instructions](../README.md) base template. They extend the same PDLC Focus Model setup with architecture conventions, documentation, and CI workflows aligned to a particular kind of system.

## What patterns do

The base template provides shared agent instructions, execution skills, hooks, rules, settings, droids, and default GitHub workflows. A pattern **does not replace** that base; it **adds** AGENTS.md overlay sections, architecture docs, and CI workflows.

Pattern-specific skills and rules are sourced from their companion plugins at install time. The template tree holds only the boilerplate files (workflows, docs, AGENTS.md overlay) that are not plugin artifacts.

## Available patterns

| Pattern | Focus | Plugin | Template boilerplate |
|---------|-------|--------|---------------------|
| [web-app](web-app/README.md) | Three-tier web application | *(none)* | AGENTS.md overlay, ARCHITECTURE.md |
| [agentic-ai](agentic-ai/README.md) | LLM orchestration, RAG, multi-agent | `pdlc-agent-quality` (4 skills, 3 rules) | 3 CI workflows, AGENTS.md overlay, ARCHITECTURE.md |
| [data-platform](data-platform/README.md) | Medallion-style data pipelines | `pdlc-data-quality` (3 skills, 3 rules) | 1 CI workflow, AGENTS.md overlay, ARCHITECTURE.md |
| [olympus-acp](olympus-acp/README.md) | AI-powered CI/CD via Olympus ACP | *(none)* | 5 AI workflows, 8 prompt files, AGENTS.md overlay, AI-WORKFLOWS.md |

## How to apply a pattern

**Via template installer:**

```bash
template-install.sh --harness factory --pattern agentic-ai
```

**Manual setup:**

1. Complete base template setup as described in the [template README](../README.md).
2. Install the pattern's companion plugin (if any) for skills and rules.
3. Merge the pattern's `AGENTS.md` and `docs/ARCHITECTURE.md` into your project.
4. Copy workflow files to `.github/workflows/`.

For pattern-specific details, see each pattern's README linked above.
