# Brownfield Bootstrap, Slice, And Index Recipes

Load `brownfield-operating-rules.md` first.

## Session Bootstrap

Confirm:

- Docs root: `<docs-root>/`
- Source roots: `<src-roots>`
- Mode: brownfield/code-first
- Slice file(s): `<docs-root>/slices/slice-<slug>.md`

Acknowledge that code is ground truth and that first-pass docs require a
skeptic pass before they are relied on.

## Create Docs Tree

Create missing structure under `<docs-root>/`:

- `slices/`
- `product/product-overview/`
- `product/features/`
- `design/building-blocks/`
- `design/system-diagrams/`
- `design/features/`
- `implementation/work-items/`
- `traceability/`

Write or update `<docs-root>/INDEX.md` as the human navigation hub.

## Establish Vertical Slice Scope

Create or update `<docs-root>/slices/slice-<slug>.md`. Missing slice
files are drafted under `.agents/work/` and written only after approval.

Required slice content:

- Slice name
- In scope
- Out of scope
- Code anchors
- ID prefix
- User journey flows, or an explicit non-user-facing note
- Toggle/configuration matrix, or an explicit no-toggle note
- `agent_sections` front matter for core vs reference sections

## Refresh INDEX

Rebuild ToC from actual files under `<docs-root>/`. Include slice files,
Product, Design, Implementation, and Traceability folders. Add an FRD to
feature-specification cross-reference table and call out missing pairs.

## Discipline Review

Review FRDs and specifications for must-fix syntax and convention issues:

- Requirements remain WHAT/WHY, not HOW.
- Acceptance criteria are atomic and testable.
- Specifications use code-grounded `#Component` and `` `Type` `` mentions.
- IDs are consistent across FRD, specification, work items, and
  traceability.

Apply must-fix corrections only. If REQ/AC or specification claims change,
run `pdlc-traceability-brownfield` afterward.
