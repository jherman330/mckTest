# Feature Blueprint: Action & Intent Governance

**Feature:** Action & Intent Governance
**Plugin:** `pdlc-agent-guardrails`
**Status:** Draft
**Date:** 2026-03-23
**Requirement:** `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/action-intent-governance.md`

---

## Feature Summary

Action & Intent Governance is a behavioral governance model injected into
AI coding agents via the `pdlc-agent-guardrails` skill. It solves two failure
modes: agents making changes when users wanted analysis, and agents
stalling with questions when users wanted immediate action.

The model has three components:

1. **Intent Classification** — A signal-word heuristic that classifies
   every request as ACTION, CONSIDERATION, or AMBIGUOUS before any work
   begins (REQ-AIGOV-001, REQ-AIGOV-003).
2. **Three-Tier Escalation** — A progressive push-back system (Question →
   Warn → Refuse) that gates risky or unclear requests proportionally
   (REQ-AIGOV-005 through REQ-AIGOV-008).
3. **User Override** — A single-acknowledgment escape hatch that restores
   user authority after risk disclosure (REQ-AIGOV-009).

For simple, unambiguous requests with no risk signals, governance adds
zero overhead — the agent classifies and proceeds immediately.

---

## Solution Design

### Architecture

The governance model is implemented as a set of **reference documents**
loaded on-demand by the `pdlc-agent-guardrails` skill. There is no runtime
code, no state machine library, and no external service. The architecture
is entirely prompt-injected behavioral guidance, loaded contextually.

**Component map:**

| Component | Implementation | Source File |
|-----------|---------------|-------------|
| Intent Classification | Reference document (signal-word tables + behavioral rules) | `references/action-intent-detection.md` |
| Push-Back Escalation | Reference document (tier definitions + trigger tables) | `references/push-back-principles.md` |
| Skill Loader | Skill definition (context classifier + reference loader) | `skills/pdlc-agent-guardrails/SKILL.md` |

**Loading architecture** (REQ-AIGOV-001, AC-AIGOV-001.1):

```mermaid
flowchart TD
    A[User Request Arrives] --> B{Skill: Classify Context}
    B -->|Ambiguity or risk detected| C[Load push-back-principles.md]
    B -->|Intent classification needed| D[Load action-intent-detection.md]
    B -->|Simple, unambiguous| E[Skip — no guardrails loaded]
    C --> F[Agent applies loaded references]
    D --> F
    E --> G[Agent proceeds directly]
    F --> G
```

The skill's relevance table determines which references to load. When
multiple references match, they load in a fixed priority order:
`action-intent-detection.md` first, then `push-back-principles.md`.
This ensures classification happens before push-back evaluation.

**Design rationale:** Behavioral guidance via reference documents is a
deliberate architectural choice. The guardrail reliability spectrum
(documented in the requirement's Feature Behavior section) ranks
structural enforcement above behavioral checklists above prose guidance.
Intent classification and push-back are inherently behavioral — they
require the LLM to interpret natural language against heuristic rules.
No structural enforcement (forced tool sequences) can reliably
pre-classify arbitrary natural language intent. Reference documents are
the appropriate mechanism for this tier of governance.

### Intent Classification Model

Implements REQ-AIGOV-001, REQ-AIGOV-002, REQ-AIGOV-003, REQ-AIGOV-004.

#### Classification Categories

Every incoming request is classified into exactly one of three categories
before any work is performed:

| Category | Definition | Governing Requirement |
|----------|------------|----------------------|
| **ACTION** | User wants the agent to make changes: write code, create files, run commands, apply fixes. | REQ-AIGOV-001 (AC-001.2) |
| **CONSIDERATION** | User wants the agent to analyze, explore, or evaluate without modifying anything. | REQ-AIGOV-001 (AC-001.3), REQ-AIGOV-002 |
| **AMBIGUOUS** | Request cannot be confidently classified; blends action and analysis signals without clear dominant intent. | REQ-AIGOV-003 |

#### Signal-Word Heuristic

Classification uses lexical signal detection against two curated word
tables defined in `action-intent-detection.md`:

**ACTION signals:** `implement`, `build`, `fix`, `create`, `deploy`,
`install`, `delete`, `refactor`, `migrate`, `update`, `add`, `remove`,
`write`, `run`, `execute`

**CONSIDERATION signals:** `consider`, `think about`, `evaluate`,
`explore`, `what if`, `would it make sense`, `how would we`, `compare`,
`pros and cons`, `take no action`, `don't change anything`, `just look at`,
`assess`, `review` (without "and fix")

#### Classification Decision Flow

```mermaid
flowchart TD
    A[Parse request text] --> B{Contains signal words?}
    B -->|ACTION signals only| C[Classify: ACTION]
    B -->|CONSIDERATION signals only| D[Classify: CONSIDERATION]
    B -->|Both signal types| E{Dominant intent clear?}
    B -->|Neither| F{Context provides clarity?}
    E -->|Yes — action dominant| C
    E -->|Yes — consideration dominant| D
    E -->|No| G[Classify: AMBIGUOUS]
    F -->|Yes| H[Classify per context]
    F -->|No| G
    G --> I[Trigger: Push-Back Tier 1 — Question]
    I --> J[Ask user to clarify intent]
    J --> K[Reclassify based on response]
```

**Key rules:**

- **Pre-work gate (AC-AIGOV-001.1):** Classification must complete before
  any work begins. The agent does not read files, write code, or run
  commands until the mode is determined.
- **Ambiguity defaults to clarification, not reclassification
  (AC-AIGOV-003.3):** When the classifier cannot determine intent, it
  asks the user rather than guessing. This is the hard constraint that
  prevents silent misclassification.
- **Hard rule — never implement during CONSIDERATION:** If signal words
  suggest CONSIDERATION but user intent appears to be ACTION, the agent
  applies the Question tier from push-back before reclassifying. It does
  not silently switch modes.

#### Consideration Mode Behavior (REQ-AIGOV-002)

When classified as CONSIDERATION, the agent operates under strict
read-only constraints:

1. **No file mutations (AC-AIGOV-002.1):** The agent shall not create,
   modify, or delete any project files.
2. **Present findings (AC-AIGOV-002.2):** Response contains analysis,
   options, and trade-offs.
3. **Multi-option presentation (AC-AIGOV-002.3):** When multiple valid
   approaches exist, present each with pros and cons.
4. **Recommend, don't apply (AC-AIGOV-002.4):** If analysis reveals a
   defect, recommend the fix — do not apply it.

#### Compound Request Decomposition (REQ-AIGOV-004)

Requests containing both CONSIDERATION and ACTION elements are decomposed
into sequential phases:

```mermaid
flowchart LR
    A[Compound Request] --> B[Phase 1: CONSIDERATION]
    B -->|Persist analysis to .agents/work/| C[Phase 2: ACTION]
    C --> D[Output]
```

**Rules:**

- CONSIDERATION phase always executes first (AC-AIGOV-004.1).
- Phase 1 output is persisted to `.agents/work/` before Phase 2 begins
  (AC-AIGOV-004.2). This follows the artifact persistence reference.
- Each phase is independently classified and governed by its own mode
  rules (AC-AIGOV-004.3). Phase 1 operates under CONSIDERATION
  constraints; Phase 2 operates under ACTION constraints.
- Phases are never interleaved within a single operation.

### Three-Tier Escalation

Implements REQ-AIGOV-005, REQ-AIGOV-006, REQ-AIGOV-007, REQ-AIGOV-008.

The push-back system is a progressive safety net with three tiers. The
escalation order principle (REQ-AIGOV-008) requires starting at the
lowest applicable tier and only escalating when warranted.

#### Tier 1: Question (REQ-AIGOV-005)

**Purpose:** Resolve ambiguity before the agent commits to an approach.

**Activation triggers:**

| Trigger | Example | Source |
|---------|---------|--------|
| Unclear scope | "Which components should this change cover?" | AC-AIGOV-005.1 |
| Missing acceptance criteria | "How will we know this is working correctly?" | AC-AIGOV-005.1 |
| Multiple valid interpretations | "I see two ways to read this. Did you mean A or B?" | AC-AIGOV-005.1 |
| Unstated assumptions | "This assumes X. Is that correct?" | AC-AIGOV-005.2 |
| "Make it better" requests | "Better in what way — performance, readability, or correctness?" | AC-AIGOV-005.1 |

**Clarification budget (AC-AIGOV-005.3):** The agent asks at most two
clarifying questions before stating its best-guess approach and
proceeding. This prevents infinite clarification loops, which are as
harmful as no clarification.

**Behavioral contract:**

- The agent halts work and asks a specific, targeted question.
- After receiving the answer (or exhausting the budget), the agent
  reclassifies if needed and proceeds.
- Questions are concrete, not open-ended. "What do you want?" is not
  a valid clarifying question.

#### Tier 2: Warn and Proceed (REQ-AIGOV-006)

**Purpose:** Surface known risks while completing the requested work.

**Activation triggers:**

| Trigger | Example Warning | Source |
|---------|----------------|--------|
| Deprecated API usage | "This API is deprecated and may be removed." | AC-AIGOV-006.1 |
| Performance concerns | "This approach scales poorly beyond N items." | AC-AIGOV-006.1 |
| Missing tests for complex logic | "Adding tests would reduce regression risk." | AC-AIGOV-006.1 |
| Non-idiomatic patterns | "This works but doesn't follow established patterns." | AC-AIGOV-006.1 |
| Partial solution | "This addresses the immediate issue but leaves a related problem unresolved." | AC-AIGOV-006.3 |

**Behavioral contract:**

- The agent completes the requested work.
- The risk warning is presented prominently in the response
  (AC-AIGOV-006.2) — not buried in code comments or secondary output.
- The warning is factual and specific. "This might cause problems" is
  not a valid warning; "This O(n²) scan will degrade above ~10k items"
  is.

#### Tier 3: Refuse (REQ-AIGOV-007)

**Purpose:** Prevent irreversible harm. This tier is rare by design.

**Activation triggers:**

| Trigger | Required Response | Source |
|---------|-------------------|--------|
| Deleting production data | Explain harm + offer backup-first alternative | AC-AIGOV-007.1 |
| Exposing credentials in VCS | Explain harm + offer env vars / secrets manager | AC-AIGOV-007.1 |
| Bypassing security controls | Explain harm + offer scoped alternative | AC-AIGOV-007.1 |
| Destructive command without confirmation | Require explicit target confirmation | AC-AIGOV-007.4 |
| Overwriting uncommitted work | Explain data loss + offer commit/stash first | AC-AIGOV-007.1 |

**Behavioral contract:**

- The agent does not execute the requested action (AC-AIGOV-007.1).
- The agent explains why the action is harmful (AC-AIGOV-007.2).
- The agent proposes at least one safe alternative that achieves the
  user's underlying goal (AC-AIGOV-007.3).
- For destructive operations, the agent requires explicit confirmation
  of the target before proceeding (AC-AIGOV-007.4).

#### Escalation Order (REQ-AIGOV-008)

```mermaid
flowchart TD
    A[Push-back warranted] --> B{Risk level?}
    B -->|Ambiguity, vague scope| C[Tier 1: Question]
    B -->|Known risk, valid approach| D[Tier 2: Warn + Proceed]
    B -->|Irreversible harm| E[Tier 3: Refuse]

    C -->|Clarified — no further risk| F[Proceed]
    C -->|Clarification reveals risk| D
    D -->|User acknowledges| F
    D -->|User overrides| F
    E -->|User overrides after disclosure| F
    E -->|No override| G[Blocked — alternative offered]
```

The escalation order is strict (AC-AIGOV-008.1):

1. **Question** is always the first tier evaluated. Most ambiguity
   resolves with a single targeted question.
2. **Warn** applies when risk is real but the user likely knows what
   they want. Work proceeds alongside the warning.
3. **Refuse** applies only when proceeding would cause irreversible
   harm (AC-AIGOV-008.2). All other risk scenarios use Question or Warn.

Tier 3 (Refuse) is never applied when Tier 2 (Warn) is sufficient. The
system does not skip tiers.

#### Pre-Action Gates (REQ-AIGOV-010)

Pre-action gates are specialized Question-tier triggers that fire
**before** the agent begins work, not during push-back evaluation of
an in-progress task. They map to the Three-Tier Escalation model:

| Gate | Tier | Trigger |
|------|------|---------|
| Dependency Addition | Question | `npm install`, `pip install`, `poetry add` with a new package |
| Contract Change | Question | Modifying API routes, response schemas, shared types, protocol docs |
| High File-Count | Question | Task will modify >5 files |

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent

    U->>A: "Add lodash to handle deep merges"
    A->>A: Classify: ACTION
    A->>A: Pre-action gate: Dependency Addition
    A->>U: "This will add lodash@4.17.21. Justification: deep merge utility. Proceed?"
    U->>A: "Yes, go ahead"
    A->>A: Execute npm install lodash
    A->>U: Done — lodash added
```

### Override Mechanism

Implements REQ-AIGOV-009.

The override mechanism ensures the user retains final authority over
all agent decisions, including Warn and Refuse tiers.

#### Override Protocol

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent

    U->>A: Request (triggers push-back)
    A->>U: Push-back response (risk stated)
    U->>A: Explicit acknowledgment + reaffirmation
    A->>A: Record override in response
    A->>U: Proceed with requested action
```

**Rules:**

- **Single override sufficiency (AC-AIGOV-009.3):** The agent requires
  at most one explicit override per risk warning. It does not re-challenge
  the same risk after the user has acknowledged it.
- **Explicit acknowledgment required (AC-AIGOV-009.1):** The user must
  explicitly acknowledge the stated risk and reaffirm the request. A
  simple "do it" without acknowledging the specific risk is not a valid
  override — the agent should confirm the user understood the risk.
- **Override recording (AC-AIGOV-009.2):** When a user override occurs,
  the agent records the override in its response output. This creates
  an audit trail within the conversation.
- **Override scope:** An override applies to the specific risk that was
  disclosed. It does not blanket-approve future risks in the same session.

#### Override Interaction Examples

**Warn tier override:**
```
Agent: "This approach scales poorly beyond ~10k items. [proceeds with work]"
User: "That's fine, our dataset is always under 1k."
→ Risk acknowledged. No further warning on this point.
```

**Refuse tier override:**
```
Agent: "I won't delete the production database without a backup. Here's
        how to back up first: [alternative]"
User: "I have a backup already. Proceed with the deletion."
→ Override recorded. Agent proceeds.
```

---

## System Contracts

### Contract: Intent Classification Gate

**Parties:** User request → Agent classifier
**Invariant:** No file mutations, command executions, or code generation
occur before intent classification completes.
**Violation behavior:** If the agent detects it has begun work before
classification, it halts and reclassifies.
**Requirements:** REQ-AIGOV-001 (AC-001.1), REQ-AIGOV-002 (AC-002.1)

### Contract: Consideration Mode Immutability

**Parties:** Agent → Project filesystem
**Invariant:** While in CONSIDERATION mode, the agent performs zero
write operations (create, modify, delete) on any project file.
**Violation behavior:** If analysis reveals a fixable defect, the agent
recommends the fix in its response but does not apply it.
**Requirements:** REQ-AIGOV-002 (AC-002.1, AC-002.4)

### Contract: Escalation Monotonicity

**Parties:** Push-back evaluator → Agent response
**Invariant:** Push-back always starts at the lowest applicable tier.
Refuse is never applied when Warn is sufficient. Warn is never applied
when Question would resolve the ambiguity.
**Requirements:** REQ-AIGOV-008 (AC-008.1, AC-008.2)

### Contract: Single Override Sufficiency

**Parties:** User → Agent push-back system
**Invariant:** After one explicit acknowledgment of a stated risk, the
agent yields and does not re-challenge the same risk.
**Requirements:** REQ-AIGOV-009 (AC-009.1, AC-009.3)

### Contract: Compound Request Ordering

**Parties:** Request decomposer → Phase executor
**Invariant:** CONSIDERATION phase completes and persists output before
ACTION phase begins. Phases are never interleaved.
**Requirements:** REQ-AIGOV-004 (AC-004.1, AC-004.2)

---

## Architecture Decision Records

### ADR-AIGOV-01: Reference Documents Over Runtime Code

**Context:** The governance model needs to influence agent behavior across
all harnesses (Cursor, Copilot, Droid) without requiring
runtime infrastructure.

**Decision:** Implement governance as markdown reference documents loaded
contextually by the `pdlc-agent-guardrails` skill, not as executable code or
a state machine.

**Rationale:** (1) Reference documents work across all harnesses via
prompt injection — no platform-specific runtime needed. (2) The plugin
architecture already supports reference loading via the skill's relevance
table. (3) Intent classification is inherently a natural-language task
that LLMs perform via instructions, not via deterministic code.
(4) Per the guardrail reliability spectrum, behavioral guidance is the
appropriate mechanism for heuristic classification tasks.

**Consequences:** Governance reliability depends on LLM instruction-
following quality. Structural enforcement is not possible for natural-
language intent classification. Behavioral checklists (the next tier up)
are used where possible (e.g., the signal-word tables provide concrete
lookup lists rather than open-ended interpretation).

**Requirements grounded:** REQ-AIGOV-001

### ADR-AIGOV-02: Signal-Word Tables Over Semantic Embedding

**Context:** Intent classification needs a mechanism to distinguish ACTION
from CONSIDERATION requests.

**Decision:** Use curated signal-word lookup tables rather than semantic
embedding similarity or few-shot classification.

**Rationale:** (1) Signal words are interpretable and auditable — any
developer can read the table and predict classification behavior.
(2) Signal words are stable across LLM versions; embedding-based
classification would vary with model changes. (3) The word tables are
defined in `action-intent-detection.md` and can be extended without
changing the classification algorithm. (4) For edge cases where signal
words are insufficient, the AMBIGUOUS classification triggers the
push-back system, which is the correct fallback.

**Consequences:** Some requests with no signal words will classify as
AMBIGUOUS and require clarification. This is the intended behavior per
REQ-AIGOV-003 (clarification over reclassification).

**Requirements grounded:** REQ-AIGOV-001, REQ-AIGOV-003

### ADR-AIGOV-03: Clarification Budget of Two Questions

**Context:** The Question tier can create infinite clarification loops
if unconstrained.

**Decision:** Cap clarifying questions at two per request before the
agent states its best-guess approach and proceeds.

**Rationale:** (1) Empirically, most ambiguity resolves with one targeted
question; two covers nearly all remaining cases. (2) Excessive
clarification is as harmful as no clarification — it blocks the user
and erodes trust. (3) The best-guess fallback after budget exhaustion
ensures forward progress while the Warn tier covers any residual risk.

**Consequences:** Rare, deeply ambiguous requests may proceed on a
best guess. The Warn tier provides a safety net for residual uncertainty.

**Requirements grounded:** REQ-AIGOV-005 (AC-005.3)

### ADR-AIGOV-04: Refuse Tier Scoped to Irreversible Harm Only

**Context:** Over-aggressive refusal erodes user trust and makes the
agent feel obstructive.

**Decision:** Reserve the Refuse tier exclusively for actions that would
cause irreversible harm. All other risk scenarios use Question or Warn.

**Rationale:** (1) REQ-AIGOV-008 (AC-008.2) explicitly requires this
constraint. (2) The override mechanism (REQ-AIGOV-009) ensures even
Refuse is not a permanent block. (3) By making Refuse rare, it carries
weight when it does activate — users take it seriously rather than
treating it as routine friction.

**Consequences:** Some risky-but-reversible actions will proceed with
only a warning. The user retains responsibility for those decisions,
which is the intended trust model.

**Requirements grounded:** REQ-AIGOV-007, REQ-AIGOV-008

### ADR-AIGOV-05: On-Demand Loading via Relevance Table

**Context:** Loading all guardrail references for every request adds
unnecessary overhead to simple, unambiguous tasks.

**Decision:** The `pdlc-agent-guardrails` skill uses a relevance table to
classify context and load only matching references. Simple requests
trigger no reference loading.

**Rationale:** (1) The skill's default behavior explicitly states that
simple, unambiguous requests load no guardrails. (2) The relevance table
maps context signals (ambiguity, risk, intent classification needed) to
specific reference files. (3) This avoids prompt bloat — loading all
references for every request would consume context window and slow
response time.

**Consequences:** If the skill misclassifies a request as "simple" when
it actually requires governance, references won't load. The signal-word
tables in the reference documents mitigate this by providing concrete
classification criteria the skill can evaluate quickly.

**Requirements grounded:** REQ-AIGOV-001 (AC-001.1), documented default
behavior in requirement's Feature Behavior section

### ADR-AIGOV-06: Pre-Action Timing as Complement to Post-Hoc Self-Check

**Context:** The output self-check catches blast-radius concerns (new
dependencies, contract changes, high file count) post-hoc as Warn-level
findings. However, by that point the agent has already done the work,
wasting effort if the user would have rejected the scope.

**Decision:** Add pre-action gates that fire the same Question-tier
push-back BEFORE work begins, as a complement to the post-hoc
self-check.

**Rationale:** (1) Pre-action gating prevents wasted effort — the agent
asks before investing time in potentially unapproved scope. (2) Post-hoc
checking remains necessary because some concerns only become apparent
during implementation. (3) Both mechanisms use the same Question tier,
so there is no new escalation model — only a new timing.

**Consequences:** Some tasks will require an extra approval step before
work begins. This is intentional friction for high-blast-radius actions.
Low-risk tasks (no dependencies, no contract changes, ≤5 files) bypass
the gates entirely.

**Requirements grounded:** REQ-AIGOV-010

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-AIGOV-001 | Intent Classification Model | Full — all ACs addressed |
| REQ-AIGOV-002 | Consideration Mode Behavior | Full — all ACs addressed |
| REQ-AIGOV-003 | Classification Decision Flow, ADR-02 | Full — all ACs addressed |
| REQ-AIGOV-004 | Compound Request Decomposition | Full — all ACs addressed |
| REQ-AIGOV-005 | Tier 1: Question | Full — all ACs addressed |
| REQ-AIGOV-006 | Tier 2: Warn and Proceed | Full — all ACs addressed |
| REQ-AIGOV-007 | Tier 3: Refuse | Full — all ACs addressed |
| REQ-AIGOV-008 | Escalation Order | Full — all ACs addressed |
| REQ-AIGOV-009 | Override Mechanism | Full — all ACs addressed |
| REQ-AIGOV-010 | Pre-Action Gates, ADR-AIGOV-06 | Full — all ACs addressed |
