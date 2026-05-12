# PDLC Drift Detection — PR Scope

## Objective

Detect specification-implementation drift in the files changed by this
pull request. Write a drift report to `drift-report.md` and post it as
a PR comment.

## Context

This project follows PDLC Cap 6 (Sync): code must match specs. Drift is
detected by comparing implementation files against their corresponding
specifications, blueprints, and documentation.

Specification locations (check in order):
1. `specs/` — behavioral specifications (BDD scenarios, acceptance criteria)
2. `docs/pdlc/` — PDLC artifacts (requirements in `requirements/`, blueprints in `foundry/`)
3. `docs/` — general documentation (API docs, architecture docs, ADRs)

If a `sync-manifest.json` exists at the project root or in a plugin directory,
use it to map features to their specification files.

## Instructions

1. Read the list of changed files from `changed-files.txt`
2. For each changed source file under `src/`:
   - Check if a corresponding spec exists under `specs/`
   - Check if PDLC artifacts reference this area in `docs/pdlc/`
   - Verify the implementation matches the specification scenarios
3. For each changed spec file under `specs/`:
   - Verify the corresponding implementation matches
4. Check if any documentation in `docs/` is affected by the code changes
   and needs updating
5. Write findings to `drift-report.md`

Report format:

```
## Drift Report — PR #[number]

### Aligned (spec = code)
- [file]: matches [spec reference]

### Drifted (spec ≠ code)
- [file]: Spec says X, code does Y
  - Recommendation: Update [code/spec], reason: [why]

### Documentation Impact
- [docs that need updating due to code changes]

### Verdict
CLEAN (no drift) | DRIFTING (action needed)
```

## Constraints

- Only check files changed in this PR — do not scan the entire repo
- If no specs/ directory exists, check only docs/
- If no specifications exist for the changed files, report "No specs found for changed files" and verdict CLEAN
- Do not create or modify specification files — only report drift
- Maximum 15 drift findings per report
