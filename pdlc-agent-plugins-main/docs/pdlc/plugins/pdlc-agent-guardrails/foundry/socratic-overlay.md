# Feature Blueprint: Socratic Method Overlay

**Feature:** Socratic Method Overlay
**Plugin:** `pdlc-agent-guardrails`
**Requirement Source:** `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/socratic-overlay.md`
**Status:** Draft
**Date:** 2026-05-08

---

## Feature Summary

The Socratic Method Overlay augments the agent's default question-asking
protocol with recursive elenchus for high-stakes work. The default
protocol — defined by `push-back-principles.md` — caps clarifying
questions at two before the agent must state a best-guess and proceed.
That cap is correct for routine work. It is wrong for ADRs, security
review, principal-engineer-review CONDITIONAL outcomes, and
inter-service contract changes, which routinely survive a single round
of challenge but should not.

The overlay is delivered as:

1. Two on-demand reference documents
   (`references/socratic-method.md`, `references/socratic-gambits.md`)
   loaded by the `pdlc-agent-guardrails` skill when high-stakes signals
   match the relevance table.
2. One always-installed rule (`rules/pdlc-socratic-mode.md`) that
   defines the activation contract — auto-activation triggers,
   user-invocation phrases, deactivation phrases, recursive cap, and
   the mandatory activation announcement.
3. Conditional edits to existing integration files that gate behavior
   on `socratic_mode_active`: `push-back-principles.md` (cap-lift),
   `pdlc-design-authoring/SKILL.md` (proceed-silently override),
   `pdlc-product-authoring/SKILL.md` (challenge-table recursion note),
   `pdlc-bdd/SKILL.md` (canonical-example back-pointer),
   `pdlc-principal-engineer-review/SKILL.md` (CONDITIONAL
   interrogation step), and the `pdlc-reviewer` droid (Socratic review
   fields).

The design principle is **augment, do not replace**. Default behavior is
preserved when the overlay is off. Sibling plugins reference the overlay
by pointer and may include short local adapter blocks, rather than
copying methodology text. The overlay reuses the existing context-aware
loader rather than introducing a parallel infrastructure.

**Requirements covered:** REQ-SOC-001 through REQ-SOC-006.

---

## Component Specification Composition

The overlay composes three existing mechanisms in `pdlc-agent-guardrails`
without modifying their contracts:

| Existing Component | How the Overlay Composes |
|---|---|
| Context-aware loader (`skills/pdlc-agent-guardrails/SKILL.md`) | Three new rows added to the relevance table; two new entries added to the priority sequence between `push-back-principles.md` and `operational-guardrails.md`. Classification logic, zero-load path, and caller-applies model are unchanged. |
| `push-back-principles.md` | One conditional exception block appended to the two-question cap section. The cap remains the default; the exception applies only when `socratic_mode_active` is true. |
| Rule installation pattern (`pdlc-right-size-effort`, `pdlc-verify-before-done`) | New rule `pdlc-socratic-mode.md` follows the same always-installed model: present in every session, but the overlay it gates is off by default. |

The overlay also integrates with two sibling plugins through one-line
pointers:

| Sibling Plugin | Integration Point | Mechanism |
|---|---|---|
| `pdlc-artifacts` | `pdlc-product-authoring`, `pdlc-design-authoring` | Pointer in skill prose; conditional gate on `socratic_mode_active` |
| `pdlc-quality-gates` | `pdlc-principal-engineer-review`, `pdlc-bdd`, `pdlc-reviewer` droid | Pointer in skill prose; CONDITIONAL-path interrogation step; canonical-example back-pointer |

**Grounding:** This composition pattern satisfies REQ-SOC-005
(single source of truth) by isolating methodology to two reference
files plus one rule, and satisfies REQ-SOC-004 (overlay composition) by
gating every sibling-plugin edit on the same boolean.

---

## Solution Design

### Architecture

The overlay is a **three-layer composition** on top of the existing
two-tier guardrail architecture (always-on rules + on-demand
references):

```
┌──────────────────────────────────────────────────────────────┐
│  Layer 3 — Always-installed rule                             │
│  rules/pdlc-socratic-mode.md                                 │
│  Defines socratic_mode_active boolean, activation triggers,  │
│  deactivation utterances, recursive cap, announcement.       │
│  Active in every session; overlay it gates is off by default.│
└──────────────────────────────────────────────────────────────┘
                            │
                            │ reads/sets
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  Layer 1 — Context signal (loader-driven)                    │
│  skills/pdlc-agent-guardrails/SKILL.md relevance table       │
│  Three new rows: auto-activation, suggest-activation, and    │
│  explicit user invocation. Skill escalation is delegated.    │
│  Loads socratic-method.md + socratic-gambits.md when matched.│
└──────────────────────────────────────────────────────────────┘
                            │
                            │ refers downstream skills via
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  Layer 2 — Cross-reference from sibling skills               │
│  One-line pointers in pdlc-product-authoring,                │
│  pdlc-design-authoring, pdlc-principal-engineer-review,      │
│  pdlc-bdd, pdlc-reviewer droid. No methodology copy.         │
└──────────────────────────────────────────────────────────────┘
```

The runtime is the LLM executing the skill set, identical to the
existing context-aware loader runtime. There is no new code, no new
storage, no configuration outside the skill, rule, and reference
files.

**Grounding:** This architecture satisfies REQ-SOC-005 AC-005.3
(loaded via existing relevance-table mechanism) and AC-005.2 (sibling
plugins reference by pointer, no duplication).

### Layer 1 — Context Signal Detection

Three new rows added to the
`skills/pdlc-agent-guardrails/SKILL.md` relevance table. The
**auto** vs **suggest** vs **explicit** distinction maps to the
three activation paths in REQ-SOC-001 (auto-activation per
AC-001.1, suggest-activation per AC-001.2, explicit per
REQ-SOC-002):

| # | Signal Description | Reference to Load | Activation | Requirement |
|---|---|---|---|---|
| 1 | Request matches any of the seven auto-activation triggers (ADR file in diff, new external dependency, inter-service contract change, auth/authz/secrets code, PE-review CONDITIONAL, spec-reviewer PARTIAL, design-authoring includes new ADR) | `socratic-method.md` + `socratic-gambits.md` | auto-engage with announcement | REQ-SOC-001 AC-001.1, AC-001.3 |
| 2 | Request matches a suggest-activation trigger (work order tagged architectural/cross-cutting/security, PR diff > 10 files) | `socratic-method.md` + `socratic-gambits.md` | load and surface opt-in prompt; do not auto-engage | REQ-SOC-001 AC-001.2 |
| 3 | User explicitly invokes Socratic mode via any of the seven invocation phrases ("be Socratic", "interrogate this", "challenge my design", "examine this", "test my reasoning", "play devil's advocate", "stress-test this") | `socratic-method.md` + `socratic-gambits.md` | explicit, no announcement required | REQ-SOC-002 AC-002.1 |

**Trigger-list governance.** AC-SOC-001.1 is the canonical source
of the seven auto-activation triggers. The rule
(`pdlc-socratic-mode.md`) and the methodology reference
(`socratic-method.md`) shall enumerate the same set without
addition or omission. Drift among the three documents is a
landing-blocker per the Default-Behavior Preservation Invariant.

**Demoted and dropped triggers.** A previous draft auto-activated on
work-order tagging ("architectural"/"cross-cutting"/"security") and
on PR diff exceeding 10 files. Both are demoted to suggest because
the first depends on user-tagging discipline (high false-positive
risk) and the second is poorly observable from the agent's typical
context window (renames inflate file counts without inflating
stakes). A previous draft also auto-activated when a `recommends`
chain placed `pdlc-agent-quality` or `pdlc-data-quality` in the
install set; this is dropped entirely because install-time signals
are not session signals — auto-firing on plugin presence converts
every session in those projects into interrogation.

Detection follows the existing LLM-as-classifier model (per
`context-aware-reference-loading.md` ADR-001). The relevance-table
descriptions are evaluated by the executing LLM against the current
context. There is no regex, no scoring threshold, no additional
classifier.

**Recursive escalation is delegated, not loader-driven.** A previous draft
included a third row firing when an authoring skill's "When to Challenge"
round went unresolved. That signal is not observable to the loader (the
loader sees current request context, not prior-turn challenge state per the
caller-applies model in `context-aware-reference-loading.md` ADR-004), so it
was removed. Active skills (`pdlc-product-authoring`,
`pdlc-design-authoring`) instead set `socratic_mode_active=true` directly
when their own challenge rounds receive vague answers, and re-enter the row
under the methodology in `socratic-method.md`. The loader's contract is
unchanged.

### Layer 2 — Cross-Reference and Adapter Pattern

Sibling skills add a pointer using the existing pattern (used today by
5+ skills for `push-back-principles.md`) plus, where needed, a short
local adapter block that names skill-specific entry points, output
fields, or Off-transition responsibilities:

```text
> When the Socratic overlay is active, see
> `../_references/pdlc-agent-guardrails/socratic-method.md` for
> recursive interrogation gambits.
```

The sibling skill's body remains unchanged in default mode. The pointer
and adapter block are declarative — they tell the agent where to look
when the overlay is active and how to connect the central contract to
the local workflow. They do not duplicate trigger lists, deactivation
rules, recursive budgets, methodology text, or gambit catalogs.

### Layer 3 — Always-Installed Rule with Default-Off Overlay

`rules/pdlc-socratic-mode.md` is installed always-on (same model as
`pdlc-right-size-effort.md` and `pdlc-verify-before-done.md`) but the
**overlay it activates is off by default**. The rule's responsibilities:

1. Define `socratic_mode_active` as the state variable that gates all
   sibling-plugin behavior changes.
2. Specify auto-activation triggers (the high-stakes signals from
   REQ-SOC-001).
3. Specify user-invocation triggers (the seven explicit phrases).
4. Specify deactivation utterances and the immediate-yield contract
   (per REQ-SOC-002 AC-002.3).
5. State the activation announcement contract (per REQ-SOC-001 AC-001.3).
6. State the recursive cap of 7 rounds (per REQ-SOC-003 AC-003.3).

### Loading Priority Insertion

The two new references are inserted into the existing priority list
(per `context-aware-reference-loading.md` ADR-003) between
`push-back-principles.md` and `operational-guardrails.md`:

| Priority | Reference |
|---|---|
| 1 | `action-intent-detection.md` |
| 2 | `push-back-principles.md` |
| **3** | **`socratic-method.md` (new, when signal matches)** |
| **4** | **`socratic-gambits.md` (new, when signal matches)** |
| 5 | `operational-guardrails.md` |
| 6 | `output-self-check.md` |
| 7 | `work-evidence.md` |
| 8 | `artifact-persistence.md` |
| 9 | Domain references (git, session, review) |

**Rationale for placement:** Socratic must come after intent
classification (the agent needs to know it is producing output, not
analyzing) and after push-back (the overlay augments push-back's
Question tier), but before output, evidence, and operational checks
(which apply to whatever decision the elenchus produces).

### Activation State Machine

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> AutoActive: AC-001.1 trigger detected
    Off --> Suggested: AC-001.2 soft trigger detected
    Off --> ExplicitActive: user invocation phrase
    Off --> SkillActive: active skill escalates on vague answer
    Suggested --> ExplicitActive: user replies 'engage Socratic'
    Suggested --> Off: user proceeds without engaging
    AutoActive --> Off: strong-phrase deactivation
    AutoActive --> Off: soft-phrase deactivation (gambit-response)
    AutoActive --> Off: recursive cap reached + summary printed
    AutoActive --> Off: inquiry exhausted + workflow exits
    ExplicitActive --> Off: strong-phrase deactivation
    ExplicitActive --> Off: soft-phrase deactivation (gambit-response)
    ExplicitActive --> Off: recursive cap reached + summary printed
    SkillActive --> Off: escalation row resolved + skill workflow exits
    SkillActive --> Off: strong-phrase deactivation
    SkillActive --> Off: recursive cap reached + summary printed
    AutoActive: announce activation (mandatory)
    Suggested: opt-in prompt (one line, once per session per signal)
    ExplicitActive: no announcement required
    SkillActive: announce on first gambit ("escalating to Socratic on vague answer")
```

> **Diagram-vs-prose contract:** The Mermaid diagram collapses
> "deactivation utterance" into two transitions for readability
> (strong vs soft phrase). The full two-tier contract — including
> the disambiguation question for soft phrases issued outside
> gambit-response context — is in the Deactivation Invariants
> section of System Contracts below. Where the diagram and the
> prose differ on edge cases, **the prose is canonical**.

The state machine has four terminal transitions back to Off, all
governed by AC-SOC-005.4:

1. **Deactivation utterance** — honored immediately on strong
   phrases regardless of active round count; honored on soft
   phrases when the utterance is a gambit-response (otherwise
   trigger one disambiguation question). Per REQ-SOC-002 AC-002.3.
2. **Recursive cap reached** — at the per-claim cap (ADR-003) or
   the per-surface budget (ADR-005), whichever applies; the agent
   summarizes open questions and proceeds under default-mode
   behavior. Per REQ-SOC-003 AC-003.3.
3. **Inquiry exhausted + workflow exits** — the user supplied a
   non-vague answer to the active gambit AND the work that
   triggered activation has reached a terminal state (skill
   workflow completed, work order reached terminal state, or the
   row in the "When to Challenge" table that triggered
   skill-driven escalation is resolved).
4. **Suggest decline** — for the `Suggested` state only: the user
   proceeded without engaging the opt-in prompt. The overlay
   never crossed into Active and no announcement is owed.

**Exhausted ≠ workflow-exits.** Earlier drafts used "inquiry
exhausted" as a single Off condition. The current contract requires
both: a non-vague answer AND scope exit. Without the scope exit,
the boolean would leak into the next claim or the next skill in
the same session — the failure mode AC-SOC-005.4 was added to
prevent.

**Default-safe behavior:** If the agent cannot determine whether the
inquiry is exhausted (the user's answer is borderline-vague), it asks
one more gambit rather than yielding silently. Over-asking by one
round is a minor friction cost; under-asking and shipping ambiguity is
the failure mode the overlay exists to prevent.

---

## System Contracts

### Loader → Overlay Contract

The overlay reuses the existing caller-applies model
(per `context-aware-reference-loading.md` ADR-004): the loader returns
the overlay reference content, and the caller (the active skill or the
agent itself) decides how to apply it. The loader does not modify
caller behavior at runtime.

**Input:** Current request context (implicit, in the LLM's context
window) plus the active skill's identity (used to disambiguate
auto-activation triggers like the `pdlc-principal-engineer-review`
CONDITIONAL signal).

**Output:** Zero, one, or two reference documents (`socratic-method.md`,
optionally `socratic-gambits.md`) loaded in priority positions 3 and 4.

**Responsibility boundary:** The loader detects high-stakes signals
and loads references. Setting `socratic_mode_active` is the rule's
responsibility, not the loader's. Applying gambits is the active
skill's responsibility.

### Overlay → Sibling Contract

Sibling plugins consume the overlay through two channels:

1. **By pointer** — each sibling skill includes a one-line cross-
   reference to `socratic-method.md`. The pointer is informational; it
   does not invoke loading on its own.
2. **By boolean gate** — sibling skill prose includes conditional
   behavior gated on `socratic_mode_active`. When the boolean is false,
   the original behavior applies. When true, the overlay-specific
   behavior applies.

The overlay does not modify sibling-plugin contracts at runtime.
Sibling plugins remain self-contained skills that read the overlay's
boolean state and adjust their own behavior accordingly.

### Deactivation Invariants

These invariants hold across all three layers:

1. **Deactivation always wins.** No layer may override a recognized
   deactivation utterance. The rule yields, the loader stops loading
   the overlay references on subsequent turns, and sibling skills
   revert to default behavior.
2. **Two tiers of deactivation, not one.** Per AC-SOC-002.2, strong
   phrases (for example, "stop interrogating" or "trust me") yield
   unconditionally; soft phrases (for example, "proceed" or "go
   ahead") yield only when they're a direct response to the most recent
   gambit. The full phrase list is canonical in
   `rules/pdlc-socratic-mode.md`. The two-tier split prevents
   false-positive deactivation from short utterances like "go ahead and
   read the file" issued mid-session about an unrelated task.
3. **Disambiguation question is not push-back.** When the agent cannot
   determine whether a soft-phrase utterance is a deactivation, it asks
   one meta-question about overlay state. That question does not count
   as a Socratic gambit, does not consume a round of the recursive
   cap, and does not violate the "deactivation without push-back"
   principle — the question is about *which deactivation* the user
   intended, not whether to deactivate.
4. **Activation is announced; deactivation is not.** Auto-activation
   prepends one announcement line per AC-SOC-001.3. Deactivation is
   silent — the next response is in default mode without commentary
   on the state transition.

### Default-Behavior Preservation Invariant

For every sibling-plugin edit made under this feature, the following
must hold:

- When `socratic_mode_active` is false, the file's **semantics** are
  preserved relative to the pre-overlay state for the sections
  modified. Prose may change to introduce the conditional structure,
  but the default-mode branch of every conditional must produce the
  same agent behavior as the original.
- The conditional gate is the only behavioral change; the original
  default-mode behavior is preserved as the default branch of the
  conditional.
- Default-mode readers may notice cosmetic changes (e.g., a
  challenge-table row that now reads "When the overlay is off, …").
  This is a documentation cost, not a behavioral regression. The
  invariant is about agent behavior under default mode, not
  byte-for-byte text equality.

This invariant is the central acceptance criterion across WO-213
(push-back cap), WO-214 (product-authoring challenge table), WO-215
(design-authoring proceed-silently), and WO-217 (principal-engineer-
review CONDITIONAL path). The three medium-risk WOs (213, 215, 217)
are recommended for batched review specifically to verify this
invariant holds consistently.

---

## Architecture Decision Records

### ADR-001: Single-Plugin Ownership

**Context:** The Socratic overlay could be implemented as a standalone
plugin (`pdlc-socratic`) with its own loader, references, and rule, or
as a feature within `pdlc-agent-guardrails`.

**Decision:** Implement as a feature within `pdlc-agent-guardrails`.

**Rationale:**

- The plugin's stated charter is "context-aware behavioral guardrails
  and universal governance rules for AI coding agents." The overlay
  fits exactly within that charter.
- The plugin's central skill is already a context-aware reference
  loader with a documented relevance table. Adding new context signals
  and references is the documented extension point
  (`context-aware-reference-loading.md` REQ-CXLD-007).
- A standalone plugin would re-implement the loader infrastructure,
  duplicate the always-on rule installation pattern, and force every
  consumer (`pdlc-artifacts`, `pdlc-quality-gates`, `pdlc-focus-model`)
  to add a second `recommends` entry.
- The repo's `AGENTS.md` directs: "Prefer `recommends` when your
  plugin only shares vocabulary or documentation with a sibling —
  forcing installation of methodology companions via `depends_on`
  blocks users who want to pilot narrower subsets of the toolkit."
  Splitting Socratic into a separate plugin would require either
  `depends_on` (blocking the narrower-subset use case) or
  `recommends` (creating a soft dependency that is still a
  cross-plugin coupling).

**Trade-off:** `pdlc-agent-guardrails` accumulates surface area. This
is bounded by the artifact inventory: 2 new references, 1 new rule, 1
relevance-table addition. The plugin already houses 9 references and
2 always-on rules; the overlay adds ~30% to that count, which is below
the threshold where extraction would be warranted.

**Grounding:** REQ-SOC-005 AC-005.1, AC-005.3.

---

### ADR-002: Always-Installed Rule with Default-Off Overlay

**Context:** The activation contract (triggers, deactivation, cap,
announcement) could be delivered as (a) an opt-in installable plugin
component that users explicitly enable, (b) a documentation-only file
referenced by other skills, or (c) an always-installed rule whose
overlay is off by default.

**Decision:** Always-installed rule with default-off overlay (option
c).

**Rationale:**

- Auto-activation on high-stakes signals is the central feature
  (REQ-SOC-001). Auto-activation requires the rule to be active in
  every session, otherwise the high-stakes signal cannot trigger
  anything. Option (a) defeats the auto-activation requirement.
- A documentation-only file (option b) cannot enforce the
  announcement contract (AC-SOC-001.3) or the deactivation-always-wins
  invariant. It can describe them, but the agent has no obligation to
  read the file on every session.
- Always-installed rules already exist in this plugin
  (`pdlc-right-size-effort`, `pdlc-verify-before-done`). The pattern is
  established and consumes minimal context per session because the
  rule is short and the overlay it gates is off in default-mode work.

**Trade-off:** Every session pays the context cost of loading the
activation rule, even when the overlay never engages. The rule is
materially larger than the two existing always-on rules because it
contains the activation, deactivation, budget, and state contracts in
one place; that cost is accepted to keep the overlay default-off while
still discoverable on high-stakes signals.

**Grounding:** REQ-SOC-001 AC-001.1, AC-001.3; REQ-SOC-005 AC-005.3.

---

### ADR-003: Recursive Cap of 7 Rounds

**Context:** REQ-SOC-003 AC-003.3 requires a hard upper bound on
elenchus rounds to prevent unbounded interrogation. The cap could be
unbounded (infinite recursion until deactivation), small (3-5 rounds),
or set higher (10+).

**Decision:** Cap at 7 rounds.

**Rationale:**

- Unbounded recursion is unacceptable: a slow LLM, a confused user,
  or a malformed gambit could keep the agent looping until session
  exhaustion. The deactivation-always-wins invariant is necessary
  but not sufficient — the user might forget the deactivation
  phrase, or might be unwilling to interrupt a respectful
  interrogation.
- The cap must be high enough to allow definition probing,
  alternative enumeration, and counter-example testing on genuinely
  complex inquiries; 3–5 feels too low based on the change author's
  intuition.
- **7 is a placeholder, not a derived value.** It was confirmed by
  the user on 2026-05-08 with no empirical basis. The number sits
  inside the plausible 5–10 band and is sized to be revisable rather
  than correct.

**Trade-off:** A wrong cap (too low or too high) is the most likely
ergonomic friction the overlay introduces. The cap is **subject to
revision via ADR amendment after the first three real high-stakes
sessions**, not by silent edit. If the cap is reached frequently
without the inquiry being exhausted, raise it. If sessions consistently
yield before reaching 7, lower it. Either change ships as an ADR-003
amendment with a new "Date" stamp and a brief evidence summary.

**Grounding:** REQ-SOC-003 AC-003.3.

---

### ADR-004: Pointer-Based Composition with Local Adapter Blocks

**Context:** Sibling plugins (`pdlc-artifacts`, `pdlc-quality-gates`)
need to apply the Socratic methodology when the overlay is active.
Three options:

- (a) Copy the methodology and gambit catalog into each sibling skill
  that needs it. Each skill becomes self-contained.
- (b) Each sibling skill links to the methodology by pointer and, when
  needed, includes a short local adapter block for skill-specific entry
  points, output fields, or Off-transition responsibilities.
- (c) Sibling skills declare a `depends_on` relationship that forces
  installation of the overlay's reference files into the sibling's
  context.

**Decision:** Pointer-based composition with local adapter blocks
(option b).

**Rationale:**

- Copy-paste (option a) creates drift: a methodology update has to be
  replicated across 5+ skill files, and the existing toolkit already
  accumulates methodology in references precisely to avoid this.
  AC-SOC-005.2 preserves the single source of truth by allowing only
  local adapter prose in sibling files, not copies of the methodology,
  gambit catalog, trigger lists, deactivation rules, or budget table.
- `depends_on` (option c) violates the AGENTS.md preference for
  `recommends` over `depends_on` for cross-plugin coupling that is
  not strictly required for correctness. The sibling plugins function
  correctly without the overlay (default behavior is unchanged); the
  overlay is an enhancement, not a prerequisite.
- The pointer pattern is already in use for `push-back-principles.md`
  by 5+ skills. The infrastructure is established, the agents already
  follow pointers, and adding Socratic to the same pattern requires
  zero new mechanics.

**Trade-off:** Pointer-following is a runtime cost — the agent has to
read the pointed-to file. Local adapter blocks add a small amount of
skill-specific prose, but keep the central method, triggers, exits, and
budgets in one place. The alternative (copy-paste) trades runtime cost
for maintenance cost, which is the worse trade in a multi-plugin
toolkit.

**Grounding:** REQ-SOC-005 AC-005.2; AGENTS.md project rule
("Single source of truth").

---

### ADR-005: Per-Surface Round Budget

**Context:** The recursive cap of 7 rounds (ADR-003) is a per-claim
cap. The principal-engineer-review use case applies the overlay across
N PARTIAL checks in one session; uniform per-check dosage produces
7×N total rounds, which on a 5–15-PARTIAL-check disposition becomes
35–105 user round-trips before disposition. The 2026-05-08 self-review
of this design flagged that as friction theater rather than
validation.

**Decision:** Per-surface round budgets, not flat per-claim caps.
ADR-003's 7-round cap remains the per-claim depth ceiling; ADR-005
governs per-surface breadth.

| Surface | Budget | Rationale |
|---|---|---|
| ADR / single claim | 7 rounds | One claim, one elenchus loop (ADR-003) |
| Code review (multi-finding) | 10 rounds total across findings | Reviewer surface is adversarial; fewer rounds prevent fatigue |
| PE review (CONDITIONAL) | 14 rounds total across PARTIAL checks | Multi-check inquiry; total budget bounds the marathon risk |
| Design authoring (single design) | 7 rounds | One design, one elenchus loop |
| BDD authoring | Per phase, no flat cap | The skill's own STOP POINTs handle exit |

**Rationale:**

- A flat 7-round cap on multi-claim surfaces produces 7×N rounds,
  which exceeds reasonable interrogation budgets. Total-budget caps
  bound the marathon risk at the surface boundary.
- The user may extend the budget once with the deliberate phrase
  **"extend Socratic"** (adds the surface's budget again). This
  converts dosage from a hard cap into a default with an explicit
  override. The phrase is intentionally non-natural — using "go
  deeper" or other natural phrases would create the same false-
  positive failure mode that motivated the soft-phrase deactivation
  tier in REQ-SOC-002 AC-002.2.
- The PE-review 14-round budget is a placeholder, sized to allow
  ~3 rounds across each of the typical 5 PARTIAL checks. Like
  ADR-003's 7-round cap, this is an unverified default subject to
  revision after the first three real CONDITIONAL sessions.

**Trade-off:** Surfaces with many genuinely distinct claims (e.g.,
a PE-review with 15 PARTIAL checks) cannot interrogate every check
exhaustively within the budget. The agent must prioritize.
Prioritization heuristic: target checks with the largest gap between
current score and the target level.

ADR-003 governs single-claim depth; ADR-005 governs multi-claim
breadth. They compose: a single high-stakes claim within a
PE-review session can still consume up to 7 rounds (ADR-003), but
the total across all claims in that session is capped at 14
(ADR-005).

**Grounding:** Code-review finding #4 (2026-05-08); REQ-SOC-003
AC-003.3.

---

## Verification Plan

Per-WO acceptance is defined in WO-208 through WO-218. The
cross-feature verification check, run after WO-217 lands:

1. **Default-mode regression:** Trigger a low-stakes session
   (single-line edit, no ADR signal, no explicit invocation). Verify
   that push-back caps at two questions, design-authoring proceeds
   silently when no upstream requirements exist, and product-authoring
   follows the unmodified "When to Challenge" table.
2. **Auto-activation visibility:** Trigger a high-stakes session
   (touch an ADR file). Verify the activation announcement appears,
   the announcement names the reason, and the deactivation utterance
   is honored.
3. **Cross-overlay non-regression:** With the overlay active, trigger
   the existing always-active guardrails (`output-self-check`,
   `work-evidence`, `pdlc-right-size-effort`). Verify each still
   applies — the overlay must not silently weaken sibling guardrails.
4. **Recursive cap behavior:** Trigger a high-stakes session and
   provide vague answers for 7 rounds. Verify the agent summarizes
   open questions and yields to default mode at round 7, rather than
   continuing or silently exiting.
5. **Bidirectional citation:** Verify `socratic-method.md` cites
   `pdlc-bdd` expand mode as the canonical example, and that
   `pdlc-bdd/SKILL.md` cites `socratic-method.md` as the underlying
   methodology vocabulary. Single-direction citation is a regression.

6. **Self-application gate.** Before the overlay is considered
   landed, apply the overlay to its own change set as a high-stakes
   (ADR-bearing) review. The overlay must produce zero blocking
   findings on the design it implements; if it surfaces a blocking
   finding on its own design, address the finding and re-run. This
   gate is a one-time prerequisite for the initial landing.
   Subsequent edits to the overlay are reviewed under default-mode
   rules (or under the overlay if they touch ADRs again). The gate
   is the meta-finding from the 2026-05-08 self-review made
   structural — the design's first canonical use is itself.

7. **Install regression.** Run `plugins-install.sh
   pdlc-agent-guardrails` on each harness and confirm
   `pdlc-socratic-mode.md` lands in the expected rule directory:

   - Droid: `~/.factory/rules/pdlc-socratic-mode.md`
   - Cursor: `.cursor/rules/pdlc-socratic-mode.md` or the user-level dir
   - Copilot: `.github/copilot/rules/pdlc-socratic-mode.md`

   The "always-installed" claim in the rule is fact-checked here. If
   the rule does not land on a harness, treat as a blocking install
   bug rather than a doc bug — the rule's correctness depends on it
   being present in every session.
