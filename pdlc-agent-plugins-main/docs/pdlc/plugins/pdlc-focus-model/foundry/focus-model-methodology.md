# Focus Model Methodology Blueprint

## Design

`pdlc-focus-model` is a lightweight instruction-only plugin with:

- one canonical skill: `skills/pdlc-focus-model/SKILL.md`
- supporting references under `references/`

## Session Boundary Protocol

Session continuity across agent sessions is maintained via a `handoff.md`
file in the agent working directory (`.agents/work/handoff.md`).

**On session start:** If `handoff.md` exists, the agent reads it to recover
context from the previous session — what was in progress, what decisions
were made, and what files were touched. This replaces cold-start context
gathering with a warm handoff.

**On session end:** The agent writes (or overwrites) `handoff.md` with a
structured summary containing:

- **What was worked on** — active tasks and their scope
- **What was completed** — finished deliverables and their locations
- **Key decisions made** — design choices, trade-offs accepted, user directives
- **Files modified** — paths of files created, edited, or deleted

The handoff document is distinct from checkpoint documents (which capture
point-in-time state for recovery). Checkpoints are append-only breadcrumbs;
the handoff is a rolling summary that always reflects the latest session
state. The handoff file is git-ignored (lives under `.agents/work/`).

## Failure Modes Taxonomy

The Focus Model identifies eight failure modes that degrade agent coherence.
The skill provides corrective guidance for each.

| # | Failure Mode | Description |
|---|-------------|-------------|
| 1 | **Premature Action** | Acting before understanding the problem — writing code before articulating what needs to change and why. |
| 2 | **Context Drift** | Gradually losing sight of the original objective as the agent processes new information or encounters tangential concerns. |
| 3 | **Scope Creep** | Expanding the task boundary beyond what was requested, often disguised as "while we're here" improvements. |
| 4 | **Analysis Paralysis** | Over-analyzing without transitioning to action — the Think phase never yields to Do. |
| 5 | **Cargo Cult Process** | Applying heavyweight methodology to trivial tasks, adding ceremony without value. |
| 6 | **Lost Checkpoint** | Failing to record progress, making it impossible to recover context after an interruption or session boundary. |
| 7 | **Echo Chamber** | Reinforcing initial assumptions without seeking disconfirming evidence or alternative interpretations. |
| 8 | **Fragmented Context** | Spreading relevant information across too many locations without a coherent summary, forcing repeated re-reading. |

## Coherence Gate Reconciliation

The Focus Model uses two distinct gate types that serve different boundaries:

- **Think→Do transition gate (SKILL.md):** Three questions asked before
  moving from analysis to implementation: (1) Can you state the problem in
  one sentence? (2) Can you list the files you will touch? (3) Can you
  describe a success test? This gate prevents Premature Action.

- **Stage transition gate (Primer):** Four questions asked at fresh session
  start or major phase shifts: (1) Is the task specific enough to act on?
  (2) Are assumptions explicit? (3) Is scope bounded? (4) Is success
  verifiable? This gate prevents Context Drift and Scope Creep at session
  boundaries.

Both gates are correct and complementary. The Think→Do gate governs the
boundary within a work unit; the stage transition gate governs the boundary
between sessions or phases.

## Architecture Decisions

1. Keep methodology separate from domain concerns (data, agentic AI, or platform-specific workflows).
2. Preserve reusable triggers (`focus model`, `think vs do`, `context recovery`).
3. Use plugin dependencies (`depends_on`) from consumers instead of duplicating
   content.
