---
name: pdlc-discipline-review
description: |
  Factory discipline review: check FRDs and specifications against syntax
  conventions and examples, apply must-fix corrections only.
  Triggers: "discipline review", "factory discipline", "syntax review",
  "convention check", "review syntax", "check conventions",
  "factory review".
---

# Discipline Review

Review FRDs and specifications for PDLC discipline — correct
syntax, consistent IDs, implementation-agnostic requirements, and
well-structured specifications. Do not rewrite for style alone; apply
must-fix corrections only.

## When to Activate

- Human asks for a discipline review, syntax review, or convention check
- A documentation pass is nearly complete and needs a quality check
  before it is considered done
- IDs, mention syntax, or requirement structure appear inconsistent across
  documents

**After this skill**, run `pdlc-traceability-brownfield` if any must-fix
changes touched REQ/AC or specification claims and you are maintaining
traceability matrices (RULE-TRACE-SEPARATE).

## Operating Rules

> **RULE-SINGLE-FILE** — Edit document files directly. No scratch copies
> or candidate revisions.

> **RULE-TRACE-SEPARATE** — If must-fix changes touch REQ/AC or specification
> claims, run `pdlc-traceability-brownfield` afterward.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree

No source roots are required for this skill. Discipline review operates
on documents; it does not re-examine code. If a code-grounding question
cannot be answered from the loaded documents, report it as a routing issue
for `pdlc-skeptic-pass-brownfield` or `pdlc-traceability-brownfield`.

## Process

### Step 1: Load review targets

Load review targets from the docs index and user-selected scope:
- `<docs-root>/product/features/` — FRDs in scope for this review
- `<docs-root>/product/product-overview/` — only when product narratives are in scope
- `<docs-root>/design/` — specifications referenced by the scope or changed in this pass

Use `../_references/pdlc-artifacts/brownfield-syntax-guide.md` as the
checklist. Load one exact example file for tone and structure only when the
document type is unclear.

### Step 2: Check requirements discipline

For each FRD, verify:
- Requirements are **implementation-agnostic** — no class names, API
  endpoints, or database schemas in REQ/AC
- Each AC covers **exactly one behavior** (no "and also" or compound
  criteria)
- **shall / should / may** used correctly (shall = mandatory, should =
  recommended, may = optional)
- REQ/AC IDs follow `REQ-<PREFIX>-###` / `AC-<PREFIX>-###.#` format
  consistently throughout the file

### Step 3: Check specification discipline

For each specification, verify:
- `#PascalCase` mentions refer to runtime components defined in a loaded
  specification or traceability evidence; if code verification is needed,
  report a routing issue instead of guessing
- `` `CamelOrSnakeTypes` `` mentions refer to schemas, models, or types
  defined in a loaded specification or traceability evidence; if code
  verification is needed, report a routing issue instead of guessing
- Feature specifications follow the composition-first pattern (shared
  components listed before feature-specific ones)
- No duplicated model/type definitions across specifications (reference once,
  link with backticks elsewhere)

### Step 4: Check ID consistency

Across FRDs, specifications, and any work items:
- REQ/AC IDs are consistent (no duplicate IDs, no orphaned references
  where a specification or work item cites a REQ that no longer exists)
- PREFIX is stable within each feature (no REQ-AUTH references in a
  Checkout FRD)

### Step 5: Produce an issue list

Categorize every issue found:
- **must-fix** — semantic errors: wrong modal verb, implementation detail
  in a requirement, `#Component` with no loaded specification or
  traceability match, orphaned REQ/AC cross-references
- **nice-to-have** — style improvements, wording tightening, structural
  preferences

### Step 6: Apply must-fix items only

Fix each must-fix item in place. Do not apply nice-to-have changes.
Present the nice-to-have list to the human for their discretion.

## Output

- Issue list with severity (must-fix / nice-to-have) and file paths
- In-place fixes for must-fix items only
- Summary: how many must-fix items were corrected

## Verification

- All must-fix items are corrected
- No nice-to-have changes were applied without human approval
- If any must-fix item touched REQ/AC or specification claims, a note is
  included in the output reminding the human to run traceability
  updates if applicable

## Escalation

Stop and ask the human if:
- A must-fix item requires restructuring an FRD significantly (e.g.,
  splitting a compound requirement into multiple REQs with new IDs) —
  confirm before proceeding
- A specification mentions a `#Component` that cannot be resolved from
  loaded specifications or traceability evidence; route code verification
  to `pdlc-skeptic-pass-brownfield` or `pdlc-traceability-brownfield`

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-index.md`
> **Syntax**: `../_references/pdlc-artifacts/brownfield-syntax-guide.md` — full
> brownfield checklist and ID conventions
> **Examples**: `../_references/pdlc-artifacts/examples/` — tone and structure reference

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
