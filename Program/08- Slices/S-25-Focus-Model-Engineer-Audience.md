# S-25 — Senior Engineer / Architect: The Focus Model

**Persona**: Senior Engineer / Architect (individual contributor or small team; technically sophisticated; may find Pipeline Model ceremony excessive for their context)
**Topic**: The Focus Model — when to skip the pipeline and collaborate directly
**Use When**: An engineer or architect is adopting PDLC solo or in a small team and the Pipeline Model's upfront tooling ceremony feels disproportionate; when someone asks "do I really need all this tooling for a 2-person team?"
**Reading Time**: 7 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For a senior engineer or architect who is the primary driver of a greenfield project — writing requirements, making architecture decisions, and building the thing. They may be working alone or with one or two other engineers. They understand AI-assisted development. They want the disciplines PDLC describes without the overhead of planning tools designed for 20-team programs.

---

## The One Thing They Need to Leave With

When you're the same person who writes the requirement and builds from it, the Pipeline Model's architecture — specialized tools handing locked specs to an execution agent — isn't what you need. You need a way to keep the agent coherent with your intent across context resets. That's the Focus Model, and it's a legitimate, complete implementation of PDLC.

---

## Content

### The Problem With Pipeline Ceremony in a Small Context

The Pipeline Model is designed for scale. When you have a dedicated PM writing PRDs, a tech lead writing blueprints, and engineers executing work orders — the formal handoffs between those roles are load-bearing. The artifacts need to be inter-system contracts because the agent executing the work order was never present when the design decisions were made.

When you're one person doing all three jobs, that architecture becomes overhead without benefit. You write a PRD in a planning tool, hand it to yourself in your architect hat, write a blueprint, hand it to yourself in your engineer hat, then execute the work order — with the same agent throughout. The formal handoffs document decisions for an audience that doesn't exist.

Teams that apply Pipeline ceremony in Coherence contexts don't skip the overhead — they route around it. They stop writing complete blueprints. They treat work orders as loose notes. The disciplines collapse, not because the engineer is undisciplined, but because the ceremony doesn't match the context.

---

### What the Focus Model Actually Is

The Focus Model implements the same seven PDLC capabilities with an architecture matched to the solo/small-team context.

**The core difference**: in Pipeline, the agent is a terminal consumer — it receives finished specs. In Coherence, the agent is an active collaborator from Stage 1.

In a Coherence session, you don't write a complete PRD and hand it to the agent. You draft the core intent and work through it with the agent: "Here's what I'm trying to build. What am I not specifying? What edge cases am I not handling? What should I decide before we go further?" The agent surfaces gaps. You make decisions. The locked PRD reflects both your initial intent and the gaps the agent identified.

The same pattern applies to blueprints. You don't produce a complete API contract and hand it to an execution agent. You sketch the architecture, the agent proposes specific contracts, you correct and confirm, the blueprint crystallizes. The agent that helped write it is the agent that will build from it.

This is not a shortcut. It's a different architecture that produces tighter intent coherence with less ceremony, because the agent's continuous participation eliminates the gap between "what the spec says" and "what was actually intended."

---

### Artifacts in Focus Model: Checkpoints, Not Contracts

In Pipeline Model, artifacts (PRDs, blueprints, work orders) are inter-system contracts. They must be complete enough that a completely different system — one that wasn't present during planning — can build from them without ambiguity.

In Focus Model, artifacts are **coherence checkpoints**. They must be complete enough that a fresh session — one that wasn't present during your working conversation — can restore alignment from the artifact alone.

This is a meaningful difference. A coherence checkpoint doesn't need to justify every design decision to an outside reader. It needs to capture what was decided and why, so that context window resets don't produce drift.

**The Coherence Gate test**: Close the conversation. Open a new session. Load the artifact. Can the agent continue without asking "what were we trying to build here?" If yes — the artifact passed the Coherence Gate. If no — it's incomplete as a checkpoint.

**Practical checkpoint structure** (minimum for a PRD or blueprint to pass the Coherence Gate):
- What we're building and why (in one paragraph)
- What we explicitly decided not to build (scope boundary)
- The key design decisions and the reasoning behind each
- Open questions (things we've deferred)
- Current state and what comes next

This is less than a Pipeline blueprint — but it's targeted at the actual failure mode in Focus Model, which is context drift across sessions, not handoff ambiguity between systems.

---

### Session Design for Coherence Work

A Coherence session may span multiple stages. You might start with intent clarification, move through decomposition, reach an initial blueprint, and begin writing the first work orders — all in one session. That's fine. The architecture is designed for it.

**When to serialize a checkpoint artifact**:
- When you're about to hit a context window limit (artifact prevents drift on reset)
- When you're transitioning between stages (requirements → design; design → implementation)
- When you've made a cluster of design decisions that would be expensive to reconstruct
- End of day / end of session — always

**Fresh session protocol in Focus Model**:
1. Load the checkpoint artifact at session start
2. Ask the agent: "We're continuing from this checkpoint. What do you need to know about context before we proceed?"
3. Let the agent confirm alignment with the artifact before new work begins
4. If the agent asks questions that suggest it missed something in the artifact — update the artifact, not just the conversation

**The Coherence Gradient as your intra-session check**:
- **Incoherent** → Current session has drifted from artifact intent. Stop. Diagnose. Return to last checkpoint.
- **Drifting** → Starting to deviate. Make the missing decision explicit now, update the artifact.
- **Aligned** → Session is coherent. Continue.
- **Locked** → Artifact and implementation confirmed consistent. Safe checkpoint.

Run this check at natural transition points — after requirements are clarified, after the first blueprint pass, after the first implementation batch.

---

### What Changes in Each Capability

**Cap 1 (Intent)**: You still lock requirements before building. The difference is that the agent helps you identify what's missing before you lock. Budget 30-60 minutes for a collaborative PRD session instead of 2+ hours writing a standalone spec.

**Caps 2-3 (Decomposition + Blueprints)**: You still decompose into independent nodes. Still write blueprints. The difference is that the agent participates in proposing the decomposition and the contracts. Your job is to correct and confirm, not to produce complete specs in isolation.

**Cap 4 (Work Orders)**: Atomicity still matters — one commit, defined acceptance criteria, bounded scope. The difference is that work orders can be created conversationally within the session rather than pre-generated by a planning tool.

**Cap 5 (Execution)**: The agent executes from work orders just as in Pipeline. Fresh session starts from checkpoint artifact, not from full conversation history.

**Cap 6 (Sync)**: You still check that code matches specs. The difference is that you're often the one holding both sides of that check — use the Coherence Gradient to flag drift before it compounds, not after.

---

### When to Use Focus Model vs. Pipeline Model

**Use Focus Model when**:
- You are the PM, architect, and engineer — same person throughout
- Team size is 1-5, with technical leads who own the full problem
- Greenfield context with high uncertainty — agent-as-collaborator is most valuable when the problem space is still being defined
- You want minimum ceremony and maximum intent coherence

**Use Pipeline Model when**:
- Planning and execution are genuinely separate roles (dedicated PM, dedicated architect)
- Multiple teams need to build from the same specs
- Audit requirements exist — the decision chain must be traceable and inspectable
- You need parallel execution across agents working on different nodes

**Hybrid**: Use Focus Model for design phases (requirements, decomposition, initial blueprints). Once the architecture is stable and work orders are well-formed, generate Pipeline-style locked artifacts for scaled execution. The disciplines overlap — the transition is an artifact format change, not a methodology change.

---

### What Good Looks Like

A senior engineer using the Focus Model correctly:
- Opens every new session by loading the checkpoint artifact and confirming alignment
- Creates checkpoint artifacts at stage transitions, not just at session end
- Uses the Coherence Gate test before moving from one stage to the next
- Runs the Coherence Gradient check when the session feels like it's drifting
- Keeps Cap 0 (guardrails) non-negotiable — automated quality gates apply regardless of model

A senior engineer using the Focus Model incorrectly:
- Skips checkpoint artifacts because "I'll remember the context"
- Lets sessions run long past the context saturation point without serializing
- Uses Focus Model as justification to skip blueprints entirely (not the same as lighter blueprints)
- Doesn't run the Coherence Gradient check and discovers drift at integration

---

## Presentation Outline

**Format**: Technical working session — peer conversation, not a methodology pitch
**Delivery Time**: 20-25 minutes
**Slide Count**: 7 slides

---

**Slide 1: "PDLC for One"**
- Headline: "The Pipeline Model is built for scale. You don't have a scale problem."
- Sub: Senior Engineer / Architect context
- Visual: Two parallel paths — Pipeline (tools → locked specs → agent) vs. Coherence (human + agent → checkpoint → continue)
- Speaker note: "Open with the context question: how many engineers are making architecture decisions on this project? If the answer is one or two, Pipeline ceremony is overhead. This session is about the model that fits."

---

**Slide 2: What Makes Pipeline Ceremony Load-Bearing (and When It Isn't)**
- Visual: Pipeline handoff diagram — PM → Refinery → locked PRD → Architect → Blueprint → Agent
- Key point: The formal handoffs carry load when different people (or systems) own each stage
- When one person owns all stages: the handoffs document decisions for an audience that doesn't exist
- Speaker note: "This isn't a critique of Pipeline. It's a fit problem. A load-bearing wall in the right building is structural. In a different building, it's just in the way."

---

**Slide 3: The Focus Model — Agent as Collaborator, Not Consumer**
- Visual: Side-by-side — Pipeline agent (receives finished specs) vs. Coherence agent (participates in creating them)
- Key points:
  - Same person owns requirements, architecture, implementation
  - Agent surfaces gaps in requirements before you lock them
  - Agent proposes API contracts; you correct and confirm
- Speaker note: "The key shift: in Pipeline, you write the spec and give it to the agent. In Coherence, you and the agent write the spec together. The agent's participation in requirements is what closes the gap between 'what the spec says' and 'what was actually intended.'"

---

**Slide 4: Checkpoint Artifacts — The Coherence Gate**
- Visual: Coherence Gate test diagram — close session → open new → load artifact → can agent continue?
- Key points:
  - Artifacts are coherence checkpoints, not inter-system contracts
  - The test: fresh session from this artifact alone, no reconstruction needed
  - Minimum structure: what we're building / what we decided not to / key decisions + reasoning / open questions / current state
- Speaker note: "Run the test before you think you need to. The time to discover a checkpoint is incomplete is before a context reset, not after one."

---

**Slide 5: Session Design — When to Serialize**
- Visual: Session arc — intent → decomposition → blueprint → work orders → implementation → checkpoint
- Serialize when: approaching context limit / transitioning between stages / cluster of design decisions made / end of session
- Fresh session protocol: load artifact → confirm alignment → proceed
- Speaker note: "The discipline is in the when, not the how. Most engineers who know they should checkpoint still let sessions run long. The rule: when you feel the session getting fat, checkpoint now. Don't wait for the reset."

---

**Slide 6: The Coherence Gradient as Your Intra-Session Check**
- Visual: Gradient bar — Incoherent → Drifting → Aligned → Locked
- Incoherent: stop and diagnose / Drifting: make the missing decision explicit / Aligned: continue / Locked: safe checkpoint
- Key line: "If you're in a session and something feels off — not wrong, just off — that's usually Drifting. Make the decision explicit before it compounds."
- Speaker note: "This is the Focus Model's equivalent of a code review. You don't need a separate sync ceremony. You run the gradient check at natural transition points."

---

**Slide 7: What Good Looks Like**
- Visual: Checklist — two columns (doing it right / doing it wrong)
- Doing it right: opens sessions by loading checkpoint / creates checkpoints at stage transitions / runs Coherence Gate before moving to next stage / keeps Cap 0 non-negotiable
- Doing it wrong: skips checkpoints because "I'll remember" / runs sessions past saturation / uses Focus Model to justify skipping blueprints / doesn't check gradient until integration
- Speaker note: "End with the question: at which of these are you already doing the right thing? The ones you're not doing — which one would have saved you the most time in the last month? Start there."

---

## Related Playbook Docs

- [Implementation-Models.md](../02-Framework/Implementation-Models.md) — Full Pipeline vs. Coherence comparison with capability-by-capability breakdown
- [Cap-5-Execution.md](../02-Framework/Cap-5-Execution.md) — Think/Do separation and Fresh Session Doctrine (applies to both models)
- [Glossary.md](../00-Introduction/Glossary.md) — Coherence Gradient definition
- [S-10-Skeptic-Intent-Problem.md](./S-10-Skeptic-Intent-Problem.md) — For engineers skeptical of PDLC overhead generally (different angle, same audience)
- [S-06-Architect-Decomposition-Blueprints.md](./S-06-Architect-Decomposition-Blueprints.md) — Decomposition and blueprints for the Architect/Tech Lead persona

---

**Slice ID**: S-25
**Last Updated**: February 26, 2026
**Version**: 1.0
**Use After**: Initial PDLC exposure — this slice lands best after someone has heard the framework overview and asked "do I really need all of this?"
**Execution phase**: Mid-adoption (after Cap 0 is set up, before full capability progression begins)

**Gamma Presentation**: https://gamma.app/docs/mlfzx8mnmgd0m2p
