# Socratic Mode

> Always-loaded activation contract for the Socratic overlay. Keep this
> file terse: it owns triggers, state, exits, budgets, and load paths.
> Runtime method and examples load only after actual activation.

## Default State

The overlay is **off** by default. Default-mode behavior, including the
two-question cap in `push-back-principles.md`, applies unless this rule
activates the overlay.

The overlay is **on** only while `socratic_mode_active=true` for the
activating surface. The boolean is conversational state, not durable
storage, and never latches across unrelated skills, subagents, sessions,
or work surfaces.

Continue Socratic mode on a later turn only when all hold:

1. The user message belongs to the same triggering surface.
2. The prior exchange used `Round N of M. <gambit> to user: ...`, the
   prior exchange was the soft-phrase disambiguation question, or the
   current turn contains a fresh activation trigger.
3. No Off transition has fired: deactivation, recursive-cap summary, or
   workflow exit.

Subagents start inactive unless the parent prompt explicitly passes:
active state, triggering surface, round count, and remaining budget.

If multi-turn inquiry produces durable analysis, write a short note under
`.agents/work/` capturing surface, rounds, open questions, and exit state.

## Auto-Activation Triggers

The overlay engages automatically when any of the following holds.
Detection is LLM-evaluated — match the description against the
current request and active skill context. This rule owns the canonical
runtime trigger set.

**Code/structural signals:**

- The diff or work order touches an ADR file (`*adr*.md`,
  `*decision-record*.md`).
- The change introduces a new external dependency.
- The change modifies an inter-service contract (API, schema, event).
- The change modifies authentication, authorization, or
  secrets-handling code.

**Workflow signals:**

- The active skill is `pdlc-design-authoring` and the design includes
  a new ADR.
- The active skill is `pdlc-principal-engineer-review` and the
  rubric returns `CONDITIONAL`.
- The active skill, droid, or reviewer agent is `pdlc-spec-reviewer`
  and any check returns `PARTIAL`.

## Suggest-Activation Triggers

The overlay does **not** auto-engage or load heavy references on these
signals. Surface one opt-in line and proceed in default mode unless the
user opts in:

> Socratic overlay suggested for [reason]. Reply 'engage Socratic'
> to enable, or proceed to skip.

- The work order is tagged or categorized as architectural,
  cross-cutting, or security. (Soft: depends on user-tagging
  discipline.)
- The PR diff exceeds 10 files. (Soft: agent rarely sees cumulative
  PR diff; file count is a poor proxy for stakes — renames hit this.)

The opt-in prompt is shown at most once per session per signal. If
the user replies with `engage Socratic` or any user-invoke phrase
below, the overlay activates without an additional auto-activation
announcement (the prompt itself was the announcement). Any other
reply proceeds in default mode.

Install-time signals do not trigger activation. A `recommends` chain
changes the install manifest, not the current request.

## User-Invoke Triggers

The overlay engages on any of the following utterances regardless of
stake level. No announcement is required for explicit invocation.

- "be Socratic"
- "interrogate this"
- "challenge my design"
- "examine this"
- "test my reasoning"
- "play devil's advocate"
- "stress-test this"

## Required Activation Workflow

When an auto-activation trigger fires, the user explicitly invokes the
overlay, or the user opts in after suggest-activation:

1. Set `socratic_mode_active=true` for the activating surface.
2. If activation was automatic, prepend the Activation Announcement.
3. Load `../skills/pdlc-socratic-overlay/SKILL.md`.
4. The overlay skill loads runtime references and emits the first gambit
   using the Externalization Contract.

Suggest-activation stops at the opt-in prompt until the user replies
`engage Socratic` or uses another User-Invoke Trigger.

## Skill-Driven Activation And Off Transition

Skills may set `socratic_mode_active=true` directly when their own
challenge rounds receive vague answers. The activating skill owns the
Off transition and must set `socratic_mode_active=false` when any hold:

1. Local inquiry is exhausted by a non-vague answer.
2. The skill workflow exits.
3. The user deactivates per this rule.
4. The recursive cap or surface budget is reached.

Never leave the boolean true because another skill might need it. A new
surface requires a fresh trigger, opt-in, or explicit invocation.

## Deactivation Triggers

Deactivation is unconditional for strong phrases and contextual for soft
phrases.

### Strong Phrases

- "stop interrogating"
- "exit Socratic"
- "exit Socratic mode"
- "enough questions"
- "trust me"
- "I've decided"

### Soft Phrases

Yield on these only when they answer the most recent gambit:

- "proceed"
- "go ahead"
- "ship it"

If ambiguous, ask one meta-disambiguation question. It does not consume
a Socratic round:

> Is that 'proceed' to disable the Socratic interrogation, or 'proceed'
> to do something else?

## Activation Announcement

When the overlay auto-activates, prepend exactly one line to the
next response:

> Socratic overlay engaged for [reason]. Say 'proceed' to disable.

`[reason]` is the matched trigger, such as "ADR file in diff",
"CONDITIONAL rubric outcome", or "new external dependency".

Explicit user invocation does not require an announcement.

## Recursive Cap

Stop at 7 rounds per claim. On cap, summarize open questions and yield;
never silently exit. Per-surface budgets bound multi-claim work:

| Surface | Budget | Notes |
|---|---|---|
| ADR / single claim | 7 rounds | One claim, one elenchus loop |
| Design authoring (single design) | 7 rounds | One design, one elenchus loop |
| Code review (multi-finding) | 10 rounds total across findings | Adversarial surface; fewer rounds prevent fatigue |
| PE review (CONDITIONAL) | 14 rounds total across PARTIAL checks | Multi-check inquiry; total budget bounds marathon risk |
| BDD authoring | Per phase, no flat cap | Skill's own STOP POINTs handle exit |

The user may extend a per-surface budget once with the deliberate
phrase **"extend Socratic"**, which adds that surface's budget again.
"go deeper" is not an extension trigger.

## Externalization Contract

Every active gambit must include round counter and addressee:

> Round 3 of 7. Definition probe to user: …

The `to user` clause proves the agent is not self-grading. Do not emit
`to self` or omit the addressee.

## Composition

While active, the two-question cap in `push-back-principles.md` is
lifted. All other guardrails still apply: `work-evidence.md`,
`output-self-check.md`, `operational-guardrails.md`, and
`artifact-persistence.md`.
