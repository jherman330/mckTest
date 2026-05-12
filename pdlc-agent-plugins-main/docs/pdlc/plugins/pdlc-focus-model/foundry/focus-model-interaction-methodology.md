# Feature Blueprint — Focus Model & Interaction Methodology

**Feature**: Focus Model & Interaction Methodology
**Plugin**: `pdlc-focus-model`
**Date**: 2026-03-23
**Status**: Draft
**Requirement Source**: `docs/pdlc/plugins/pdlc-focus-model/requirements/focus-model-interaction-methodology.md`

---

## 1. Feature Summary

The Focus Model is a methodology-based feature — agent instructions and reference documents, not compiled code — that structures AI agent interactions as **progressive coherence transformation**. It solves the fundamental problem that LLMs have no persistent memory between API calls: continuity is simulated by including prior messages in input, and when those messages are truncated, everything the agent "knew" is lost.

The feature provides three layers:

1. **A primitive library** of five atomic interaction operations from which all workflows are composed (REQ-FOCUS-002).
2. **A recipe system** of four pre-built assemblies that right-size process depth to task complexity (REQ-FOCUS-003).
3. **A coherence pipeline** — the most comprehensive recipe — that progresses through seven stages from goal definition to implementation, with checkpoint persistence and gate verification at each boundary (REQ-FOCUS-004, REQ-FOCUS-005, REQ-FOCUS-006).

The feature is delivered entirely through skill instructions (`SKILL.md`) and reference documents (`focus-model-primer.md`, `focus-model-templates.md`). There is no runtime code; the "implementation" is the set of instructions an agent follows and the templates a user pastes into sessions.

---

## 2. Component Blueprint Composition

The feature is composed of three files that form a layered instruction architecture:

| Component | Path | Role | Consumed By |
|-----------|------|------|-------------|
| **Skill definition** | `plugins/pdlc-focus-model/skills/pdlc-focus-model/SKILL.md` | Dispatch layer — activation triggers, primitive summary, failure mode table, recovery protocol outline | Agent harness (auto-loaded on trigger match) |
| **Primer reference** | `plugins/pdlc-focus-model/references/focus-model-primer.md` | Teaching layer — full primitive definitions, pipeline stages, assembly heuristics, coherence gate/gradient, failure mode catalog, context recovery doctrine | Agent (loaded on-demand by skill) |
| **Templates reference** | `plugins/pdlc-focus-model/references/focus-model-templates.md` | Execution layer — copy-paste prompt blocks for §0 invocation, §1–§7 stages, §8–§10 assembly recipes, §11 context recovery, checkpoint document template | User (pasted into sessions) |

```mermaid
graph TD
    A[User trigger] --> B[Harness loads SKILL.md]
    B --> C{Task complexity?}
    C -->|Needs teaching| D[Agent loads focus-model-primer.md]
    C -->|Needs templates| E[Agent/User loads focus-model-templates.md]
    D --> F[Agent applies methodology]
    E --> F
    F --> G[Checkpoint documents in .agents/work/]
```

### Load Sequence

The skill's `SKILL.md` contains `> **Reference**: Load ...` directives that tell the agent when to pull in the primer or templates. This is a **lazy-load** pattern: the skill definition is small enough to fit in any context window, while the heavier references are loaded only when needed. This directly supports REQ-FOCUS-011 (context budget management).

---

## 3. Solution Design

### 3.1 Architecture: Instruction-as-Code

The Focus Model has no runtime. Its architecture is the structure of its instruction documents and their relationships. The design treats agent instructions as a form of source code — versioned, composable, and testable (via the coherence gate).

```mermaid
graph LR
    subgraph "Skill Layer (always loaded)"
        SK[SKILL.md<br/>triggers, summaries,<br/>failure modes]
    end

    subgraph "Reference Layer (loaded on demand)"
        PR[Primer<br/>full framework,<br/>definitions, heuristics]
        TM[Templates<br/>prompt blocks,<br/>REPL checklists]
    end

    subgraph "Artifact Layer (persisted to disk)"
        CP[Checkpoint Documents<br/>.agents/work/]
    end

    SK -->|"Load reference"| PR
    SK -->|"Load reference"| TM
    PR -->|"Informs"| TM
    TM -->|"Produces"| CP
    CP -->|"Feeds back into"| SK
```

**Key architectural properties:**

- **Layered loading** (REQ-FOCUS-011): The skill is ~90 lines; the primer is ~265 lines; the templates are ~505 lines. An agent handling a trivial task loads only the skill. An agent running a full pipeline loads all three. This matches context budget to task scope.
- **No circular dependencies**: Skill → Primer → Templates → Checkpoint Documents. Checkpoints feed back into subsequent sessions but never modify the instruction documents themselves.
- **Harness-agnostic**: The skill and references use only markdown and standard file paths. They work identically across Cursor, Droid, and Copilot per the plugin harness mapping in `AGENTS.md`.

### 3.2 Interaction Primitives

Five atomic operations from which all workflows are composed (REQ-FOCUS-002).

| # | Primitive | Purpose | Output | Key Constraint | Requirement |
|---|-----------|---------|--------|----------------|-------------|
| 1 | **System Prompt** | Set identity, constraints, domain context | None (session config) | Exactly one per session; always present | AC-FOCUS-002.2 |
| 2 | **Analysis Prompt** ("think") | Read, reason, assess — produce understanding | Checkpoint document | Output is a document, never code | AC-FOCUS-001.1, AC-FOCUS-002.2 |
| 3 | **Action Prompt** ("do") | Implement, build, execute | Code / working artifacts | Consumes prior analysis output | AC-FOCUS-001.2, AC-FOCUS-002.2 |
| 4 | **Checkpoint Document** | Persist coherence state to disk | `.agents/work/` file | Always serialized; never ephemeral | AC-FOCUS-002.2, AC-FOCUS-006.1 |
| 5 | **REPL Loop** | Human review and iterative correction | Updated artifacts | Operates within a single phase | AC-FOCUS-002.2, AC-FOCUS-008.1 |

#### Think-Do Separation (REQ-FOCUS-001)

The most critical design constraint: primitives 2 and 3 must never execute concurrently. Analysis prompts widen the beam (explore, diagnose, plan); action prompts narrow it (implement, fix, build). Mixing them in a single prompt causes **scattering** — shallow analysis and unfocused implementation.

```mermaid
flowchart LR
    T["Think Step<br/>(Primitive 2)"] -->|"produces"| CP["Checkpoint<br/>(Primitive 4)"]
    CP -->|"consumed by"| D["Do Step<br/>(Primitive 3)"]
    D -->|"reviewed via"| R["REPL Loop<br/>(Primitive 5)"]
```

**Enforcement mechanism**: The skill instructs the agent to halt implementation and produce a checkpoint document if it detects that it is combining reasoning and implementation within a single step (AC-FOCUS-001.4). This is a soft guardrail — it relies on the agent following the instruction, not on runtime enforcement.

#### Independence Property (AC-FOCUS-002.4)

Each primitive is independently usable. The simplest valid assembly is primitives 1 + 3 (system prompt + action prompt). No primitive requires all other primitives to be present. This ensures the Focus Model is opt-in and does not impose overhead on trivial tasks (relates to REQ-FOCUS-003 right-sizing).

### 3.3 Recipe System

Four pre-built assemblies that right-size process depth to task complexity (REQ-FOCUS-003).

| Recipe | Primitives Used | Checkpoints | REPL Points | Complexity Heuristic | Template Section |
|--------|----------------|-------------|-------------|---------------------|-----------------|
| **One-Shot Prompt** | 1 + 3 | 0 | 1 (review output) | Known pattern, < 3 files | §8 |
| **Small In-Flight Fix** | 1 + 2 + 3 + 4 + 5 | 1 (`fix-plan.md`) | 2 (after plan, after impl) | Handful of lines, clear pattern | §9 |
| **Medium Bug Fix** | All 5, looped | 2 (`defect-analysis.md`, `fix-plan.md`) | 3 (after analysis, plan, impl) | Multiple files, needs investigation | §10 |
| **Full Pipeline** | All 5 × 7 stages | 6 (one per stage 1–6) | 7 (one per stage) | Architecture change, new system, 10+ files | §0–§7 |

#### Decision Heuristic (AC-FOCUS-003.3)

The primer defines a context budget tier table that maps observable task characteristics to a recommended recipe:

| Tier | Files Involved | Recommended Recipe | Requirement |
|------|---------------|-------------------|-------------|
| TRIVIAL | 0–2 | One-shot or skip | AC-FOCUS-011.2 |
| STANDARD | 3–5 | Small fix | AC-FOCUS-003.3 |
| COMPREHENSIVE | 6–10 | Medium bug fix | AC-FOCUS-003.3 |
| FULL | 10+ | Full pipeline | AC-FOCUS-011.3 |

#### Cross-Recipe Transitions (AC-FOCUS-003.5)

Users may upgrade or downgrade recipes at any point. When upgrading, existing checkpoint documents are treated as inputs to the next stage in the higher-complexity recipe. Downgrading is permitted but the user accepts that skipped analysis may result in alignment risk. This is documented in the requirement's "Feature Behavior & Rules" section.

#### Default Behavior (AC-FOCUS-003.4)

The Focus Model is opt-in and defaults to the lightest recipe that satisfies the task's complexity. Running the full pipeline for a trivial task is a recognized failure mode ("Cargo Cult Process").

### 3.4 Coherence Pipeline

The full seven-stage pipeline — the most comprehensive recipe — for complex, multi-component tasks (REQ-FOCUS-004).

```mermaid
flowchart TB
    subgraph "Divergent Stages (explore, cheap corrections)"
        S1["Stage 1<br/>Goal / Requirements"] -->|checkpoint| S2["Stage 2<br/>Starting Details"]
        S2 -->|checkpoint| S3["Stage 3<br/>Domain Context"]
        S3 -->|checkpoint| S4["Stage 4<br/>Gap Analysis"]
    end

    subgraph "Convergent Stages (narrow, costly corrections)"
        S4 -->|checkpoint| S5["Stage 5<br/>Solution Design"]
        S5 -->|checkpoint| S6["Stage 6<br/>Implementation Plan"]
        S6 -->|checkpoint| S7["Stage 7<br/>Implement"]
    end

    S1 -.->|"coherence gate"| G1{Pass?}
    G1 -->|yes| S2
    G1 -->|no| S1

    S4 -.->|"coherence gate"| G4{Pass?}
    G4 -->|yes| S5
    G4 -->|no| S4

    S6 -.->|"coherence gate"| G6{Pass?}
    G6 -->|yes| S7
    G6 -->|no| S6
```

#### Stage Specification

| Stage | Purpose | Inputs | Output Artifact | Template | Requirement |
|-------|---------|--------|-----------------|----------|-------------|
| 1. Goal/Requirements | Establish scope, constraints, success criteria | Goal statement, prior context | `requirements.md` | §1 | AC-FOCUS-004.1 |
| 2. Starting Details | Anchor current state — what exists today | Requirements + codebase | `starting-details.md` | §2 | AC-FOCUS-004.1 |
| 3. Domain Context | Load domain knowledge, conventions, constraints | Requirements + starting details | `domain.md` | §3 | AC-FOCUS-004.1 |
| 4. Gap Analysis | Identify delta between current and target state | All prior (1–3) | `gap-analysis.md` | §4 | AC-FOCUS-004.1 |
| 5. Solution Design | Map transformation path, make design decisions | All prior (1–4) | `design.md` | §5 | AC-FOCUS-004.1 |
| 6. Implementation Plan | Sequence work into ordered, scoped tasks | All prior (1–5) | `plan.md` | §6 | AC-FOCUS-004.1 |
| 7. Implement | Execute the plan | All prior (1–6) | Code/artifacts | §7 | AC-FOCUS-004.1 |

#### Cumulative Input Property (AC-FOCUS-004.2)

Each stage consumes the output artifacts of **all** preceding stages. Stage 5 reads stages 1–4. Stage 7 reads stages 1–6. This is why checkpoint persistence is critical — without durable artifacts, later stages lose access to earlier decisions.

#### Divergent / Convergent Split (AC-FOCUS-004.5)

- **Stages 1–4 (divergent)**: Explore, load context, identify gaps. Corrections here are cheap and high-leverage. The user should front-load their review attention.
- **Stages 5–7 (convergent)**: Narrow toward implementation. By Stage 7, corrections should be cosmetic. If they aren't, the divergent stages were insufficient.

#### Stage Skipping (AC-FOCUS-004.6)

Individual stages may be skipped when not applicable (e.g., Stage 2 for greenfield work). Skips must be recorded so that context recovery can account for them. The templates note this explicitly for Stage 2.

### 3.5 Checkpoint Mechanism

Checkpoint documents are the persistence layer that makes the Focus Model resilient to context loss (REQ-FOCUS-006).

#### Checkpoint Document Schema (AC-FOCUS-006.2)

Every checkpoint uses a standard template defined in `focus-model-templates.md`:

```markdown
# {{stage_name}} — {{task_slug}}
**Date**: {{YYYY-MM-DD}} | **Stage**: {{N}} of 7 | **Status**: {{draft|reviewed|approved}}
**Goal**: {{one-sentence goal}}

## Summary
{{2-3 sentences}}

## Detail
{{stage-specific content}}

## Assumptions
| # | Assumption | Confidence |
|---|-----------|------------|
| 1 | {{assumption}} | {{high/medium/low}} |

## Open Questions
- {{question or "None"}}
```

**Required fields** (AC-FOCUS-006.2): goal statement, summary, stage-specific detail, assumptions with confidence levels, open questions. These five elements ensure the document is **self-contained** — interpretable by a reader with no access to the conversation that produced it (AC-FOCUS-006.3).

#### Storage Location

All checkpoints persist to `.agents/work/` following the naming convention defined in `AGENTS.md`: `YYYYMMDD_HHMM-<slug>.md`. This directory is git-ignored; checkpoints are ephemeral working artifacts, not permanent deliverables.

#### Checkpoint-as-Source-of-Truth Doctrine

When a conflict exists between a checkpoint document and something stated in conversation, the checkpoint takes precedence. Conversations are disposable execution environments; artifacts carry the state. This doctrine is stated in the requirement's "Feature Behavior & Rules" section and reinforced in the primer's "Context Recovery Protocol."

#### Context Recovery Protocol (REQ-FOCUS-007)

When context degrades:

```mermaid
flowchart TD
    D["Context degradation detected<br/>(drift, contradictions, repetition)"] --> STOP["1. Stop — do not continue"]
    STOP --> NEW["2. Open new session<br/>(system prompts reload)"]
    NEW --> PRIME["3. Paste §0 invocation prompt"]
    PRIME --> LOAD["4. Load checkpoints in stage order<br/>(§11 recovery prompt)"]
    LOAD --> VERIFY["5. Agent summarizes understanding<br/>User verifies"]
    VERIFY -->|Aligned| RESUME["6. Resume from last<br/>completed stage"]
    VERIFY -->|Misaligned| CORRECT["Correct agent, re-verify"]
    CORRECT --> VERIFY
```

Key properties:
- Recovery resumes from the last completed stage, not from the beginning (AC-FOCUS-007.5).
- The agent summarizes its understanding and waits for user verification before resuming (AC-FOCUS-007.3).
- The system should detect degradation proactively (drift, contradictions, repetition) and alert the user (AC-FOCUS-007.4). This is implemented as an instruction in the §0 invocation prompt: "If you sense context degradation mid-session, say so."

### 3.6 Coherence Verification

#### Coherence Gate (REQ-FOCUS-005)

At every stage boundary, the following test is applied:

> "If a fresh session received only this artifact plus project guardrails, would its output stay aligned with the stated goal?"

This test is **empirically executable** (AC-FOCUS-005.3): start a new session, provide only the artifact, and observe whether the agent stays aligned. Coherence is testable, not subjective.

The gate is enforced by instruction: the §0 invocation prompt tells the agent to verify the gate before declaring a stage complete. The REPL checklists in the templates include a coherence gate check item for every stage.

#### Coherence Gradient (REQ-FOCUS-010)

Four levels for naming alignment state:

| Level | Signal | Corrective Action |
|-------|--------|--------------------|
| **Incoherent** | Output contradicts requirements or prior artifacts | Full re-read of checkpoint chain; possible restart |
| **Drifting** | Output plausible but diverging from target | Re-read most recent checkpoint; restate goal |
| **Aligned** | Output tracks requirements; minor corrections needed | Continue with REPL corrections |
| **Locked** | Output matches target; corrections are cosmetic | Proceed to next stage |

The gradient can be assessed at any point during a pipeline (AC-FOCUS-010.2), not only at stage boundaries. When coherence degrades (e.g., Locked → Drifting), the system surfaces the degradation and recommends a corrective action (AC-FOCUS-010.3).

### 3.7 Failure Mode Catalog (REQ-FOCUS-009)

The skill and primer define two categories of failure modes:

**Agent behavior failures:**

| Failure | Symptom | Correction | Source |
|---------|---------|------------|--------|
| Hallucination | Confident but factually wrong | Provide sources; ask agent to cite evidence | Primer |
| Lost-in-the-middle | Ignores info provided in context | Move critical info to start/end of context | Primer |
| Unstated assumptions | Fills gaps with wrong priors | State assumptions explicitly; ask agent to list its own | Primer |
| Conflation | Merges distinct concepts | Explicitly distinguish; use different terminology | Primer |
| Overfitting to examples | Over-applies patterns | Diversify examples; note exceptions | Primer |

**Process failures:**

| Failure | Symptom | Correction | Priority | Source |
|---------|---------|------------|----------|--------|
| Premature Action | Writing code before understanding | Stop. Checkpoint first. | **High** (AC-FOCUS-009.4) | Skill + Primer |
| Context Drift | Losing track of original goal | Re-read checkpoint. Restate goal. | **High** (AC-FOCUS-009.5) | Skill + Primer |
| Scope Creep | Adding features not in analysis | Check checkpoint scope. Defer extras. | Medium | Skill + Primer |
| Analysis Paralysis | Analyzing without converging | Set time limit. Force checkpoint. | Medium | Skill + Primer |
| Cargo Cult Process | Full pipeline for a typo fix | Right-size: use appropriate recipe. | Low | Skill + Primer |
| Lost Checkpoint | Proceeding without persisted analysis | Always write to `.agents/work/` first. | Medium | Skill + Primer |
| Echo Chamber | Restating inputs without adding insight | Each stage must ADD something new. | Low | Skill + Primer |
| Fragmented Context | Analysis spread across turns | Consolidate into one checkpoint document. | Medium | Skill + Primer |
| REPL Bypass | Errors compound silently | Gate every checkpoint; don't skip review. | Medium | Primer |

**Priority rule** (from requirement Feature Behavior & Rules): When multiple failures are observed simultaneously, premature action and context drift take priority because they compound other failures.

---

## 4. System Contracts

### 4.1 Skill Activation Contract

The skill declares trigger phrases in its YAML frontmatter:

```yaml
triggers: "focus model", "think vs do", "coherence pipeline",
  "context recovery", "right-size", "assembly recipe", "coherence gate"
```

When any trigger matches, the harness loads `SKILL.md`. The skill then conditionally loads references via `> **Reference**: Load ...` directives.

### 4.2 Checkpoint Document Contract (REQ-FOCUS-006)

Every checkpoint document MUST contain:

| Field | Required | Purpose |
|-------|----------|---------|
| `stage_name` | Yes | Identifies pipeline stage |
| `Date` | Yes | Temporal ordering for recovery |
| `Stage N of 7` | Yes | Pipeline position |
| `Status` | Yes | Draft / reviewed / approved |
| `Goal` | Yes | One-sentence goal statement |
| `Summary` | Yes | 2–3 sentence summary |
| `Detail` | Yes | Stage-specific content |
| `Assumptions` | Yes | Numbered, with confidence levels |
| `Open Questions` | Yes | List or "None" |

### 4.3 Coherence Gate Contract (REQ-FOCUS-005)

At every stage boundary the gate test MUST be applied. The stage MUST NOT advance until the gate passes (AC-FOCUS-005.2). The gate is embedded in:
- The §0 invocation prompt (agent-side enforcement)
- Each stage template's REPL checklist (human-side enforcement)

### 4.4 Think-Do Boundary Contract (REQ-FOCUS-001)

- Analysis steps produce documents, never code (AC-FOCUS-001.1).
- Implementation steps consume prior analysis output (AC-FOCUS-001.2).
- Analysis precedes implementation (AC-FOCUS-001.3).
- If the agent detects it is combining reasoning and implementation, it halts and produces a checkpoint (AC-FOCUS-001.4).

### 4.5 Context Recovery Contract (REQ-FOCUS-007)

- On degradation: stop, new session, reload checkpoints in stage order (AC-FOCUS-007.1, AC-FOCUS-007.2).
- After loading: agent summarizes understanding, waits for verification (AC-FOCUS-007.3).
- Resume from last completed stage, not from beginning (AC-FOCUS-007.5).

---

## 5. Architecture Decision Records

### ADR-FOCUS-001: Methodology Over Code

**Context**: The Focus Model could be implemented as runtime tooling (a CLI that manages sessions, enforces gates, persists checkpoints automatically) or as agent instructions and reference documents.

**Decision**: Deliver as pure methodology — skill instructions and reference markdown files.

**Rationale**:
- Agent harnesses already have file I/O, session management, and context loading. Duplicating these in a CLI adds complexity without capability.
- Instruction-based delivery works across all three supported harnesses (Cursor, Droid, Copilot) without platform-specific code.
- The coherence gate is designed to be empirically testable by a human, not enforced by automation. Automating it would require solving the alignment verification problem, which is the very problem the gate tests for.
- Aligns with REQ-FOCUS-002 (primitives are interaction operations, not software components).

**Consequences**: Enforcement is soft — an agent can ignore instructions. Mitigated by: the REPL loop (human review catches violations), the coherence gate (under-specified artifacts are caught at boundaries), and the failure mode catalog (named diagnoses help users recognize violations).

### ADR-FOCUS-002: Lazy-Load Reference Architecture

**Context**: The full Focus Model documentation (primer + templates) is ~770 lines. Loading it all into every session would consume significant context budget, violating REQ-FOCUS-011.

**Decision**: Three-tier lazy loading — skill (always loaded, ~90 lines), primer (loaded on demand), templates (loaded on demand).

**Rationale**:
- A trivial task needs only the skill's summary tables.
- A full pipeline needs the primer for understanding and templates for execution.
- The `> **Reference**: Load ...` directive pattern lets the agent decide what to load based on task complexity, implementing REQ-FOCUS-003 (right-sizing) at the instruction level.

**Consequences**: An agent may fail to load a needed reference if it misjudges task complexity. Mitigated by: the skill's "When to Activate" section provides clear heuristics, and the recipe decision heuristic in the primer gives concrete file-count thresholds.

### ADR-FOCUS-003: Checkpoints in `.agents/work/` (Git-Ignored)

**Context**: Checkpoint documents could be stored in versioned project directories (committed to git) or in the ephemeral `.agents/work/` directory (git-ignored).

**Decision**: Store in `.agents/work/` per `AGENTS.md` convention.

**Rationale**:
- Checkpoints are working artifacts, not deliverables. They capture in-progress understanding that may be revised, abandoned, or superseded.
- Committing them would pollute version history with intermediate analysis states.
- The coherence pipeline's final output (Stage 7) produces actual code and artifacts that ARE committed. The checkpoints are scaffolding.

**Consequences**: Checkpoints do not survive repository cloning or branch switching. This is acceptable because checkpoints are session-scoped — they serve the current task's context recovery, not long-term project memory. If analysis results need to be preserved permanently, they should be promoted to `docs/pdlc/` per AGENTS.md guidance.

### ADR-FOCUS-004: Empirical Coherence Gate Over Automated Verification

**Context**: The coherence gate could be automated (e.g., a tool that starts a fresh session and tests alignment) or manual (a human applies the test mentally or literally).

**Decision**: Manual/empirical gate with optional literal execution.

**Rationale**:
- Automating the gate requires a second LLM call to evaluate alignment, which introduces its own coherence risks (the evaluator can hallucinate agreement).
- The manual gate is zero-cost when applied as a mental model ("would this artifact stand alone?") and high-confidence when applied literally (start a new session, feed the artifact, observe).
- REQ-FOCUS-005 requires the gate to be "empirically executable," not "automatically executed."

**Consequences**: Gate quality depends on user diligence. Mitigated by: REPL checklists include the gate as a checkbox item, making it a visible step in the review workflow rather than an implicit expectation.

---

## Traceability Matrix

| Requirement | Blueprint Section | Implementation Artifact |
|-------------|-------------------|------------------------|
| REQ-FOCUS-001 | §3.2 Think-Do Separation, §4.4 | SKILL.md (failure modes), Primer (Think vs Do) |
| REQ-FOCUS-002 | §3.2 Interaction Primitives | SKILL.md (primitive table), Primer (§ The Five Primitives) |
| REQ-FOCUS-003 | §3.3 Recipe System | SKILL.md (assembly recipes), Primer (Choosing Your Assembly), Templates (§8–§10) |
| REQ-FOCUS-004 | §3.4 Coherence Pipeline | Primer (§ The Coherence Pipeline), Templates (§1–§7) |
| REQ-FOCUS-005 | §3.6 Coherence Gate | Primer (§ The Coherence Gate), Templates (REPL checklists) |
| REQ-FOCUS-006 | §3.5 Checkpoint Mechanism | Templates (checkpoint template, all stage outputs) |
| REQ-FOCUS-007 | §3.5 Context Recovery Protocol | SKILL.md (recovery protocol), Primer (§ Context Recovery), Templates (§11) |
| REQ-FOCUS-008 | §3.2 REPL Loop primitive, §3.3 REPL points | Templates (REPL checklists per stage) |
| REQ-FOCUS-009 | §3.7 Failure Mode Catalog | SKILL.md (failure mode table), Primer (§ When Focus Fails) |
| REQ-FOCUS-010 | §3.6 Coherence Gradient | Primer (§ Coherence Gradient) |
| REQ-FOCUS-011 | §3.1 Architecture, ADR-FOCUS-002 | SKILL.md (lazy-load directives), Primer (context budget tiers) |
