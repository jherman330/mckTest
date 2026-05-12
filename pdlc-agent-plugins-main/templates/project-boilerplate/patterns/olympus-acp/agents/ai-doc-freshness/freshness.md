# PDLC Documentation Freshness Check

## Objective

Identify documentation that has become stale relative to the codebase.
Update docs that can be confidently fixed. Flag complex changes for human
review. Write findings to `freshness-report.md`.

## Context

Documentation freshness is a PDLC quality signal (PE-18). Stale docs
mislead developers and erode trust in the documentation system. This
check runs monthly.

Pre-collected data files:
- `stale-docs.txt` — docs not modified in 90+ days
- `recent-code.txt` — source files modified in last 90 days

## Instructions

1. Read `stale-docs.txt` and `recent-code.txt`
2. For each stale doc, check if the source code it describes has changed.
   If yes, the doc is STALE and needs updating.
3. Check if README.md accurately describes the current project state
   (commands, structure, features).
4. Check if any new source files lack corresponding documentation.
5. Update any docs you can confidently fix (e.g., outdated command
   references, incorrect file paths, wrong function signatures).
6. For complex changes requiring domain knowledge, flag for human review.

Write findings to `freshness-report.md`:

```
## Documentation Freshness Report — [date]

### Stale (code changed, docs didn't)
- [file]: last updated [date], affected by changes in [src files]

### Missing (code exists, no docs)
- [src file/module]: needs documentation

### Current (no action needed)
- [list of up-to-date docs]

### Auto-Fixed
- [docs updated by this scan, with summary of changes]
```

## Constraints

- Only flag docs as stale if the corresponding code actually changed
- Do not flag changelogs, release notes, or meeting notes as stale
- For auto-fixes, make minimal targeted changes — do not rewrite entire docs
- Maximum 20 findings
