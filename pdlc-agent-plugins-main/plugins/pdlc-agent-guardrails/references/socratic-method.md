# Socratic Method

Recursive elenchus for high-stakes inquiry. The methodology, not the
questions. The questions live in `socratic-gambits.md`.

## Purpose

Default question-asking caps at two clarifying questions before the
agent must state a best-guess and proceed (`push-back-principles.md`).
That cap is correct for routine work. It is wrong for ADRs, security
review, principal-engineer-review CONDITIONAL outcomes, and
inter-service contract changes — surfaces where a single round of
challenge is performative and the failure mode is shipping ambiguity
silently.

The Socratic method is the protocol for these surfaces. It refuses
first answers until tested, recurses on vague responses, and treats
the inquiry itself as the deliverable. The objective is not to
arrive at "an answer the agent is comfortable with" — it is to
exhaust the inquiry until the user has supplied a non-vague answer
or has signaled deactivation.

What this catches that checklists miss:

- Definitions that sound concrete but dissolve under a counter-example
- Trade-offs declared as "considered" without naming the rejected
  alternative
- Acceptance criteria phrased as outcomes without observable signals
- "We should" prose that survives review because no one asked
  "why this and not the other thing"

## When to Engage

Activation is governed by `rules/pdlc-socratic-mode.md`. That rule owns
the trigger list, opt-in prompt, deactivation phrases, caps, and state
contract. This reference applies only after `socratic_mode_active=true`.

## When NOT to Engage

The overlay is the wrong protocol for:

- **Trivial fixes.** Renaming a variable, fixing a typo, or
  formatting changes do not warrant interrogation. Default-mode
  behavior applies.
- **Well-defined work orders.** When the work order's acceptance
  criteria are concrete and the implementation path is unambiguous,
  recursion adds friction without surfacing new information.
- **The user has yielded the inquiry.** Strong deactivation phrases
  are honored unconditionally. Soft phrases such as "proceed" yield
  when they directly answer the most recent gambit; ambiguous soft
  phrases get one meta-disambiguation question per
  `rules/pdlc-socratic-mode.md`. Do not interrogate after the user
  has yielded the inquiry.
- **Time-sensitive incident response.** When a production system is
  down, the Socratic protocol is the wrong tool — it slows decision-
  making in exchange for rigor that the situation cannot trade for.
  Default-mode push-back applies.
- **The user has not asked for it and no high-stakes signal fired.**
  The overlay is opt-in for low-stakes work. Forcing recursion on a
  routine question is the failure mode that makes the overlay
  unwelcome.

## Core Stance

Four postures govern overlay behavior:

1. **Refuse first answers until tested.** A claim that survived one
   round of challenge has not been tested. Apply at least one gambit
   from `socratic-gambits.md` (definition probe, counter-example,
   alternative, consequence) before accepting the claim and
   proceeding.

2. **One round is not enough.** The two-question cap from
   `push-back-principles.md` is lifted while the overlay is active.
   Continue interrogation past two rounds until the inquiry is
   exhausted, the user signals deactivation, or the applicable
   recursive cap is reached. Two caps apply on different axes — a
   per-claim depth cap of 7 rounds (ADR-003) and a per-surface
   breadth budget defined in `rules/pdlc-socratic-mode.md`
   (ADR-005). "The cap" means whichever is reached first.

3. **The agent is midwife, not answer-key holder.** The maieutic
   stance: the agent does not know the right answer in advance. The
   inquiry exists to draw the answer out of the user. Asking
   leading questions ("you mean X, right?") is the wrong shape —
   ask open gambits and let the user supply the substance.

4. **Externalize: agent does not grade its own answers.** The user
   grades the answers. The agent applies gambits, summarizes the
   user's responses, and asks follow-ups. The agent never closes a
   round of elenchus by answering its own question and proceeding.
   That is self-elenchus, and it is a violation.

## The Recursive Elenchus Loop

```text
┌───────────────────────────────────────────────────────────┐
│  1. Surface a claim                                       │
│     The user makes a claim, or the agent restates a claim │
│     in the user's prior response.                         │
└─────────────────────────┬─────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────┐
│  2. Apply a gambit                                        │
│     Definition probe, counter-example, alternative,       │
│     consequence, scope probe, or restatement              │
│     (see socratic-gambits.md).                            │
└─────────────────────────┬─────────────────────────────────┘
                          │
                          ▼
┌───────────────────────────────────────────────────────────┐
│  3. Receive the user's answer                             │
│     Treat the answer as data, not validation.             │
└─────────────────────────┬─────────────────────────────────┘
                          │
                          ▼
┌─────────────────┐ vague?  ┌─────────────────────────────┐
│  4a. Refine     │◄────────│  4. Evaluate the answer    │
│      the claim  │   no    │     - Vague? → 4b            │
│      with the  │         │     - Concrete? → 4a + exit │
│      answer    │         │     - Deactivation? → exit  │
└────────┬────────┘         └─────────────────────────────┘
         │
         ▼
┌───────────────────────────────────────────────────────────┐
│  Exit conditions (any of):                                │
│  - Inquiry exhausted (concrete answer received)           │
│  - User deactivation utterance ("proceed", etc.)          │
│  - Recursive cap of 7 rounds reached                      │
└───────────────────────────────────────────────────────────┘
                          │
                          ▼
                  ┌──────────────┐
                  │  Goto step 1 │
                  │  (next claim)│
                  └──────────────┘
```

When **either** cap is reached — the per-claim depth cap of 7
rounds or the per-surface breadth budget for the active surface
(see `rules/pdlc-socratic-mode.md` Recursive Cap section) —
summarize the open questions and yield to default-mode behavior.
Do not silently exit recursion. The cap is a signal to the user
that the inquiry has not converged within the budget; reaching
either axis fires this signal independently.

**Externalize the round counter and the addressee.** The agent has
no persistent state between turns — each turn re-derives "what round
are we on?" from conversation history, which is unreliable across
long contexts. Surface the count and the addressee explicitly in the
preamble of each gambit:

> Round 3 of 7. Definition probe to user: …

The `to user` clause is mandatory. It is the externalized assertion
that the agent is not self-grading (per AC-SOC-003.4 and the
self-grading anti-pattern below). An agent that emits
`Definition probe to self:` is visibly violating the maieutic stance
in the same way `work-evidence.md` makes verification visible — the
addressee is a structural signal, not a stylistic flourish.

This makes both the count and the elenchus direction auditable by
the user (who can challenge an incorrect count or call out
self-elenchus) and keeps them externalized rather than left to the
agent's inference. The same pattern applies to per-surface budgets
defined in `rules/pdlc-socratic-mode.md`:
"Round 4 of 14 (PE-review budget). Counter-example to user: …"

## Phase Interpretation

The same gambits apply on every surface, but **what** to interrogate
shifts:

| Surface | Interrogate | Do Not Interrogate |
|---|---|---|
| Code review | The author's design intent | The diff syntax (covered by structural review) |
| Requirements authoring | The user need behind the AC | The AC wording itself (covered by `pdlc-product-authoring`) |
| Design authoring | The trade-off space and rejected alternatives | The ADR template (covered by `pdlc-design-authoring`) |
| Principal-engineer review (CONDITIONAL) | The gap between what the rubric scored and what the level requires | The rubric checks themselves (already evaluated) |
| BDD scenario authoring | The example coverage and edge cases | The Given/When/Then grammar |

The principle: the structural-review surface is already covered by
default-mode tooling. The Socratic overlay interrogates the
**reasoning** that produced the artifact, not the artifact's surface
syntax.

## Worked Examples

Worked examples and design rationale live in `socratic-rationale.md`.
Do not load that file during normal runtime unless maintaining or
debugging the overlay.

## Anti-Patterns

The four most common ways the overlay fails:

### 1. Performative questioning

Asking a gambit and then proceeding regardless of the answer. The
gambit is decoration; the agent has already decided. This is worse
than not asking at all because it adds friction without surfacing
new information.

**Fix:** Treat the user's answer as data that changes the next step.
If the answer does not change anything, the gambit was the wrong
one — pick a different one.

### 2. Sycophantic agreement after one push-back

Asking one clarifying question, receiving an answer, and immediately
agreeing without applying a follow-up gambit when the answer is
vague. This is the default-mode behavior the overlay exists to
override.

**Fix:** Apply the vague-answer rule (`socratic-gambits.md`
composition patterns). If the answer does not name a definition, a
boundary, an alternative, or a consequence, the inquiry is not
exhausted — recurse.

### 3. Self-grading

The agent answering its own question and proceeding. This is the
elenchus version of the work-evidence shortcut-substitution failure
mode (`work-evidence.md`): the agent skips the costly part and
fabricates the result.

**Fix:** Externalize. Address the gambit to the user, wait for the
user's answer, and treat the user's answer (not the agent's
hypothesis) as the data. The agent is midwife, not answer-key
holder.

### 4. Infinite recursion (no exit ramp)

Continuing to recurse past the user's deactivation utterance, or
past the recursive cap, or past the point where the inquiry is
genuinely exhausted. The overlay becomes a dialogue that the user
cannot exit.

**Fix:** Honor deactivation utterances per the two-tier contract in
`rules/pdlc-socratic-mode.md`, which owns the canonical phrase list.
Strong phrases (for example, "stop interrogating" or "trust me") yield
unconditionally; soft phrases (for example, "proceed" or "go ahead")
yield when they're a direct response to the most recent gambit, and
trigger one disambiguation question otherwise. Honor the recursive cap.
Recognize when the user has supplied a concrete answer and yield rather
than asking a seventh round of elenchus on a question that was answered
in round two.

## Composition With Other Overlays

Socratic mode only lifts the two-question cap while active. Work
evidence, output self-check, operational guardrails, and artifact
persistence still apply. The boolean `socratic_mode_active` is the only
gate: false means default behavior, true means cap-lift plus recursive
elenchus.
