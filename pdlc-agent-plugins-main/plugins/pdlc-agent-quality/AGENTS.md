# pdlc-agent-quality — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-agent-quality`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/` and `rules/` directly.

Guardrails for the pdlc-agent-quality plugin. This plugin provides
instruction-only skills and rules for LLM application quality: agent
evaluation, prompt review, RAG quality, guardrail testing, and standards for
prompt safety, tool authorization, and context management.

---

## Skill Authoring

- Skills are instruction-only SKILL.md files — no library code.
- Each skill lives in its own directory under `skills/<skill-name>/SKILL.md`.
- Skills must be self-contained: an agent should be able to follow the skill
  without reading external files (except project-specific context).
- Do not add runtime dependencies. Skills guide agent behavior through
  structured instructions, not executable code.

## Rules

- Rule files in `rules/` define agentic-AI-specific standards (prompt safety,
  tool authorization, context management).
- Rules are installed as harness-specific rule or instruction files during
  plugin installation.

## Scope

- Changes to skill instructions (SKILL.md) should be reviewed for
  consistency with other skills in this plugin.
- Changes to rules are documentation-only and should be reviewed for
  alignment with the agentic AI pattern and with related skills.

## Plugin Structure

```
plugins/pdlc-agent-quality/
├── README.md
├── AGENTS.md
├── sync-manifest.json
├── skills/
│   ├── pdlc-agent-eval/SKILL.md
│   ├── pdlc-prompt-review/SKILL.md
│   ├── pdlc-rag-quality/SKILL.md
│   └── pdlc-guardrail-testing/SKILL.md
└── rules/
    ├── pdlc-prompt-safety.md
    ├── pdlc-tool-authorization.md
    └── pdlc-context-management.md
```

## Relationship to Other Plugins

- **pdlc-quality-gates** — Adds execution-phase testing, review, and Focus
  Model skills, plus optional hooks and droids. Use together when you want both
  classic software quality gates and agentic-LLM-specific checks.
