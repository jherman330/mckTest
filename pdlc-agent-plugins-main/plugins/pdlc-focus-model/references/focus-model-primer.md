# Focus Model Primer

Quickstart guide to the Focus Model for agent interactions.

## Core Idea

Treat each prompt as a coherence transform. Start broad to understand, then
narrow to execute. Persist understanding in checkpoint documents so work
survives context loss and session transitions.

## Five Primitives

| Primitive | Purpose | Output |
|-----------|---------|--------|
| System prompt | Set guardrails and behavior | Session constraints |
| Analysis prompt | Think without acting | Analysis artifact |
| Action prompt | Implement from approved analysis | Code or files |
| Checkpoint document | Persist state between turns | `.agents/work/*.md` |
| REPL loop | Human-in-the-loop correction | Revised artifact |

## Think vs Do

- Analysis prompts should not write code.
- Action prompts should not re-open requirements unless blocked.
- If ambiguity appears during implementation, stop and return to analysis.

## Coherence Pipeline (7 stages)

1. Goal and requirements
2. Starting details
3. Domain context
4. Gap analysis
5. Solution design
6. Implementation plan
7. Implementation

Stages 1-4 are divergent (understand the problem). Stages 5-7 are convergent
(build the solution).

## Coherence Gate

Before moving between stages, ask:

1. Is the artifact specific enough for a fresh session?
2. Are assumptions explicit?
3. Is scope bounded?
4. Is success verifiable?

If any answer is "no", revise the artifact first.

## Context Recovery

When context drifts or a session ends:

1. Start a new session.
2. Reload checkpoint files in stage order.
3. Ask for a summary and compare to expected state.
4. Resume from last completed stage.

Conversations are disposable; artifacts carry continuity.
