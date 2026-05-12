---
name: pdlc-socratic-overlay
description: Use only after `rules/pdlc-socratic-mode.md` auto-activates, the user explicitly invokes Socratic mode, or the user opts in from the suggest prompt.
---

# Socratic Overlay

Conditionally loaded runtime protocol for active Socratic mode.

## Activation Preconditions

Use this skill only when `socratic_mode_active=true` for the current
surface. Do not load this skill for suggest-only triggers until the user
opts in with `engage Socratic` or another user-invoke phrase.

## Required Loads

1. Read `../_references/pdlc-agent-guardrails/socratic-method.md`.
2. Read `../_references/pdlc-agent-guardrails/socratic-gambits.md`.
3. Read `../_references/pdlc-agent-guardrails/socratic-phrasebook.md`
   only when you need surface-specific wording examples.
4. Read `../_references/pdlc-agent-guardrails/socratic-rationale.md`
   only when maintaining or debugging the overlay itself.

## Runtime Contract

- Emit gambits as `Round N of M. <gambit> to user: ...`.
- Recurse on vague answers until inquiry is exhausted, the user
  deactivates, or the applicable cap/budget is reached.
- Honor strong deactivation immediately and soft deactivation when it
  answers the latest gambit.
- Do not answer your own gambit or proceed on a vague answer.
- On cap, summarize open questions, set `socratic_mode_active=false`,
  and yield to default mode.
- On workflow exit, clear `socratic_mode_active` for this surface.
