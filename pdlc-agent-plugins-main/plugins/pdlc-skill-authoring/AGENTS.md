# pdlc-skill-authoring — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-skill-authoring`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/` directly.

Guardrails for the shared skill-authoring plugin.

## Plugin Purpose

This plugin owns generic guidance for creating new `SKILL.md` files. It should
remain independent from any single domain plugin or external platform.

## Scope

- Instruction-only content.
- No runtime dependencies, hooks, droids, or commands.
- Keep examples aligned with repository-wide conventions.

## Change Discipline

- Preserve required sections for authored skills (purpose, triggers, process,
  verification, constraints, escalation).
- Keep frontmatter guidance synchronized with current harness behavior.
- Prefer stable, reusable patterns over plugin-specific details.
