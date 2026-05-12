# Feature Blueprint: Artifact & Output Quality

**Feature:** Artifact & Output Quality
**Plugin:** `pdlc-agent-guardrails`
**Status:** Draft
**Date:** 2026-03-23
**Requirement:** `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/artifact-output-quality.md`

---

## Feature Summary

The Artifact & Output Quality feature enforces two independent quality
mechanisms within the `pdlc-agent-guardrails` plugin:

1. **Artifact Persistence** — non-trivial analytical and planning outputs
   (reviews, investigations, comparisons, proposals) are written to durable
   storage before results appear in conversation, ensuring they survive
   session boundaries and can be referenced, shared, or promoted into
   permanent project documentation.

2. **Output Self-Check** — implementation outputs (code changes,
   configuration updates) pass through a structured verification checklist
   before delivery, with findings classified into three severity tiers that
   determine whether delivery is blocked, flagged, or simply noted.

These mechanisms are orthogonal. A single task may trigger both (e.g.,
investigating a bug produces an artifact, and the subsequent fix triggers
a self-check), but neither depends on the other.

---

## Solution Design

### Architecture

The `pdlc-agent-guardrails` skill acts as an on-demand behavioral reference
loader. It does not execute persistence or self-check logic itself; it
classifies the current context against a relevance table and loads the
matching reference documents for the calling agent to apply.

```
Request arrives
      │
      ▼
┌─────────────────────┐
│  Context Classifier  │  (SKILL.md relevance table)
└─────┬───────┬───────┘
      │       │
      ▼       ▼
┌──────────┐ ┌───────────────┐
│ artifact │ │ output-self-  │
│-persist- │ │  check.md     │
│ ence.md  │ │               │
└──────────┘ └───────────────┘
      │               │
      ▼               ▼
  Write to        Verify
  .agents/work/   implementation
  before reply    before reply
```

**Context signals that trigger loading** (from SKILL.md relevance table):

| Signal | Reference loaded |
|--------|-----------------|
| Agent performed multi-step analysis | `artifact-persistence.md` |
| Agent is about to produce output | `output-self-check.md` |

Loading priority is fixed: `output-self-check.md` loads at priority 3,
`artifact-persistence.md` at priority 4. When both are relevant, self-check
evaluation conceptually runs first (it gates delivery), while artifact
persistence applies to the analytical portion of the response independently.

**Rationale:** The loader-based architecture keeps guardrail definitions
declarative and versionable as markdown. The skill itself carries no runtime
state; it is a pure classifier that returns reference content for the caller
to integrate. This satisfies REQ-ARTQ-006.1's requirement for a verification
pass without coupling it to any specific harness runtime.

---

### Persistence Model

*Implements: REQ-ARTQ-001, REQ-ARTQ-002, REQ-ARTQ-003, REQ-ARTQ-004,
REQ-ARTQ-005*

#### Trigger: Verb-Driven Classification

Artifact creation is triggered when the user's request matches a
substantive-work verb, not by response length (REQ-ARTQ-005.2). The
`artifact-persistence.md` reference defines the canonical verb table:

| Verb | Artifact Type |
|------|--------------|
| review | Review notes with findings and recommendations |
| analyze | Analysis document with observations and conclusions |
| plan | Plan document with steps, dependencies, and estimates |
| investigate | Investigation log with findings and evidence |
| propose | Proposal document with options and trade-offs |
| report | Report with structured summary and data |
| audit | Audit log with pass/fail results per item |
| compare | Comparison matrix with criteria and outcomes |

Close synonyms are matched broadly (REQ-ARTQ-005.2, Feature Behavior &
Rules): "look into" maps to investigate, "evaluate" to analyze, "lay out
a plan" to plan. Exact synonym coverage is intentionally unspecified;
the design goal is broad intent matching, not strict keyword comparison.

**Trivial response exemption (REQ-ARTQ-005.1):** If the full response fits
in one or two sentences and required no multi-step analysis, no artifact is
created regardless of verb match.

#### Naming Convention

*Implements: REQ-ARTQ-002.1, REQ-ARTQ-002.2, REQ-ARTQ-002.3*

All artifacts follow a single filename format:

```
YYYYMMDD_HHMM-<slug>.md
```

| Component | Source | Purpose |
|-----------|--------|---------|
| `YYYYMMDD_HHMM` | Current wall-clock time, 24-hour format | Satisfies REQ-ARTQ-002.1 (timestamp) |
| `<slug>` | Kebab-case descriptive label | Satisfies REQ-ARTQ-002.2 (descriptive label) |
| Single format across all sessions | Convention defined once in reference doc | Satisfies REQ-ARTQ-002.3 (consistent format) |

Examples: `20260323_1430-api-gap-analysis.md`,
`20260323_0900-migration-plan.md`.

#### Storage Location

*Implements: REQ-ARTQ-003.1, REQ-ARTQ-003.2*

All artifacts are written to `.agents/work/`, the single well-known
directory for agent working files (REQ-ARTQ-003.2). This directory is
defined at the project level in `AGENTS.md` and is consistent across
all plugins and sessions.

When presenting results, the agent includes the full artifact path in
the response (REQ-ARTQ-003.1), e.g.:

> Full analysis saved to `.agents/work/20260323_1430-api-gap-analysis.md`.

#### Write-Before-Present Invariant

*Implements: REQ-ARTQ-001.2*

The `artifact-persistence.md` reference states rule 1: "Persist before
presenting. Write the artifact to disk first, then reference it in the
conversation response." This is the core ordering invariant. The agent
must complete the file write operation and confirm success before any
results derived from that artifact appear in the conversation stream.

If persistence fails, the agent must notify the user of the failure rather
than silently presenting un-persisted results (Feature Behavior & Rules).

#### Full Reasoning Chain Capture

*Implements: REQ-ARTQ-001.3*

Rule 2 of the persistence reference: "Never accumulate analysis only in
conversation context. Long-form reasoning that took multiple steps to
produce is too valuable to exist only in a chat transcript." The artifact
must contain the full reasoning chain, not only the summary.

#### Lifecycle Management

*Implements: REQ-ARTQ-004.1, REQ-ARTQ-004.2*

Artifacts follow a two-phase lifecycle:

1. **Ephemeral working file.** Created in `.agents/work/`, which is
   git-ignored (rule 3 of persistence reference; REQ-ARTQ-004.1). The
   directory's `.gitignore` pattern (`**/*`) excludes all contents from
   version control.

2. **Promoted documentation.** When artifact content warrants long-term
   retention, the agent or user moves it to the appropriate permanent
   project documentation location (REQ-ARTQ-004.2). Target locations
   depend on content type — e.g., `docs/pdlc/plugins/<name>/references/`
   for investigation notes, `docs/pdlc/plugin-framework/requirements/` for
   cross-cutting analysis.

No automated promotion mechanism exists; promotion is a deliberate act.
This keeps working files lightweight and avoids polluting permanent
documentation with draft artifacts.

---

### Self-Check Protocol

*Implements: REQ-ARTQ-006, REQ-ARTQ-007, REQ-ARTQ-008*

#### Scope Boundary

*Implements: REQ-ARTQ-006.3*

The self-check evaluates **only changes introduced during the current
task**. Pre-existing issues in the codebase are explicitly out of scope.
The `output-self-check.md` reference reinforces this for specific items
(e.g., leftover debug code checks apply only to statements "added during
this session," not pre-existing ones).

#### Verification Procedure

*Implements: REQ-ARTQ-006.1, REQ-ARTQ-006.2*

The `output-self-check.md` reference defines a four-step protocol:

1. **Pause.** After finishing the implementation, the agent pauses before
   composing its response.
2. **Walk the checklist.** Each row in the checklist table is evaluated
   against the changes made.
3. **Act on findings.** Per severity tier:
   - **Block** → fix the issue, then re-check from step 2.
   - **Warn** → add a warning line to the response.
   - **Note** → add a note line to the response.
4. **Silent pass.** If no issues are found, proceed normally without
   mentioning the checklist (REQ-ARTQ-008.1).

The re-check loop on Block fixes (step 3) satisfies REQ-ARTQ-007.4:
after resolving a block-level issue, the agent re-verifies to confirm
no new issues were introduced by the fix.

#### Checklist Coverage

*Implements: REQ-ARTQ-006.2*

The `output-self-check.md` reference defines ten checks covering all
categories required by REQ-ARTQ-006.2:

| Required Category (REQ-ARTQ-006.2) | Checklist Check | Severity |
|-------------------------------------|----------------|----------|
| Security vulnerabilities | SQL injection | Block |
| Security vulnerabilities | Hardcoded secrets | Block |
| Security vulnerabilities | Unsafe shell commands | Block |
| Error-handling gaps | Bare exception handlers | Warn |
| Error-handling gaps | Missing error handling | Warn |
| Undiscussed new dependencies | New dependencies | Warn |
| Breaking changes to public interfaces | API contract changes | Warn |
| Leftover debug code | Leftover debug code | Note |
| Dead code | Dead code | Note |
| Naming convention violations | Inconsistent naming | Note |

The checklist is intentionally generic. Project-specific or
language-specific checks belong in individual skill definitions or project
guardrails, not in this reference document.

---

### Severity Classification

*Implements: REQ-ARTQ-007*

Three severity tiers govern delivery behavior:

#### Block (REQ-ARTQ-007.1)

**Definition:** A finding severe enough that the output must not be
delivered until it is resolved.

**Categories:** SQL injection, hardcoded secrets, unsafe shell commands.

**Agent behavior:**
- Fix the issue immediately.
- Re-run the full checklist against the modified output (REQ-ARTQ-007.4).
- Repeat until no Block-level issues remain.
- Delivery is gated: the user never sees output with unresolved Block
  issues, regardless of urgency (Feature Behavior & Rules).

#### Warn (REQ-ARTQ-007.2)

**Definition:** A finding that should be explicitly flagged to the user
alongside the delivered output.

**Categories:** Bare exception handlers (silent error swallowing),
undiscussed new dependencies, breaking API contract changes, missing
error handling.

**Agent behavior:**
- Deliver the output.
- Include an explicit, visible warning describing the concern in the
  response summary.
- Do not block delivery.

#### Note (REQ-ARTQ-007.3)

**Definition:** A minor quality observation included for the user's
discretion.

**Categories:** Leftover debug code (session-scoped), dead code,
inconsistent naming.

**Agent behavior:**
- Deliver the output.
- Mention the observation in the completion summary.
- Do not flag with warning-level visibility.

#### Reporting Format (REQ-ARTQ-008.2)

When issues exist, findings are grouped and presented by severity tier
(Block → Warn → Note). When no issues exist, the verification process
is not mentioned (REQ-ARTQ-008.1).

---

## System Contracts

### Contract: Artifact Persistence Reference

**Source:** `plugins/pdlc-agent-guardrails/references/artifact-persistence.md`
**Consumer:** Any agent or skill that receives this reference from the
guardrails skill loader.

| Contract Element | Specification |
|-----------------|---------------|
| Storage directory | `.agents/work/` |
| Filename format | `YYYYMMDD_HHMM-<slug>.md` |
| Write ordering | Persist to disk before presenting in conversation |
| Git status | Directory is git-ignored (`**/*`) |
| Trigger verbs | review, analyze, plan, investigate, propose, report, audit, compare (plus synonyms) |
| Exemption | Trivial responses (1–2 sentences, no multi-step analysis) |

### Contract: Output Self-Check Reference

**Source:** `plugins/pdlc-agent-guardrails/references/output-self-check.md`
**Consumer:** Any agent or skill that receives this reference from the
guardrails skill loader.

| Contract Element | Specification |
|-----------------|---------------|
| Trigger | Completion of any implementation task |
| Scope | Current-session changes only |
| Severity tiers | Block (fix before delivery), Warn (flag on delivery), Note (mention in summary) |
| Block-fix loop | Re-check after every Block fix |
| Silent pass | No mention of checklist when clean |
| Check count | 10 checks across 3 tiers |

### Contract: Skill Loader (SKILL.md)

**Source:** `plugins/pdlc-agent-guardrails/skills/pdlc-agent-guardrails/SKILL.md`
**Consumer:** Calling agents and skills.

| Contract Element | Specification |
|-----------------|---------------|
| Loading signal for persistence | "Agent performed multi-step analysis" |
| Loading signal for self-check | "Agent is about to produce output" |
| Load priority (self-check) | 3 |
| Load priority (persistence) | 4 |
| Reference path pattern | `../../references/<name>.md` relative to SKILL.md |

---

## Architecture Decision Records

### ADR-1: Loader Architecture Over Embedded Logic

**Context:** The guardrails skill could embed persistence and self-check
logic directly, or it could load declarative reference documents for the
calling agent to apply.

**Decision:** Use a reference-loading architecture. The skill classifies
context and returns markdown reference content; the calling agent applies
it.

**Grounding:** REQ-ARTQ-006.1 requires a verification pass but does not
prescribe an execution engine. The loader pattern keeps guardrail
definitions portable across harnesses (Cursor, Copilot,
Droid) without runtime coupling.

**Consequences:** Guardrail behavior depends on the calling agent
faithfully applying loaded references. There is no enforcement layer
beyond the reference content itself.

### ADR-2: Verb-Driven Trigger Over Length-Based Heuristic

**Context:** Artifact creation could be triggered by response length
(e.g., "create an artifact if the response exceeds N lines") or by
the semantic intent of the user's request.

**Decision:** Use verb-driven triggering. The persistence reference defines
eight canonical verbs; synonyms are matched broadly.

**Grounding:** REQ-ARTQ-005.2 explicitly states that artifact creation
should not trigger "unless multi-step reasoning was required" when no
substantive-work verb is present. REQ-ARTQ-001.1 enumerates the trigger
verbs. The Feature Behavior & Rules section states: "Artifact creation
is verb-driven, not length-driven."

**Consequences:** Short but substantive analysis (e.g., a three-sentence
security audit finding) correctly produces an artifact. Long
conversational explanations without analytical verbs correctly skip
artifact creation.

### ADR-3: Three-Tier Severity Over Binary Pass/Fail

**Context:** The self-check could use a binary pass/fail model (any issue
blocks delivery) or a tiered model with graduated responses.

**Decision:** Use three tiers: Block (fix before delivery), Warn (flag
on delivery), Note (mention in summary).

**Grounding:** REQ-ARTQ-007 defines three tiers with explicit handling
rules per tier. REQ-ARTQ-008.2 requires grouped presentation by severity.
The Feature Behavior & Rules section states: "Block-level issues are
non-negotiable… Warn and note-level issues do not block delivery."

**Consequences:** Quality enforcement is proportional to risk. Critical
safety issues (secrets, injection, destructive ops) are never delivered
unresolved. Moderate concerns get explicit visibility without blocking
developer velocity. Minor hygiene items are surfaced without noise.

### ADR-4: Current-Session Scope for Self-Check

**Context:** The self-check could evaluate the entire file or only the
changes introduced during the current task.

**Decision:** Scope verification to current-session changes only.

**Grounding:** REQ-ARTQ-006.3 states: "The verification shall evaluate
only the changes introduced during the current task, not pre-existing
issues in the codebase." The `output-self-check.md` reference reinforces
this (e.g., leftover debug code check applies only to statements "added
during this session").

**Consequences:** The agent does not produce false positives from
pre-existing technical debt. Users who want a broader audit must
explicitly request one.

### ADR-5: Silent Pass — No Noise on Clean Output

**Context:** The agent could always mention that it performed a quality
check (transparency) or stay silent when no issues are found (noise
reduction).

**Decision:** Silent pass. When no issues are found, the agent does not
mention the verification process.

**Grounding:** REQ-ARTQ-008.1 states: "When no quality issues are found
during verification, the system shall not mention the verification
process in the response."

**Consequences:** Clean outputs are not cluttered with boilerplate quality
assurance statements. The trade-off is that users may not know the check
occurred, but this is acceptable because the check's value is in catching
issues, not in demonstrating process.

### ADR-6: Ephemeral-by-Default With Manual Promotion

**Context:** Artifacts could be committed to version control immediately,
or they could start as ephemeral working files with an opt-in promotion
path.

**Decision:** Artifacts are ephemeral by default (git-ignored). Promotion
to permanent documentation is a deliberate, manual action.

**Grounding:** REQ-ARTQ-004.1 requires artifacts to be excluded from
version control by default. REQ-ARTQ-004.2 requires that promotion to
permanent documentation be supported but does not require it to be
automatic.

**Consequences:** The `.agents/work/` directory stays lightweight and
can be cleaned freely. Valuable artifacts are preserved only when
someone actively decides to promote them, preventing documentation
sprawl from routine agent analysis.
