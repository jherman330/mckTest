# pdlc-quality-gates — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-quality-gates`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/`, `references/`,
> `droids/`, `rules/`, and `hooks/` directly.

This plugin puts hard constraints on your agent's execution. Hooks
physically block destructive operations before they reach the shell.
Rules enforce mandatory testing and security on every request — the agent
cannot opt out. Droids enforce role separation so
pdlc-reviewer cannot implement, pdlc-worker cannot touch git, and pdlc-spec-reviewer
is read-only on code. Skills impose structured workflows that force
planning before implementation and evidence-driven execution.

These are not suggestions. They are enforceable boundaries that restrict
what the agent is allowed to do during the execution phase.

---

## Skill Authoring

- Skills are instruction-only SKILL.md files — no library code.
- Each skill lives in its own directory under `skills/<skill-name>/SKILL.md`.
- Skills must be self-contained dispatchers: triggers, invariants, stop
  conditions, output contract, and exact reference-load instructions stay in
  `SKILL.md`. Long examples, rubrics, templates, and phrasebooks belong in
  conditionally loaded references.
- Do not add runtime dependencies. Skills guide agent behavior through
  structured instructions, not executable code.
- Ordinary skills should stay under ~1.5k estimated tokens; complex
  orchestration skills should stay under ~2.5k unless behavior must be active
  on every invocation.

## Hooks

- Hook scripts live in `hooks/` using the per-harness layout.
- Each harness subdirectory (`factory/`, `cursor/`, `copilot/`) contains
  a registration file and a `hooks/` directory with the scripts.
- Hook scripts must be Python 3.10+ compatible using only the stdlib.
- Hooks must be idempotent — running them multiple times produces the
  same result.

## Rules

- Rule files in `rules/` define project-wide standards.
- Rules are installed as harness-specific rule/instruction files during
  plugin installation.

## Droids

- Droid definitions in `droids/` are agent persona templates.
- Each droid file uses YAML front matter for metadata (name, description,
  model, tools) and markdown body for instructions.
- Droids map to different harness concepts during installation:
  `droids/` → Droid `droids/`, Cursor `agents/`, Copilot `agents/`.

## Scope

- Changes to skill instructions (SKILL.md) should be reviewed for
  consistency with other skills in this plugin.
- Changes to hooks require testing the hook in isolation with sample
  JSON input on stdin.
- Changes to rules are documentation-only and should be reviewed for
  alignment with existing conventions.

## Relationship to Core Governance Plugins

- `pdlc-agent-guardrails` owns universal behavioral governance
  (`pdlc-right-size-effort`, `pdlc-verify-before-done`, intent and evidence
  principles) and the `pdlc-ci-prompt-generator` CI utility skill.
- `pdlc-focus-model` *(recommended companion, declared in `prereqs.json`
  under `recommends`)* — Owns the shared think-vs-do methodology and
  the `pdlc-think-then-do` skill that operationalizes it for work-order
  delivery. Do not redefine focus-model concepts in this plugin.
- This plugin focuses on execution enforcement: hooks, testing disciplines,
  and role-separated execution droids.
