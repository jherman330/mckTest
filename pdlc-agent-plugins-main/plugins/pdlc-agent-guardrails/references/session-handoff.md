# Session Handoff

Protocol for maintaining continuity between agent sessions.

## On Session Start

1. Read `.agents/work/handoff.md` in the workspace root.
2. If the file is missing, create it with an empty template. Never error
   on a missing handoff file.
3. Use the contents to restore context: in-progress tasks, recent
   artifacts, known blockers, and decisions made in prior sessions.

## On Session End

Before closing the session, update `.agents/work/handoff.md` with:

| Section | Content |
|---------|---------|
| **Task Status** | What was accomplished, what remains in progress |
| **Recent Artifacts** | Paths to files created or significantly modified |
| **Blockers** | Anything that prevented progress or needs external input |
| **Context for Next Session** | Key decisions, assumptions, or state the next session needs to know |

## Handoff File Format

```markdown
# Session Handoff

## Last Updated
YYYY-MM-DD HH:MM

## Task Status
- [x] Completed task
- [ ] In-progress task

## Recent Artifacts
- `.agents/work/YYYYMMDD_HHMM-slug.md` — description

## Blockers
- Description of blocker

## Context for Next Session
- Key context item
```

## Rules

- The handoff file is a living document, not an append-only log. Replace
  stale content rather than accumulating it.
- Keep it concise. The next session's agent has limited context window —
  only include what is necessary to resume work.
- Do not include conversation transcripts or verbose logs. Link to
  artifacts in `.agents/work/` instead.
