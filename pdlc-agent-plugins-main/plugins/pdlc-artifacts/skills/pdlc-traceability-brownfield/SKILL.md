---
name: pdlc-traceability-brownfield
description: |
  Update or audit traceability matrices linking requirements and
  specifications to source code evidence, in brownfield documentation
  projects.
  Triggers: "update traceability", "traceability audit",
  "traceability matrices", "link requirements to code",
  "link specifications to code", "traceability update",
  "audit traceability".
---

# Traceability — Brownfield

Maintain traceability matrices that link requirements and specifications to
source code evidence. This skill is the **exclusive owner** of
`<docs-root>/traceability/` — no other brownfield skill modifies these
files (RULE-TRACE-SEPARATE).

Two modes:

- **Update mode** — run after any session that changes REQ/AC or
  specifications. Full reconciliation against code, decision gate per
  sub-section.
- **Audit mode** — lighter spot-check for mid-sprint hygiene. Run after
  refactors or before release when matrices may have drifted.

## When to Activate

**Update mode:** Run after completing any of:
- `pdlc-foundation-specifications-brownfield` (diagrams, containers, components modes)
- `pdlc-product-brownfield`, `pdlc-design-brownfield`
- `pdlc-skeptic-pass-brownfield`

Product-overview-only changes are a traceability no-op unless related
FRDs or specifications also changed. Diagram-only changes are a no-op
unless they alter or expose specification claims.

**Audit mode:** Run when matrices are present but may be stale — after a
refactor, before a release, or when [PARTIAL]/[UNTRACED] entries have accumulated.

**Choose mode based on context:** if REQ/AC or specifications changed this
session → update mode; if standalone hygiene request → audit mode. Treat
product-overview-only and diagram-only changes as no-op unless they alter
or expose FRD/specification claims.

## Operating Rule

> **RULE-BROWNFIELD** — Code is ground truth. Traceability entries report
> what code evidence exists, not what was claimed.

This skill is the exclusive owner of files under `<docs-root>/traceability/`
per RULE-TRACE-SEPARATE. All other skills defer to it.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Source root(s)** (`<src-roots>`) — one or more source code paths
- **Slice file(s)** — one or more `<docs-root>/slices/slice-<slug>.md` that
  confirm code anchors and PREFIXes for this pass

## Update Mode Process

Run the sub-sections below that match the artifacts changed in this
session. Skip sub-sections whose artifacts are unchanged.

### Specification traceability

When specifications under `<docs-root>/design/` exist or have changed:

1. Load `<docs-root>/traceability/specification-traceability.md` (or create
   if missing) following `../_references/pdlc-artifacts/traceability/specification-traceability-brownfield.md`
2. For each specification changed this session, update its traceability rows:
   - Use [TRACED][PARTIAL][UNTRACED] status markers with file+line evidence
   - Write a short derivation sentence per row
   - Keep Coverage Report tables at the top of the file accurate
3. Only add or adjust matrix rows for specifications that belong to the named
   slice(s)

### Requirements traceability

When FRDs under `<docs-root>/product/features/` contain REQ/AC that
exist or have changed:

1. Load `<docs-root>/traceability/requirements-traceability.md` (or
   create if missing) following
   `../_references/pdlc-artifacts/traceability/requirements-traceability.md`
2. For each REQ/AC changed this session, update its traceability row:
   - Every row must have [TRACED][PARTIAL][UNTRACED] status and code evidence
   - Prefer relative links to files and line ranges
3. Only add or adjust rows for REQ/AC that belong to the named slice(s)

### Shared rules for update mode

- Mark [PARTIAL]/[UNTRACED] honestly where code paths are unclear or missing
- If a specification or FRD row no longer applies, document the source-doc
  dependency and route back to the owning source-document skill first
- If a broken claim requires fixing the FRD/specification: document the
  dependency in the session summary, stop traceability edits for that row,
  fix the source doc through its owning skill, then rerun traceability

## Audit Mode Process

1. Load `<docs-root>/traceability/specification-traceability.md` and
   `<docs-root>/traceability/requirements-traceability.md`
2. For each [PARTIAL] or [UNTRACED] entry, attempt to resolve:
   - **Upgrade to [TRACED]** — find new file+line evidence in `<src-roots>`
   - **Source claim needs narrowing** — document the dependency and route
     back to the owning source-document skill; do not edit the source doc here
   - **Mark deferred** — add explicit reason if no resolution is possible
     this session
3. Update Coverage Report tables at the top of each file
4. Produce a summary: how many [PARTIAL]/[UNTRACED] entries were resolved,
   deferred, or routed as source-document dependencies

## Output

**Update mode:**
- Updated `<docs-root>/traceability/specification-traceability.md` (if
  specifications changed)
- Updated `<docs-root>/traceability/requirements-traceability.md` (if
  REQ/AC changed)
- Summary of rows added/updated

**Audit mode:**
- Updated traceability files with [PARTIAL]/[UNTRACED] entries resolved or deferred
- Summary of status changes

## Verification

- Only files under `<docs-root>/traceability/` are modified
- Every new or updated row has [TRACED]/[PARTIAL]/[UNTRACED] status and at least one
  file+line citation
- Coverage Report tables are updated
- FRD and specification files are NOT modified by this skill. Broken source
  claims are reported as dependencies for the owning source-document skill.

## Escalation

Stop and ask the human if:
- A traceability row requires changing the FRD or specification — report
  the source-document dependency and ask whether to route to the owning skill
- The scope of the pass is unclear (multiple slices with overlapping
  PREFIXes) — confirm which rows to update

## Reference

> **Recipes**: `../_references/pdlc-artifacts/recipes/brownfield-traceability.md`
> **Guides**: `../_references/pdlc-artifacts/traceability/requirements-traceability.md` and
> `../_references/pdlc-artifacts/traceability/specification-traceability-brownfield.md`
> **Conventions**: `../_references/pdlc-artifacts/brownfield-conventions.md` — Operating
> Rules (RULE-TRACE-SEPARATE) and Status Markers sections

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
