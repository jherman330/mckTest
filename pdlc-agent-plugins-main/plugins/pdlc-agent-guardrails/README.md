# Agent Guardrails

Universal agent behavior patterns for safer, more deliberate AI coding.

## Overview

This plugin provides the `pdlc-agent-guardrails` skill — an on-demand
behavioral reference loader. The skill classifies the current context
and loads only the matching guardrail references for the calling agent
or skill to apply.

It also owns universal always-on behavioral rules that other plugins
should reference rather than duplicate.

## Skills

| Skill | Description |
|-------|-------------|
| `skills/pdlc-agent-guardrails/SKILL.md` | Context-aware guardrail reference loader |
| `skills/pdlc-ci-prompt-generator/SKILL.md` | Generate project-specific AI PR review prompts for CI |

## Rules

| Rule | Description |
|------|-------------|
| `rules/pdlc-right-size-effort.md` | Match planning depth to task complexity and risk |
| `rules/pdlc-verify-before-done.md` | Require verification evidence before claiming completion |
| `rules/pdlc-socratic-mode.md` | Auto-activate Socratic overlay for high-stakes work; user-invocable |

## References

| Reference | Description |
|-----------|-------------|
| `references/artifact-persistence.md` | When and how to persist working artifacts |
| `references/action-intent-detection.md` | Distinguishing ACTION from CONSIDERATION requests |
| `references/operational-guardrails.md` | Pre-action blast-radius gates |
| `references/output-self-check.md` | Pre-completion verification checklist |
| `references/push-back-principles.md` | When to question, warn, or refuse |
| `references/git-commit-governance.md` | Permission model for git commits |
| `references/session-handoff.md` | Continuity protocol between agent sessions |
| `references/work-evidence.md` | Evidence requirements for claimed work |
| `references/code-review-scope.md` | Scoping rules for code review |
| `references/socratic-method.md` | Recursive elenchus methodology for high-stakes inquiry |
| `references/socratic-gambits.md` | Catalog of Socratic question-types per surface |

## Usage

Install this plugin to make the `pdlc-agent-guardrails` skill and its
reference documents available to agents and other plugins that depend
on universal guardrail behavior.

## Socratic Overlay Tutorial

The Socratic overlay is a high-rigor question protocol for work where a
quick clarification pass is not enough. Default guardrails still apply
for routine tasks: the agent asks at most a couple of clarifying
questions, states a best guess, and proceeds. When the Socratic overlay
is active, that two-question cap is lifted for the active surface.

An **overlay** means the behavior is layered on top of the normal
guardrails rather than replacing them. Verification, evidence,
right-sizing, and safety rules still apply. The overlay only changes
how deeply the agent interrogates claims, trade-offs, assumptions, and
vague answers.

### What It Does

While active, the agent runs recursive elenchus:

1. Surface the claim being tested.
2. Ask one Socratic gambit.
3. Treat the user's answer as data, not validation.
4. Recurse if the answer is vague, unbounded, or missing a trade-off.
5. Stop when the inquiry is exhausted, the user disables the overlay,
   or the round budget is reached.

Every emitted question must make the active round visible:

```text
Round 1 of 7. Definition probe to user: What does "secure" mean here:
authz boundaries, secrets handling, auditability, or something else?
```

The `to user` clause matters: the agent is not supposed to answer its
own challenge and proceed. The user grades the answer; the agent asks
the next useful question.

### When It Activates Automatically

The overlay auto-activates for high-stakes work:

- An ADR or decision-record file is in scope (`*adr*.md`,
  `*decision-record*.md`).
- A new external dependency is introduced.
- An inter-service contract changes, such as an API, schema, or event.
- Authentication, authorization, or secrets-handling code changes.
- `pdlc-design-authoring` produces a design with a new ADR.
- `pdlc-principal-engineer-review` returns `CONDITIONAL`.
- `pdlc-spec-reviewer` returns any `PARTIAL` check.

When activation is automatic, the agent announces it before the first
question:

```text
Socratic overlay engaged for [reason]. Say 'proceed' to disable.
```

### When It Is Suggested

Some signals are important but noisy. They prompt instead of activating
automatically:

- A work order is tagged architectural, cross-cutting, or security.
- A PR diff exceeds 10 files.

The agent should say:

```text
Socratic overlay suggested for [reason]. Reply 'engage Socratic'
to enable, or proceed to skip.
```

### User Trigger Phrases

Users can invoke the overlay directly with any of these phrases:

- "be Socratic"
- "interrogate this"
- "challenge my design"
- "examine this"
- "test my reasoning"
- "play devil's advocate"
- "stress-test this"

After a suggestion prompt, `engage Socratic` also enables the overlay.

### Deactivation and Budget

Strong deactivation phrases stop the overlay immediately:

- "stop interrogating"
- "exit Socratic"
- "exit Socratic mode"
- "enough questions"
- "trust me"
- "I've decided"

Soft phrases stop the overlay only when they clearly answer the most
recent Socratic question:

- "proceed"
- "go ahead"
- "ship it"

The default depth budget is 7 rounds per claim. Some workflows use a
surface-level budget instead, such as 14 rounds across a principal
engineer review. The user can extend the active budget once by saying
`extend Socratic`.

### The Six Gambits

The overlay uses six question shapes. Each one attacks a different kind
of ambiguity:

| Gambit | Use it when |
|--------|-------------|
| Definition probe | A term is undefined or slippery |
| Scope probe | Boundaries are unclear |
| Alternative | A decision names no rejected option |
| Consequence | The failure mode is not characterized |
| Restatement | The agent and user may be misaligned |
| Counter-example | A claim sounds universal but may have exceptions |

Example:

```text
User: Challenge my design: we should add Redis caching to make this endpoint fast.

Agent: Round 1 of 7. Definition probe to user: What does "fast" mean
for this endpoint: p50, p95, p99 latency, throughput, or cost per request?

User: Just noticeably faster.

Agent: Round 2 of 7. Counter-example to user: Give me a request pattern
where Redis would not improve perceived latency, or might make correctness
worse.
```

The goal is not to make the agent comfortable. The goal is to make the
claim concrete enough that the user can decide whether it survives.

## PDLC Documentation

Detailed requirements and technical blueprints for this plugin's features:

| Stage | Path |
|-------|------|
| Requirements | `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/` |
| Blueprints | `docs/pdlc/plugins/pdlc-agent-guardrails/foundry/` |
