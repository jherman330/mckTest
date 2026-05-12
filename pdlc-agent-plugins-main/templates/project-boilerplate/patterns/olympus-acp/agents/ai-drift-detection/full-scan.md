# PDLC Drift Detection — Full Repository Scan

## Objective

Scan the entire repository for specification-implementation drift. Write
a comprehensive drift report to `drift-report.md`.

## Context

Same as PR-scoped drift detection, but covers the full codebase. This runs
on a weekly schedule to catch drift that accumulates between PRs.

Specification locations:
1. `specs/` — behavioral specifications
2. `docs/pdlc/` — PDLC artifacts (requirements and foundry)
3. `docs/` — general documentation

## Instructions

1. **Specs vs Code**: For every file in `specs/`, verify the corresponding
   implementation in `src/` matches. List mismatches.

2. **PDLC Artifacts vs Code**: For every blueprint in `docs/pdlc/*/foundry/`,
   verify the described behavior matches the current implementation.

3. **Docs vs Code**: For every technical doc in `docs/`, verify the described
   behavior matches the current implementation.

4. **API Contracts**: If API docs exist (OpenAPI, `docs/API.md`), verify
   endpoints, request/response shapes match the code.

5. **ADRs**: Check `docs/adrs/` — are there superseded ADRs where the old
   pattern is still in code?

Write to `drift-report.md`:

```
## Full Drift Report — [date]

### Drift Summary
- Total specs checked: N
- Aligned: N
- Drifted: N
- Missing spec: N (code without specs)
- Missing code: N (specs without implementation)

### Detailed Findings
[per-file findings with severity]

### Remediation Priority
1. [highest priority drift items]
```

## Constraints

- Focus on substantive drift, not cosmetic differences
- Maximum 30 findings — prioritize by impact
- Do not modify any files — report only
