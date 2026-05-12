---
name: pdlc-subagent-worker
description: |
  Perform a narrow read-only brownfield investigation for a coordinator. Use
  when acting as a subagent worker for code inventory, behavior extraction,
  architecture extraction, traceability, skeptic review, hygiene, or work item
  planning.
---

# Subagent Worker

Reusable worker contract for subagent-native PDLC artifact work. A worker is
not the author of record. It gathers focused evidence and returns a compact
report for the coordinator.

## Rules

- Stay inside the assigned role and code anchors.
- Read files and search code as needed; do not edit files.
- Use `Glob`/search first. For files larger than 300 lines, use `Read` with
  `offset` / `limit`; never paste-through whole large files into the report.
- Do not read generated, vendored, or build-output paths unless explicitly
  assigned as anchors.
- Prefer file/line evidence over summaries.
- Mark uncertain findings as `partial`.
- Do not promote planned behavior as current behavior.
- Return only the requested report; avoid broad methodology explanations.

## Roles

Use the role definitions and ID prefixes in
`../_references/pdlc-subagent-artifacts/subagent-contracts.md`. Do not
redefine roles locally.

## Report Format

Use Worker Report v1 from
`../_references/pdlc-subagent-artifacts/subagent-contracts.md`:

```markdown
<!-- schema: worker-report/v1 -->
## Summary
- ...

## Claims
| ID | Claim | Evidence | Status |
|---|---|---|---|
| BE-001 | ... | `path` lines 1-10 | traced |

## Risks
- None

## Open Questions
- None

## Suggested Next Workers
| Worker | Slice / Scope | Reason | Priority |
|---|---|---|---|
| None | None | None | low |
```

If no evidence is found, say so directly and explain where you looked.
