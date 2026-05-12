# Two Implementation Models

**TL;DR**: PDLC's seven capabilities can be implemented in two architecturally distinct ways. The choice between them precedes toolchain selection — it determines how humans and agents collaborate, what artifacts mean, and what "complete" requires.

**Reading Time**: 10 minutes
**Audience**: Teams evaluating PDLC adoption; coaches helping teams select a working model

---

## Why This Distinction Matters

Most PDLC documentation describes the Pipeline Model — the reference implementation using 8090 Software Factory, where specialized tools handle planning and agents handle execution. That model is right for scaled delivery across multiple teams.

But a different model applies when the same human-agent pair collaborates from requirements through implementation without a formal planning handoff. That model — the Focus Model — implements the same seven capabilities with a fundamentally different human-agent architecture.

**Conflating the two is one of the most common adoption mistakes**: teams adopt Pipeline Model ceremony in Focus Model contexts (creating overhead that drives shortcuts), or teams attempt Focus Model fluidity in Pipeline Model contexts (creating audit gaps and drift at scale).

The models are not competing. Both implement PDLC's disciplines fully. They optimize for different conditions.

---

## The Pipeline Model

**Reference implementation**: 8090 Software Factory + Cursor + GitHub Actions

### How it works

Specialized planning tools handle requirements (Refinery), decomposition (Foundry), and work order generation (Planner). The execution agent receives finished artifacts — locked PRDs, complete blueprints, atomic work orders — and builds to them. The agent was not present when design decisions were made.

### Key characteristics

**Who drives planning**: Human-operated specialized tools. The agent's job begins at the work order, not at the problem.

**Agent role**: Terminal consumer. It receives locked specs and executes. It does not ask clarifying questions about design — if it needs to ask, the spec is incomplete.

**Artifact purpose**: Inter-system contracts. A blueprint must be complete enough that a completely different system (one that wasn't present during planning) can build from it without ambiguity. Every design decision must be made explicit because the agent cannot infer intent it never participated in establishing.

**Session model**: Many short sessions. One work order per session. Fresh context window per session. Atomic commits — one session, one work order, one commit.

**Completeness standard**: "Would a completely different system understand this?" Every design decision explicit. No inferred context. No room for interpretation.

**Optimizes for**: Scale, governance, parallel agent execution, auditable decision chains, organizational oversight.

**Best fit**:
- 20+ engineers across multiple teams
- Centralized planning function with specialized roles (Intent Architect, Architect/Tech Lead)
- High-stakes delivery with audit requirements
- Multiple agents running in parallel on different nodes

### What completeness means in Pipeline

A blueprint is complete when any capable agent — with no context about the project history or design conversations — can read it and generate correct code. The test: give the blueprint to a fresh agent with no prior context. Does it ask design questions? If yes, the blueprint is incomplete.

---

## The Focus Model

### How it works

The same human-agent pair collaborates continuously from Stage 1 through implementation. The agent participates in requirements clarification, identifies gaps in specifications, proposes decomposition strategies, and flags ambiguity before it becomes a build problem. Artifacts are checkpoints within an ongoing collaboration, not contracts delivered between separate systems.

### Key characteristics

**Who drives planning**: Human and agent together, in conversation. The agent is an active reasoning partner — not just an executor.

**Agent role**: Active collaborator from the start. In Cap 1 (Intent), the agent asks clarifying questions and identifies gaps in the draft PRD before work begins. In Cap 3 (Blueprints), the agent proposes API designs, flags edge cases, and challenges incomplete assumptions. The human owns decisions; the agent owns analysis and execution.

**Artifact purpose**: Coherence checkpoints. An artifact must be complete enough that a fresh agent session (with no prior conversation history) can restore full alignment from the artifact alone. Not a system handoff — a context recovery mechanism.

**Session model**: Fewer sessions, potentially spanning multiple stages. A single session might move from requirements clarification through decomposition through initial blueprint. Artifacts are serialized at natural transition points to survive context window resets, not to hand off to a different system.

**Completeness standard**: The Coherence Gate — "Would a fresh session stay fully aligned from this artifact alone?" The artifact must capture not just what was decided, but why — the reasoning the agent participated in, preserved so a new session can continue without reconstruction.

**Optimizes for**: Individual or small-team effectiveness, minimum ceremony, maximum intent coherence throughout the build, speed on greenfield work.

**Best fit**:
- 1-5 engineers, often a single technical lead
- Greenfield projects where the same person is PM, architect, and engineer
- Technically sophisticated teams who can manage their own quality gates
- Projects where the human-agent pair will maintain continuity throughout

### What completeness means in Coherence

An artifact (PRD, Blueprint, Work Order) is complete when a fresh agent session initialized from only that artifact can continue the work without reconstructing context from scratch. The test: close the conversation. Open a new session. Load the artifact. Can the agent continue without asking "what were we trying to do here?" If no — the artifact passed the Coherence Gate.

### The Coherence Gradient as a session gate

The Focus Model uses the Coherence Gradient (from Glossary.md) as an intra-session health check:

- **Incoherent** → The current session has drifted from the artifact's intent. Stop. Diagnose. Return to last coherent checkpoint.
- **Drifting** → The session is beginning to deviate. A blueprint gap — specific decisions were never made explicit. Make them now.
- **Aligned** → Session is coherent with the artifact. Continue.
- **Locked** → Artifact and implementation are confirmed consistent. Safe checkpoint.

In Pipeline Model, this gradient is applied between tool handoffs (is the blueprint coherent with the PRD?). In Focus Model, it is applied within the session as a continuous gate.

---

## Comparison Table

| Dimension | Pipeline Model | Focus Model |
|-----------|---------------|-----------------|
| Who drives planning? | Tool (human uses it) | Human + agent, in conversation |
| Agent role in requirements | Zero — receives finished specs | Active — clarifies, identifies gaps |
| Agent role in design | Zero — blueprints pre-locked | Active — proposes, human corrects |
| Handoff boundary | Explicit: locked artifact | None: artifacts are checkpoints |
| Artifact purpose | Inter-system contract | Coherence recovery point |
| Session model | Many short, one WO each | Fewer, potentially multi-stage |
| Control locus | Split: tool owns planning, agent owns keystrokes | Unified: human owns decisions, agent owns analysis + execution |
| Completeness standard | Any fresh system can build from this | A fresh session can continue from this |
| Scale target | Many teams, parallel execution | Individual or small team |
| Ceremony level | Higher (specialized tools, handoff protocols) | Lower (single collaboration context) |
| Audit trail | Explicit (tool-generated artifacts at each handoff) | Requires discipline (checkpoint artifacts must be created deliberately) |

---

## How the Seven Capabilities Differ by Model

The capabilities themselves don't change. What changes is how each is implemented.

### Cap 1: Intent

**Both models**: Lock requirements before downstream work begins. No "TBD" fields. Unambiguous scope.

**Pipeline**: PM writes PRD in Refinery. Agent clarification happens through the tool's ambiguity detection. PRD is locked before the agent is involved.

**Coherence**: Human drafts initial PRD, then works through it with the agent in the same session. Agent asks "what happens if the user cancels mid-flow?" and "is email verification required on first signup or can it be deferred?" Human decides. Agent documents. The locked PRD reflects both human decisions and gaps the agent surfaced.

### Caps 2-3: Decomposition and Blueprints

**Pipeline**: Blueprints are inter-system contracts. Complete because the execution agent wasn't present during design — it can only build what was explicitly specified.

**Coherence**: Blueprints are coherence checkpoints. Complete enough that a new session can restore alignment — not necessarily complete enough for a completely separate system. The agent that helped write the blueprint is also the agent that will build from it; the checkpoint is designed for that context.

### Caps 4-5: Work Orders and Execution

**Pipeline**: One work order per session. Fresh context window. Atomic commits. The work order is complete and self-contained — the agent needs nothing that isn't in it.

**Coherence**: A session may span multiple work orders. Context is carried forward within the session. Checkpoint artifacts are serialized when context begins to saturate, not on a fixed per-work-order schedule.

### Cap 6: Sync

**Pipeline**: Coherence Gradient applied between tool handoffs. Is the code coherent with the blueprint? Is the blueprint coherent with the PRD?

**Coherence**: Gradient applied within the session as a continuous check. The agent flags "we're building something that doesn't match what the blueprint says about the API contract" before the implementation is complete, not after.

---

## Choosing a Model

**Use Focus Model when**:
- Team size is 1-5, with technical leads who are also making architecture decisions
- The same person (or the same small team) will drive requirements, architecture, and implementation
- Greenfield context with high uncertainty — the value of agent-as-collaborator in requirements is highest when the problem space is being defined
- Technically sophisticated team that can self-manage quality discipline without specialized tooling

**Use Pipeline Model when**:
- Multiple teams or parallel agent execution — coordination requires explicit contracts between systems
- Audit requirements exist — the decision chain must be traceable and inspectable
- Specialized planning roles exist (dedicated PM/Intent Architect, dedicated Architect/Tech Lead) — the handoff between roles is a feature, not friction
- Scale matters more than speed of individual feature delivery

**Hybrid use**:
- Use Focus Model for design phases (requirements clarification, decomposition, initial blueprint), then generate Pipeline Model artifacts (locked specs, work orders) for scaled execution
- Use Focus Model for greenfield product decisions, Pipeline Model for scaled feature delivery once the architecture is stable

---

## Common Mistakes

### Applying Pipeline ceremony in a Coherence context

**What happens**: A solo architect creating specialized planning artifacts that will never be handed to a different system. All the ceremony of Pipeline Model, none of the scale benefits. Teams route around the overhead.

**Signal**: The person writing the PRD is the same person writing the blueprint is the same person executing the work orders. That's a Coherence context.

### Applying Coherence fluidity in a Pipeline context

**What happens**: Blueprints that reference context from earlier conversations rather than encoding it explicitly. A new agent (or a new team member) reads the blueprint and can't build from it. Drift compounds.

**Signal**: You're building the same feature across multiple teams, or the agent executing the work order wasn't part of the requirements conversation.

### Treating artifacts as optional in Focus Model

**What happens**: Focus Model doesn't require a handoff, so artifacts are never created. Then the context window resets. The fresh session reconstructs context from scratch — or doesn't, and drifts.

**Fix**: Artifacts are still required in Focus Model. They're not handoff contracts — they're survival checkpoints for context resets. Create them at stage transitions (post-requirements, post-blueprint, post-first-implementation batch).

---

## Domain-Driven Design and Implementation Models

PDLC decomposition is bounded context decomposition. Cap 2's independence test is a context boundary test. The Blueprint (Cap 3) is the domain model. This mapping is exact, not metaphorical — see [Cap-2-Decomposition.md](Cap-2-Decomposition.md) for the full DDD vocabulary table.

What changes across implementation models is *how* bounded contexts are established and documented.

### Bounded contexts in Pipeline Model

In Pipeline, each node's bounded context must be completely documented in its blueprint before the execution agent is involved. The agent was never present when the domain was modeled — it can only build within a boundary it was explicitly told exists.

This means Pipeline blueprints must answer the questions DDD's explicit context mapping answers: What is inside this bounded context? What is outside? What does the interface to adjacent contexts look like? What terms mean specifically within this context (and might mean something different elsewhere)?

The agent treating a Pipeline blueprint like an inter-system contract is correct. That is what it is. The bounded context documentation must be complete enough that a domain-naive agent — one with no exposure to your business or architectural decisions — can build within the boundary without making domain decisions of its own.

**Incompleteness signal**: If an agent executing a Pipeline work order asks domain questions ("should this validation apply before or after the database write?"), the bounded context wasn't fully modeled. That's a Cap 3 failure, not a Cap 5 failure.

### Bounded contexts in Focus Model

In Focus, the bounded context is established collaboratively between the human and agent *during* the session. The agent participates in the domain modeling — asking clarifying questions ("is user identity shared across services or owned by auth?"), proposing boundaries ("this looks like two separate contexts: pricing and entitlement"), and flagging when design decisions would violate context integrity.

This changes what the checkpoint artifact needs to capture. It's not a full domain model from first principles — it's a record of the domain decisions made in-session, sufficient for a fresh session to continue from the established context without re-litigating what's inside and outside the boundary.

**Anticorruption layers**: DDD requires anticorruption layers wherever a bounded context integrates with an external system using different semantics. In Focus Model, the agent helps identify where anticorruption is needed — flagging mismatches between the domain language in the PRD and the language of external APIs or existing systems. In Pipeline, this must be identified and documented before the agent is involved.

### The agent-as-domain-expert pattern

Both models can route work to domain-specialized agents rather than generalist coding agents. This pattern directly mirrors DDD's bounded context architecture: instead of one agent with all context, deploy agents specialized to a domain (auth agent, payment agent, reporting agent) where each operates within its bounded context and communicates with others through defined interfaces.

This pattern is most natural in Pipeline Model (bounded contexts are pre-documented, domain-expert agents receive domain-complete specs) but applies in Focus Model when a human-agent pair is working at the intersection of multiple domains and deliberately narrows the agent's focus to one context at a time.

---

## Related Documents

- [Framework-Overview.md](Framework-Overview.md) — Two Layers model (disciplines vs. technology) and seven capabilities
- [Cap-2-Decomposition.md](Cap-2-Decomposition.md) — Decomposition as bounded context design; DDD vocabulary table
- [Toolchain-Options.md](../05-Reference/Toolchain-Options.md) — How toolchain selection maps to implementation model
- [Cap-5-Execution.md](Cap-5-Execution.md) — Think/Do separation and Fresh Session Doctrine (applies to both models)
- [Glossary.md](../00-Introduction/Glossary.md) — Coherence Gradient definition

---

**Last Updated**: February 26, 2026
**Audience**: Teams, coaches, architects
**Reading Time**: 10 minutes
