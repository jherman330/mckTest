---
name: pdlc-index-refresh
description: |
  Refresh INDEX.md — rebuild the table of contents from the filesystem
  and update the FRD-to-specification cross-reference table.
  Triggers: "refresh index", "update INDEX", "rebuild ToC",
  "index hygiene", "refresh INDEX.md", "update table of contents".
---

# Index Refresh

Rebuild `<docs-root>/INDEX.md` as a truthful navigation hub. Walks the
filesystem to discover what actually exists, rebuilds the table of
contents, and updates the FRD-to-specification cross-reference table.

Run this skill after the docs tree grows or changes — new FRDs, new
feature specifications, renamed files, or added slice files.

## When to Activate

- Human asks to refresh, rebuild, or update INDEX.md
- New FRDs or feature specifications have been added
- Slice files have been created or renamed
- INDEX.md links are stale or broken

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree

No source roots are needed. This skill operates only on the docs
filesystem.

## Process

### Step 1: Walk the filesystem

Walk `<docs-root>/` and list every markdown file under:
- `slices/` — all slice scope files (`slice-*.md`)
- `product/product-overview/` — all product overview documents
- `product/features/` — all FRDs
- `design/building-blocks/` — all container and component specifications
- `design/system-diagrams/` — all diagram files
- `design/features/` — all feature specifications
- `implementation/work-items/` — all work item files
- `traceability/` — all traceability matrices
- Top-level markdown at `<docs-root>/` (excluding INDEX.md itself)

Record only paths that actually exist — do not invent or guess files.

### Step 2: Rebuild the table of contents

Replace or update the ToC / document index in `INDEX.md` so that every
linked path exists. Use relative links consistent with the rest of the
file. Group entries the way humans browse:

| Section | Contents |
|---|---|
| **Slices (scope)** | All `slices/slice-*.md` files |
| **Product (requirements)** | Product overview documents and FRDs |
| **Design (specifications & diagrams)** | Foundation specifications and feature specifications |
| **Implementation (work items)** | Work item files |
| **Traceability** | Requirements and specification traceability matrices |

List every `slices/slice-*.md` file explicitly. Replace any orphan `scope-*.md`
files at the docs root with forward-links to their slice files.

### Step 3: Update FRD-to-specification cross-reference

Under `product/features/`, list each FRD (`*.md`).
Under `design/features/`, list each feature specification (`*.md`).

Add or update a single table in INDEX.md that maps:
- FRD path → matching feature specification path (same slug / same basename)

Call out gaps explicitly:
- FRD with no specification yet
- Specification with no FRD (or ambiguous match)

Include only rows for paths that actually exist. If naming is
inconsistent, describe the mismatch in one line rather than guessing a
pairing.

### Step 4: Consistency pass

- Keep the INDEX.md tone as a navigation hub for humans
- Verify any existing links to agent guides or getting-started docs still
  resolve correctly

## Output

- Updated `<docs-root>/INDEX.md` only

## Verification

- Every link in INDEX.md resolves to a file that exists
- Slices section lists all `slices/slice-*.md` files
- FRD-to-specification cross-reference table is present and accurate
- Gaps (FRD without specification, specification without FRD) are called out
  explicitly

## Escalation

Stop and ask the human if:
- `<docs-root>/` does not exist — create the docs tree first
- A file at the docs root has an ambiguous name that may belong in a
  different folder — ask before moving it

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-index.md`
> **Conventions**: `../_references/pdlc-artifacts/brownfield-conventions.md` — File Naming
> Conventions section

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
