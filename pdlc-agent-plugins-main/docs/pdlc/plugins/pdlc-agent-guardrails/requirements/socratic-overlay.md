# Socratic Method Overlay

## Overview

AI coding agents in this toolkit are governed by a push-back protocol
that caps clarifying questions at two before the agent must state a
best-guess and proceed. That cap is correct for low-stakes work — it
prevents infinite clarification loops and keeps the agent unblocking
itself on routine tasks. It is wrong for high-stakes work. Architectural
decisions, security-sensitive review, and ADR-bearing designs survive
checklists routinely; what they do not survive is recursive elenchus.
The Socratic method — refusing first answers until tested, asking
follow-up gambits when responses are vague, and treating the inquiry
itself as the deliverable — is the missing protocol for these surfaces.

This feature consolidates scattered Socratic-adjacent mechanics already
present in the toolkit (the BDD expand mode's Story → Rules → Examples
→ Questions sequence, the push-back-principles Question tier, "When to
Challenge" tables in authoring skills) into a single behavioral
**overlay** that augments default behavior rather than replacing it.
The overlay is owned by `pdlc-agent-guardrails` because that plugin's
charter is "context-aware behavioral guardrails and universal
governance rules for AI coding agents," and its central skill is
already a context-aware reference loader with a documented relevance
table. The overlay reuses the loader's signal-to-reference mechanism,
adds an always-installed rule that defines the activation contract, and
wires sibling plugins to the methodology by pointer rather than copy.

Users need this feature because checklist-only review and capped
question-asking are **hypothesized** to have failure modes for
high-stakes work: a single round of "are you sure?" risks being
performative, and the two-question cap may stop the agent before
reasoning is exhausted on architectural or security-sensitive surfaces.
This is a working hypothesis — empirical evidence from the toolkit's
own session record has not yet been collected; the overlay's first
several high-stakes sessions are themselves the validation of the
motivating claim. The Socratic overlay makes recursive interrogation
the default for high-stakes surfaces while leaving low-stakes default
behavior unchanged. Auto-activation is announced and instantly
dismissible so the user retains full control even if the hypothesis
turns out to be wrong on a given surface.

## Terminology

- **Socratic overlay**: A behavioral mode that augments the agent's
  default question-asking with recursive interrogation. The overlay
  composes with existing guardrails rather than replacing them.
- **Elenchus**: The recursive question-test-refine loop at the core of
  the Socratic method. Surface a claim, test it with a counter-example
  or definition probe, refine the claim, repeat until the inquiry is
  exhausted.
- **Maieutic stance**: The midwife posture — the agent does not hold
  the answer, it draws the answer out of the user. The agent does not
  grade its own answers (no self-elenchus).
- **Gambit**: A specific question type in the Socratic catalog —
  definition probe, scope probe, alternative, consequence, restatement,
  counter-example. Gambits are surface-specific in their phrasing but
  uniform in their structure.
- **Auto-activation**: The overlay engaging without an explicit user
  trigger, in response to a high-stakes signal detected by the rule
  (`pdlc-socratic-mode.md`). Auto-activation must be announced.
- **`socratic_mode_active`**: The boolean state variable defined by
  the rule. Sibling plugin edits gate behavior on this flag so that
  default behavior is unchanged when the overlay is off.
- **Recursive cap**: A composite ceiling on elenchus rounds with two
  axes: a **per-claim depth cap** (7 rounds on a single claim, per
  ADR-003) and a **per-surface breadth cap** (a total-rounds budget
  across claims within one surface, per ADR-005 and the table in
  `rules/pdlc-socratic-mode.md`). Both are placeholder values
  subject to revision via ADR amendment after first three real
  high-stakes sessions. "The cap" in agent-facing prose means
  "whichever cap is reached first."

## Requirements

---

### REQ-SOC-001: Overlay Auto-Activation

**User Story:** As an agent operating on high-stakes work (ADRs,
architectural decisions, security review, CONDITIONAL principal-
engineer-review outcomes), I want the Socratic overlay to engage
automatically, so that I do not silently ship architectural decisions
that survived only one round of challenge.

**Acceptance Criteria:**

- **AC-SOC-001.1:** The overlay shall **auto-activate** (engage
  without user opt-in, per AC-SOC-001.3 announcement contract) when
  any of the following structural or workflow signals is detected.
  This is the canonical auto-activation trigger list; the rule
  (`rules/pdlc-socratic-mode.md`) and the methodology reference
  (`references/socratic-method.md`) shall enumerate the same set
  without addition or omission:
  1. The active work order, diff, or skill context touches an ADR
     file (`*adr*.md`, `*decision-record*.md`).
  2. The change introduces a new external dependency.
  3. The change modifies an inter-service contract (API, schema,
     event).
  4. The change modifies authentication, authorization, or
     secrets-handling code.
  5. The active skill is `pdlc-principal-engineer-review` and the
     rubric returns `CONDITIONAL`.
  6. The active skill is `pdlc-spec-reviewer` and any check returns
     `PARTIAL`.
  7. The active skill is `pdlc-design-authoring` and the design
     includes a new ADR (this overlaps with #1 once the ADR file
     lands; both are kept so the trigger fires before the file
     exists on disk).
- **AC-SOC-001.2:** The overlay shall offer **suggest-activation**
  (surface a one-line opt-in prompt, do not auto-engage) when any of
  the following soft signals is detected:
  1. The work order is tagged or categorized as architectural,
     cross-cutting, or security. Soft because it depends on
     user-tagging discipline at work-order-authoring time.
  2. The PR diff exceeds 10 files. Soft because the agent rarely
     sees the cumulative PR diff and file count is a poor proxy for
     stakes (renames hit this).

  The opt-in prompt shall read: `Socratic overlay suggested for
  [reason]. Reply 'engage Socratic' to enable, or proceed to skip.`
  The user's next utterance disposition the prompt: `engage Socratic`
  (or any user-invoke phrase from AC-SOC-002.1) activates;
  anything else proceeds in default mode without re-prompting in
  the same session.
- **AC-SOC-001.3:** When auto-activation occurs, the agent shall
  prepend one announcement line to its next response in the form
  `Socratic overlay engaged for [reason]. Say 'proceed' to disable.`
  Auto-activation without an announcement is a regression. The
  suggest-activation opt-in prompt in AC-SOC-001.2 is a separate
  contract and shall not be conflated with the auto-activation
  announcement.
- **AC-SOC-001.4:** When the active skill is `pdlc-design-authoring`
  and the design includes a new ADR (auto-activation trigger #7 in
  AC-SOC-001.1), the design-authoring "proceed silently" default
  shall yield to a purpose-elicitation question per AC-SOC-004.2.
- **AC-SOC-001.5:** Install-time signals (e.g., a `recommends` chain
  placing `pdlc-agent-quality` or `pdlc-data-quality` in the install
  set) shall **not** trigger auto- or suggest-activation. The
  overlay activates per session in response to session-time signals,
  not in response to plugin presence in the install set.

---

### REQ-SOC-002: Overlay User Invocation

**User Story:** As a user working on a low-stakes task that I
nonetheless want stress-tested, I want explicit phrases that engage
the overlay on demand, and I want explicit phrases that disengage it
immediately, so that I retain full control over when the agent
interrogates me.

**Acceptance Criteria:**

- **AC-SOC-002.1:** When the user's request contains any of the
  invocation phrases ("be Socratic", "interrogate this", "challenge my
  design", "examine this", "test my reasoning", "play devil's
  advocate", "stress-test this"), the overlay shall activate
  regardless of stake level. Auto-activation announcement is not
  required for explicit user invocation.
- **AC-SOC-002.2:** Deactivation phrases come in two tiers whose canonical
  runtime list is owned by `rules/pdlc-socratic-mode.md`. **Strong
  phrases** (for example, "stop interrogating" or "trust me") deactivate
  the overlay immediately wherever they appear in the user's utterance,
  regardless of conversational context. **Soft phrases** (for example,
  "proceed" or "go ahead") deactivate only when they appear as the user's
  response to the most recent Socratic gambit; when a soft phrase appears
  in an unrelated utterance during an overlay-active session, the overlay
  continues. When the agent cannot determine whether a soft-phrase
  utterance is a deactivation, it shall ask one disambiguation question
  before yielding.
- **AC-SOC-002.3:** Strong-phrase deactivation utterances shall be
  honored without push-back, regardless of how many rounds of elenchus
  have completed and regardless of whether the agent considers the
  inquiry exhausted. Soft-phrase deactivation utterances may trigger
  one disambiguation question per AC-SOC-002.2; the disambiguation
  question is not push-back and does not count as a Socratic gambit.

---

### REQ-SOC-003: Recursive Interrogation

**User Story:** As a user authoring requirements, designs, or
high-stakes review, I want the agent to recurse on vague answers
rather than stopping at the first plausible response, so that
ambiguity does not escape into specifications or merged code.

**Acceptance Criteria:**

- **AC-SOC-003.1:** When the overlay is active, the
  `push-back-principles.md` two-question cap shall be lifted. The
  agent shall continue interrogation past two rounds until one of the
  exit conditions in AC-SOC-003.3 is met.
- **AC-SOC-003.2:** When the user's answer to a Socratic question is
  itself vague (definition not given, scope not bounded, alternative
  not named, consequence not characterized), the agent shall ask a
  follow-up gambit before proceeding with design, implementation, or
  disposition.
- **AC-SOC-003.3:** The agent shall stop recursion when any of the
  following hold: (a) the inquiry is exhausted (the user has
  supplied a non-vague answer to the active gambit), (b) the user
  signals deactivation per AC-SOC-002.2, or (c) the applicable
  recursive cap is reached. On (c) the agent shall summarize the
  open questions and proceed under default-mode behavior, not
  silently exit recursion.

  **Two caps apply, on different axes.** The recursive cap is not a
  single number; it is a depth cap *and* a breadth cap that compose:

  - **Per-claim depth cap:** 7 rounds of elenchus on a single claim.
    This bounds how deep the agent recurses on one definition,
    one trade-off, one assumption.
  - **Per-surface breadth cap:** a total-rounds budget across all
    claims interrogated within a single surface (e.g., a code
    review, a PE-review CONDITIONAL pass). This bounds the
    marathon failure mode that arises on multi-claim surfaces
    where 7×N would produce dozens of round-trips.

  The per-surface budget table is owned by the rule
  `rules/pdlc-socratic-mode.md` (Recursive Cap section). The
  numerical defaults and their rationale are recorded as ADR-005 in
  the corresponding blueprint
  (`docs/pdlc/plugins/pdlc-agent-guardrails/foundry/socratic-overlay.md`).
  Sibling skills shall reference the rule's table by pointer rather
  than restate the numbers, so cap revisions ship in one place.

  Both caps are placeholder values subject to revision via ADR
  amendment after the first three real high-stakes sessions per
  ADR-003 and ADR-005. Until amended, "the cap" in any agent-facing
  prose means "whichever cap is reached first" — depth or breadth.
- **AC-SOC-003.4:** The agent shall not grade its own answers. When
  recursing, the gambit must be addressed to the user, not to the
  agent itself. Self-elenchus (the agent answering its own question
  and proceeding) is a violation.

---

### REQ-SOC-004: Overlay Composition

**User Story:** As an agent loading multiple guardrail references, I
want the Socratic overlay to compose cleanly with other overlays, so
that activating Socratic does not silently weaken or duplicate other
guardrail behavior.

**Acceptance Criteria:**

- **AC-SOC-004.1:** When the Socratic overlay is active, the
  `push-back-principles.md` two-question cap shall be lifted per
  AC-SOC-003.1, and the cap-lift exception shall be documented in
  `push-back-principles.md` itself rather than in a separate
  reference.
- **AC-SOC-004.2:** When the Socratic overlay is active, the
  `pdlc-design-authoring` "Proceed silently — trust the user's intent"
  default for the row "No upstream requirements exist for the feature"
  shall be replaced by a purpose-elicitation question
  (`What user need or product goal motivates this feature? I will
  design from your answer.`). When the overlay is off, the default
  behavior shall be unchanged.
- **AC-SOC-004.3:** All other overlays in `pdlc-agent-guardrails`
  (`work-evidence.md`, `output-self-check.md`,
  `operational-guardrails.md`, `artifact-persistence.md`) shall apply
  unchanged regardless of overlay state. Activating Socratic shall not
  bypass evidence requirements, completion-claim checks, blast-radius
  gates, or persistence rules.
- **AC-SOC-004.4:** When the Socratic overlay is active in the
  `pdlc-product-authoring` skill, the existing "When to Challenge"
  table shall be augmented with an instruction to recurse on each row
  until the inquiry is exhausted. The table itself shall not be
  rewritten — the overlay is additive.

---

### REQ-SOC-005: Single Source of Truth

**User Story:** As a plugin author wiring my skill to the Socratic
overlay, I want the methodology documented in exactly one location,
so that I can compose by pointer rather than copying methodology text
across plugins and accumulating drift.

**Acceptance Criteria:**

- **AC-SOC-005.1:** The overlay methodology shall live in
  `plugins/pdlc-agent-guardrails/references/socratic-method.md`. The
  gambit catalog shall live in
  `plugins/pdlc-agent-guardrails/references/socratic-gambits.md`. The
  activation contract (triggers, deactivation, announcement,
  recursive cap) shall live in
  `plugins/pdlc-agent-guardrails/rules/pdlc-socratic-mode.md`.
- **AC-SOC-005.2:** Sibling plugins (`pdlc-artifacts`,
  `pdlc-quality-gates`) shall reference the overlay by pointer using
  the existing pattern
  (`> When the Socratic overlay is active, see ...`). They may include
  short local adapter blocks that name skill-specific entry points,
  output fields, or Off-transition responsibilities. They shall not
  duplicate methodology text, gambit catalogs, trigger lists,
  deactivation rules, or recursive budget tables into their own skill
  files.
- **AC-SOC-005.3:** The overlay shall be loaded by the
  `pdlc-agent-guardrails` skill via the existing relevance-table
  mechanism. Three new context-signal rows shall be added (auto-
  activation on high-stakes signals per AC-SOC-001.1, suggest-
  activation on soft signals per AC-SOC-001.2, explicit user
  invocation per AC-SOC-002.1); the loader's classification logic,
  priority ordering, and zero-load path shall not be modified.
  Recursive escalation from authoring skills (per AC-SOC-003.2)
  is **not** loader-driven — active skills set
  `socratic_mode_active` directly when their own challenge rounds
  receive vague answers, because prior-turn challenge state is not
  visible to the loader's caller-applies model.
- **AC-SOC-005.4:** Skills that set `socratic_mode_active=true`
  per AC-SOC-005.3 are also responsible for setting it back to
  false. The Off transition shall fire when **any** of the
  following holds: (a) the user supplied a non-vague answer to
  the gambit that triggered the escalation and the row that
  motivated the escalation is resolved; (b) the skill's primary
  workflow exits; (c) the user signals deactivation per
  AC-SOC-002.2; or (d) the recursive cap per AC-SOC-003.3 is
  reached. Skills shall not leave the boolean true past their own
  workflow scope — cross-skill overlay continuation requires a
  fresh activation trigger in the next skill's context.
  Auto-activation paths (AC-SOC-001.1) use the same Off contract,
  with "skill workflow exits" interpreted as "the work order or
  task that triggered auto-activation reaches a terminal state."
- **AC-SOC-005.5:** The feature shall be registered in
  `plugins/pdlc-agent-guardrails/sync-manifest.json` as a 7th feature
  entry pointing to this requirements doc and the corresponding
  foundry blueprint.

---

### REQ-SOC-006: Canonical Example Citation

**User Story:** As an agent learning the Socratic methodology from
the reference document, I want a working example already in the
toolkit to ground the abstraction, so that I apply gambits concretely
rather than improvising from prose.

**Acceptance Criteria:**

- **AC-SOC-006.1:** The methodology reference (`socratic-method.md`)
  shall cite `pdlc-bdd` expand mode's Story → Rules → Examples →
  Questions sequence as the canonical worked example of the
  recursive elenchus loop. The citation shall include the file path
  and a short explanation of how the BDD STOP POINTs map to elenchus
  refinement boundaries.
- **AC-SOC-006.2:** The `pdlc-bdd` skill shall include a back-pointer
  identifying its expand mode as a Socratic implementation, citing
  `socratic-method.md` for the underlying methodology vocabulary.
  Without the back-pointer, the citation in AC-SOC-006.1 is
  unilateral.
- **AC-SOC-006.3:** Future canonical examples shall follow the same
  bidirectional-citation pattern: the methodology cites the example,
  and the example cites the methodology. Single-direction citations
  are a regression.

---

## Feature Behavior & Rules

**Default behavior must not change.** Every edit to an existing file
made under this feature is gated on `socratic_mode_active`. When the
flag is false, the file's original semantics apply. This includes the
push-back two-question cap, the design-authoring "proceed silently"
row, and the principal-engineer-review CONDITIONAL disposition path.
Regression of default behavior is not an acceptable trade-off for
overlay activation.

**Auto-activation must be announced.** Per AC-SOC-001.3, every
auto-activation prepends one line to the next response that names the
reason and the deactivation utterance. The announcement is not
optional. Without it, auto-activation is invisible and undismissible,
which violates the user-control principle in REQ-SOC-002.

**Deactivation always wins, with the strong/soft split preserved.**
Per AC-SOC-002.3, strong deactivation utterances are honored
unconditionally. Soft phrases yield only when they are direct responses
to the most recent Socratic gambit; when context is unclear, the agent
asks one meta-disambiguation question and then honors the user's answer.
The full phrase list is canonical in `rules/pdlc-socratic-mode.md`.
The agent does not push back on a recognized deactivation, does not ask
"are you sure?", and does not complete a final round of elenchus before
yielding. This is the explicit safety valve that makes auto-activation
acceptable.

**Cross-overlay precedence.** When multiple overlays are active, the
existing `pdlc-agent-guardrails` loader priority order applies. The
Socratic overlay sits between `push-back-principles.md` and
`operational-guardrails.md` in the priority list — it is loaded after
intent classification and push-back but before output, evidence, and
operational checks. The overlay augments push-back's Question tier; it
does not replace it.

**Personal `~/AGENTS.md` engagement model.** The user's personal
engagement model is "one round of pushback, stand down on
acknowledgment." The Socratic overlay does not conflict: the personal
model governs the agent's general posture across all sessions; the
overlay is a per-task augmentation that activates on high-stakes
signals or explicit invocation. When both apply, the overlay's
recursive interrogation supersedes the personal model's one-round cap
for the active task only. Default sessions remain governed by the
personal engagement model alone.

**Hooks integration is deferred.** A future enhancement could enforce
overlay activation through a Cursor / Droid / Copilot hook (e.g.,
"block agent output if `socratic_mode_active==true` and no
announcement line is present", or "block work-order completion if the
overlay should have engaged but didn't"). This is in scope for a
follow-up to `pdlc-quality-gates` and is explicitly out of scope for
the initial overlay implementation.

**Known incompleteness:** Until the announcement-enforcement hook
ships, the activation announcement is enforced by the same LLM that
decides to activate. This is aspirational, not structural. The
overlay's own guardrail-reliability spectrum
(`push-back-principles.md`: *structural > behavioral > aspirational*)
flags self-inspection as unreliable for LLMs. Users who require
structural enforcement of the announcement contract must wait for the
hook follow-up; users piloting the overlay accept this known gap.
The same caveat applies to the self-elenchus prohibition in
AC-SOC-003.4 — there is no structural mechanism preventing the agent
from grading its own answers, only the prose rule.
