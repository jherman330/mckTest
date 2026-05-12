---
name: pdlc-skeptic-pass-brownfield
description: |
  Second reverse-engineering review: falsify documentation claims
  against source code and correct or remove what doesn't hold.
  Triggers: "skeptic pass", "second review", "falsify docs",
  "quality gate", "challenge claims", "second pass",
  "verify docs against code".
---

# Skeptic Pass — Brownfield

Quality gate for brownfield documentation. Treat all existing documents
as provisional and attempt to falsify every major claim against source
code. Fix or delete what doesn't hold; mark the rest with [PARTIAL]/[UNTRACED].

This is not an optional polish step — run it after every first-pass
documentation session before relying on the docs.

## When to Activate

- Human asks for a skeptic pass, second review, or quality gate
- A first-pass documentation session (`pdlc-product-brownfield`,
  `pdlc-design-brownfield`, `pdlc-product-overview-brownfield`, etc.)
  has just completed
- Documents have been in place for a while and code has changed

**After this skill completes**, always run `pdlc-traceability-brownfield`
to update traceability matrices to match the corrected documents
(RULE-TRACE-SEPARATE).

## Operating Rules

> **RULE-BROWNFIELD** — Code is ground truth. A document claim that
> cannot be grounded in code must be fixed, deleted, or marked [PARTIAL]/[UNTRACED].

> **RULE-SINGLE-FILE** — Edit the existing document files directly. No
> scratch copies or candidate drafts.

> **RULE-TRACE-SEPARATE** — This skill does not update traceability
> files. Run `pdlc-traceability-brownfield` after this skill completes.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Source root(s)** (`<src-roots>`) — one or more source code paths
- **Slice file(s)** — one or more `<docs-root>/slices/slice-<slug>.md` that
  declare the scope for this review

## Process

### Step 1: Establish review scope

Read each named slice file. Load the FRDs, specifications, and diagrams
explicitly referenced by those slices, then expand only to directly linked
artifacts needed to falsify a claim:
- `<docs-root>/product/features/<slug>.md`
- `<docs-root>/design/features/<slug>.md`
- `<docs-root>/design/building-blocks/` — specifications referenced by the slice
- `<docs-root>/design/system-diagrams/` — diagrams scoped to the slice
- `<docs-root>/product/product-overview/` — if in scope for this review

### Step 2: Falsify each major claim

For each major claim in the loaded documents (responsibility, API
contract, data model, user-visible behavior, deployment boundary):

1. Search `<src-roots>` for **contradicting or missing evidence**
2. Determine the outcome:
   - **Claim survives** — leave it unchanged
   - **Claim contradicted** — fix the document text to match code
   - **Claim missing from code** — mark [UNTRACED] if important, [PARTIAL] if uncertain
   - **Claim invented** — delete it

3. While reviewing:
   - Tighten cross-references and IDs where you split or merge
     requirements
   - Fix `#` or backtick mentions that reference components not found
     in code
   - Narrow overstated responsibilities in component or container
     specifications

### Step 3: Apply fixes in place

Edit the source document files directly (RULE-SINGLE-FILE). Do not create
new versions or copies. Every fix is applied to the canonical file.

### Step 4: Produce a changelog summary

Write a concise changelog of what was corrected, what was removed, and
what stayed [PARTIAL]/[UNTRACED] with a brief rationale for each retained marker.

Deliver this summary to the human before the session closes.

## Output

- Updated FRDs, specifications, and diagrams (in place) — only the files
  covered by the named slices
- A short **changelog summary**: corrections made, deletions, and
  remaining [PARTIAL]/[UNTRACED] markers with rationale

## Next Step

Run `pdlc-traceability-brownfield` after this skill to update traceability
matrices to match the corrected documents.

## Verification

- Every major claim in the covered documents has been checked against
  `<src-roots>`
- No invented claims remain without [PARTIAL]/[UNTRACED] markers
- Changelog summary lists what was fixed, what was removed, and what
  stayed uncertain
- No traceability files under `<docs-root>/traceability/` were modified
  by this skill

## Escalation

Stop and ask the human if:
- A major claim cannot be resolved (no evidence for or against) — mark
  [PARTIAL] and note the specific code path that is unclear; ask the human
  whether to defer
- A fix would require significant restructuring of an FRD (e.g.,
  splitting a requirement into two) — confirm before proceeding

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-skeptic-pass.md`
> **Conventions**: `../_references/pdlc-artifacts/brownfield-conventions.md` — Operating
> Rules and Status Markers sections

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
