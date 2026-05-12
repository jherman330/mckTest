# pdlc-agent-guardrails — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-agent-guardrails`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/`, `references/`, and
> `rules/` directly.

## Skills

- `skills/pdlc-agent-guardrails/` — Context-aware guardrail reference loader
- `skills/pdlc-ci-prompt-generator/` — Generate project-specific AI PR review
  prompts for CI

## Core Guardrails — Always Active

The always-active behavioral guardrails (Scope Discipline, Security
Awareness, Blast-Radius Gates) live in the **installed** reference at
`references/operational-guardrails.md`. Work Evidence rules live in
`references/work-evidence.md`. The rules `pdlc-right-size-effort` and
`pdlc-verify-before-done` are also installed and always active.

These installed artifacts are the source of truth. Do not duplicate
behavioral guidance here — update the references and rules instead.

## References

| Reference | Purpose |
|-----------|---------|
| `references/artifact-persistence.md` | When and how to persist working artifacts |
| `references/action-intent-detection.md` | Distinguishing ACTION from CONSIDERATION requests |
| `references/operational-guardrails.md` | Always-active scope/security constraints + blast-radius gates |
| `references/output-self-check.md` | Pre-completion verification checklist |
| `references/push-back-principles.md` | When to question, warn, or refuse |
| `references/git-commit-governance.md` | Permission model for git commits |
| `references/session-handoff.md` | Continuity protocol between agent sessions |
| `references/work-evidence.md` | Evidence requirements for claimed work |
| `references/code-review-scope.md` | Scoping rules for code review |
| `references/socratic-method.md` | Recursive elenchus methodology for high-stakes inquiry |
| `references/socratic-gambits.md` | Catalog of Socratic question-types per surface |

## Rules

| Rule | Purpose |
|------|---------|
| `rules/pdlc-right-size-effort.md` | Enforce right-sized planning depth by task risk |
| `rules/pdlc-verify-before-done.md` | Require verification evidence before completion claims |
| `rules/pdlc-socratic-mode.md` | Auto-activate Socratic overlay for high-stakes work; user-invocable |
