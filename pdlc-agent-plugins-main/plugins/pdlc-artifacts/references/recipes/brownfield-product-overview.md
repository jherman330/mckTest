# Brownfield Product Overview Recipe

Load `brownfield-operating-rules.md` first.

Use when shipping behavior exists under `<src-roots>` and the goal is to
infer executive-readable product context from code evidence.

## Inputs

- Docs root: `<docs-root>/`
- Source roots: `<src-roots>`

## Additional Context

- Optional slice files for known anchors, boundaries, journeys, or naming
- Existing README/docs, runbooks, support notes, or architecture notes that help
  frame code-grounded product context

## Decision Gate

For each product overview document under
`<docs-root>/product/product-overview/`:

- **File exists** — Load it, preserve still-valid prose, and reconcile
  against code evidence.
- **File missing** — Draft under `.agents/work/` using the matching
  product-overview template and write only after approval.

## Evidence Sources

Use `<src-roots>` as the evidence scope. If slice files are supplied, inspect
their code anchors first. Corroborate prose with entrypoints, public APIs,
auth/role code, configuration, telemetry, logs, tests, infrastructure, and
README/docs only when supported by code.

## Writing Rules

- Keep language executive-readable.
- Cite source files for significant claims.
- Mark uncertain inferences [PARTIAL].
- Leave sparse sections sparse instead of inventing product intent.

## Outputs

- Reconciled or approved product overview documents
- Evidence summary listing key source files
- Source roots used, plus any slice file(s) supplied as additional context
