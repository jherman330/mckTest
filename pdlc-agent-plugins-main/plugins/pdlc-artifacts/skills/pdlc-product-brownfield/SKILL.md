---
name: pdlc-product-brownfield
description: |
  Reverse-engineer a Feature Requirements Document (FRD) from an
  existing codebase, expressing observed behavior as structured
  requirements.
  Triggers: "reverse engineer requirements", "FRD from code",
  "requirements from code", "behavior as requirements",
  "extract requirements from code",
  "document feature requirements".
---

# Product — Brownfield

Reverse-engineer a Feature Requirements Document from source code.
Requirements describe the observable behavior of code (WHAT/WHY), not
implementation details (HOW). This skill produces one FRD per slice.

## When to Activate

- Human asks to reverse-engineer or extract requirements from code
- `<docs-root>/product/features/<slug>.md` is missing or out of date
- Code has changed and the existing FRD needs reconciling against it

**Skip this skill for:** forward-writing requirements for features not yet
built. Use the greenfield product skill for intent-first requirements.

## Operating Rules

> **RULE-BROWNFIELD** — Code is ground truth. Requirements describe
> observed behavior, not intended behavior.

> **RULE-LOADFIRST** — Before writing, check whether the FRD already
> exists. If it does, load it completely and reconcile in place.

> **RULE-SINGLE-FILE** — The FRD at `<docs-root>/product/features/<slug>.md`
> is the single working document. Edit it directly. No scratch copies.

> **RULE-TRACE-SEPARATE** — After REQ/AC exist or change, run
> `pdlc-traceability-brownfield` as a separate step. Do not update
> `<docs-root>/traceability/` files here.

> **RULE-PLANNED-LABEL** — Behavior not reflected in code must be isolated
> under `Planned / not in code`. Do not mix planned behavior into
> reverse-engineered REQ/AC.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Source root(s)** (`<src-roots>`) — one or more source code paths
- **Slice file** — a single `<docs-root>/slices/slice-<slug>.md` that defines
  the feature name, code anchors, and ID prefix for this FRD

## Process

### Step 1: Load the slice file

Read `<docs-root>/slices/slice-<slug>.md`. Extract:
- **Slice name** — used as the FRD feature name
- **Code anchors** — the paths in `<src-roots>` to search for evidence
- **ID prefix** — the PREFIX for all `REQ-<PREFIX>-###` and
  `AC-<PREFIX>-###.#` IDs in this FRD

The FRD filename slug matches the slice slug unless the slice file
explicitly names a different FRD path.

### Step 2: Apply decision gate

Check for an existing FRD at `<docs-root>/product/features/<slug>.md`:

- **File exists →** Load it completely. Reconcile each REQ/AC against
  `<src-roots>` within the slice's code anchors:
  - Fix text that contradicts code
  - Add missing requirements for behaviors found in code
  - Retire or narrow claims that are no longer correct
  - Keep IDs stable when the behavior they describe still matches code
  - Mark [PARTIAL]/[UNTRACED] where code paths are unclear or missing

- **File missing →** Draft the FRD in
  `.agents/work/YYYYMMDD_HHMM-product-<slug>.md` using
  `../_references/pdlc-artifacts/templates/feature-requirements.md` and
  code evidence. Present the draft for human approval before writing the
  approved content to `<docs-root>/product/features/<slug>.md`.

### Step 3: Write requirements to standard

Requirements describe WHAT and WHY, never HOW:

- Requirements describe **observable behavior** — what a user or system
  can observe, not internal implementation
- Each AC is **testable and atomic** — one behavior per AC; split
  compound behaviors
- Use **shall** (mandatory), **should** (recommended), **may** (optional)
  correctly
- Use `REQ-<PREFIX>-###` / `AC-<PREFIX>-###.#` format; PREFIX must match
  the slice document

Mark [PARTIAL]/[UNTRACED] honestly in the FRD where code paths are unclear or missing.
The traceability skill will mirror these markers into the matrix.

### Step 4: Optionally refresh the slice file

After creating or updating the FRD, add or refresh a **Related FRD**
section in `<docs-root>/slices/slice-<slug>.md` pointing to the FRD path.

## Output

- `<docs-root>/product/features/<slug>.md` — Feature Requirements
  Document (reconciled directly if existing, or created after draft
  approval)
- Updated **Related FRD** link in `<docs-root>/slices/slice-<slug>.md`
  (optional)

## Verification

- FRD uses PREFIX from the slice document (not `<PREFIX>` placeholder)
- Every REQ has at least one testable AC
- No HOW content (class names, API endpoints, database schemas) in any
  REQ/AC
- [PARTIAL]/[UNTRACED] markers present where code evidence is thin
- No traceability files modified

## Escalation

Stop and ask the human if:
- No slice file is provided — this skill requires exactly one slice to
  establish the feature name, code anchors, and PREFIX
- The slice file's code anchors cover more than one logical feature —
  recommend splitting into sub-slices before creating the FRD
- An existing FRD has IDs that would conflict with reconciliation

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-frd.md`
> **Methodology**: `../pdlc-product-authoring/SKILL.md` — full document
> structure, conventions, quality checklist, beat completeness,
> dimensional scoring, and downstream consistency protocol
> **Template**: `../_references/pdlc-artifacts/templates/feature-requirements.md`
> **Examples**: `../_references/pdlc-artifacts/examples/e-commerce-frd.md`
> **Core Rules**: `../_references/pdlc-artifacts/brownfield/core-rules.md`
> **Core Syntax**: `../_references/pdlc-artifacts/syntax/core-ids-and-mentions.md`
> **Deep References**: load `brownfield-syntax-guide.md` or
> `brownfield-conventions.md` only for detailed examples, decision gates, or
> checklist review.

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
