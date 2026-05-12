# Session Strategies

Reference for structured session management within the Focus Model.
Session strategies formalize how an agent discovers, loads, and creates
checkpoint documents at the boundary of a work session.

## Strategies

### `auto` (default)

On session start, scan `.agents/work/` for checkpoint files matching the
current task. If a relevant checkpoint is found, load it and resume from
the last recorded stage. If no checkpoint is found, start fresh.

**Discovery protocol:**

1. List checkpoint files: `ls -t .agents/work/checkpoint-*.md`
2. Read the most recent candidate (up to 3)
3. Check whether the checkpoint's **Goal** line matches the current task
4. If match → load and resume from the last completed stage
5. If no match → start a fresh session (no checkpoint loaded)

**When to use:** Default for all tasks. Provides zero-friction continuity
for multi-session work without forcing the agent to guess whether prior
context exists.

### `fresh`

Ignore all prior checkpoints. Start from scratch regardless of what exists
in `.agents/work/`. Do not read `handoff.md`.

**When to use:**

- After a major scope change or pivot
- Exploratory/spike work where prior context would bias investigation
- User explicitly says "start fresh", "from scratch", "clean slate"
- When the prior approach failed and a structurally different solution is needed

**Behavior:** Skip checkpoint discovery entirely. Create a new checkpoint
document if the task warrants one (Medium Bug Fix recipe or above).

### `resume`

Require a prior checkpoint. If no matching checkpoint is found, do not
proceed — ask the user for context before starting.

**When to use:**

- Continuing a multi-session task ("pick up where we left off")
- User explicitly says "continue working on X", "resume", "where were we"
- The task references a specific prior work item by name or ID

**Behavior:**

1. Scan `.agents/work/` using the discovery protocol (same as `auto`)
2. If a matching checkpoint is found → load and resume
3. If no checkpoint is found → **stop and ask the user**:
   "I don't have a checkpoint for this task. Can you provide context
   on what was done previously and where to pick up?"

## Strategy Inference

Agents determine the strategy from natural language cues in the user's
first message:

| Signal | Strategy |
|--------|----------|
| No prior context mentioned, new task description | `auto` |
| "start fresh", "from scratch", "clean slate", "new approach" | `fresh` |
| "continue", "resume", "pick up", "where were we", "keep going" | `resume` |
| References a specific WO/task by name with continuation intent | `resume` |
| References a specific WO/task by name with restart intent | `fresh` |

If the signal is ambiguous, default to `auto`.

## Checkpoint Naming

**Format:** `checkpoint-{task-slug}-{YYYYMMDD}.md`

Examples:
- `checkpoint-api-auth-refactor-20260414.md`
- `checkpoint-drift-detection-ci-20260410.md`
- `checkpoint-wo-2-1-prompt-authoring-20260414.md`

The `handoff.md` file is a special case — it's the "last session" summary,
not tied to a specific task. It's always written on session end and always
read on session start (unless strategy is `fresh`).

## Checkpoint Structure

Every checkpoint document should contain:

```
# Checkpoint: {Task Name}

## Goal
One sentence: what "done" looks like.

## Strategy
auto | fresh | resume

## Current Stage
Which pipeline stage was last completed (e.g., "Analysis", "Implementation").

## Completed
- [list of completed steps with dates]

## Pending
- [list of remaining steps]

## Key Decisions
- [decisions made and their rationale]

## Files Modified
- [paths only, not content]

## Open Questions
- [unresolved questions for the user]
```

## Recovery Failure

When a checkpoint is loaded but the codebase has changed since it was
written (e.g., another developer or agent modified the same files):

1. Note the discrepancy in the response
2. Re-analyze the affected files
3. Update the checkpoint with current state
4. Resume from the appropriate stage (may need to back up)

Do not silently proceed with stale checkpoint data.

## Relationship to Existing Protocols

- **Context Recovery Protocol** (Focus Model SKILL.md): Session strategies
  formalize the ad-hoc recovery process into named behaviors. `auto` is
  equivalent to the existing recovery protocol. `resume` adds the
  "stop and ask" safety net. `fresh` is the explicit bypass.

- **Session Boundary Protocol** (Focus Model SKILL.md): The `handoff.md`
  read/write cycle remains unchanged. Session strategies add structure to
  *how* checkpoint discovery works beyond the handoff file.

- **Olympus ACP Sessions**: These strategies are conceptually aligned with
  Olympus ACP's `auto`/`create`/`resume` session management for CI workflows.
  The naming is intentional — teams familiar with Olympus ACP's model will
  recognize the semantics.
