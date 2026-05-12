# Brownfield Traceability Recipe

Load `brownfield-operating-rules.md` first.

This recipe is owned by `pdlc-traceability-brownfield`. It is the
exclusive path for modifying files under `<docs-root>/traceability/`.

## Update Mode

Run after any session that changes FRDs, specifications, or
skeptic-pass corrections. Product-overview-only changes are a no-op
unless related FRDs/specifications also changed. Diagram-only changes are
a no-op unless they alter or expose specification claims.

Inputs:

- `<docs-root>/slices/slice-*.md`
- Changed FRDs under `<docs-root>/product/features/`
- Changed specifications/diagrams under `<docs-root>/design/`
- Source roots: `<src-roots>`

Update only rows belonging to the named slice(s).

### Specification Traceability

Update or create `<docs-root>/traceability/specification-traceability.md`.
For each changed specification, record:

- [TRACED]/[PARTIAL]/[UNTRACED] status
- File and line evidence
- Short derivation sentence
- Accurate coverage report totals

### Requirements Traceability

Update or create `<docs-root>/traceability/requirements-traceability.md`.
For each changed REQ/AC, record:

- [TRACED]/[PARTIAL]/[UNTRACED] status
- File and line evidence
- Accurate coverage report totals

## Audit Mode

Use after refactors or before release. For each [PARTIAL] or [UNTRACED]
entry, either upgrade with evidence, report a source-claim dependency for
the owning skill, or mark deferred with an explicit reason.

## Source-Document Dependency

If a traceability row reveals a bad FRD or specification claim, do not fix
that source document inside this recipe. Document the dependency, route
back to the owning source-document skill, then rerun traceability after
the source claim is corrected.

## Outputs

- Updated traceability files only
- Summary of rows added, updated, upgraded, deferred, or routed as
  source-claim dependencies
- Source-doc fix dependencies that must be handled outside this recipe
