---
name: pdlc-focus-model
description: |
  Meta-methodology for structuring agent interactions as progressive
  coherence transformation. Right-sizes structure to task complexity.
  Triggers: "focus model", "think vs do", "coherence pipeline",
  "context recovery", "right-size", "assembly recipe", "coherence gate".
---

# Focus Model Skill

Structure agent interactions as progressive coherence transformation -
matching the depth of process to the complexity of the task.

## When to Activate

- User mentions focus model, coherence pipeline, or context recovery
- Agent needs to right-size structure for a task
- Session context has degraded and needs recovery
- User asks "how should I approach this?" for a complex task

## The 5 Primitives

Every agent interaction is built from five primitives:

| Primitive | Purpose | Artifact |
|-----------|---------|----------|
| System Prompt | Set identity, constraints, domain | None (session config) |
| Analysis Prompt | Think without acting - understand the problem | Checkpoint document |
| Action Prompt | Act on understood problem - implement | Code/files |
| Checkpoint Document | Persist understanding between turns | `.agents/work/` file |
| REPL Loop | Iterative refinement cycle | Updated artifacts |

> **Reference**: Load `../_references/pdlc-focus-model/focus-model-primer.md`
> for full primitive definitions and the coherence pipeline.

## Assembly Recipes

Match process depth to task complexity:

| Recipe | When to Use | Steps |
|--------|-------------|-------|
| One-Shot Prompt | Trivial fix, typo, rename | Action prompt only |
| Small In-Flight Fix | Bug fix, small feature | Analysis -> Action |
| Medium Bug Fix | Multi-file change, needs investigation | Analysis -> Checkpoint -> Action -> Verify |
| Full Pipeline | Architecture change, new system | All 7 coherence stages with checkpoints |

> **Reference**: Load `../_references/pdlc-focus-model/focus-model-templates.md`
> for complete templates for each recipe and all 7 pipeline stages.

## Think vs. Do Separation

The core discipline: never think and act in the same step.

- **Think step**: Read, analyze, plan. Output is a checkpoint document.
- **Do step**: Implement from the checkpoint. Output is code/files.
- **Never**: Start implementing while still analyzing. If you catch
  yourself writing code during analysis, stop and checkpoint first.

## Coherence Gate

Before transitioning from Think to Do, verify:

1. Can I state the problem in one sentence?
2. Can I list the files I will change?
3. Can I describe the test that proves success?

If any answer is "no" -> more analysis needed. Do not proceed.

## Failure Modes

| Mode | Symptom | Correction |
|------|---------|------------|
| Premature Action | Writing code before understanding the problem | Stop. Write a checkpoint document first. |
| Context Drift | Losing track of the original goal mid-implementation | Re-read the checkpoint. Restate the goal. |
| Scope Creep | Adding features not in the original analysis | Check the checkpoint scope. Defer extras. |
| Analysis Paralysis | Analyzing without converging on a plan | Set a time limit. Force a checkpoint. |
| Cargo Cult Process | Running all 7 stages for a typo fix | Right-size: use the appropriate recipe. |
| Lost Checkpoint | Proceeding without persisting analysis | Always write to `.agents/work/` before acting. |
| Echo Chamber | Restating inputs without adding insight | Each stage must add something the input lacked. |
| Fragmented Context | Spreading analysis across conversation turns | Consolidate into a single checkpoint document. |

## Context Recovery Protocol

When resuming work after a break or context loss:

1. List files in `.agents/work/` sorted by date
2. Read the most recent checkpoint document
3. Verify it matches the current codebase state
4. Resume from the appropriate pipeline stage

> **Reference**: Load `../_references/pdlc-focus-model/focus-model-primer.md`
> for the full 7-stage Coherence Pipeline and context recovery details.

### Session Boundary Protocol

On **session start**, read `.agents/work/handoff.md` if it exists. A missing
file is normal (first session or deliberate reset). Use the content to
recover context: what was being worked on, what's pending, key decisions.

On **session end** (before final response), update `.agents/work/handoff.md`:
- What was worked on this session
- What was completed vs still pending
- Key decisions made and their rationale
- Files modified (paths only, not content)

This is a lightweight summary - not a substitute for full checkpoint
documents written during analysis stages.

## Session Strategy

Determine session strategy from the user's opening message:

| Signal | Strategy | Behavior |
|--------|----------|----------|
| New task, no prior context mentioned | `auto` | Scan for matching checkpoints; load if found, else start fresh |
| "start fresh", "from scratch", "clean slate" | `fresh` | Skip all checkpoint discovery; start from zero |
| "continue", "resume", "pick up where we left off" | `resume` | Require a prior checkpoint; ask user if none found |

**Checkpoint discovery** (`auto` and `resume`):

1. `ls -t .agents/work/checkpoint-*.md | head -5`
2. Read the most recent candidate's **Goal** line
3. If the goal matches the current task → load and resume
4. If no match → `auto` starts fresh; `resume` asks the user

**Checkpoint naming**: `checkpoint-{task-slug}-{YYYYMMDD}.md`

If the signal is ambiguous, default to `auto`.

> **Reference**: Load `../_references/pdlc-focus-model/session-strategies.md`
> for full protocol details, checkpoint structure, and recovery failure handling.

Reference paths use installed locations under
`../_references/pdlc-focus-model/`. In a source checkout, the same files live
under `plugins/pdlc-focus-model/references/`.
