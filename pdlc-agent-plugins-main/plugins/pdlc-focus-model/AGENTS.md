# pdlc-focus-model — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-focus-model`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/` and `references/`
> directly.

Guardrails for the shared Focus Model methodology plugin.

## Plugin Purpose

This plugin owns cross-cutting Focus Model guidance:

- think-vs-do separation
- coherence pipeline staging
- context recovery
- right-sized effort selection

It should remain domain-neutral and reusable across all other plugins.

## Skills

- `skills/pdlc-focus-model/` — Focus Model workflow and activation rules
- `skills/pdlc-think-then-do/` — Analysis-before-implementation enforcement
  (moved from `pdlc-quality-gates`)

## Scope

- Instruction-only content (`skills/` and `references/`).
- No runtime dependencies, hooks, droids, or executable library code.
- Keep examples generic; avoid coupling to a specific platform unless
  explicitly noted.

## Change Discipline

- Changes to `SKILL.md` should preserve trigger clarity and stage ordering.
- Reference docs should stay consistent with the skill's terminology.
- When moving methodology into another plugin, prefer references/links
  rather than duplicating source guidance.
