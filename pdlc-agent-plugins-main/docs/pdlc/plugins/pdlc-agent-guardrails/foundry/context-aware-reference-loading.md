# Feature Blueprint: Context-Aware Reference Loading

**Feature:** Context-Aware Reference Loading
**Plugin:** `pdlc-agent-guardrails`
**Requirement Source:** `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/context-aware-reference-loading.md`
**Status:** Draft
**Date:** 2026-03-23

---

## Feature Summary

The `pdlc-agent-guardrails` plugin ships nine behavioral reference documents
and a single skill (`skills/pdlc-agent-guardrails/SKILL.md`) that acts as the
context-aware loader. The skill classifies the current request against a
static relevance table, selects matching references, orders them by a
fixed priority, and returns the loaded content to the caller. Simple
requests load nothing; ambiguous requests load a baseline pair; specific
domain signals load the corresponding domain reference alongside any
applicable universal references.

The feature replaces an "always-load-everything" pattern with a
signal-driven model: detect what matters, load only that, skip the rest.

---

## Solution Design

### Architecture

The system is a single-skill, document-routing architecture with three
layers:

```
┌─────────────────────────────────────────────────────┐
│  Caller Layer                                       │
│  (agent, skill, user trigger phrase)                │
└────────────────────┬────────────────────────────────┘
                     │ invokes
                     ▼
┌─────────────────────────────────────────────────────┐
│  Loader Layer — skills/pdlc-agent-guardrails/SKILL.md    │
│  ┌───────────┐  ┌──────────────┐  ┌─────────────┐  │
│  │ Classify  │→ │ Select refs  │→ │ Order & load │  │
│  │ context   │  │ (relevance   │  │ (priority    │  │
│  │ signals   │  │  table)      │  │  sequence)   │  │
│  └───────────┘  └──────────────┘  └─────────────┘  │
└────────────────────┬────────────────────────────────┘
                     │ reads
                     ▼
┌─────────────────────────────────────────────────────┐
│  Reference Layer — references/*.md                  │
│  9 self-contained behavioral guardrail documents    │
└─────────────────────────────────────────────────────┘
```

There is no runtime code, no database, no configuration file outside the
skill itself. The SKILL.md is a prompt-program: it contains the
classification logic, the relevance table, the priority order, and the
reference paths. The LLM executing the skill IS the runtime.

**Grounding:** This architecture satisfies REQ-CXLD-006 (caller
integration) by exposing a single invocation point, and REQ-CXLD-007
(extensibility) by isolating new references and signals to table rows
that do not affect existing mappings.

### Signal Detection

The skill defines nine context signals. Each signal is detected by the
LLM evaluating the current request against the signal's natural-language
description in the relevance table.

| # | Signal ID | Detection Heuristic | Requirement |
|---|-----------|---------------------|-------------|
| 1 | `ambiguity-risk` | Request contains vague scope, missing criteria, multiple interpretations, or destructive operations | REQ-CXLD-001 AC-001.1 |
| 2 | `intent-classification` | Request requires distinguishing ACTION vs. CONSIDERATION mode | REQ-CXLD-001 AC-001.2 |
| 3 | `output-production` | Agent is about to produce implementation output (code, config, commands) | REQ-CXLD-001 AC-001.3 |
| 4 | `artifact-persistence` | Agent has performed multi-step analysis, planning, or investigation | REQ-CXLD-001 AC-001.4 |
| 5 | `version-control` | Context involves git operations (commit, push, branch, merge) | REQ-CXLD-001 AC-001.5 |
| 6 | `session-lifecycle` | A session is starting or ending | REQ-CXLD-001 AC-001.6 |
| 7 | `code-review` | Context involves reviewing code changes | REQ-CXLD-001 AC-001.7 |
| 8 | `operational-risk` | Request involves dependency addition, API contract change, or multi-file scope | REQ-CXLD-001 AC-001.8 |
| 9 | `completion-claim` | Agent is claiming task completion or presenting implementation results | REQ-CXLD-001 AC-001.9 |

The detection model is **LLM-evaluated heuristic** — the executing
agent reads the relevance table descriptions and matches them against
the current context. There is no keyword regex, no classifier model, no
scoring threshold. The LLM IS the classifier.

```mermaid
flowchart TD
    A[Incoming request] --> B{Simple &<br/>unambiguous?}
    B -- Yes --> C[Zero signals detected]
    C --> D[Return empty — no references loaded]
    B -- No --> E{Match against<br/>relevance table}
    E -- No domain signals --> F[Baseline signals:<br/>ambiguity-risk +<br/>intent-classification]
    E -- Domain signals found --> G[Detected signal set]
    F --> H[Select mapped references]
    G --> H
    H --> I[Order by priority]
    I --> J[Load reference files]
    J --> K[Return loaded content to caller]
```

**Grounding:** The signal detection model satisfies all nine acceptance
criteria under REQ-CXLD-001 by mapping each context signal to a row in
the relevance table embedded in SKILL.md.

### Reference Activation Rules

Each signal maps to exactly one reference document. The mapping is
defined in SKILL.md's relevance table:

| Context Signal | Reference Document | Type | Requirement |
|---|---|---|---|
| `ambiguity-risk` | `push-back-principles.md` | Universal | REQ-CXLD-002 AC-002.3 |
| `intent-classification` | `action-intent-detection.md` | Universal | REQ-CXLD-002 AC-002.3 |
| `output-production` | `output-self-check.md` | Universal | REQ-CXLD-002 AC-002.3 |
| `artifact-persistence` | `artifact-persistence.md` | Universal | REQ-CXLD-002 AC-002.3 |
| `version-control` | `git-commit-governance.md` | Domain-specific | REQ-CXLD-002 AC-002.4 |
| `session-lifecycle` | `session-handoff.md` | Domain-specific | REQ-CXLD-002 AC-002.4 |
| `code-review` | `code-review-scope.md` | Domain-specific | REQ-CXLD-002 AC-002.4 |
| `operational-risk` | `operational-guardrails.md` | Universal | REQ-CXLD-002 AC-002.3 |
| `completion-claim` | `work-evidence.md` | Universal | REQ-CXLD-002 AC-002.3 |

**Activation rules:**

1. A reference is activated if and only if its mapped signal is detected
   (REQ-CXLD-002 AC-002.1, AC-002.5).
2. If a reference is matched by multiple signals, it is loaded once in
   its priority-determined position (Feature Behavior: No duplication).
3. If a mapped reference file is missing from disk, the loader skips it
   and continues (Feature Behavior: Graceful degradation).

**Baseline set** (REQ-CXLD-003): When a request is complex or ambiguous
but no domain-specific signals are present, the loader activates the
baseline pair:

- `push-back-principles.md` (via `ambiguity-risk`)
- `action-intent-detection.md` (via `intent-classification`)

When domain-specific signals ARE present alongside complexity, the
baseline references are included with the domain references
(REQ-CXLD-003 AC-003.3).

**Default-safe behavior:** If the loader cannot determine whether a
request is simple or complex, it treats the request as complex and loads
the baseline set. Failing toward more guidance is the defined default.

### Loading Priority

When multiple references are activated, they are loaded in this fixed
order (REQ-CXLD-004):

| Priority | Reference | Rationale |
|----------|-----------|-----------|
| 1 | `action-intent-detection.md` | Must classify intent before any other guardrail applies |
| 2 | `push-back-principles.md` | Governs whether to proceed, warn, or refuse — gates all downstream action |
| 3 | `operational-guardrails.md` | Blast-radius and dependency gates apply before output is produced |
| 4 | `output-self-check.md` | Applies to implementation output, which comes after intent is resolved |
| 5 | `work-evidence.md` | Evidence checks apply to completion claims after output is produced |
| 6 | `artifact-persistence.md` | Persistence decisions follow analysis completion |
| 7 | Domain references (git, session, review) | Narrowest scope; applied after universal checks |

The priority order is deterministic: the same set of matched references
always produces the same loading sequence (REQ-CXLD-004 AC-004.3).

When only one reference is matched, it is loaded directly without
priority-ordering logic (REQ-CXLD-004 AC-004.2).

### Zero-Load Path

When a request is simple and unambiguous and matches no context signal,
the loader activates zero references and returns an empty result to the
caller (REQ-CXLD-005).

This is not an error state. The empty result signals "no guardrails
needed" (REQ-CXLD-005 AC-005.2). The caller proceeds with its task
unmodified.

Examples of zero-load requests:
- "What does this function do?" (simple analysis, no ambiguity)
- "Rename variable `x` to `count`" (clear ACTION, no risk)
- "List the files in `src/`" (informational, no guardrail surface area)

---

## System Contracts

### Caller → Loader Contract (REQ-CXLD-006)

**Invocation interface:** The loader is invoked by reading
`skills/pdlc-agent-guardrails/SKILL.md`. The skill's trigger phrases serve as
the user-facing invocation mechanism; for skill-to-skill invocation, the
caller references `pdlc-agent-guardrails` by name in its own skill definition.

**Input:** The current request context (implicit — the LLM already holds
it in its context window).

**Output:** Zero or more reference document contents, loaded in priority
order.

**Responsibility boundary:** The loader selects and sequences references.
It does not apply them. Application is the caller's responsibility
(REQ-CXLD-006 AC-006.3).

### Loader → Reference Contract

**Path convention:** All references live at `../../references/` relative
to the skill file, resolving to `plugins/pdlc-agent-guardrails/references/`.

**File format:** Each reference is a self-contained Markdown document
with its own heading, rules, and examples. References have no
dependencies on each other and no shared state.

**Extensibility contract (REQ-CXLD-007):** To add a new reference:

1. Create a new `.md` file in `references/`.
2. Add a row to the relevance table in SKILL.md mapping a context signal
   to the new reference.
3. If universal, insert into the priority list above domain references.
   If domain-specific, append to the domain group.

No existing signal-to-reference mappings are modified.

### Two-Tier Delivery Model

The plugin delivers guardrails through two tiers:

1. **Always-on rules** — Installed as harness rules (e.g., into
   `.cursor/rules/`). These are active on every agent interaction without
   skill invocation. Current always-on rules:
   - `pdlc-right-size-effort` — Proportional effort matching
   - `pdlc-verify-before-done` — Evidence-backed completion claims

2. **On-demand references** — Loaded by `SKILL.md` when context signals
   match. These provide detailed behavioral protocols that would be too
   expensive to keep in context for every interaction.

The two tiers are complementary: always-on rules provide the behavioral
floor; on-demand references provide depth when the situation warrants it.

### Operational Guardrails Sub-Feature

`operational-guardrails.md` is a universal reference activated by the
`operational-risk` signal. It covers blast-radius gates for:

- **Dependency additions** — New dependencies require a health check
  (recent releases, adoption, maintenance status) before adding.
- **API contract changes** — Changes to public API surface require
  explicit acknowledgment of downstream impact.
- **Multi-file scope** — Changes spanning multiple modules trigger
  a scope-proportionality check to prevent uncontrolled blast radius.

### Reference Inventory

| Reference | Lines | Scope | Key Mechanic |
|-----------|-------|-------|--------------|
| `action-intent-detection.md` | 108 | Universal | ACTION vs. CONSIDERATION mode classification via signal words |
| `push-back-principles.md` | 89 | Universal | Three-tier escalation: Question → Warn → Refuse |
| `output-self-check.md` | 54 | Universal | 10-item checklist with Block / Warn / Note severity |
| `operational-guardrails.md` | — | Universal | Blast-radius gates, dependency addition safeguards |
| `work-evidence.md` | — | Universal | Evidence-backed claims, hollow implementation detection |
| `artifact-persistence.md` | 52 | Universal | Persist-before-present rule for multi-step analysis |
| `git-commit-governance.md` | 42 | Domain | Permission model: implicit consent vs. explicit confirmation |
| `session-handoff.md` | 54 | Domain | Read-on-start / write-on-end protocol for `.agents/handoff.md` |
| `code-review-scope.md` | 40 | Domain | Diff-only review scope with Must Fix / Observation categories |

---

## Architecture Decision Records

### ADR-001: LLM-as-Classifier over Programmatic Signal Detection

**Context:** REQ-CXLD-001 requires detecting nine context signals.
Detection could be implemented as keyword matching, a trained classifier,
or LLM prompt evaluation.

**Decision:** Use LLM prompt evaluation. The relevance table in SKILL.md
describes each signal in natural language; the executing LLM matches the
descriptions against the current context.

**Rationale:**

- The plugin is a skill (a prompt-program), not a software service. There
  is no runtime to host a classifier or execute regex.
- Natural-language signal descriptions are more expressive than keyword
  lists. "Request involves ambiguity or risk" captures nuance that a
  regex cannot.
- The detection heuristic is as capable as the LLM executing it, which
  aligns with the plugin's deployment model (installed into an AI coding
  harness).

**Trade-off:** Detection accuracy depends on the LLM's capability. A
weaker model may miss signals or over-trigger. This is acceptable because
the default-safe behavior (load baseline on uncertainty) bounds the
downside, and the zero-load path bounds the upside waste.

**Grounding:** REQ-CXLD-001

---

### ADR-002: Static Relevance Table over Dynamic Configuration

**Context:** Signal-to-reference mappings could be stored in a separate
config file (JSON/YAML), a database, or inline in the skill definition.

**Decision:** Inline the relevance table directly in SKILL.md as a
Markdown table.

**Rationale:**

- The skill is a single-file prompt-program. Adding external config files
  creates a dependency the LLM must resolve at read time.
- A Markdown table is readable by both humans and LLMs without a parser.
- Nine signals and nine references fit comfortably in a table. There is
  no scale pressure to externalize.

**Trade-off:** Adding a new reference requires editing SKILL.md. This is
acceptable because additions are additive (append a row) and do not
modify existing rows, satisfying REQ-CXLD-007.

**Grounding:** REQ-CXLD-007

---

### ADR-003: Fixed Priority Order over Dynamic Scoring

**Context:** REQ-CXLD-004 requires deterministic ordering. The order
could be computed dynamically (e.g., by relevance score) or defined
statically.

**Decision:** Define a fixed priority list in SKILL.md:
intent → push-back → output-check → persistence → domain.

**Rationale:**

- Intent classification must come first because it determines whether the
  agent should act or analyze. All subsequent guardrails depend on this
  determination.
- Push-back principles come second because they gate whether to proceed
  at all. Loading output-check before push-back would produce guidance
  for an action that might be refused.
- The universal-before-domain ordering ensures broad safety checks apply
  before narrow operational rules.
- A static list is trivially deterministic (REQ-CXLD-004 AC-004.3) and
  requires no scoring model.

**Trade-off:** A dynamic scoring model could theoretically optimize
ordering per-request. The cost is non-determinism and complexity that the
current nine-reference scale does not justify.

**Grounding:** REQ-CXLD-004

---

### ADR-004: Caller-Applies Model over Self-Applying Loader

**Context:** REQ-CXLD-006 specifies that the loader returns references
for the caller to apply. An alternative would be a self-applying loader
that injects guardrails directly into the agent's behavior.

**Decision:** The loader returns loaded reference content. The caller
decides how to apply it.

**Rationale:**

- Self-application would require the loader to modify the caller's
  prompt or behavior at runtime, which is not possible in a skill-based
  architecture where each skill is a stateless prompt-program.
- Caller-applies preserves composability: different callers can apply the
  same references differently (e.g., a code review agent applies
  `code-review-scope.md` as scope rules; a commit agent applies
  `git-commit-governance.md` as permission checks).
- This model keeps the loader's responsibility narrow (select +
  sequence) and avoids coupling it to any specific caller's behavior
  model.

**Grounding:** REQ-CXLD-006 AC-006.3

---

### ADR-005: Default-Safe on Classification Uncertainty

**Context:** The loader must handle cases where it cannot determine
whether a request is simple or complex.

**Decision:** When uncertain, treat the request as complex and load the
baseline set (`push-back-principles.md` + `action-intent-detection.md`).

**Rationale:**

- Loading two references when none were needed is a minor token cost.
  Loading zero references when guardrails were needed is a safety gap.
  The asymmetry favors over-loading.
- The baseline pair (intent detection + push-back) is the lightest
  meaningful guardrail set — it costs ~200 lines of context but provides
  the two most broadly applicable safety mechanisms.

**Trade-off:** Simple requests that are misclassified as complex will
incur unnecessary context consumption. This is bounded by the baseline
set size (2 references, ~200 lines).

**Grounding:** REQ-CXLD-003 AC-003.1, Feature Behavior (Defaults)
