# pdlc-data-quality — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-data-quality`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/` and `rules/` directly.

Guardrails for the pdlc-data-quality plugin. This plugin provides
instruction-only skills and rules for data quality review, data contract
validation, PII classification, retention policy, and schema evolution
on data platforms.

---

## Skill Authoring

- Skills are instruction-only SKILL.md files — no library code.
- Each skill lives in its own directory under `skills/<skill-name>/SKILL.md`.
- Skills must be self-contained: an agent should be able to follow the skill
  without reading external files (except project-specific context).
- Do not add runtime dependencies. Skills guide agent behavior through
  structured instructions, not executable code.

## Rules

- Rule files in `rules/` define platform-wide standards for contracts, PII,
  and retention.
- Rules are installed as harness-specific rule or instruction files during
  plugin installation.
- Changes to rules are documentation-only and should be reviewed for
  consistency with the skills that reference contract schema and checklists.

## Scope

- Changes to skill instructions (SKILL.md) should be reviewed for alignment
  with the contract schema, severity model, and checklist IDs used across
  skills.
- Changes to rules should stay synchronized with expectations implied by
  `pdlc-data-contract-validation`, `pdlc-data-quality-review`, and `pdlc-schema-evolution`
  where those skills reference contracts, quality, or migrations.

## Plugin structure

```
plugins/pdlc-data-quality/
├── README.md
├── AGENTS.md
├── sync-manifest.json
├── skills/
│   ├── pdlc-data-quality-review/
│   │   └── SKILL.md
│   ├── pdlc-data-contract-validation/
│   │   └── SKILL.md
│   └── pdlc-schema-evolution/
│       └── SKILL.md
└── rules/
    ├── pdlc-data-contracts.md
    ├── pdlc-pii-classification.md
    └── pdlc-retention-policy.md
```

## Enforcement Model

This plugin is instruction-only — it has no hooks, droids, or commands.
Enforcement relies on agents invoking skills at trigger points (contract
changes, schema PRs, phase gates) rather than automated hook execution.
Teams wanting automated enforcement should pair this plugin with
`pdlc-quality-gates`, which provides hook infrastructure that can invoke
these skills on relevant file-change patterns.

## Relationship to other plugins

- **pdlc-quality-gates** — Optional complement. That plugin focuses on
  execution-phase software quality (tests, BDD, reviews, work orders). This
  plugin focuses on data platform concerns; teams may install both when agents
  implement code and data artifacts under the same harness.
