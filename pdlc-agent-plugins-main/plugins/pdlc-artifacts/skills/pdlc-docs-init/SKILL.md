---
name: pdlc-docs-init
description: |
  Create the documentation tree and INDEX.md for a PDLC documentation
  project.
  Triggers: "create docs tree", "init docs",
  "set up documentation structure", "create INDEX",
  "initialize docs", "bootstrap docs folder".
---

# Docs Init

Create the folder structure and navigation hub for a PDLC documentation
project. Run once per project before any authoring or reverse-engineering
passes.

## When to Activate

- Human asks to create or initialize a docs tree
- `<docs-root>/` does not yet exist or is missing standard folders
- Human asks to "set up" or "bootstrap" PDLC-style docs for a repo

## Inputs Required

- **Docs root** (`<docs-root>`) — path where the documentation tree will
  be created (e.g., `docs/pdlc/`, `docs/project-name/`, or any path the human
  specifies)

No source root is needed for this step.

## Process

### Step 1: Create the folder structure

Create the following directories under `<docs-root>/`. Empty directories
are acceptable — INDEX.md is the only required file at this stage.

```
<docs-root>/
  slices/                    # vertical slice scope files (one per slice)
  product/
    product-overview/        # six narrative overview documents
    features/                # one FRD per feature slice
  design/
    building-blocks/         # container and component specifications
    system-diagrams/         # architecture diagrams (one perspective per file)
    features/                # one feature specification per slice
  implementation/
    work-items/              # work item files (one per work item)
  traceability/              # requirements and specification traceability matrices
```

### Step 2: Write INDEX.md

Write `<docs-root>/INDEX.md` as the human navigation hub. It must explain:

1. **What each folder holds**, including:
   - `slices/` — vertical slice scope files (used by brownfield
     workflows for evidence scoping)
   - `product/` — requirements (product overviews and FRDs)
   - `design/` — specifications and architecture diagrams
   - `implementation/` — work items for planned changes
   - `traceability/` — matrices linking claims to source code (brownfield)

2. **The Product → Design → Implementation flow** — brief description of how
   requirements feed specifications, which feed work items

3. **How traceability files are used** — spot-checking claims with
   file/line evidence; run after authoring sessions

4. **A Slices section** (initially empty or with a placeholder) — this
   section grows as slice files are created

Write in plain language; INDEX is for humans, not agents.

### Step 3: Confirm outputs

List the directories and INDEX.md path to the human for confirmation.

## Output

- `<docs-root>/` directory tree (8 folders)
- `<docs-root>/INDEX.md` — navigation hub with folder descriptions,
  pipeline flow, traceability explanation, and empty Slices section

## Verification

- All 8 folders exist (slices, product/product-overview, product/features,
  design/building-blocks, design/system-diagrams, design/features,
  implementation/work-items, traceability)
- INDEX.md covers all folder descriptions, the pipeline flow, and
  traceability usage
- No FRDs, specifications, or slice files are created in this step

## Escalation

Stop and ask the human if:
- `<docs-root>` is not specified — do not guess a path
- A file or folder at the target location would be overwritten — confirm
  before proceeding

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-index.md`

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
