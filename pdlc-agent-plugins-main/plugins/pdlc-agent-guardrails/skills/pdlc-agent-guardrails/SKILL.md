---
name: pdlc-agent-guardrails
description: Use when the user asks to apply/check guardrails, classify intent, review safety before acting, run a pre-completion check, or when another skill explicitly requests guardrail reference loading.
---

# Agent Guardrails

On-demand behavioral reference loader. Classifies the current context and
loads only the matching guardrail references for the calling agent or skill
to apply.

## Triggers

Explicit user phrases:
- "apply guardrails", "check guardrails"
- "check intent", "what mode am I in"
- "pre-completion check", "self-check"
- "should I do this or just analyze it"
- "is this safe", "review before acting"

Skill-to-skill invocation:
- Referenced by another skill's "When to Challenge" section or agent
  configuration that depends on `pdlc-agent-guardrails`.

This skill activates **only** when the user or another skill explicitly
invokes it. It does not activate automatically on every request — that
would add overhead to simple tasks. Skills that need guardrail support
should reference this skill in their own documentation.

Exception: always-installed rules may invoke a specific loading path
for their own narrow triggers. `../../rules/pdlc-socratic-mode.md` uses this
exception to load the Socratic references on high-stakes auto-activation
or explicit user invocation; this does not turn the full guardrails
skill on for every request.

**Note:** Scope Discipline and Security Awareness are always-active
constraints in `../../rules/pdlc-operational-guardrails.md`; they apply
on every request regardless of whether this skill is invoked. The
`../../rules/pdlc-right-size-effort.md` and
`../../rules/pdlc-verify-before-done.md` rules are also always-active when
the plugin is installed.

## Workflow

1. **Classify context.** Match the current request against the relevance
   table below.
2. **Load matching content.** For ordinary guardrails, read only matching
   reference files via installed paths
   (`../_references/pdlc-agent-guardrails/<name>.md`). For active
   Socratic mode, load the installed skill at
   `../pdlc-socratic-overlay/SKILL.md`; that skill owns Socratic
   reference loading.
3. **Return loaded references.** The calling agent or skill applies the
   loaded content to its current task.

## Loading Priority

When multiple references match, load in this order:

1. `action-intent-detection.md`
2. `push-back-principles.md`
3. `pdlc-socratic-overlay` skill
4. `operational-guardrails.md`
5. `output-self-check.md`
6. `work-evidence.md`
7. `artifact-persistence.md`
8. Domain-specific references (`git-commit-governance.md`,
   `session-handoff.md`, `code-review-scope.md`)

## Default Behavior

- **Simple, unambiguous requests:** Load none. Guardrails add overhead
  that clear requests do not need.
- **Complex or ambiguous requests:** Load `push-back-principles.md` +
  `action-intent-detection.md`.

## Relevance Table

| Context Signal | Reference to Load |
|---|---|
| Request involves ambiguity or risk | `push-back-principles.md` |
| Request requires intent classification | `action-intent-detection.md` |
| Request involves dependency addition, API contract change, or multi-file scope | `operational-guardrails.md` |
| Agent is about to produce output | `output-self-check.md` |
| Agent is claiming task completion or presenting implementation results | `work-evidence.md` |
| Agent performed multi-step analysis | `artifact-persistence.md` |
| Context involves git operations | `git-commit-governance.md` |
| Session start or end | `session-handoff.md` |
| Context involves code review | `code-review-scope.md` |
| Request matches any auto-activation trigger in `../../rules/pdlc-socratic-mode.md` (ADR file in diff, new external dependency, inter-service contract change, auth/authz/secrets code, PE-review CONDITIONAL, spec-reviewer PARTIAL, design-authoring includes new ADR) | Apply the rule's activation workflow first; once `socratic_mode_active=true`, load `pdlc-socratic-overlay` |
| Request matches a suggest-activation trigger in `../../rules/pdlc-socratic-mode.md` (work order tagged architectural/cross-cutting/security, PR diff > 10 files) | Surface the opt-in prompt only. Do not load Socratic references unless the user opts in. |
| User explicitly invokes Socratic mode (see `../../rules/pdlc-socratic-mode.md` for the full 7-phrase list, e.g. "be Socratic", "interrogate this", "challenge my design", "examine this", "test my reasoning", "play devil's advocate", "stress-test this") | Apply the rule's activation workflow first; once `socratic_mode_active=true`, load `pdlc-socratic-overlay` |

## Reference Paths

Reference paths use installed locations under
`../_references/pdlc-agent-guardrails/`. In a source checkout, the same files
live under `plugins/pdlc-agent-guardrails/references/`.

The Socratic overlay is a skill, not a reference. Installed path:
`../pdlc-socratic-overlay/SKILL.md`.

| Reference | Path |
|-----------|------|
| Action Intent Detection | `../_references/pdlc-agent-guardrails/action-intent-detection.md` |
| Push-Back Principles | `../_references/pdlc-agent-guardrails/push-back-principles.md` |
| Operational Guardrails | `../_references/pdlc-agent-guardrails/operational-guardrails.md` |
| Output Self-Check | `../_references/pdlc-agent-guardrails/output-self-check.md` |
| Artifact Persistence | `../_references/pdlc-agent-guardrails/artifact-persistence.md` |
| Git Commit Governance | `../_references/pdlc-agent-guardrails/git-commit-governance.md` |
| Session Handoff | `../_references/pdlc-agent-guardrails/session-handoff.md` |
| Work Evidence | `../_references/pdlc-agent-guardrails/work-evidence.md` |
| Code Review Scope | `../_references/pdlc-agent-guardrails/code-review-scope.md` |
| Socratic Method | `../_references/pdlc-agent-guardrails/socratic-method.md` |
| Socratic Gambits | `../_references/pdlc-agent-guardrails/socratic-gambits.md` |
| Socratic Phrasebook | `../_references/pdlc-agent-guardrails/socratic-phrasebook.md` |
| Socratic Rationale | `../_references/pdlc-agent-guardrails/socratic-rationale.md` |
