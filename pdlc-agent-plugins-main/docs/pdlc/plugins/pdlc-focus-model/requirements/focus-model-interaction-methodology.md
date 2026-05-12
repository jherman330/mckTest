# Focus Model & Interaction Methodology

## Overview

The Focus Model is a structured interaction methodology that shapes how AI agents engage with users during product development activities. It reframes agent interaction as **progressive coherence transformation** — each prompt is a deliberate lens that focuses the agent's latent capability toward a target outcome. Instead of relying on an unstructured conversation metaphor that breaks down as context windows fill or sessions degrade, the Focus Model provides composable building blocks and assembly patterns that make attention management intentional, context scoping explicit, and progress durable.

Users need this methodology because AI coding assistants have no persistent memory between API calls; continuity is simulated by including prior messages in input, and when those messages are truncated or lost, so is everything the agent "knew." This produces predictable failures — requirement drift, contradicted decisions, confident-sounding assumptions, and convention-ignoring code — that are not model limitations but interaction design problems. The Focus Model solves these by giving users and agents a shared discipline for separating analysis from action, right-sizing process to task complexity, persisting understanding as durable artifacts, and recovering cleanly from context loss.

## Terminology

- **Coherence**: The degree to which an agent's output stays aligned with stated requirements and prior decisions across turns and sessions.
- **Primitive**: One of five atomic interaction operations from which all workflows are composed: system prompt, analysis prompt, action prompt, checkpoint document, and REPL loop.
- **Checkpoint Document**: A written artifact that captures the current state of understanding, persisted to disk so it survives context loss.
- **Assembly Recipe**: A pre-defined composition of primitives matched to a particular level of task complexity.
- **Coherence Pipeline**: The full seven-stage assembly — the most comprehensive recipe — progressing from goal definition through implementation.
- **Coherence Gate**: A verification test applied at stage boundaries to confirm an artifact carries enough state for a fresh session to stay aligned.
- **Coherence Gradient**: A four-level vocabulary (Incoherent, Drifting, Aligned, Locked) for naming the current degree of alignment between agent output and target requirements.
- **Think Step**: An interaction where the agent reads, analyzes, and plans — producing a document, not code.
- **Do Step**: An interaction where the agent implements from a prior analysis — producing working artifacts, not documents.
- **REPL Loop**: An iterative refinement cycle within a single phase where a human reviews agent output and requests corrections.
- **Context Recovery**: The protocol for resuming work after context loss by loading persisted checkpoint documents into a fresh session.
- **Right-Sizing**: Selecting the assembly recipe whose depth of process matches the complexity of the task at hand.

## Requirements

### REQ-FOCUS-001: Think-Do Separation

**User Story:** As a user working with an AI agent, I want analysis and implementation to occur in separate, sequential steps, so that the agent fully understands a problem before attempting to solve it.

**Acceptance Criteria:**

- **AC-FOCUS-001.1:** When the agent is in an analysis step, it shall produce a document artifact and shall not produce code or implementation artifacts.
- **AC-FOCUS-001.2:** When the agent is in an implementation step, it shall consume the output of a prior analysis step as its input.
- **AC-FOCUS-001.3:** When a user initiates a task that involves both analysis and implementation, the system shall sequence the analysis step before the implementation step.
- **AC-FOCUS-001.4:** When the agent detects that it is combining reasoning and implementation within a single step, it shall halt implementation and produce a checkpoint document before proceeding.

### REQ-FOCUS-002: Composable Interaction Primitives

**User Story:** As a user, I want all agent interactions to be built from a small set of well-defined building blocks, so that I can understand, predict, and control the agent's behavior at each step.

**Acceptance Criteria:**

- **AC-FOCUS-002.1:** The system shall define exactly five interaction primitives: system prompt, analysis prompt, action prompt, checkpoint document, and REPL loop.
- **AC-FOCUS-002.2:** Each primitive shall have a single, distinct purpose: the system prompt sets identity and constraints; the analysis prompt produces understanding; the action prompt produces working artifacts; the checkpoint document persists state; the REPL loop enables iterative refinement.
- **AC-FOCUS-002.3:** Every agent workflow shall be expressible as a composition of one or more of these five primitives.
- **AC-FOCUS-002.4:** Each primitive shall be independently usable — no primitive shall require all other primitives to be present.

### REQ-FOCUS-003: Right-Sized Assembly Recipes

**User Story:** As a user, I want pre-defined workflow recipes matched to different levels of task complexity, so that I apply the right amount of process structure without over-engineering simple tasks or under-engineering complex ones.

**Acceptance Criteria:**

- **AC-FOCUS-003.1:** The system shall provide at least four assembly recipes spanning the complexity spectrum from trivial to complex tasks.
- **AC-FOCUS-003.2:** Each recipe shall specify which primitives it uses and in what sequence.
- **AC-FOCUS-003.3:** The system shall provide a decision heuristic that maps observable task characteristics (number of files, clarity of scope, need for investigation) to a recommended recipe.
- **AC-FOCUS-003.4:** When a user does not select a recipe, the system should default to the lightest recipe that satisfies the task's complexity characteristics.
- **AC-FOCUS-003.5:** The system shall allow a user to upgrade or downgrade to a different recipe at any point during a task.

### REQ-FOCUS-004: Coherence Pipeline

**User Story:** As a user undertaking a complex, multi-component task, I want a structured multi-stage pipeline that progresses from goal definition through implementation, so that each stage builds on validated prior work and the final output stays aligned with original requirements.

**Acceptance Criteria:**

- **AC-FOCUS-004.1:** The coherence pipeline shall consist of seven ordered stages: Goal/Requirements, Starting Details, Domain Context, Gap Analysis, Solution Design, Implementation Plan, and Implement.
- **AC-FOCUS-004.2:** Each stage shall consume the output artifacts of all preceding stages as input.
- **AC-FOCUS-004.3:** Each stage shall produce exactly one checkpoint document as output (except the final stage, which produces working artifacts).
- **AC-FOCUS-004.4:** The system shall not advance to the next stage until the current stage's artifact has been reviewed.
- **AC-FOCUS-004.5:** Stages 1 through 4 (divergent stages) shall focus on exploration, context loading, and gap identification; stages 5 through 7 (convergent stages) shall focus on narrowing toward implementation.
- **AC-FOCUS-004.6:** The system should allow individual stages to be skipped when not applicable (e.g., starting details for greenfield work), provided the skip is recorded.

### REQ-FOCUS-005: Coherence Gate Verification

**User Story:** As a user, I want a testable quality check applied at every stage boundary, so that I can confirm each artifact carries enough information for work to continue without loss of alignment.

**Acceptance Criteria:**

- **AC-FOCUS-005.1:** At every stage boundary, the system shall apply the coherence gate test: "If a fresh session received only this artifact plus project guardrails, would its output stay aligned with the stated goal?"
- **AC-FOCUS-005.2:** When a coherence gate evaluation returns a negative result, the system shall not advance to the next stage until the artifact is revised.
- **AC-FOCUS-005.3:** The coherence gate test shall be empirically executable — a user may validate it by starting a new session, providing only the artifact, and observing whether the agent stays aligned.

### REQ-FOCUS-006: Checkpoint Document Persistence

**User Story:** As a user, I want the agent to persist its understanding as durable, written artifacts at key points, so that progress survives context loss, session breaks, and context window truncation.

**Acceptance Criteria:**

- **AC-FOCUS-006.1:** When the agent completes an analysis step, it shall produce a checkpoint document and persist it to the designated working directory.
- **AC-FOCUS-006.2:** Each checkpoint document shall include at minimum: a goal statement, a summary, stage-specific detail, stated assumptions with confidence levels, and open questions.
- **AC-FOCUS-006.3:** Checkpoint documents shall be self-contained — interpretable by a reader (human or agent) with no access to the conversation that produced them.
- **AC-FOCUS-006.4:** The system shall not proceed from analysis to implementation without a persisted checkpoint document.

### REQ-FOCUS-007: Context Recovery

**User Story:** As a user, I want a defined protocol for resuming work after context loss or session degradation, so that I can continue from where I left off without re-doing completed analysis.

**Acceptance Criteria:**

- **AC-FOCUS-007.1:** When a session degrades or context is lost, the system shall direct the user to stop working in the current session and start a fresh one.
- **AC-FOCUS-007.2:** The recovery protocol shall reload checkpoint documents in pipeline stage order into the new session.
- **AC-FOCUS-007.3:** After loading artifacts, the system shall summarize its understanding and wait for user verification before resuming work.
- **AC-FOCUS-007.4:** The system should detect signs of context degradation (drift, contradictions, repetition) and proactively alert the user.
- **AC-FOCUS-007.5:** Recovery shall resume from the last completed stage, not from the beginning of the pipeline.

### REQ-FOCUS-008: REPL Loop and Human Review

**User Story:** As a user, I want defined pause points where I can review agent output, provide corrections, and approve before the agent proceeds, so that I maintain control over direction and quality at each step.

**Acceptance Criteria:**

- **AC-FOCUS-008.1:** Each assembly recipe shall define explicit REPL points where the agent pauses for human review.
- **AC-FOCUS-008.2:** At each REPL point, the agent shall present its output and wait for user approval, correction, or questions before proceeding.
- **AC-FOCUS-008.3:** When a user provides corrections during a REPL loop, the agent shall incorporate the corrections into the current artifact before advancing.
- **AC-FOCUS-008.4:** The system shall provide a review checklist for each pipeline stage to guide user evaluation of the agent's output.

### REQ-FOCUS-009: Failure Mode Detection and Correction

**User Story:** As a user, I want the system to recognize common interaction failure patterns and provide named diagnoses with specific corrections, so that I can quickly resolve problems without trial and error.

**Acceptance Criteria:**

- **AC-FOCUS-009.1:** The system shall define a catalog of named failure modes covering both agent behavior failures (e.g., hallucination, lost-in-the-middle, unstated assumptions) and process failures (e.g., premature action, scope creep, analysis paralysis).
- **AC-FOCUS-009.2:** Each failure mode shall include an observable symptom and a prescribed correction action.
- **AC-FOCUS-009.3:** When the agent exhibits a known failure mode symptom, the system should identify the failure by name and suggest the corresponding correction.
- **AC-FOCUS-009.4:** The prescribed correction for premature action shall be to halt implementation and produce a checkpoint document.
- **AC-FOCUS-009.5:** The prescribed correction for context drift shall be to re-read the most recent checkpoint and restate the goal.

### REQ-FOCUS-010: Coherence Gradient Assessment

**User Story:** As a user, I want a shared vocabulary for describing how aligned or misaligned the agent's output is, so that I can communicate precisely about quality and decide what corrective action is needed.

**Acceptance Criteria:**

- **AC-FOCUS-010.1:** The system shall define four coherence levels: Incoherent (output contradicts requirements), Drifting (output plausible but diverging), Aligned (output tracks requirements with minor corrections needed), and Locked (output matches target; corrections are cosmetic).
- **AC-FOCUS-010.2:** The system should support assessing coherence level at any point during a pipeline, not only at stage boundaries.
- **AC-FOCUS-010.3:** When coherence degrades (e.g., from Locked to Drifting), the system should surface the degradation and recommend a corrective action (e.g., re-read an artifact, apply context recovery).

### REQ-FOCUS-011: Context Budget Management

**User Story:** As a user, I want guidance on how much context to load based on task scope, so that I use the agent's context window efficiently and avoid premature truncation.

**Acceptance Criteria:**

- **AC-FOCUS-011.1:** The system shall define context budget tiers that map the number of relevant files to a recommended process depth.
- **AC-FOCUS-011.2:** When a task involves 0–2 files, the system should recommend a one-shot or skipped-analysis approach.
- **AC-FOCUS-011.3:** When a task involves 10 or more files, the system should recommend the full coherence pipeline.
- **AC-FOCUS-011.4:** The system shall allow the user to override the recommended tier at any time.

## Feature Behavior & Rules

### Primitive Composition

All interaction patterns are compositions of the five primitives. The simplest valid assembly is a system prompt plus an action prompt. Adding more primitives adds structure but never changes the fundamental primitive semantics. No workflow may introduce operations outside the five defined primitives.

### Stage Ordering and Dependencies

Within the coherence pipeline, stages are strictly ordered: each stage's input includes all prior stage artifacts. Stages may be skipped when not applicable, but skips shall be recorded so that context recovery can account for them. The divergent stages (1–4) are where corrections are cheapest and highest-leverage; the convergent stages (5–7) assume prior decisions are settled.

### Checkpoint as Source of Truth

Checkpoint documents — not conversation history — are the authoritative record of decisions and understanding. When a conflict exists between a checkpoint document and something stated in conversation, the checkpoint takes precedence. Conversations are disposable execution environments; artifacts carry the state.

### Right-Sizing Defaults

The Focus Model is opt-in and defaults to minimal structure. Users should start with the lightest applicable recipe and add structure only when the task demands it. Running the full seven-stage pipeline for a trivial task is itself a recognized failure mode (Cargo Cult Process).

### Cross-Recipe Transitions

A user may begin with a lighter recipe and upgrade mid-task if complexity increases. When upgrading, the system shall treat any existing checkpoint documents as inputs to the next stage in the higher-complexity recipe. Downgrading mid-task is permitted but the user accepts that skipped analysis may result in alignment risk.

### Failure Mode Priority

When multiple failure modes are observed simultaneously, premature action and context drift take priority because they compound other failures. The system should address these first before diagnosing secondary issues.
