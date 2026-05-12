# Bringing Ideas into Focus: A Framework for Effective Agentic Software Development

## A Mental Model for Human-AI Collaboration in the Product Development Lifecycle

---

## Executive Brief

> For leaders responsible for AI-assisted delivery outcomes. No technical background required. ~3 minutes.

Organizations adopting AI coding assistants and agentic development tools face a predictable failure pattern: initial productivity gains erode as teams discover that AI interactions drift from requirements, lose context, and produce inconsistent output across sessions. These failures are not caused by model limitations — they are caused by a mismatch between how teams interact with AI and how AI actually works.

The Focus Model is a lightweight framework that corrects this mismatch. It provides:

- **Five composable operations** that structure AI interactions from simple prompts to full development workflows, scaled to task complexity. Teams adopt incrementally — no process overhaul required.
- **A checkpoint system** that preserves decisions, requirements, and design state as durable documents. When AI sessions are interrupted or context is lost, teams resume from checkpoints rather than starting over. The litmus test: *"If I gave this artifact to a fresh session with no other context, would the agent produce output consistent with our requirements?"*
- **A context infrastructure practice** that treats project-specific knowledge — architecture, conventions, stack, anti-patterns — as versioned files in the repository, automatically loaded before every session. This shifts the AI's default behavior from "the average of the internet" to "the right answer for this codebase."
- **A failure-mode vocabulary** that names common AI interaction failures (drift, hallucination, context loss) and pairs each with a specific correction. Teams diagnose problems faster because they have a shared language for what went wrong.

**What to expect**: Reduced rework from AI drift, faster time from requirements to working code, fewer incidents where missing domain context forces rework, and fewer incidents where context loss forces teams to re-derive earlier decisions.

**What it costs**: Zero tooling investment. The framework operates through prompt discipline, document artifacts, and versioned context files. It layers onto existing workflows and AI tools without requiring new infrastructure.

**Governance implication**: The checkpoint artifacts and versioned context files create an auditable trail of requirements, design decisions, implementation rationale, and team conventions — a side effect of the methodology, not an additional compliance burden.

**Next step**: Ask your engineering leads to pilot the framework on one feature or bug-fix cycle using the measurement template in §11, then compare correction cycles, time-to-implementation, and context-loss incidents against a baseline task.

> For the technical methodology, continue to [Section 1](#1-introduction) below.

> **Validation status**: The framework is based on observed patterns in agentic software development but has not yet been validated through controlled study. The measurement starter kit in §11 provides a template for teams to generate their own before/after data.

### For Executives and Engineers

- **For executives**: A lightweight governance model for improving delivery predictability and reducing rework from AI drift.
- **For engineers**: A composable toolkit of focus operations, a context infrastructure practice, and an artifact system for keeping agentic work aligned from requirements to implementation.

### Reader guide (choose a path)

- **Exec 7-minute read**: §1 (Problem) → §4 (Five primitives) → §5 (Context as infrastructure) → §7 (Recovery protocol) → §11 (Recommendations)
- **Engineer deep dive**: §1–§11 + Appendices

If you only take one thing from this paper: separate **think** (analysis) from **do** (action), serialize decisions into **artifacts**, treat project context as **infrastructure** (not copy-paste), and test each checkpoint with the Coherence Gate: *"Would a fresh session stay aligned from this artifact alone?"*

### Key terms (30-second glossary)

- **Focus**: intentionally shaping model output toward a target outcome using prompts, context, and constraints.
- **Coherence**: how aligned outputs are with the target (operationally: fewer correction cycles and less drift).
- **Primitive**: one atomic focus operation (system prompt, analysis prompt, action prompt, artifact/checkpoint, REPL loop).
- **Stage**: one step in the 7-stage Coherence Pipeline (a full "projector" assembly).
- **Artifact / checkpoint**: a durable document that captures the current coherence state and decisions.
- **Priming document**: a versioned file in the repository that encodes project-specific knowledge (architecture, conventions, stack) and is automatically loaded before each session.
- **Focus Context Stack**: the complete structured context shaping agent behavior at any point — system prompt (behavioral constraints) + priming document (project knowledge) + loaded checkpoint artifacts (task-specific decisions).
- **Quality Dimensions**: domain-configurable scoring axes that decompose coherence into measurable channels (e.g., correctness, convention adherence, security posture).
- **REPL**: iterative loop within a stage (read output → correct → re-run) until "good enough."

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Background: How LLMs Actually Work](#2-background-how-llms-actually-work)
3. [The Focus Model: Core Framework](#3-the-focus-model-core-framework)
4. [Atomic Focus Operations](#4-atomic-focus-operations)
5. [Context as Infrastructure](#5-context-as-infrastructure)
6. [The Coherence Pipeline: Staged Development](#6-the-coherence-pipeline-staged-development)
7. [Context Window Recovery](#7-context-window-recovery)
8. [Diagnosis and Correction: When Focus Fails](#8-diagnosis-and-correction-when-focus-fails)
9. [Anti-Patterns: Common Mistakes](#9-anti-patterns-common-mistakes)
10. [Worked Examples](#10-worked-examples)
11. [Conclusion and Recommendations](#11-conclusion-and-recommendations)
12. [Appendix A: Optics Primer for Engineers](#appendix-a-optics-primer-for-engineers)
13. [Appendix B: The Mathematics of LLM Inference](#appendix-b-the-mathematics-of-llm-inference)
14. [Appendix C: Related Work](#appendix-c-related-work)
15. [Appendix D: Knowledge Priming Template](#appendix-d-knowledge-priming-template)
16. [References](#references)

---

## 1. Introduction

### The Problem with "Conversation"

When we describe interactions with Large Language Models as "conversations," we import assumptions from human dialogue: turn-taking, shared memory, mutual understanding, progressive relationship building. These assumptions are misleading.

An LLM has no memory between API calls. It builds no relationship with you. Each response is computed fresh from the full input context. What feels like a conversation is actually a series of independent function evaluations where you, the human, manage continuity by carefully constructing each input.

This mismatch between mental model and reality produces predictable failures:

- Teams often assume the model "remembers" earlier context (it only sees what's in the current window)
- Teams often assume the model "understands" their intent (it predicts likely continuations)
- Teams often assume corrections accumulate (they may be lost if context is truncated)

### The Default Behavior Problem

There is a second, equally damaging mismatch: teams assume the model knows their codebase. It does not. Without explicit project context, the model defaults to the most statistically likely patterns from its training data — which is, effectively, the average of the internet.

Consider a request: "Create a UserService that handles authentication." Without project context, a typical AI assistant produces Express.js with JWT stored in localStorage, a `utils/auth.js` file, class-based syntax, and an outdated bcrypt API. The code compiles and runs. But the project uses Fastify, httpOnly cookies, a `lib/services/` directory structure, functional style, and the latest bcrypt. The AI's output is *generically correct* and *specifically wrong*.

This is the same problem as asking a new hire to write production code on Day 1 without onboarding. The code will reflect their prior experience — not your team's conventions. The difference is that a new hire learns once and retains. The AI forgets between sessions and must be re-onboarded every time — unless the onboarding is encoded as infrastructure.

### Problem Statement

**Core problem**: Teams treat LLM interaction as conversation, but the model operates as stateless inference over the current context window — with no inherent knowledge of the project it is working on.

**Contributing factors**:

- Misleading conversational metaphors that imply memory, shared understanding, and continuity
- Context window limits that drop early decisions and requirements
- Lack of structured checkpoints to preserve and reapply coherence
- Missing domain context that causes the model to default to generic patterns from training data

**Impact**:

- Drift from requirements and repeated correction cycles
- Lost context leading to contradictory outputs
- Generic code that violates project conventions, requiring rework
- Slower delivery and reduced trust in agentic workflows

### A Better Mental Model

This white paper proposes an alternative: **the Focus Model**. Instead of conversation, think of each interaction as applying focus to undifferentiated potential.

Consider a light source. Unfocused, it illuminates everything dimly. Pass that light through a lens, and it concentrates on a specific point. Pass it through a series of lenses and filters, and you can project a precise image. Imagine an analog film projector.

An LLM's capacity is like that unfocused light — vast but diffuse. Each prompt acts as a lens, focusing the model's latent knowledge toward a specific output. A well-designed interaction is like a well-designed optical system: each element contributes to bringing the final image into sharp focus.

But you do not always need the full projector. A single lens held up to the light is already a focusing tool — simpler, faster, immediately useful. The Focus Model works the same way. Its simplest application is a single well-crafted prompt. Its most comprehensive is a seven-stage development pipeline. Everything in between is a valid assembly of the same underlying primitives. Structure is opt-in, scaled to task complexity: a flashlight for a quick fix, a projector for a feature epic.

And just as a projector needs a film frame loaded with content to project a meaningful image, the AI needs project-specific knowledge loaded into its context to produce meaningful code. Without the film, the projector casts a bright, focused rectangle of nothing. Without domain context, the AI produces a bright, focused rectangle of generic patterns. Section 5 describes how to treat this domain context as infrastructure — always loaded, always current.

### Composition Over Configuration

The Focus Model favors composition over configuration. Rather than prescribing a fixed process, it provides five atomic operations that practitioners compose to match task complexity. The operations are independently useful, composable in arrangements matched to the task, and incrementally adoptable. You are already using the Focus Model every time you write a system prompt — you are just applying one primitive. Adding more primitives adds more structure. None is mandatory.

This opt-in philosophy means the Focus Model has zero minimum overhead. It meets practitioners where they are and scales with them as tasks grow in complexity and risk.

### Who This Paper Is For

This paper targets software engineers learning to work effectively with AI coding assistants and agentic development tools. It assumes:

- Basic familiarity with LLMs (you've used ChatGPT, Claude, or similar)
- Software development experience (you understand requirements, design, implementation)
- No prior knowledge of optics (we provide a primer in [Appendix A](#appendix-a-optics-primer-for-engineers))

### What This Looks Like in Practice

Before introducing the framework, here is what unfocused interaction looks like — and why it fails.

**Task**: Add a date filter to the invoice query endpoint.

```text
User: Add a date filter to the invoice endpoint.

Agent: Here's the updated code:

def get_invoices(start_date=None, end_date=None):
    query = "SELECT * FROM invoices"
    if start_date:
        query += f" WHERE date >= '{start_date}'"
    if end_date:
        query += f" AND date <= '{end_date}'"
    return db.execute(query)

User: This has SQL injection. Also, we use an ORM, not raw SQL.

Agent: Sorry! Here's the ORM version:

def get_invoices(start_date=None, end_date=None):
    query = session.query(Invoice)
    if start_date:
        query = query.filter(Invoice.date >= start_date)
    if end_date:
        query = query.filter(Invoice.date <= end_date)
    return query.all()

User: You forgot access control. We're multi-tenant.

Agent: Right, here's the updated version...
```

**Diagnosis**: Skipped collimator (no requirements clarification), no domain context (didn't know about the ORM, multi-tenancy), no priming (the model defaulted to raw SQL — the "average of the internet"), diffraction (filled gaps with assumptions — raw SQL, single-tenant), multiple correction cycles wasted. Sections 3-6 introduce the framework that prevents these failure modes. Section 10, Example 3 shows the same task completed with focused interaction and proper context priming — zero correction cycles.

---

## 2. Background: How LLMs Actually Work

### The f(x) Abstraction

Under the hood, LLM inference is linear algebra — embedding, attention, feed-forward layers, repeated dozens to hundreds of times (see Appendix B for the full forward-pass walkthrough). For our purposes, we can skip the internals and focus on what matters for practitioners. A prompt and response cycle can be abstracted as a function:

```math
response = f(x; θ, s)
```

Where:

- **x** = full input (system prompt + conversation history + current message + injected context)
- **θ** = model weights (fixed after training)
- **s** = sampling parameters (temperature, top-p, etc.)
- **f(x)** = the model's transformation function

With deterministic sampling (temperature=0), this becomes a pure function: identical inputs always produce identical outputs. The apparent creativity comes from the combinatorial explosion of possible inputs, not from randomness in the function itself.

**Key insight:** The model is stateless at inference time. There is no hidden memory, no accumulating relationship. "Memory" is simulated by including conversation history in x, while system-level tooling can persist state externally. If history is truncated or lost, so is the model's effective "memory."

### The Attention Budget

Understanding *why* context matters requires one mechanical insight: transformer attention operates as a **finite budget**. Every token in the context window competes for influence over the model's output. The model does not process context uniformly — it allocates attention dynamically, weighting some tokens heavily and others minimally.

This has a direct practical consequence: **focused, high-signal project context shifts the balance of what the model pays attention to.** A priming document that says "We use Fastify 4.x, not Express" does not merely add information — it shifts attention weight away from Express patterns (which dominate training data) toward Fastify patterns. The effect is not additive; it is competitive. Curation matters more than volume.

This is why a 50-line priming document can outperform 500 lines of pasted documentation. The shorter document concentrates attention on exactly the signals that differentiate your project from the training-data average. The longer document dilutes attention across information the model may not need, reducing the weight allocated to the critical signals.

### The Knowledge Hierarchy

Not all context is created equal. In practice, three layers of knowledge influence the model's output, ordered by priority:

| Layer | Priority | Description |
|-------|----------|-------------|
| **Priming context** | Highest | Explicit project knowledge — architecture, conventions, stack, anti-patterns — loaded via system prompts, agent instruction files, or priming documents. Directly competes for attention weight. |
| **Conversation context** | Medium | What has been discussed in the current session — recent files, prior turns, accumulated decisions. Fades as conversation lengthens and early tokens lose attention weight. |
| **Training data** | Lowest | Billions of tokens from the internet — generic patterns, outdated APIs, popular-but-wrong defaults. The fallback when neither priming nor conversation provides a signal. |

When priming context is absent, the model falls through to training data — producing the "average of the internet." When priming context is present and well-curated, it occupies the highest-priority attention layer, suppressing generic defaults and steering the model toward project-specific patterns.

This hierarchy is the mechanistic explanation for why the Focus Model's artifacts and priming documents work: they occupy the layers that outrank training data in the attention competition.

---

## 3. The Focus Model: Core Framework

### Prior Art

The Focus Model builds on prior research in function composition, iterative refinement, multi-agent coordination, long-context behavior, and knowledge priming. For the full survey and citation mappings, see [Appendix C: Related Work](#appendix-c-related-work).

### The Optical Analogy

```text
  OPTICAL MODEL
  =============

  ┌──────────┐  raw    ┌───────────┐ directed ┌───────────┐ concentrated ┌──────────┐ content   ┌────────────┐ sharpened ┌──────────┐ constrained ┌─────────────┐
  │   Bulb   │ ──────> │ Reflector │ ───────> │ Condenser │ ───────────> │   Film   │ encoded   │ Projection │ ────────> │ Aperture │ ──────────> │   Screen    │
  │  (Light  │  light  │           │          │  (Lens)   │              │ (Frame)  │ ───────>  │   (Lens)   │           │          │             │  (Focused   │
  │  Source) │         └───────────┘          └───────────┘              └──────────┘           └────────────┘           └──────────┘             │   Image)    │
  └──────────┘                                                                                                                                    └─────────────┘
       |                     |                     |                        |                      |                       |                            |
       |                     |                     |                        |                      |                       |                            |
  LLM INTERACTION            |                     |                        |                      |                       |                            |
  ===============            |                     |                        |                      |                       |                            |
       |                     |                     |                        |                      |                       |                            |
  ┌──────────┐         ┌───────────┐          ┌───────────┐           ┌──────────┐          ┌────────────┐          ┌───────────┐                ┌─────────────┐
  │  Model   │         │  System   │          │ Require-  │           │  Domain  │          │ Implement- │          │Constraints│                │   Model     │
  │ Capacity │         │  Prompt   │          │  ments    │           │ Context  │          │ation Detail│          │/ Guardrail│                │   Output    │
  └──────────┘         └───────────┘          └───────────┘           └──────────┘          └────────────┘          └───────────┘                └─────────────┘
```

*Figure 1: Focus Model system diagram (optical analogy).*

Imagine a film projector. The bulb produces raw light — high energy, undifferentiated, illuminating nothing in particular. That light passes through a series of optical elements (reflector, condenser, film frame, projection lens, aperture), each transforming the signal before it reaches the screen. The final image is the cumulative result of all transformations applied in sequence.

The film frame is critical. Without it, the projector casts a bright, focused rectangle of nothing — all optics functioning perfectly, no content to project. In LLM terms, the film frame is your domain context: the project knowledge, conventions, and examples that give the model something specific to project rather than generic patterns from training data. Section 5 describes how to engineer this film frame as durable, versioned infrastructure.

The minimal assembly — model capacity plus a system prompt — is already applying focus. The full projector uses every element. Both are valid applications of the same framework; the practitioner chooses how many lenses the task requires. The table mapping each optical element to its LLM equivalent, and the composition formula that formalizes this sequence, appear in Section 4.

### Coherence State

We define **coherence** as the degree to which a model's outputs align with the target outcome established in the requirements and prior artifacts. High coherence means the model is producing outputs that advance the goal. Low coherence means outputs are scattered across the possibility space — plausible but not useful.

Coherence is influenced by the knowledge hierarchy (§2): priming context establishes a baseline coherence floor, conversation context builds on it, and training data fills whatever gaps remain. A well-primed session starts at a higher coherence baseline than an unprimed session — the "film frame" is already loaded.

Coherence is not directly measurable (there is no "coherence meter"), but it is observable through three proxy metrics:

1. **Correction cycles** — fewer corrections per stage means higher coherence. If the human rarely needs to redirect, the focus is sharp.
2. **Recovery fidelity** — after a context-loss event and artifact reload, how many corrective turns are needed before the agent is back on track? Fewer turns means coherence was well-serialized in the artifacts.
3. **First-pass acceptance** — does the artifact produced by a stage satisfy its acceptance criteria on the first iteration of the REPL loop? Consistent first-pass acceptance is the strongest practical signal of high coherence.

These are not coherence itself — they are how practitioners detect its presence or absence.

#### Coherence Gradient

For communication between practitioners — and between practitioners and agents — it helps to name coherence levels rather than treat it as a binary:

| Level | Signal | Example |
|-------|--------|---------|
| **Incoherent** | Output contradicts requirements or prior artifacts | Agent ignores access control requirements after they were specified in the design doc |
| **Drifting** | Output is plausible but diverging from target | Agent uses correct patterns but applies them to the wrong feature or scope |
| **Aligned** | Output tracks requirements; minor corrections needed | Implementation is close but misses an edge case identified in gap analysis |
| **Locked** | Output matches target; corrections are cosmetic | Code matches design doc; only naming or formatting adjustments remain |

```text
  INCOHERENT          DRIFTING              ALIGNED               LOCKED
  ──────────────────────────────────────────────────────────────────────────────>

  ┌────────────────┬────────────────────┬────────────────────┬─────────────────┐
  │ ############## │ xxxxxxxxxxxxxxxx   │ :::::::::::::::::: │                 │
  │ ############## │ xxxxxxxxxxxxxxxx   │ :::::::::::::::::: │                 │
  └────────────────┴────────────────────┴────────────────────┴─────────────────┘
    Contradicts        Plausible but        Tracks target;       Matches target;
    requirements       diverging            minor corrections    cosmetic only
```

**Effect of priming on the gradient**: Without priming, sessions typically start *Drifting* — the model produces plausible output that does not match your project's conventions. With effective priming, sessions can start *Aligned* — the model already knows your stack, structure, and patterns before the first task prompt.

When a practitioner says "coherence dropped after the context recovery," they can now say "we went from Locked to Drifting" — a more precise diagnosis that points toward specific corrections (re-read the design artifact, verify the agent loaded it).

This gradient is also useful for **agentic tools consuming the Focus Model as methodology**. An agent operating under Focus Model conventions can self-assess: "My output references a database pattern not established in any loaded artifact — I may be Drifting. I should ask the human to confirm or load additional context." The gradient provides a shared vocabulary between human and agent for negotiating coherence state during the REPL loop.

#### The Focus Context Stack

At any point in a session, the agent's behavior is shaped by the combination of its system prompt (behavioral constraints), priming document (project knowledge), and loaded checkpoint artifacts (task-specific decisions). We call this combination the **Focus Context Stack** — the complete structured context that determines the agent's coherence floor and working state.

The stack has three tiers, ordered by loading mechanism:

| Tier | Content | Loading | Survives recovery? |
|------|---------|---------|-------------------|
| **Infrastructure** | System prompt + priming doc | Automatic | Yes (auto-reloads) |
| **Task state** | Checkpoint artifacts | Manual | Yes (must be re-fed) |
| **Ephemeral** | Conversation history | Implicit | No (lost on session end) |

The Focus Context Stack provides a single term for communicating about agent state: "The agent's Focus Context Stack includes priming, requirements, and the design doc — but not the gap analysis, which hasn't been loaded yet." It is also the unit of transfer for sub-agents: each sub-agent receives its own Focus Context Stack, at minimum the infrastructure tier plus whatever task-specific artifacts are relevant to its sub-task.

#### Quality Dimensions

The Coherence Gradient tells you the *degree* of alignment — but not *where* alignment is strong or weak. Quality Dimensions decompose coherence into named, scoreable axes that make diagnosis actionable.

Quality Dimensions are **domain-configurable**: the Focus Model provides the framework; teams define dimensions relevant to their domain. A starter set for software engineering:

| Dimension | What It Measures | Signal When Low |
|-----------|-----------------|-----------------|
| Correctness | Does it do what was specified? | Wrong behavior, missed requirements |
| Convention adherence | Does it match project patterns? | Wrong framework, naming, file structure |
| Security posture | Injection, auth, data exposure | Raw SQL, missing access control, exposed secrets |
| Test coverage | Are changes covered by tests? | No tests, wrong test framework, missing edge cases |
| API contract fidelity | Does it match the schema/contract? | Breaking changes, wrong response shapes |
| Readability | Can a human follow the code? | Dense logic, missing context, unclear naming |
| Dependency hygiene | New/outdated/unnecessary deps? | Unapproved packages, version conflicts |

With dimensional scoring, "Drifting" becomes actionable. Instead of "this doesn't look right," a practitioner can say: "Convention adherence is low; correctness is high — re-read the priming doc and regenerate using project patterns." The REPL loop's evaluation function sharpens from a single ordinal (the gradient) to a multi-channel diagnostic.

The optical analogy supports this naturally: dimensional scoring is **spectral analysis** — examining different wavelengths of the coherence beam to diagnose which frequencies are sharp and which are distorted. Just as chromatic aberration manifests differently in red light than in blue, coherence failures manifest differently across quality dimensions.

Dimensions are scored per-artifact, not globally. A requirements document and an implementation have different relevant dimensions. Teams should identify which dimensions matter most at each pipeline stage and score accordingly.

Quality Dimensions also bridge to the failure mode taxonomy (§8): low convention adherence paired with high correctness typically indicates Diffraction (unstated assumptions about project patterns). Low correctness with high convention adherence suggests Aberration (hallucinated logic, right style). Low scores across multiple dimensions point toward Scattering (unfocused output). This gives practitioners a diagnostic bridge from dimensional scores to failure mode identification and correction.

This concept is adapted from the multi-dimensional heatmap scoring in Herman (2025) [12], generalized from narrative-specific dimensions (tension, pacing, dialogue density) to a domain-configurable framework applicable to any field.

#### The Coherence Gate (checkpoint test)

At each checkpoint, apply this decision test:

> *"If I gave this artifact to a fresh session with no other context, would the agent produce output consistent with our requirements?"*

If yes, the artifact encodes sufficient coherence to serve as a recovery point. If no, the artifact is under-specified — it doesn't carry enough state to survive a context loss event. This test is the operational definition of "sufficient coherence" referenced in the REPL termination condition (Section 4): a REPL loop is complete when its checkpoint document passes the coherence gate.

A stronger form of the gate adds assumption visibility: *"Does this artifact also make its assumptions explicit, so a fresh session can validate or challenge them rather than silently inheriting them?"* Artifacts that pass this extended gate are more resilient to Diffraction (§8) — the failure mode where the agent fills gaps with unstated assumptions.

The test is also literally executable: you can start a new session, feed it only the artifact, ask the agent to continue, and see whether it stays aligned. This makes coherence empirically testable, not just intuitively assessed.

The analogy describes the *structure* of focusing — elements in sequence, each transforming the signal. The next section provides the *formalism*: a composition formula and five atomic operations that make this structure actionable.

---

## 4. Atomic Focus Operations

### The Five Primitives

The Focus Model is not a single workflow. It is a set of composable primitives. The seven-stage Coherence Pipeline (Section 6) is one assembly of these primitives — the full projector. A one-shot prompt is another assembly — a flashlight. The full case is the seven-stage pipeline. Everything in between is a valid application of the model.

The five primitives are discrete operations a practitioner can choose to apply:

| # | Primitive | What It Does | Optical Analogy | Constraint |
|---|-----------|-------------|-----------------|------------|
| 1 | **System prompt / agent instructions** | Foundation layer — establishes behavioral direction, guardrails, identity, and project knowledge | Reflector + film frame | Exactly one per session; always present |
| 2 | **Analysis prompt** ("think") | Agent reads, reasons, assesses, diagnoses — produces understanding | Condenser lens | Output is a document, not code |
| 3 | **Action prompt** ("do") | Agent implements, builds, executes — produces working artifacts | Projection lens | Consumes prior analysis output |
| 4 | **Checkpoint document** | Written artifact capturing coherence state, persisted to disk | Calibration mark | Always serialized; never ephemeral |
| 5 | **REPL loop** (Read-Execute-Print) | Human or agent iteration within a phase — verification and correction | Adaptive optics | Operates within a single phase |

**Key properties of the primitives:**

- **Independently useful.** You do not need all five to apply the Focus Model. A system prompt plus a single action prompt (primitives 1 + 3) is the simplest valid assembly.
- **Composable.** Primitives combine in different arrangements to address tasks of varying complexity.
- **Scalable.** More primitives, more structure, larger and riskier tasks. Fewer primitives, lighter process, smaller tasks.
- **The PDLC is one assembly.** The seven-stage Coherence Pipeline (Section 6) is what you get when you compose all five primitives into a full product development cycle. It is one valid — and the most comprehensive — assembly. It is not the Focus Model itself.

#### Primitive 1: System Prompt — Behavioral Constraints and Knowledge Infrastructure

The system prompt is the most load-bearing primitive. It serves two distinct functions:

**Behavioral constraints** — guardrails, persona, coding conventions, security rules, and output formatting. These tell the model *how to behave*. Example: "Always use parameterized queries. Never log sensitive data. Follow the project's naming conventions."

**Knowledge infrastructure** — project-specific context that tells the model *what it's working on*. Architecture overview, tech stack and versions, directory structure, code examples, anti-patterns to avoid. This is the "film frame" — the content the projector needs to cast a meaningful image rather than a bright rectangle of nothing.

Both functions occupy the highest-priority layer of the knowledge hierarchy (§2). Both are "fixed corrective lenses" — permanent corrections applied to every interaction without per-turn re-specification. The distinction matters because they have different maintenance cadences: behavioral constraints change rarely (team conventions are stable), while knowledge infrastructure changes with the codebase (new framework version, new directory, deprecated pattern).

Section 5 describes how to engineer the knowledge infrastructure component as durable, versioned files — treating context as infrastructure rather than habit.

#### Optical Element Mapping

The five primitives correspond — though not 1:1 — to the optical elements introduced in Section 3. Some optical elements map to a single primitive (reflector maps to behavioral constraints in the system prompt); others map to a combination of primitives (condenser and projection lens map to the interplay of analysis and action prompts). The analogy builds intuition; the primitives are the practical toolkit.

| Optical Element | LLM Equivalent | Function | Flashlight? |
| --------------- | -------------- | -------- | ----------- |
| Light source (bulb) | Model capacity | Raw potential — all possible outputs | Always present |
| Reflector | System prompt (behavioral constraints) | Establishes primary direction | Yes (minimum) |
| Condenser lens | Requirements | Concentrates on target outcome | Optional |
| Film frame | Domain context (knowledge infrastructure) | Provides specific content/knowledge | Optional* |
| Projection lens | Implementation details | Sharpens toward actionable output | Optional |
| Aperture | Constraints/guardrails | Limits what can pass through | Optional |
| Final image | Model output | Realized coherent response | Always present |

*\*Optional per-interaction, but strongly recommended as always-loaded infrastructure. See Section 5.*

### The Composition Formula

At its simplest, a focus operation is a single transformation:

```math
output = f₁(x₀)
```

Where x₀ is the system prompt and f₁ is your prompt. This is the flashlight — one lens, one transformation. Add a second operation and you get:

```math
output = f₂(f₁(x₀))
```

Where f₁ might be an analysis prompt ("read this code and explain the defect") and f₂ an action prompt ("implement the fix"). This is already a two-stage workflow with meaningful structure. The general case composes arbitrarily:

```math
output = fₙ(fₙ₋₁(...f₂(f₁(x₀))))
```

Where:

- **x₀** = initial state (system prompts + guardrails + priming context)
- **fₙ** = the nth conversation turn (user prompt + assistant response)
- Each f applies focus, transforming the coherence state

Note that x₀ now includes priming context as part of the initial state. A well-primed x₀ shifts the coherence baseline upward before the first transformation is applied — the entire composition chain starts from a higher floor.

**Properties of this composition:**

1. **Order matters** — f₂(f₁(x)) ≠ f₁(f₂(x)); the sequence of focus operations affects the outcome
2. **Bidirectional focus** — Early turns may expand (explore possibilities), later turns collapse (converge on solution), like a semantic map-reduce operation
3. **Cumulative transformation** — Each turn builds on (and is constrained by) previous turns
4. **Lossy transmission** — Information can be lost or distorted at each step (see Section 8, Failure Mode Taxonomy)
5. **Initial state quality matters** — A higher-quality x₀ (better priming) reduces the number of transformations needed to reach coherence

```text
                 f1           f2            f3                fn
  ┌──────┐    ┌──────┐    ┌──────────┐   ┌───────┐         ┌───────┐    ┌────────┐
  │  x0  │───>│f1(x0)│───>│f2(f1(x0))│──>│f3(...)│──> ... >│fn(...)│───>│ Output │
  │      │    │      │    │          │   │       │         │       │    │Focused │
  │System│    │Turn 1│    │ Turn 2   │   │Turn 3 │         │Turn n │    │ result │
  │prompt│    │      │    │          │   │       │         │       │    │        │
  │+prime│    └──────┘    └──────────┘   └───────┘         └───────┘    └────────┘
  │+guard│
  └──────┘
    light ─────────────────────────────────────────────────────────────> dark
                      (cumulative transformation deepens focus)
```

### Think vs. Do: The Fundamental Distinction

The most practically useful distinction a new practitioner can learn is the difference between analysis prompts and action prompts.

**Analysis prompts** widen the beam. They ask the agent to read, assess, compare, diagnose, or plan. The output is a document — an understanding of the problem, not a solution to it. Analysis prompts correspond to divergent focus: exploring the possibility space, loading context, identifying gaps. When you ask an agent to "read this code and explain the defect," that is an analysis prompt.

**Action prompts** narrow the beam. They ask the agent to implement, fix, build, refactor, or execute. The output is working artifacts — code, configuration, scripts. Action prompts correspond to convergent focus: collapsing toward a specific implementation. When you ask an agent to "implement the fix described in the plan," that is an action prompt.

```text
  ANALYSIS PROMPT (THINK)
  =======================

       Narrow                                                    Wide
       input             Explore / Assess / Diagnose             output
  ┌──────────┐       ┌──────────────────────────────┐       ┌──────────────┐
  │  xxxxxx  │ ───>  │      Widen the beam          │ ───>  │  Document    │
  └──────────┘       │      (investigate)           │       │  (analysis)  │
                     └──────────────────────────────┘       └──────┬───────┘
                                                                   :
                                                          feeds into
                                                                   :
  ACTION PROMPT (DO)                                               :
  ==================                                               v

       Wide                                                  Narrow
       input             Implement / Build / Execute         output
  ┌──────────────┐   ┌──────────────────────────────┐   ┌──────────┐
  │  Document    │   │      Narrow the beam         │   │  Code    │
  │  (analysis)  │──>│      (execute)               │──>│  (impl)  │
  └──────────────┘   └──────────────────────────────┘   └──────────┘
```

Mixing analysis and action in a single prompt tends to produce **scattering** — the agent tries to reason and build simultaneously, often producing shallow analysis and unfocused implementation. Separating them is not overhead — in practice, it is one of the most effective ways to maintain coherence. Think first, then do. The documents produced by thinking become the input consumed by doing.

### The REPL: Iteration Within Phases

No phase is one-shot. Within any phase — whether analysis or action — the human (or the agent itself) reads output, evaluates it, corrects it, and re-runs. This is the REPL loop: Read the output, Execute a correction (edit the document, re-prompt, ask a clarifying question), Print the revised result, and Loop until coherence is sufficient.

The REPL is the mechanism by which each phase achieves *enough* coherence before producing a checkpoint document. Without it, phases would be fire-and-forget — a single pass with no verification. The REPL is why the Focus Model produces reliable results: each primitive application is iteratively refined, not blindly trusted.

Two forms of the REPL exist:

- **Human-in-the-loop REPL.** The human reads the agent's output, edits the document or provides corrective feedback, and the agent re-reads and adjusts. This is adaptive optics — real-time correction of observed distortion.
- **Agent-based REPL.** The agent runs tests, reads error output, self-corrects, and re-runs. This is automated aberration detection within a phase. The human reviews the final result rather than each intermediate step.

Both forms serve the same function: iterative convergence toward sufficient coherence before the checkpoint document is written. Coherence is sufficient when the human judges the artifact ready to serve as input to the next stage — or, for agent-based REPLs, when the relevant tests pass and the agent's output matches the acceptance criteria established in the prior checkpoint.

Quality Dimensions (§3) sharpen the REPL's evaluation function. Without dimensions, the REPL operates on gut feel: "this doesn't look right." With dimensions, each iteration targets specific deficiencies: "convention adherence is low — re-read the priming doc and regenerate using project patterns." Each REPL cycle should improve at least one low-scoring dimension. When all relevant dimensions score acceptably, the REPL terminates and the checkpoint document is written.

### Composition: From One-Shot to Full PDLC

The primitives compose. Task complexity determines how many you use and how you arrange them. The following spectrum illustrates valid assemblies from simplest to most comprehensive:

```
One-shot prompt:
  [1: system prompt + priming] → [3: action prompt]

Small in-flight fix:
  [1: system prompt + priming] → [2: analysis] → [5: REPL] → [4: plan doc]
  → [3: action] → [5: REPL]

Medium bug fix:
  [1: system prompt + priming] → [2: analysis] → [5: REPL] → [4: defect doc]
  → [2: analysis] → [5: REPL] → [4: plan doc]
  → (optional: new session)
  → [3: action] → [5: REPL] → repeat until resolved

Full feature (PDLC — Section 6):
  [1: system prompt + priming] → ([2: analysis] → [5: REPL] → [4: artifact]) × 7 stages
  → [3: action] → [5: REPL]
```

```text
  LESS STRUCTURE / SMALL TASKS                           MORE STRUCTURE / COMPLEX TASKS
  (Flashlight)                                           (Projector)
  <───────────────────────────────────────────────────────────────────────────────────>

  ┌─────────────────────────────────────────────────────────────────────────────────┐
  │                                                                                 │
  │  ONE-SHOT PROMPT          [1]──>[3]                                             │
  │  (2 primitives)                                                                 │
  │                                                                                 │
  │─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─│
  │                                                                                 │
  │  SMALL FIX                [1]──>[2]──>[5]──>[4]──>[3]──>[5]                     │
  │  (4 primitives)                                                                 │
  │                                                                                 │
  │─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─│
  │                                                                                 │
  │  MEDIUM BUG FIX           [1]──>[2]──>[5]──>[4]──>[2]──>[5]──>[4]──>[3]──>[5]   │
  │  (5 primitives, looped)                                                         │
  │                                                                                 │
  │─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─│
  │                                                                                 │
  │  FULL FEATURE PDLC        [1]──>[2+5+4]──>[x7 stages]──>[3+5]                  │
  │  (all 5 primitives x7)                                                          │
  │                                                                                 │
  └─────────────────────────────────────────────────────────────────────────────────┘
```

The Coherence Pipeline (Section 6) is what you get when you compose all five primitives into a full development cycle aligned with the product development lifecycle. It aligns naturally with the projector metaphor because the primitives *are* the optical elements. But you do not need the whole projector to shine a flashlight — and a flashlight is still applying focus.

### Worked Primitive Assemblies

The following compact examples demonstrate Focus Model usage without the full PDLC pipeline. Full narrative walkthroughs appear in Section 10.

#### Assembly 1: Small In-Flight Fix

A developer notices a small defect while working — not in an active agentic session. A handful of lines across a handful of files, clear pattern.

1. **Analysis prompt**: Developer describes the defect and points at the code. "Analyze this and write a fix plan." → Agent produces `fix-plan.md`.
2. **REPL**: Human reads the plan, makes corrections.
3. **Action prompt**: "Re-read the plan and implement it." → Agent implements the fix.
4. **REPL**: Human verifies the result.

**Primitive inventory**: System prompt (implicit, always loaded — including priming context), one analysis prompt, one action prompt, one checkpoint document, two REPL loops. The simplest non-trivial assembly — and still recognizably the Focus Model.

#### Assembly 2: Medium Bug Fix

A developer receives a bug ticket and enters an agentic session. All five primitives are active, but no seven-stage pipeline is invoked.

1. **Analysis prompt**: "Read the bug ticket and the relevant code. Analyze the defect and write your findings as a document. Ask me any clarifying questions." → Agent produces `defect-analysis.md`.
2. **REPL**: Human reads the analysis, validates reasoning, edits the document where the agent's understanding is wrong.
3. **Analysis prompt**: "Re-read the defect analysis. Derive an implementation plan from it. Ask me any questions before proceeding." → Agent produces `fix-plan.md`.
4. **REPL**: Human reads the plan, validates approach, corrects any missteps.
5. *(Optional)*: Human starts a new session if the plan is large — fresh context window, better repeatability. Loads `defect-analysis.md` and `fix-plan.md` into the new session. Priming context re-loads automatically.
6. **Action prompt**: "Read the bug ticket, the defect analysis, and the action plan. Execute the plan." → Agent implements the fix.
7. **REPL**: Human verifies results. If defects remain, cycle repeats from step 1 or step 3.

**Primitive inventory**: System prompt (always active, including priming), two analysis prompts, one action prompt, two checkpoint documents, three REPL loops. Zero PDLC stages. The Focus Model at work.

---

## 5. Context as Infrastructure

### The Problem: Context as Habit

Most teams share project context with AI by copy-pasting — manually dumping files, code samples, and conventions into the chat at the start of each session. This works once. It does not scale.

The failure modes are predictable:

- **Forgotten context**: The developer forgets to paste the ORM conventions, and the AI generates raw SQL.
- **Inconsistent context**: Different team members paste different snippets, and AI output varies.
- **Stale context**: A developer pastes last month's architecture overview, and the AI generates patterns for a framework version that has since been upgraded.
- **Context loss**: The session ends, and every piece of pasted context is gone. The next session starts from zero.

Copy-pasting is context as *habit* — dependent on individual memory and discipline, invisible to the team, unreviewable, unversioned. It is the equivalent of configuring a server by hand rather than using infrastructure-as-code. It works until it doesn't, and when it doesn't, you cannot diagnose why.

### The Solution: Context as Infrastructure

The alternative is to treat project context as **versioned infrastructure** — files stored in the repository, automatically loaded by the AI tool, reviewed via pull request, and maintained on a cadence alongside the codebase.

This is, in essence, **manual RAG** (Retrieval-Augmented Generation): filling the AI's context window with high-value, project-specific information before asking for code generation. But instead of an automated retrieval system searching a vector database, the practitioner curates the documents by hand and the tool loads them by convention.

The priming document is the onboarding packet for a new hire — but for the AI. It answers the questions a competent engineer would ask on their first day:

- "What's the tech stack, and which versions?"
- "Where do files go?"
- "What naming conventions do you follow?"
- "Show me an example of good code in this codebase."
- "What should I *not* do?"

#### Where Priming Documents Live

Most AI coding assistants support automatically loaded context files:

| Tool | Location | Loading behavior |
|------|----------|-----------------|
| Cursor | `.cursor/rules` | Auto-loaded every session |
| GitHub Copilot | `.github/copilot-instructions.md` | Auto-loaded every session |
| Claude Projects | Project Knowledge uploads | Persistent across conversations |
| Agentic tools (Factory, Cline, etc.) | `AGENTS.md`, `.factory/` files, agent instructions | Auto-loaded per configuration |

The specific location varies by tool. The principle is universal: **the priming document lives where the tool will automatically find it, in a path that is version-controlled and PR-reviewable.**

### Priming vs. Checkpoint Artifacts

The Focus Model now distinguishes two categories of persistent documents:

| Property | Priming document | Checkpoint artifact |
|----------|-----------------|-------------------|
| **Scope** | Project-wide (entire codebase) | Task-specific (one feature, one bug) |
| **Lifetime** | Persists across all sessions | Persists across sessions for one task |
| **Loading** | Automatic (tool convention) | Manual (practitioner loads relevant artifacts) |
| **Maintenance** | Reviewed quarterly or on major changes | Created and consumed during task lifecycle |
| **Content** | Architecture, stack, conventions, examples | Requirements, design decisions, implementation plans |
| **Knowledge hierarchy** | Priming layer (highest priority) | Conversation layer (medium priority) |
| **Optical analogy** | Film frame (always loaded, provides content) | Calibration marks (alignment points for recovery) |

Both are durable. Both are version-controlled. Both pass the coherence gate test. The difference is scope and loading mechanism: priming documents are always-on infrastructure; checkpoint artifacts are task-scoped working documents.

### Engineering Effective Priming Documents

An effective priming document is a **cheat sheet, not an encyclopedia**. Target under 50 lines of essential context. The attention budget (§2) means that volume dilutes signal — a 50-line priming document concentrating on the signals that differentiate your project from training-data defaults will outperform a 500-line brain dump.

The seven-section anatomy that has proven effective in practice:

1. **Architecture overview** — What kind of application? Major components? How do they interact?
2. **Tech stack and versions** — Runtime, framework, database, auth, testing, validation. Version numbers matter — APIs change between versions.
3. **Curated knowledge sources** — The 5-10 docs, blog posts, and internal references that shaped how the team thinks. Not a link dump — a curated list of *why we trust this source*.
4. **Project structure** — Where files live. File placement conventions.
5. **Naming conventions** — File naming, function naming, type naming, constant naming. Consistency over personal preference.
6. **Code examples** — 2-3 examples of "good code" from the codebase. Show, don't tell.
7. **Anti-patterns to avoid** — Patterns the team has explicitly rejected. "Do NOT use class-based services." "Do NOT store JWT in localStorage."

A complete template with examples appears in [Appendix D](#appendix-d-knowledge-priming-template).

### The "Too Much" Trap

The most common priming failure is overloading. If a priming document exceeds 3 pages, apply these questions:

- Does the AI need *all* of this to generate a service?
- Can detailed docs live elsewhere and just be referenced? ("See ADR-007 for the auth decision rationale.")
- Are edge cases included that rarely come up?

A stale priming document is worse than none — it teaches the AI outdated patterns with high-priority attention weight. A bloated priming document is nearly as bad — it dilutes the attention budget, reducing the influence of the signals that matter most.

### Maintaining Priming Documents

Treat priming documents as code, not docs:

- **Stored in the repository** — Version-controlled, visible, auditable.
- **Changes require PR review** — Like any code change, priming changes are reviewed by the team.
- **Owned by a tech lead** — Someone is accountable for quarterly review, aligned with dependency updates.
- **Reference, don't duplicate** — For auth decisions: "See ADR-007." For API contracts: "See OpenAPI spec at `/api/schema.yaml`." For deployment: "See ops runbook."

**Update triggers:**

| Trigger | Action |
|---------|--------|
| New framework version | Update stack section |
| New architectural pattern adopted | Add code example |
| AI repeatedly makes same mistake | Add anti-pattern |
| Major refactor changes structure | Review project structure section |
| Dependency upgrade with API changes | Update tech stack versions |

---

## 6. The Coherence Pipeline: Staged Development

The Coherence Pipeline is the **full assembly** of the five atomic focus operations (Section 4), arranged as a seven-stage product development lifecycle. It represents the most comprehensive composition — appropriate for features, epics, and complex multi-file changes. For smaller tasks, lighter assemblies of the same primitives suffice (see Section 4, "Composition: From One-Shot to Full PDLC").

Section 1 described why unstructured LLM interactions fail. The Coherence Pipeline is the structural remedy — a seven-stage workflow that applies the five primitives (Section 4) in a product development lifecycle sequence, with priming context (Section 5) providing the knowledge foundation throughout. Complex development tasks fail without it because:

1. **Insufficient context** — The model lacks information needed for a good answer
2. **Ambiguous intent** — The model guesses what you want (often incorrectly)
3. **No checkpoint recovery** — If context is lost, you start over
4. **No correction opportunity** — Errors compound through the interaction

### The REPL-PDLC Model

```ascii
Divergent Focus                       Convergent Focus
Goal → Details → Context → Gap   ||   Design → Plan → Implement
```

We propose structuring agentic development as a **staged coherence pipeline** aligned with the first half of the Product Development Lifecycle:

| Stage | Purpose | Artifact | Focus Operation |
| ----- | ------- | -------- | --------------- |
| 1. Goal/Requirements | Establish what "focused" means | Requirements doc | Collimate (align toward target) |
| 2. Starting Details | Anchor current state | Context brief | Ground (establish position) |
| 3. Domain Context | Load relevant knowledge | Domain primer | Expand (broaden coverage) |
| 4. Gap Analysis | Identify delta to target | Gap report | Differentiate (separate known/unknown) |
| 5. Solution Design | Map transformation path | Design doc | Converge (narrow to approach) |
| 6. Implementation Plan | Sequence the work | Plan/tasklist | Sequence (order operations) |
| 7. Implement | Execute | Code/artifacts | Realize (produce output) |

```text
                      DIVERGENT (explore)                                 CONVERGENT (execute)
          <─────────────────────────────────────>           <──────────────────────────────────────>

  ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌───────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
  │ 1. Goal /  │   │ 2. Starting│   │ 3. Domain  │   │ 4. Gap        │   │ 5. Solution│   │ 6. Implem- │   │ 7. Imple-  │
  │ Require-   │──>│   Details  │──>│  Context   │──>│  Analysis     │──>│   Design   │──>│ entation   │──>│   ment     │
  │ ments      │   │            │   │            │   │               │   │            │   │   Plan     │   │            │
  │ (Collimate)│   │ (Ground)   │   │ (Expand)   │   │(Differentiate)│   │ (Converge) │   │ (Sequence) │   │ (Realize)  │
  └─────┬──────┘   └─────┬──────┘   └─────┬──────┘   └──────┬────────┘   └─────┬──────┘   └─────┬──────┘   └─────┬──────┘
        |                |                |                 |                  |                |                |
        v                v                v                 v                  v                v                v
  ┌──────────┐     ┌──────────┐     ┌──────────┐       ┌──────────┐       ┌──────────┐     ┌──────────┐     ┌──────────┐
  │Requiremts│     │ Context  │     │  Domain  │       │   Gap    │       │  Design  │     │ Plan /   │     │ Code /   │
  │   doc    │     │  brief   │     │  primer  │       │  report  │       │   doc    │     │ tasklist │     │ artifacts│
  └──────────┘     └──────────┘     └──────────┘       └──────────┘       └──────────┘     └──────────┘     └──────────┘
       (artifacts)
```

**Note on Stage 3 and priming context**: Stage 3 (Domain Context) is where task-specific domain knowledge is loaded — code samples relevant to the current feature, related service behavior, database schema details. This is distinct from the priming document (Section 5), which provides project-wide baseline knowledge and is already loaded before Stage 1 begins. Think of priming as the film frame already in the projector; Stage 3 is choosing which scene to project.

In practice, a well-maintained priming document makes Stage 3 lighter — the agent already knows the stack, conventions, and anti-patterns. Stage 3 can focus on the specific code, schemas, and patterns relevant to the current task rather than re-teaching the agent about the project.

### Phase Characteristics

#### Stages 1-4: Divergent Focus (Exploration)

Early stages intentionally expand the coherence space. You're exploring possibilities, loading context, identifying gaps. The "lens" is widening the beam to capture more relevant information.

This is where **human bandwidth is highest**. Corrections here have maximum leverage — a misaligned requirement in Stage 1 propagates through all subsequent transformations.

#### Stages 5-7: Convergent Focus (Execution)

Later stages collapse toward implementation. The design narrows options, the plan sequences work, implementation produces artifacts. The "lens" is concentrating the beam to a sharp point.

Human corrections decrease as coherence locks in. By Stage 7, you're making micro-adjustments, not fundamental redirections.

### The Checkpoint Mechanism

```text
                ┌──────────────────┐
                │  Human edits     │ <─────────────────────────┐
                │  artifact_N      │                           │
                └────────┬─────────┘                           │
                         │                                     │
                         v                                     │
                ┌──────────────────┐                           │
                │  Agent reads     │                           │
                │  artifact_N      │                           │
                └────────┬─────────┘                           │
                         │                                     │
                         v                                     │
                ┌──────────────────┐                           │
                │  Stage N+1       │                           │
                │  executes        │                           │
                └────────┬─────────┘                           │
                         │                                     │
                         v                                     │
                ┌──────────────────┐                           │
                │  artifact_N+1    │                           │
                │  produced        │                           │
                └────────┬─────────┘                           │
                         │                                     │
                         v                                     │
                    ┌──────────┐                               │
                   / Coherence  \                              │
                  /    Gate?     \───── Fail ───────────────────┘
                  \              /
                   \            /
                    └────┬─────┘
                         │
                        Pass
                         │
                         v
                ┌──────────────────┐
                │  Proceed to      │
                │  Stage N+2       │
                └──────────────────┘
```

Each stage produces a **document artifact** that captures the coherence state:

```ascii
Stage N produces: artifact_N.md

Human reviews artifact_N.md
Human edits artifact_N.md (optional)
Agent re-reads artifact_N.md

Stage N+1 begins with: x₀' = system_prompt + priming_context + artifact_N.md
```

**Properties of artifacts:**

1. **Serialized coherence** — The document encodes "where we are" in the focus process
2. **Human-editable** — Corrections redirect focus (like adjusting a mirror)
3. **Context-recoverable** — If conversation resets, re-reading artifacts restores state (and priming context restores automatically)
4. **Format-flexible** — Usually markdown files, but format adapts to function. With appropriate tooling, agents can generate PDLC artifacts directly in standard project management tools like Atlassian Jira and GitHub.
5. **Assumption-explicit** — Each artifact lists the assumptions it encodes: what the agent believes to be true at this stage, what it inferred from context, and what it is uncertain about. This makes the agent's working model inspectable and challengeable during the REPL loop, rather than allowing wrong assumptions to surface as bugs during implementation. Example:

```text
## Assumptions
- Database is PostgreSQL 15 (from priming doc)
- Invoice table has a `created_at` column with UTC timestamps (from code review in Stage 2)
- Multi-tenant filtering uses `organization_id` (from priming doc)
- UNCERTAIN: Whether date filtering should include or exclude boundary dates (not specified in requirements)
```

Explicit assumptions connect directly to the Diffraction failure mode (§8): when assumptions are visible, they can be validated or challenged during the REPL loop. When assumptions are implicit, they silently fill gaps with training-data priors and surface as defects downstream.

**Decision traceability**: For complex tasks, key decisions should be tagged with identifiers in the artifact where they originate, and referenced in downstream artifacts where they are fulfilled or modified. This creates a traceable chain from requirement to implementation:

```text
=== requirements.md ===
- [REQ-AUTH-01] All database queries must filter by tenant_id
- [REQ-AUTH-02] JWT tokens stored in httpOnly cookies only

=== design.md ===
- Query builder includes mandatory tenant filter [traces REQ-AUTH-01]
- Auth middleware sets httpOnly cookie on login [traces REQ-AUTH-02]

=== implementation review ===
- Verified: all 4 new queries include tenant_id filter [fulfills REQ-AUTH-01]
- Verified: token storage uses httpOnly cookies [fulfills REQ-AUTH-02]
```

This practice is adapted from narrative callback indexing — tracking "seeds" planted in early artifacts and verifying their "payoff" in later stages (Herman, 2025) [12]. It enables a new review type: **trace review**, where a reviewer walks the traceability chain to verify that every requirement was honored and no decision was silently dropped during context transitions. Traceability is most valuable for high-risk tasks (security, compliance, multi-tenant isolation). For small fixes, it is optional overhead.

---

## 7. Context Window Recovery

Context windows are finite. Long conversations eventually exceed the limit, forcing truncation. This is where artifacts and priming infrastructure become critical — and where most practitioners make their costliest mistake.

### The Problem

**Without artifacts or priming:**

```text
Conversation truncated at turn 50
Turns 1-20 lost (including requirements, context, conventions, early decisions)
Model now operating without foundational context
Falls back to training data defaults
Coherence collapses
```

**With artifacts and priming infrastructure:**

```text
Conversation truncated at turn 50
Start new conversation
Priming context auto-loads (stack, conventions, anti-patterns — restored automatically)
Agent reads: requirements.md, context.md, design.md, plan.md
Coherence restored from checkpoints + infrastructure
Continue from Stage 6
```

The priming document provides automatic recovery of project-wide knowledge — it loads without any manual intervention. The checkpoint artifacts provide manual recovery of task-specific decisions. Together, they make context window recovery a routine procedure rather than a crisis.

The artifacts act as **optical bench alignment points** — calibrated references that let you resume the focus process without replaying every prior transformation. The priming document acts as the **permanent film frame** — always loaded, always providing the project-specific content the projector needs.

```text
  WITHOUT Artifacts/Priming                     WITH Artifacts + Priming Infrastructure
  ============================                  =========================================

  ┌──────────────────┐                          ┌──────────────────┐
  │ Turn 1-20        │                          │ Turn 1-50        │
  │ Requirements,    │                          │ Full             │
  │ context, early   │                          │ conversation     │
  │ decisions,       │                          └────────┬─────────┘
  │ conventions      │                                   │
  └────────┬─────────┘                                truncated
           │                                             │
        truncated                                        v
           │                                    ┌──────────────────┐
           v                                    │ Turn 1-20 lost   │
  ┌──────────────────┐                          │   but...         │
  │    XX LOST XX    │                          └────────┬─────────┘
  └──────────────────┘                                   │
                                                         v
  ┌──────────────────┐                          ┌──────────────────┐
  │ Turn 21-50       │                          │ Priming doc      │
  │ Remaining        │                          │ AUTO-LOADS       │
  │ context          │                          │ (conventions,    │
  └────────┬─────────┘                          │  stack, anti-    │
           │                                    │  patterns)       │
           v                                    └────────┬─────────┘
  ┌──────────────────┐                                   │
  │ Agent continues  │                                   v
  │ WITHOUT          │                          ┌──────────────────┐
  │ foundation       │                          │ Checkpoint       │
  │ (raw SQL,        │                          │ artifacts        │
  │  wrong framework,│                          │ manually loaded  │
  │  no conventions) │                          │ (requirements,   │
  └────────┬─────────┘                          │  design, plan)   │
           │                                    └────────┬─────────┘
           v                                             │
  ┌──────────────────┐                                   v
  │ !! Coherence     │                          ┌──────────────────┐
  │    collapses     │                          │  OK  Coherence   │
  └──────────────────┘                          │      restored    │
                                                └──────────────────┘
```

*Figure: Context window recovery — without vs. with artifact checkpoints and priming infrastructure.*

### The Fresh Session Doctrine

**Context Window Recovery is not summarization — it is session replacement.** When context is exhausted, the recommended practice is to start a new session rather than asking the model to "summarize the conversation so far" and continuing. Summarization is lossy in ways that specifically destroy the Focus Model's structural properties: guardrails encoded in system prompts are flattened into prose, the ordering of focus operations is collapsed, and the early semantic alignment that shaped the agent's "reflector" and "condenser" is corrupted. Truncation is equally destructive — it silently drops the earliest turns, which are precisely where foundational directives and requirements live.

Both failure modes produce a degraded coherence state that *appears* functional but drifts in subtle, hard-to-diagnose ways. The agent continues generating plausible output, but that output is no longer anchored to the original requirements or constrained by the original guardrails. This is the most insidious form of focus loss: the image looks sharp but is projected from the wrong film frame.

Priming infrastructure mitigates the worst of this damage: even if a developer *does* summarize instead of restarting, the priming document continues to enforce project conventions at the highest priority layer. But priming cannot recover task-specific decisions — those require checkpoint artifacts.

### Conversations as Cattle, Not Pets

The Focus Model inverts the typical relationship between conversations and artifacts. In conventional usage, the conversation is the "work" and artifacts are optional byproducts. In the Focus Model, **artifacts and priming documents are the durable state; conversations are disposable execution environments**.

A conversation is a transient compute substrate — valuable while active, discardable when exhausted. The PDLC artifacts it produces carry task-specific coherence state forward. The priming documents carry project-wide knowledge forward. This means there is no reason to preserve a long conversation for its own sake. When it fills, discard it and start fresh. Everything worth preserving is already serialized — task state in artifacts, project knowledge in priming docs.

This is analogous to cloud infrastructure philosophy: treat servers as cattle (replaceable, stateless), not pets (precious, hand-configured). In infrastructure, "cattle" are identical, replaceable instances; "pets" are hand-configured, irreplaceable servers. Treat conversations the same way. Your artifacts and priming docs are the persistent volume; the conversation is the ephemeral container.

### Structural Compression

A natural concern: if loading artifacts restores the coherence state, doesn't the recovered window just fill up again? No. Each PDLC artifact is a *compacted refinement*, not a transcript replay. A 50-turn conversation that produced `requirements.md` might consume 20,000 tokens as dialogue history. The artifact itself carries the distilled coherence state in perhaps 2,000 tokens. Across a full pipeline, five artifacts totaling 8,000-12,000 tokens can encode coherence that took 100,000+ tokens of conversation to develop. (These figures are order-of-magnitude estimates based on the authors' experience with the pipeline described in Section 6. Actual compression ratios depend on task complexity, artifact granularity, and conversation verbosity.) This compression is structural — a side effect of staged refinement — not algorithmic. No summarization model is involved.

The priming document adds a fixed overhead — typically under 2,000 tokens for a well-curated document — that is amortized across the entire session. This is a negligible cost for the coherence floor it establishes.

### Recovery Protocol

When context is exhausted, follow this procedure:

1. **Stop.** The recommended practice is to avoid continuing in the current session. Avoid summarizing or truncating.
2. **Open a new session.** System prompts, agent instruction files, and priming documents re-inject automatically, restoring the **infrastructure tier** of the Focus Context Stack.
3. **Load PDLC artifacts in order.** Feed the agent: requirements → context → gap analysis → design → plan, in sequence. Order matters — each artifact assumes the prior ones as context, mirroring the original focus pipeline. This restores the **task state tier** of the Focus Context Stack.
4. **Verify coherence.** Ask the agent to summarize its understanding of the current state. Compare against your own understanding. Correct any misalignment before proceeding.
5. **Continue from the last completed stage.** The agent is now operating with a restored Focus Context Stack — the same coherence state as before the context loss, minus the conversational noise.

Note that Step 2 is where priming infrastructure pays its largest dividend: project-wide knowledge is restored *automatically*, without the practitioner needing to remember which conventions to re-inject. Only task-specific artifacts (Step 3) require manual loading.

Models with larger context windows (e.g., Claude Opus 4.6 with 200K tokens) will defer recovery events, but the protocol remains identical regardless of window size. A larger window is not an excuse to skip artifact creation or priming — you are merely deferring the inevitable, and when it arrives, you will be grateful for checkpoints and infrastructure.

---

## 8. Diagnosis and Correction: When Focus Fails

Every optical system has aberrations — imperfections that distort the final image. LLM interactions have analogous failure modes. Naming them — and pairing each with its correction — helps diagnose and fix problems quickly.

### Failure Mode Taxonomy

| Optical Phenomenon | LLM Failure Mode | Description | Symptom |
| ------------------ | ---------------- | ----------- | ------- |
| **Aberration** | Hallucination | Output distorted from true signal | Confident but factually wrong statements |
| **Absorption** | Lost-in-the-middle | Information present but not attended | Model ignores context from middle of long inputs |
| **Diffraction** | Unstated assumptions | Coherence bends around gaps | Model fills gaps with implicit (often wrong) assumptions |
| **Scattering** | Topic drift | Coherence disperses across directions | Response wanders away from the question |
| **Chromatic aberration** | Conflation | Distinct concepts blurred together | Two similar requirements merged incorrectly |
| **Vignetting** | Context truncation | Edges of context receive less influence | Early tokens in long context are effectively ignored |
| **Flare** | Overfitting to examples | Spurious patterns from bright sources | Model over-applies patterns from few-shot examples |
| **Opacity** | REPL bypass | Verification loop skipped or stalled | Errors compound silently through subsequent stages |

### Diagnosing Failures

#### Aberration (Hallucination)

- *Symptom*: Model states facts confidently that are wrong
- *Cause*: Insufficient grounding in source material; model extrapolates beyond knowledge
- *Correction*: Provide authoritative sources; ask model to cite evidence; reduce temperature

#### Absorption (Lost-in-the-middle)

- *Symptom*: Model ignores information you provided
- *Cause*: Attention patterns favor beginning/end of context; middle content "absorbed"
- *Correction*: Move critical information to beginning or end; repeat key points; use structured headers

#### Diffraction (Unstated assumptions)

- *Symptom*: Model proceeds confidently based on assumptions you didn't provide
- *Cause*: Gaps in context filled with training distribution priors
- *Correction*: Explicitly state assumptions; ask model to list its assumptions before proceeding. A well-maintained priming document preemptively fills the most common gaps (stack, conventions, anti-patterns), reducing diffraction at the source.

#### Scattering (Topic drift)

- *Symptom*: Response starts relevant but wanders off-topic. On the Coherence Gradient (§3), scattering typically manifests as a drop from *Aligned* to *Drifting* — the output remains plausible but diverges from the target.
- *Cause*: Weak focus; multiple possible directions; model follows tangent
- *Correction*: Constrain scope explicitly; use structured output format; interrupt and redirect. The goal is to restore coherence from *Drifting* back to *Aligned* or *Locked*.

#### Chromatic Aberration (Conflation)

- *Symptom*: Model treats two distinct things as one
- *Cause*: Similar concepts not clearly differentiated in context
- *Correction*: Explicitly distinguish concepts; use different terminology; separate into different sections

#### Vignetting (Context truncation)

- *Symptom*: Model "forgets" early context in long conversations
- *Cause*: Context window limits; early tokens have diminished influence
- *Correction*: Use artifact checkpoints; summarize and re-inject key context; start fresh with artifacts. Priming documents are immune to vignetting — they are re-injected at session start and occupy the highest-priority attention layer.

#### Flare (Overfitting to examples)

- *Symptom*: Model over-applies a pattern from examples in context
- *Cause*: Few-shot examples exert disproportionate attention weight
- *Correction*: Balance examples with explicit constraints; include counter-examples; add anti-patterns to priming document

#### Opacity (REPL bypass)

- *Symptom*: Errors from early stages surface only during implementation or testing, long after the defective artifact was produced
- *Cause*: Human skipped review of an intermediate artifact, or agent self-correction looped without converging
- *Correction*: Treat each checkpoint document as a gate — no stage proceeds until the prior artifact has been read and validated. For agent-based REPLs, set a maximum iteration count and escalate to human review if the loop does not converge

### Correction Mechanisms

The Focus Model provides correction mechanisms analogous to optical compensation for aberrations.

#### Correction Taxonomy

| Optical Mechanism | Agentic Equivalent | Function | When Applied |
|-------------------|-------------------|----------|------------- |
| **Adaptive optics** | Human edits mid-conversation | Real-time correction responding to observed distortion | During any stage |
| **Fixed corrective lens** | Agent instruction files / system prompts / priming docs | Permanent bias correction for known distortions | Always active |
| **Optical bench alignment** | Artifact checkpoints | Calibration points verifying coherence | Between stages |
| **Aperture stop** | Guardrails / constraints | Limits what information can pass | Always active |
| **Collimator** | Requirements document | Aligns divergent possibilities into parallel direction | Stage 1 |
| **Beam expander** | Domain context injection | Widens coverage to capture more of target | Stage 3 |
| **Spatial filter** | Scope constraints | Removes noise and artifacts from signal | Any stage |
| **Reference beam** | Few-shot examples / code examples in priming | Provides interference pattern for coherent reconstruction | Any stage |

#### Human Edits as Adaptive Optics

```text
  ┌────────────────┐     ┌─────────────────┐       ┌────────────────┐
  │ Agent produces │────>│ Human detects   │─ No ─>│   Proceed      │
  │ artifact       │     │ aberration?     │       └────────────────┘
  └────────────────┘     └────────┬────────┘
         ^                        │
         │                   Yes (distortion
         │                     found)
         │                        │
         │                        v
         │               ┌─────────────────┐
         │               │ Human edits     │
         │               │ artifact        │
         │               │ (deformable     │
         │               │  mirror)        │
         │               └────────┬────────┘
         │                        │
         │                        v
         │               ┌─────────────────┐
         │               │ Agent re-reads  │
         │               │ corrected       │
         │               │ artifact        │
         │               └────────┬────────┘
         │                        │
         │                        v
         │               ┌─────────────────┐
         └───────────────│ Agent produces  │
                         │ revised output  │
                         └─────────────────┘
```

When you edit an artifact, you're applying real-time correction:

```text
Agent produces: design.md
Human reads: "This design assumes PostgreSQL, but we use MySQL"
Human edits: Changes database references to MySQL
Agent re-reads: design.md (now with MySQL)
Coherence redirected
```

This is like adaptive optics in telescopes — sensors detect atmospheric distortion, and deformable mirrors adjust in real-time to correct it.

**Key principle**: Human edits are **mirrors**, not forks. They redirect the coherence beam, not split it into parallel paths. (Though sub-agents can act as beam splitters — see below.)

**Note on priming**: If the agent repeatedly makes the same mistake across sessions (e.g., always assumes PostgreSQL when you use MySQL), the correction should be promoted from an artifact edit to a priming document entry. One-time corrections belong in artifacts; recurring corrections belong in infrastructure.

#### System Prompts and Priming as Fixed Corrective Lenses

Agent instruction files, system prompts, and priming documents apply permanent corrections:

```text
System prompt: "Always follow the project's naming conventions"
Priming doc:   "Database: MySQL 8.x with Sequelize ORM (not PostgreSQL, not raw SQL)"
```

The system prompt corrects a behavioral tendency (inconsistent naming). The priming document corrects a knowledge gap (wrong database assumption). Both operate as fixed corrective lenses — permanent corrections for known distortions, applied without requiring per-interaction adjustment. Like eyeglasses correct vision defects, fixed corrective lenses correct the predictable gap between training-data defaults and project reality.

**Architecture**: Guardrails live in system prompts, not artifacts. Project knowledge lives in priming documents, not conversation. Artifacts carry task-specific coherence state. On context recovery, system prompts and priming docs re-inject automatically; artifacts require manual loading.

#### Sub-Agents as Beam Splitters

```text
                         ┌───────────────────────┐
                         │    Parent Agent       │
                         │  (single coherence    │
                         │       beam)           │
                         └──────────┬────────────┘
                                    │
                       ┌────────────┼────────────┐
                       │ split      │ split      │ split
                       v            v            v
              ┌──────────────┐ ┌──────────┐ ┌──────────────┐
              │ Sub-Agent A  │ │Sub-Agent │ │ Sub-Agent C  │
              │ Database     │ │   B      │ │ Frontend     │
              │ schema       │ │ API      │ │ components   │
              │              │ │endpoints │ │              │
              └──────┬───────┘ └────┬─────┘ └──────┬───────┘
                     │              │              │
                     v              v              v
              ┌──────────────┐ ┌──────────┐ ┌──────────────┐
              │ schema.md    │ │ api.md   │ │components.md │
              └──────┬───────┘ └─────┬────┘ └──────┬───────┘
                     │               │             │
                     └─────────────┬─┴─────────────┘
                                   │
                                   v
                         ┌───────────────────────┐
                         │    Parent Agent       │
                         │  (Reduce / Synthesize)│
                         └──────────┬────────────┘
                                    │
                                    v
                         ┌──────────────────────┐
                         │  Unified coherence   │
                         │       state          │
                         └──────────────────────┘
```

Complex tasks may benefit from parallel focus paths:

```text
Parent agent: "Implement user authentication"
  ├── Sub-agent A: "Design database schema" → schema.md
  ├── Sub-agent B: "Design API endpoints" → api.md
  └── Sub-agent C: "Design frontend components" → components.md
Parent agent: reads schema.md, api.md, components.md → synthesizes
```

This is a **map-reduce** pattern:

- **Map**: Split coherence into parallel specialized paths
- **Reduce**: Parent reads all artifacts, synthesizes into unified coherence

The "reduce" step is itself a focus transformation — the parent applies focus to merge parallel coherence states.

**Sub-agents and the Focus Context Stack**: Each sub-agent receives its own Focus Context Stack — at minimum the infrastructure tier (priming doc + system prompt), plus whatever task-specific artifacts are relevant to its sub-task. Sub-agents do not inherit the parent's conversation context (the ephemeral tier) — they start fresh. The infrastructure tier ensures they start at the same coherence floor as the parent, even without conversation history.

---

## 9. Anti-Patterns: Common Mistakes

Section 8 described what failure modes look like and how to correct them once observed. This section describes the behavioral patterns that *produce* those failures — the mistakes that allow aberrations into the optical system in the first place. Where Section 8 is diagnostic ("the image is blurry — here is the aberration type and its correction"), Section 9 is preventive ("here is the alignment error that introduced the aberration").

The anti-patterns below apply when a Focus Model primitive or pipeline stage *should* have been used but was skipped or misapplied. They are not a checklist requiring every stage on every task. For lighter assemblies (see Section 4, "Composition: From One-Shot to Full PDLC"), fewer primitives are expected — and that is correct usage, not an anti-pattern. The question is: *did you apply enough focus for the task's complexity and risk?*

### Anti-Pattern 1: Skipping the Collimator

**Mistake**: Jumping to implementation without establishing requirements.

```text
User: "Write me a user authentication system"
Agent: [Produces 500 lines of code with JWT, OAuth, sessions, password hashing...]
User: "No, I just needed a simple username/password check"
```

**Optical analogy**: Light never collimated — enters optical system divergent, produces blurry, scattered image.

**Correction**: Teams that begin with Stage 1 (requirements) report fewer correction cycles downstream. Effective requirements prompts include: "What specifically do you need? What's in scope? What's explicitly out of scope?"

### Anti-Pattern 2: No Checkpoints

**Mistake**: Long conversation with no artifacts, then context truncates.

```text
Turn 1-50: Detailed requirements discussion, design decisions, implementation choices
Turn 51: Context window exceeded, turns 1-30 truncated
Turn 52: Agent contradicts earlier decisions (which it can no longer see)
```

**Optical analogy**: Optical bench with no alignment markers — when bumped, impossible to restore configuration.

**Correction**: Creating artifacts at each stage — even brief summaries — preserves coherence for recovery.

### Anti-Pattern 3: Insufficient Domain Context

**Mistake**: Assuming the model knows your codebase, conventions, or constraints.

```text
User: "Add error handling to the payment service"
Agent: [Produces generic try/catch patterns that don't match codebase conventions]
User: "We use our custom ErrorBoundary class"
Agent: [Still doesn't know what ErrorBoundary looks like]
```

**Optical analogy**: Projecting without the film frame — light focused but no content to project.

**Correction**: Including relevant code samples, conventions, and constraints in Stage 3 (domain context) reduces the gap between the model's assumptions and the codebase's reality. Better yet: encode recurring domain context in a priming document (Section 5) so it is always available without manual loading. The model only knows what is in context.

### Anti-Pattern 4: Ignoring Feedback Density Curve

**Mistake**: Minimal engagement in early stages, heavy correction in late stages.

```text
Stage 1: User accepts requirements doc without review
Stage 2: User accepts context brief without review
Stage 3: User accepts domain primer without review
Stage 7: "Wait, this is all wrong! You misunderstood the requirements!"
```

**Optical analogy**: Allowing misalignment through the entire optical train, then trying to correct at the final lens.

**Correction**: Front-loading human attention yields the highest return. Corrections in Stage 1 have maximum leverage; by Stage 7, corrections tend to be damage control rather than steering.

### Anti-Pattern 5: Treating Sub-Agents as Inherited Context

**Mistake**: Assuming sub-agents share the parent's context.

```text
Parent agent: [Has read requirements.md, design.md, extensive discussion]
Parent: Spawn sub-agent for "database schema"
Sub-agent: [Starts fresh with no context]
Sub-agent: [Produces schema inconsistent with design.md]
```

**Optical analogy**: Splitting a beam but forgetting to align the daughter beams with the original.

**Correction**: Passing relevant artifacts and the priming document explicitly to sub-agents avoids this failure. Each sub-agent reads its own context — there is no inheritance. Priming infrastructure helps: if sub-agents auto-load the priming document, they at least start with project-wide knowledge even when task-specific context is missing.

### Anti-Pattern 6: Over-Constraining Early

**Mistake**: Applying narrow constraints before exploration.

```text
User: "Design a caching system. It must use Redis, TTL of 5 minutes, LRU eviction."
Agent: [Produces exactly what was specified]
User: [Later realizes memcached would be better, TTL needs to vary, LFU is more appropriate]
```

**Optical analogy**: Aggressive aperture stop before the beam expander — blocks potentially useful light.

**Correction**: Stages 1-4 benefit from exploration before constraining. Divergent focus identifies options; convergent stages apply constraints.

### Anti-Pattern 7: No Guardrails

**Mistake**: Relying on conversation history for behavioral constraints.

```text
Turn 5: User says "Use TypeScript, not JavaScript"
Turn 45: Context truncated, turn 5 lost
Turn 46: Agent produces JavaScript code
```

**Optical analogy**: Relying on ambient conditions instead of fixed corrective lenses.

**Correction**: Permanent constraints belong in system prompts or agent instruction files, where they are re-injected on every context recovery. Project knowledge (stack, conventions) belongs in priming documents for the same reason. Anything that must survive context loss should live in infrastructure, not conversation.

### Anti-Pattern 8: Ignoring Response Signals

**Mistake**: Not monitoring agent output for signs of context gaps.

```text
Agent: Here's the database query:
       query = f"SELECT * FROM invoices WHERE user_id = '{user_id}'"

[No intervention — SQL injection vulnerability ships to production]
```

**Optical analogy**: Ignoring sensor readings in adaptive optics — distortion accumulates uncorrected.

**Correction**: Monitoring agent output for critical signals (SQL string concatenation, missing access control filters, bare exception handlers) catches aberrations early. Proactive correction — catching the symptom as it emerges rather than after the code is committed — reduces downstream rework. System prompts, agent instruction files, and priming documents can encode known signal patterns as permanent guardrails. Future tooling may automate this scanning (see Response Chain Inference in §11, Future Directions).

### Anti-Pattern 9: Summarizing Instead of Restarting

**Mistake**: Context window fills, user asks the model to "summarize the conversation so far" and continues in the same session.

```text
Turn 51: Context window exceeded
Turn 52: User says "Summarize everything so far so we can continue"
Turn 53: Agent produces a 500-token summary. Guardrails flattened to prose.
         Requirement nuances lost. Design rationale collapsed.
         Session continues with degraded coherence state.
Turn 60: Agent violates a coding convention from Turn 3 (no longer in context).
         Output looks correct but has drifted from original constraints.
```

**Optical analogy**: Replacing the entire optical train — reflector, condenser, film frame, projection lens, aperture — with a single dirty lens.

**Correction**: Start a fresh session. Re-inject system prompts (they load automatically). Priming documents load automatically. Read PDLC artifacts in pipeline order. Verify coherence before continuing. Conversations are cattle, not pets — the artifacts and priming docs carry the state, not the chat history. See Section 7 for the full recovery protocol.

### Anti-Pattern 10: The Encyclopedia Trap

**Mistake**: Overloading the priming document with exhaustive documentation.

```text
Priming document: 2,000 lines
Covers every microservice, every API endpoint, every database table,
every naming convention variant, every historical architecture decision...

Result: AI generates code that is vaguely correct everywhere
        but precisely correct nowhere. Key signals (stack version,
        primary conventions, critical anti-patterns) drowned out.
```

**Optical analogy**: Flooding the film gate with overlapping transparencies — the projection becomes a muddy blur of everything rather than a sharp image of anything.

**Correction**: A priming document is a cheat sheet, not documentation. Target under 50 lines. Include only the signals that differentiate your project from training-data defaults. Reference detailed docs ("See ADR-007") rather than inlining them. The attention budget (§2) is finite — curation is more valuable than coverage.

### Anti-Pattern 11: Stale Priming

**Mistake**: Priming document written six months ago, never updated.

```text
Priming doc says: "Framework: Express.js 4.x"
Project migrated to: Fastify 4.x three months ago

AI generates Express.js code with high confidence
(priming context is highest-priority layer!)
```

**Optical analogy**: A film frame from an old movie loaded into the projector — the optics are perfect, the focus is sharp, and the image is entirely wrong.

**Correction**: A stale priming document is *worse* than no priming document — it teaches wrong patterns with the highest attention priority. Treat priming documents as code: store in repo, require PR review for changes, assign ownership for quarterly review (see Section 5, "Maintaining Priming Documents"). Add priming review to the checklist for framework upgrades and major refactors.

### Anti-Pattern 12: Generic Priming

**Mistake**: Priming document too vague to shift attention from training-data defaults.

```text
Priming doc says: "Use modern best practices and clean code principles.
Follow industry-standard patterns. Write testable, maintainable code."

Result: This tells the AI nothing. It was already going to do
        the generic version of all of these things. No attention
        weight shifted. Training-data defaults unchanged.
```

**Optical analogy**: A film frame that is blank except for the word "PICTURE" — technically present, functionally absent.

**Correction**: Be specific. Not "modern best practices" but "Fastify 4.x, not Express." Not "clean code" but "functional services, not class-based." Not "testable code" but "Vitest + Testing Library, not Jest." Specificity is what shifts the attention budget away from generic defaults toward project-specific patterns.

---

## 10. Worked Examples

### Example 1: Small In-Flight Fix (Minimal Primitive Assembly)

**Task**: Developer notices that a log message in the API gateway service is printing a user identifier in plain text instead of using the sanitized logger.

```text
=== Primitive 1 (always active): System prompt + priming ===

Agent instruction files loaded. Security guardrails active.
Priming document loaded: logging conventions, sanitized logger utility
location, and security anti-patterns.

=== Analysis prompt ===

User: In the API gateway's request handler at line 47,
there's a logger.info(f"Processing request for user {user_id}").
This should use our sanitized logging pattern. Analyze this and write
a fix plan.

Agent: The issue is straightforward. Line 47 uses an f-string that
embeds user_id directly in the log message. Per the project's
logging security conventions [loaded from priming doc], user
identifiers should be passed as structured fields to the sanitized
logger, not interpolated into message strings.

Fix plan:
1. Replace logger.info(f"Processing request for user {user_id}")
   with logger.info("Processing request for user",
   extra={"user_id": sanitize_id(user_id)})
2. Verify sanitize_id is imported from the logging security utility
3. Check for similar patterns in the same file

[fix-plan.md created]

=== REPL: Human reviews ===

User reads the plan. Correct. No edits needed. "Go."

=== Action prompt ===

User: Re-read the plan and implement it.

Agent: [Changes line 47, adds import, finds and fixes two more
instances on lines 82 and 134 in the same file]

=== REPL: Human verifies ===

User reviews diff. Three changes, all following the same pattern.
Correct. Done.
```

**Diagnosis**:

- Three active primitives (plus implicit system prompt with priming): one analysis prompt, one action prompt, one checkpoint document, two REPL loops
- The simplest non-trivial assembly — and still recognizably the Focus Model
- The agent knew the sanitized logger pattern *without being told* — priming document provided project-specific logging conventions
- Total interaction: four turns. No pipeline overhead. Focus applied, coherence maintained, security pattern enforced

### Example 2: Medium Bug Fix (Compact Primitive Assembly)

**Task**: Fix a race condition in the user provisioning workflow reported in a bug ticket.

```text
=== Primitive 1 (always active): System prompt + priming ===

Agent instruction files loaded. Guardrails, conventions, and behavioral
constraints are in effect. Priming document loaded: async patterns,
shared utility locations, testing conventions.

=== Analysis prompt ===

User: Here's the bug ticket and the relevant code in
the provisioning service's workflow module. Read both,
analyze the defect, and write your findings as a document. Ask me
any clarifying questions.

Agent: I've analyzed the race condition. The issue is that
create_database and seed_default_roles execute concurrently
via asyncio.gather, but seed_default_roles assumes the database
already exists. When create_database is slow (>2s),
seed_default_roles fails with a ConnectionRefusedError.

Questions:
1. Should these be sequential, or should seed_default_roles
   retry with backoff?
2. Is there a health-check endpoint for the database?
   (I see from the priming doc that a health-check utility
   exists in the shared utilities module — should I use it?)

[defect-analysis.md created]

=== REPL: Human reviews ===

User reads defect-analysis.md. The analysis correctly identifies
the race condition but misses that the same pattern exists in
create_search_index. User edits the document to add
the second instance.

=== Analysis prompt ===

User: Re-read the defect analysis (I've edited it). Derive an
implementation plan. Ask me any questions before proceeding.

Agent: Based on the updated analysis, here's the plan:
1. Replace asyncio.gather with sequential execution for
   dependent operations (database, then roles; search index, then config)
2. Keep independent operations parallel (database setup || search setup)
3. Add health-check wait using existing shared utility before
   dependent steps
4. Add regression tests for both race conditions (using Vitest
   per project conventions)

[fix-plan.md created]

=== REPL: Human reviews ===

User reads fix-plan.md. Approves.

=== New session (optional — user judges plan is large enough) ===

User starts a fresh session. Agent instruction files and priming doc
re-load automatically. Feeds defect-analysis.md and fix-plan.md to
the new session.

=== Action prompt ===

User: Read the bug ticket, the defect analysis, and the action plan.
Execute the plan.

Agent: [Implements the fix: restructures asyncio.gather, adds
health-check waits using existing utility, adds two regression
tests]

=== REPL: Human verifies ===

User runs tests, reviews diff. All tests pass. Done.
```

**Diagnosis**:

- All five primitives active: system prompt with priming, two analysis prompts, one action prompt, two checkpoint documents (`defect-analysis.md`, `fix-plan.md`), three REPL loops
- Zero PDLC stages invoked — no requirements doc, no gap analysis, no solution design phase
- The agent found the shared health-check utility *from the priming document* — without priming, it would have proposed creating a new one
- The agent used the correct test framework (Vitest) *from the priming document* — without priming, it would have defaulted to Jest
- One human correction (missed second race condition) — caught by REPL loop
- **Coherence trajectory** (§3, Coherence Gradient): Started at *Aligned* (priming provided correct baseline). The missed race condition briefly dropped to *Drifting*. After the human edit, coherence moved to *Locked* through implementation.

### Example 3: Good Focus (Full Pipeline Demonstration)

**Task**: Add a date filter to the invoice query endpoint.

*(This walkthrough highlights Stages 1, 3, 5, and 7 for brevity. In practice, Stages 2 (starting details), 4 (gap analysis), and 6 (implementation plan) occur as part of the conversational flow between the stages shown.)*

```text
=== Priming context (auto-loaded) ===

The agent begins with project knowledge already loaded:
- Framework: Fastify 4.x with async route handlers
- ORM: Prisma 5.x (not raw SQL, not Sequelize)
- Auth: JWT with httpOnly cookies
- Multi-tenant: All queries filtered by organization_id
- Testing: Vitest + Testing Library
- Naming: kebab-case files, camelCase functions, PascalCase types
- Anti-patterns: No raw SQL, no localStorage JWT, no class-based services

=== Stage 1: Requirements ===

User: I need to add a date filter to the invoice query endpoint. Before
implementing, let's clarify requirements.

Agent: I'll help you add a date filter. Let me confirm the requirements:

**Questions:**
1. Filter by invoice creation date, due date, or payment date?
2. Support date ranges (start AND end) or single date comparisons?
3. Should missing dates return all invoices or empty results?
4. Any timezone considerations?

User:
1. Creation date
2. Date ranges, both optional
3. Missing dates = all invoices (no filter applied)
4. Store as UTC, accept local time in API

Agent: **Requirements artifact:**
- [REQ-DATE-01] Filter by creation date (createdAt)
- [REQ-DATE-02] Both start and end optional; missing = no filter
- [REQ-DATE-03] Store UTC, accept local time in API
[requirements-date-filter.md created]

=== Stage 3: Domain Context ===

Agent: I already know from project conventions that we use Prisma 5.x
and filter by organization_id for multi-tenancy. I need the specific
code for this task. Please share:
1. Current invoice query endpoint code
2. Your Prisma model for Invoice
3. Any existing date handling utilities

User: [Provides code samples]

Agent: **Domain context captured:**
- Async Fastify route with Prisma query builder
- Invoice model with createdAt (DateTime, UTC)
- Using date-fns for UTC conversion
- Access control via organizationId on all queries
[context-invoice-service.md created]

=== Stage 5: Solution Design ===

Agent: Based on requirements and context, here's my design:

**Approach:**
- Add optional `startDate` and `endDate` query params (ISO 8601)
- Convert to UTC using existing date-fns utilities
- Add to existing Prisma query builder pattern
- Maintain organizationId filter (critical for access control)

**Changes:**
1. `routes/invoice.ts`: Add query params with Zod validation
2. `lib/services/invoice-service.ts`: Add date filters to query builder
3. `tests/invoice-service.test.ts`: Add date filter test cases

[design-date-filter.md created]

User: Looks good. Proceed.

=== Stage 7: Implement ===

Agent: [Produces implementation matching design, with access control,
proper timezone handling, Prisma ORM patterns, Zod validation,
Vitest tests — all matching project conventions from priming doc.
Traces: REQ-DATE-01 through REQ-DATE-03 fulfilled.]
```

**Analysis**:

- Collimator applied (requirements clarified before implementation)
- Priming context loaded automatically (agent already knew Fastify, Prisma, Zod, Vitest, multi-tenancy, naming conventions)
- Domain context loading was lighter than it would be without priming — agent only needed task-specific code, not project fundamentals
- Artifacts created (recoverable if context lost)
- Single implementation pass (zero correction cycles)
- Focus maintained throughout (coherence high at each stage)
- **Contrast with Section 1 example**: The same task without priming produced raw SQL, missed access control, and required multiple correction cycles. With priming and the pipeline, zero corrections needed.

### Example 4: Context Recovery

**Scenario**: Conversation exceeds context window during Stage 6.

```text
[Previous conversation truncated]

User: Let's continue. The context was truncated.

Agent: Starting fresh session.

Priming context auto-loaded: ✓
  (stack, conventions, anti-patterns — no manual action needed)

Reading task-specific artifacts:
- requirements-auth-system.md ✓
- context-user-service.md ✓
- gap-analysis-auth.md ✓
- design-auth-system.md ✓
- plan-auth-implementation.md ✓

**Recovered state:**
- Building OAuth2 + JWT authentication
- 12 implementation tasks planned
- Tasks 1-5 completed (user model, token service, login endpoint,
  refresh endpoint, middleware)
- Currently on Task 6: logout endpoint

Project conventions confirmed from priming doc:
- Fastify route handlers, Prisma ORM, Vitest tests
- JWT in httpOnly cookies (not localStorage)
- kebab-case files, functional services

Ready to continue with Task 6. Should I proceed?

User: Yes, continue.

Agent: [Implements logout endpoint consistent with earlier decisions
and project conventions]
```

**Analysis**:

- Priming document restored project-wide knowledge automatically (zero manual effort for conventions, stack, anti-patterns)
- Checkpoint artifacts restored task-specific decisions manually (five artifacts loaded)
- Recovery was clean (no repeated decisions, no contradictions, no convention violations)
- Human verified recovery before proceeding
- Implementation consistent with design (focus maintained)

---

## 11. Conclusion and Recommendations

### Summary

The Focus Model reframes LLM interactions from "conversations" to "progressive coherence transformations." This shift in mental model:

1. **Explains why conversations fail** — Focus aberrations (hallucination, drift, conflation) have named causes and corrections
2. **Provides composable primitives and a structured methodology** — Five atomic operations compose into workflows scaled to task complexity, from a single prompt to the seven-stage PDLC pipeline
3. **Treats context as infrastructure** — Project knowledge is encoded in versioned, auto-loaded priming documents rather than ad-hoc copy-pasting, shifting the model's default behavior from generic patterns to project-specific conventions
4. **Enables recovery** — Artifact checkpoints preserve task-specific coherence; priming infrastructure preserves project-wide knowledge automatically
5. **Optimizes human effort** — Front-loading attention in divergent stages maximizes correction leverage

### Recommendations for Practitioners

**For Individual Engineers:**

1. **Adopt the mental model** — Think "applying focus," not "having a conversation"
2. **Learn the five primitives first** — System prompt, analysis prompt, action prompt, checkpoint document, REPL loop. These are your building blocks; the PDLC pipeline is one assembly
3. **Start with a priming document** — Even before adopting the full framework, write a priming document for your project. The seven-section template in Appendix D takes 30 minutes and immediately improves output quality. This is the single highest-ROI action in the Focus Model.
4. **Scale structure to risk** — A one-shot prompt is the Focus Model with one primitive. A full PDLC pipeline is the Focus Model with all five. Match your investment in structure to the task's complexity and blast radius. The framework is opt-in — start light, add structure when you need it.
5. **Create artifacts** — Even brief summaries preserve coherence
6. **Front-load review** — Your attention is most valuable in Stages 1-4
7. **Diagnose failures by type** — Name the aberration, apply the correction
8. **Promote recurring corrections** — If you correct the same mistake across sessions, add it to the priming document. One-time corrections belong in artifacts; recurring corrections belong in infrastructure.

**For Teams:**

1. **Standardize artifact formats** — Consistent structure enables recovery by any team member
2. **Create and maintain a team priming document** — Store it in the repo, require PR review for changes, assign ownership. This is the single most impactful team-level adoption step.
3. **Establish guardrails in system prompts** — Team conventions are most effective when permanent, not conversational
4. **Document checkpoint recovery procedures** — When context is lost, how do we resume?
5. **Train on failure modes** — Teams that can diagnose aberrations correct faster
6. **Add priming review to refactor checklists** — When the stack or conventions change, the priming document must change too

**For Organizations:**

1. **Build focus-aware tooling** — IDEs and platforms should support staged workflows, artifact management, and auto-loaded priming context
2. **Measure coherence** — Track conversation success rates, correction cycles, recovery incidents
3. **Invest in Stage 1-4 templates and priming templates** — Good requirements and context templates reduce downstream rework
4. **Treat priming as onboarding infrastructure** — Just as new-hire onboarding improves productivity, AI priming improves output quality. The investment is analogous and the payoff is continuous.

### Summary Principles

- Scope, constraints, and success metrics are most effective when established before Stage 1 begins.
- Project-wide knowledge is most effective when encoded as versioned infrastructure (priming documents) rather than per-session copy-pasting.
- Artifacts produced and versioned per stage (requirements, context, design, plan) serve as both working documents and recovery points; each should pass the Coherence Gate ("Would a fresh session stay aligned from this artifact alone?").
- Human review in Stages 1-4 yields the highest correction leverage; later stages tend to be execution-focused.
- Recovering from checkpoints rather than replaying history preserves coherence more reliably; priming documents restore project knowledge automatically, and re-injecting guardrails and system prompts on every resume restores behavioral constraints.
- Recurring corrections should be promoted from artifacts to priming documents — from task-scoped to infrastructure-scoped.
- Tracking correction cycles per task, time-to-implementation, and context-loss incidents provides a baseline for evaluating framework effectiveness (see Measurement Starter Kit below).

### Measurement starter kit (pilot template)

The Focus Model's claims — fewer correction cycles, faster implementation, reduced context loss, better convention adherence — are hypotheses built on anecdotal evidence, not established findings. Use this template to test them in your own environment. Even a single before/after comparison on a real task contributes evidence.

The metrics below are organized by the section of the framework they validate. All are observable without tooling — a practitioner can track them with a notepad.

**Pipeline metrics** (§6: Coherence Pipeline):

- **Correction cycles per task**: count "major redirects" after Stage 4 (e.g., requirement/design reversals) and total iterations of plan, implement, fix.
- **Time-to-implementation**: time from Stage 1 start to first working artifact (e.g., merged PR or passing test suite for the task).
- **First-pass acceptance rate**: percentage of stages where the artifact was accepted on the first REPL iteration.

**Recovery metrics** (§7: Context Window Recovery):

- **Context-loss incidents**: number of times a session was restarted because the window filled or early decisions were lost.
- **Recovery time**: time from "context lost" to "ready to continue" after reloading artifacts and priming.
- **Post-recovery correction cycles**: number of corrective turns needed after recovery (these tend to decrease as artifact quality and priming improve).

**Priming metrics** (§5: Context as Infrastructure):

- **Convention violations per task**: how many times the agent used wrong framework, wrong patterns, wrong naming, or wrong file structure — indicating missing or stale priming.
- **Priming-preventable corrections**: corrections that would not have been needed if the priming document had included the relevant information. Track these to improve the priming document iteratively.
- **Time spent re-teaching project context**: time spent per session telling the agent things it should already know.

**Quality dimension metrics** (§3: Quality Dimensions):

- **Dimensional scores per task**: even subjective 1-5 ratings on each dimension (correctness, convention adherence, security posture, etc.) provide actionable signal.
- **Lowest-scoring dimension per task**: which dimension most often needs correction? This identifies systemic weaknesses — e.g., if security posture is consistently low, the priming document may need a security section.
- **Dimension-to-correction mapping**: which dimensions improve most from priming? From requirements? From design docs? This reveals which Focus Model components provide the highest leverage for each quality axis.

**Failure-mode metrics** (§8: Diagnosis and Correction):

- **Aberration frequency by type**: which failure modes appear most often (hallucination, drift, conflation, etc.).
- **Mean turns to correction**: after a failure mode is detected, how many turns to restore coherence.

```text
Task type: [bugfix | feature | refactor]
Complexity: [small | medium | large]

Baseline (previous similar tasks):
  - Correction cycles per task: [#]
  - Time-to-implementation: [duration]
  - Context-loss incidents: [#]
  - Convention violations: [#]
  - First-pass acceptance rate: [%]

With Focus Model (artifacts + priming + staged pipeline):
  - Correction cycles per task: [#]
  - Time-to-implementation: [duration]
  - Context-loss incidents: [#]
  - Convention violations: [#]
  - First-pass acceptance rate: [%]
  - Recovery time (if applicable): [duration]
  - Post-recovery correction cycles: [#]
  - Priming-preventable corrections: [#]
  - Most common failure mode: [type]
  - Lowest-scoring quality dimension: [dimension]

Notes:
  - What changed? [artifact quality, priming quality, prompt structure, review timing]
  - What failed? [where coherence dropped, which failure mode, which dimensions scored low]
  - What should be added to priming doc? [patterns the AI got wrong]
```

### Call to Action

Put the Focus Model to work on your next agentic task. Start with the priming document — it takes 30 minutes to write (use the template in Appendix D) and immediately shifts your AI's output from generic patterns to project-specific conventions. Then add artifacts when tasks grow complex. The framework is a practical antidote to unfocused output and a straightforward way to unlock the multiplier effect teams expect from agentic development. Try it on one real workflow and track correction cycles, time-to-implementation, convention violations, and context-loss incidents.

### Future Directions

The Focus Model suggests several areas for further development:

#### 1. Quantitative Coherence Metrics

Can we measure focus quality automatically? Semantic intent graphs — where each artifact and prompt is embedded in vector space — could make coherence measurable as cosine similarity between the current conversation state and the target outcome embedding. Thresholds could trigger alerts when coherence drops below a configured level, prompting the practitioner to re-read the requirements artifact. A natural extension is optimal checkpoint placement: predicting when coherence state has changed enough to warrant serialization, but before context window pressure forces lossy truncation.

#### 2. Automated Aberration Detection (Response Chain Inference)

Agent output could be scanned as it is generated to detect emerging context gaps — a mechanism we call Response Chain Inference (RCI). RCI would pattern-match against known signals in the agent's response stream (e.g., raw SQL concatenation, missing access control filters, bare exception handlers) and either inject corrective context mid-response or queue it for the next turn. Future systems could maintain a running "aberration score" that automatically escalates to human review when it exceeds a threshold, transforming human-in-the-loop from reactive to proactive.

#### 3. Adaptive Context Budgets

Not all tasks need full context alignment. A budget system could allocate context window tokens based on task complexity — the aperture analogy applies: narrow aperture (small budget) for simple tasks maintains sharp focus; wide aperture (large budget) for complex tasks captures more context at the cost of some precision. Automated phase detection and dependency-aware artifact loading could further reduce the manual context-alignment ceremony by classifying the current development phase from prompt semantics and resolving artifact dependency graphs on recovery.

#### 4. Automated Priming Document Maintenance

Priming documents currently require manual curation. Future tooling could analyze agent correction patterns across sessions and automatically suggest priming document updates: "The agent has been corrected about the test framework 4 times this week — suggest adding 'Vitest, not Jest' to the priming document." This would close the feedback loop between runtime corrections and infrastructure maintenance.

#### 5. Sub-Agent Coordination Patterns

The beam-splitter model (Section 8) needs formalization. Open questions include: How should parent agents partition coherence for sub-agents? What minimal context must each sub-agent receive? How should conflicting sub-agent outputs be reconciled? Should priming documents be tool-specific (different priming for different sub-agent roles)?

---

## Appendix A: Optics Primer for Engineers

This appendix provides minimal optical background for engineers unfamiliar with the domain. The Focus Model uses optics as a *structural analogy* — you don't need deep optical knowledge, just enough to understand the correspondences.

### Light as Information

Light is electromagnetic radiation. For our analogy:

- **Brightness** ≈ Amount of information
- **Direction** ≈ Semantic alignment (toward target vs. scattered)
- **Color** ≈ Type/category of information
- **Focus** ≈ Coherence/precision of information

### Basic Optical Elements

**Lens**: Bends light rays. Converging lens focuses to a point; diverging lens spreads out.

- *In Focus Model*: Prompts that narrow (converge) or expand (diverge) the possibility space

**Mirror**: Redirects light without changing its character.

- *In Focus Model*: Human edits that redirect without adding new information

**Filter**: Blocks certain wavelengths while passing others.

- *In Focus Model*: Constraints that exclude certain outputs (guardrails)

**Aperture**: Opening that controls how much light passes.

- *In Focus Model*: Scope constraints that limit breadth of response

**Prism/Splitter**: Divides light into components.

- *In Focus Model*: Sub-agents splitting work into parallel streams

**Film frame**: The content to be projected — without it, the projector casts focused light but no image.

- *In Focus Model*: Domain context and priming documents — the project-specific knowledge that gives meaning to the model's focused output

### Optical Aberrations

**Spherical aberration**: Edges of lens focus differently than center → blurry image.

- *In Focus Model*: Edge cases handled differently than core cases

**Chromatic aberration**: Different colors focus at different distances → color fringing.

- *In Focus Model*: Conflation of distinct concepts

**Coma**: Off-axis points appear comet-shaped.

- *In Focus Model*: Tangential topics distorting the main point

**Distortion**: Straight lines appear curved.

- *In Focus Model*: Systematic bias warping outputs

**Vignetting**: Edges of image darker than center.

- *In Focus Model*: Context edges (early tokens) receiving less attention

### The Film Projector Model

Our primary analogy is the film projector:

```text
[Bulb] → [Reflector] → [Condenser] → [Film] → [Lens] → [Screen]
   ↓          ↓            ↓           ↓         ↓          ↓
 Model    System       Requirements  Domain   Details    Output
capacity   prompt                    context
                                   (priming +
                                   task-specific)
```

Each element transforms the light. The film provides content; the optics focus it; the screen displays the result. No single element produces the image alone — it's the composed system that works. And without the film frame loaded with project-specific content, the projector casts a bright, focused rectangle of nothing.

---

## Appendix B: The Mathematics of LLM Inference

For readers who want to understand the mechanics behind the `f(x; θ, s)` abstraction in Section 2, this appendix sketches the forward pass. For an accessible visual walkthrough, see Jay Alammar's "The Illustrated Transformer" (2018). For formal treatment, see Vaswani et al., "Attention Is All You Need" (2017) [10].

### The Forward Pass (Sketch)

The forward pass transforms an input sequence into an output token through four stages, repeated across dozens to hundreds of layers:

1. **Embedding.** Each input token is mapped to a high-dimensional vector. Positional encoding is added so the model knows token order. The result is a matrix where each row represents one token's initial state.

2. **Self-Attention.** Each token "attends" to every other token in the sequence, computing relevance scores. This is where context is built — a token's representation becomes a weighted blend of all tokens it finds relevant. Multi-head attention runs this process in parallel across several independent "attention heads," each learning different relevance patterns (e.g., one head might attend to syntactic structure, another to semantic similarity). The attention budget (§2) is a practical consequence of this mechanism: tokens compete for limited attention weight, and high-signal priming tokens can shift the distribution away from training-data defaults.

3. **Feed-Forward Network.** Each token's attention-blended representation passes through a small neural network (two linear transformations with a nonlinearity between them). This is where the model applies learned knowledge — pattern matching, factual recall, reasoning heuristics.

4. **Repeat.** Steps 2-3 repeat for every layer in the model (e.g., 96 layers in a large model). Each layer refines the representation, building progressively more abstract and context-aware token states.

After the final layer, the model projects the last token's representation into a probability distribution over the vocabulary. The sampling parameters (temperature, top-p) determine how that distribution is collapsed into a single output token. The process repeats autoregressively — each generated token is appended to the input, and the forward pass runs again to produce the next token.

### The Focus Model Implication

The key takeaway: the entire forward pass is a deterministic function. Given the same input, weights, and sampling parameters, it produces the same output. The "intelligence" is in the weights (learned during training) and the input (constructed by the practitioner). The Focus Model operates on the input — the only variable the practitioner controls at inference time. Priming documents and checkpoint artifacts are both mechanisms for engineering higher-quality inputs.

---

## Appendix C: Related Work

The Focus Model builds on several lines of prior research. This appendix consolidates the relevant work; the main text references it by citation number.

**Function composition.** The idea of treating LLM interactions as function composition has precedent. The **Graph of Thoughts** framework (Besta et al., 2023) models LLM outputs as vertices in a graph, with composition operations as edges [1]. **LangChain's composition module** explicitly supports chaining prompts as composed functions [2]. The **Chameleon framework** (Lu et al., 2023) synthesizes programs from composed LLM calls and external tools [3]. The Focus Model extends this idea from individual reasoning steps to entire conversations, and grounds it in an intuitive visual analogy for practitioners.

**Iterative refinement.** Work such as **Self-Refine** (Madaan et al., 2023) [4] and **ReAct** (Yao et al., 2023) [5] shows that staged feedback loops improve alignment and correctness. The Focus Model aligns with these findings while providing a more intuitive visual framework for practitioners.

**Multi-agent coordination and human-in-the-loop.** Multi-agent frameworks like **AutoGen** (Wu et al., 2023) provide coordinated agent roles and orchestration patterns [6]. **LangGraph's interrupt system** provides state management during human-in-the-loop pauses [7]. Human-in-the-loop research (e.g., Amershi et al., 2014) highlights review-and-approve workflows, active learning loops, and confidence-threshold escalation [8]. The Focus Model frames these mechanisms through the focus/correction analogy, making the *purpose* of each mechanism intuitive, and connects them to the PDLC structure via the "checkpoint as coherence serialization" mental model.

**Long-context behavior.** Research on long-context behavior — including the **"lost in the middle" phenomenon** where attention to mid-context tokens decays (Liu et al., 2023) [9] — underscores how coherence degrades without intentional focus maintenance.

**Multi-dimensional quality scoring.** Herman (2025) introduces multi-dimensional heatmap scoring for AI-generated narrative, scoring output across twelve named dimensions (tension, pacing, dialogue density, etc.) [12]. The Focus Model adapts this concept as domain-configurable Quality Dimensions (§3), generalizing from narrative-specific dimensions to a framework applicable to any domain. Herman's callback indexing — tracking "seeds" planted in early narrative artifacts and verifying their "payoff" in later stages — informs the Focus Model's decision traceability practice for checkpoint artifacts (§6).

**Knowledge priming and context engineering.** Garg (2026) introduces **Knowledge Priming** as a pattern for reducing friction in AI-assisted development [11]. The core insight — treating project context as versioned infrastructure rather than ad-hoc copy-pasting — provides the practical foundation for the Focus Model's context infrastructure layer (Section 5). Garg's attention-budget framing (transformer attention as finite competition between tokens) informs the Focus Model's explanation of why priming documents shift model behavior (§2). The seven-section priming template (Appendix D) is adapted from Garg's anatomy of an effective priming document, which mirrors the onboarding packet a new hire would receive.

---

## Appendix D: Knowledge Priming Template

This appendix provides a ready-to-use template for creating a project priming document. Adapted from Garg (2026) [11], the template mirrors the seven-section anatomy described in Section 5.

**Target length**: Under 50 lines. This is a cheat sheet, not documentation. Curation matters more than coverage — include only the signals that differentiate your project from training-data defaults.

**Placement**: Store in the location your AI tool auto-loads (see Section 5, "Where Priming Documents Live").

---

### Template

```markdown
# Project Priming: [Project Name]

## Architecture Overview
[What kind of application? Major components? How do they interact?
2-4 sentences. Example:]

This is a microservices-based e-commerce platform.
- API Gateway: Handles routing, auth, rate limiting
- User Service: Authentication, profiles, preferences
- Order Service: Cart, checkout, order history
Services communicate via async message queues (RabbitMQ).
Each service owns its database (PostgreSQL).

## Tech Stack and Versions
[Specificity matters. Version numbers matter — APIs change between versions.]

- **Runtime**: Node.js 20.x (LTS)
- **Framework**: Fastify 4.x (NOT Express)
- **Database**: PostgreSQL 15 with Prisma ORM 5.x
- **Auth**: JWT with httpOnly cookies (NOT localStorage)
- **Testing**: Vitest + Testing Library (NOT Jest)
- **Validation**: Zod schemas (NOT Joi)

## Curated Knowledge Sources
[The 5-10 docs and references that shaped how the team thinks.
Not a link dump — curated, with reasons.]

| Topic | Source | Why We Trust It |
|-------|--------|-----------------|
| Fastify patterns | https://fastify.dev/docs/latest/ | Official docs, matches our version |
| Prisma best practices | https://www.prisma.io/docs/guides | Canonical ORM guide |
| Auth architecture | ADR-007 (internal) | Records our auth design decision |

## Project Structure
[Where files live. File placement conventions.]

src/
├── lib/
│   ├── services/      # Business logic (functional, not class-based)
│   ├── repositories/  # Database access layer
│   ├── schemas/        # Zod validation schemas
│   └── utils/          # Pure utility functions
├── routes/             # Fastify route handlers
├── middleware/          # Auth, logging, error handling
├── types/              # TypeScript type definitions
└── config/             # Environment-specific config

## Naming Conventions
[Consistency over personal preference.]

- **Files**: kebab-case (user-service.ts, NOT UserService.ts)
- **Functions**: camelCase, verb-first (createUser, validateToken)
- **Types/Interfaces**: PascalCase with descriptive suffixes (UserCreateInput, AuthResponse)
- **Constants**: SCREAMING_SNAKE_CASE (MAX_RETRY_COUNT)
- **Boolean variables**: is/has/can prefix (isActive, hasPermission)

## Code Examples
[2-3 examples of "good code" from the codebase. Show, don't tell.
Note key patterns.]

// Service pattern: functional, async, Prisma, returns typed result
export const createUser = async (input: UserCreateInput): Promise<User> => {
  const validated = userCreateSchema.parse(input);
  return prisma.user.create({ data: validated });
};

## Anti-patterns (Do NOT use)
[Patterns the team has explicitly rejected.]

- Class-based services (use functional approach)
- Express.js patterns (this project uses Fastify)
- Storing JWT in localStorage (use httpOnly cookies)
- Using `any` type (always define proper types)
- Putting business logic in route handlers (use services layer)
- Raw SQL queries (use Prisma ORM)
- Jest test patterns (use Vitest)
```

---

### Maintenance Checklist

Review on the following triggers (see Section 5):

- [ ] New framework version adopted
- [ ] New architectural pattern introduced
- [ ] AI repeatedly makes the same mistake (add to anti-patterns)
- [ ] Major refactor changes directory structure
- [ ] Quarterly review (align with dependency updates)

---

## References

**Citation style**: Endnotes.

[1] Besta, M., et al. "Graph of Thoughts: Solving Elaborate Problems with Large Language Models." arXiv preprint arXiv:2308.09687 (2023). [Link](https://arxiv.org/abs/2308.09687)

[2] LangChain. "Composition Module Documentation." (2024). [Link](https://python.langchain.com/docs/modules/composition/)

[3] Lu, P., et al. "Chameleon: Plug-and-Play Compositional Reasoning with Large Language Models." arXiv preprint arXiv:2304.09842 (2023). [Link](https://arxiv.org/abs/2304.09842)

[4] Madaan, A., et al. "Self-Refine: Iterative Refinement with Self-Feedback." arXiv preprint arXiv:2303.17651 (2023). [Link](https://arxiv.org/abs/2303.17651)

[5] Yao, S., et al. "ReAct: Synergizing Reasoning and Acting in Language Models." arXiv preprint arXiv:2210.03629 (2023). [Link](https://arxiv.org/abs/2210.03629)

[6] Wu, T., et al. "AutoGen: Enabling Next-Gen LLM Applications through Multi-Agent Conversation." arXiv preprint arXiv:2308.08155 (2023). [Link](https://arxiv.org/abs/2308.08155)

[7] LangChain. "LangGraph Interrupts: Human-in-the-Loop." (2025). [Link](https://langchain-ai.github.io/langgraph/agents/human-in-the-loop/)

[8] Amershi, S., et al. "Power to the People: The Role of Humans in Interactive Machine Learning." CHI (2014). [Link](https://onlinelibrary.wiley.com/doi/abs/10.1609/aimag.v35i4.2513)

[9] Liu, N., et al. "Lost in the Middle: How Language Models Use Long Contexts." arXiv preprint arXiv:2307.03172 (2023). [Link](https://arxiv.org/abs/2307.03172)

[10] Vaswani, A., et al. "Attention Is All You Need." Advances in Neural Information Processing Systems 30 (NeurIPS 2017). [Link](https://arxiv.org/abs/1706.03762)

[11] Garg, R. "Knowledge Priming." martinfowler.com (2026). Part of: *Patterns for Reducing Friction in AI-Assisted Development*. [Link](https://martinfowler.com/articles/reduce-friction-ai/knowledge-priming.html)

[12] Herman, J. "RNT: Reverse Narrative Transformer." Internal document (2025). Multi-dimensional quality scoring and callback indexing for AI-generated narrative.

---

## About the Author

Iz Evans is a software engineering leader specializing in AI-assisted development workflows and agentic system design. With experience building and scaling multi-service platforms that integrate LLMs into the product development lifecycle, Iz developed the Focus Model from observed patterns in production agentic development — where the gap between how teams interact with AI and how AI actually works produces measurable, preventable failures.

---

## Document Information

- **Title**: Bringing Ideas into Focus: A Framework for Effective Agentic Software Development
- **Version**: 3.1
- **Date**: 2026-03-01
- **Author**: Iz Evans
- **Status**: Draft for review
- **Changelog**:
  - **v3.1** (2026-03-01): Integrated concepts from Herman (2025) RNT paper. Added Quality Dimensions (§3) — domain-configurable scoring axes that decompose the Coherence Gradient into actionable channels. Added Focus Context Stack (§3) — named term for the union of system prompt + priming doc + checkpoint artifacts. Added assumption-explicit checkpoint property and decision traceability to checkpoint mechanism (§6). Updated REPL section with dimensional scoring (§4). Updated recovery protocol and sub-agent sections with Focus Context Stack terminology (§7, §8). Added quality dimension metrics to measurement starter kit (§11). Updated worked Example 3 with decision traceability tags. Added Herman (2025) to Appendix C and References.
  - **v3.0** (2026-03-01): Integrated Knowledge Priming concepts (Garg, 2026). Added Section 5 (Context as Infrastructure), Appendix D (Knowledge Priming Template). Enriched Sections 1-4 with attention budget, knowledge hierarchy, and priming/infrastructure distinction. Added three priming-related anti-patterns (§9). Updated worked examples with priming context. Added priming metrics to measurement starter kit. Added Automated Priming Document Maintenance to future directions.
  - **v1.9** (2026-02-15): Initial public draft. Five primitives, seven-stage Coherence Pipeline, failure mode taxonomy, context window recovery, worked examples, measurement starter kit.
- **Canonical status**: This white paper is the authoritative source for the Focus Model's current scope and feature status. Concepts described in the Future Directions section (§11) — including Response Chain Inference, Automated Phase Detection, Dependency-Aware Context Loading, and Automated Priming Document Maintenance — are research directions, not current capabilities. Earlier drafts may reflect a different status for these features; this document supersedes them.

---

*This white paper was developed through the Focus Model methodology it describes — staged requirements gathering, domain context loading, gap analysis, and iterative refinement with human-in-the-loop checkpoints. The Knowledge Priming integration was informed by Rahul Garg's work on reducing friction in AI-assisted development. The Quality Dimensions and decision traceability concepts were adapted from John Herman's Reverse Narrative Transformer.*
