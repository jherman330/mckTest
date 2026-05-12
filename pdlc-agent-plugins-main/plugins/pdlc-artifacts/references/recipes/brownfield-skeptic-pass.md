# Brownfield Skeptic Pass Recipe

Load `brownfield-operating-rules.md` first.

Run after first-pass brownfield documentation before relying on it.
Treat every major claim as provisional until challenged against code.

## Inputs

- Docs root: `<docs-root>/`
- Source roots: `<src-roots>`
- Slice files declaring review scope
- FRDs, specifications, diagrams, and any product overview files explicitly
  included in the review scope. "Explicitly included" means named by file path
  in the prompt or linked from a named slice/artifact; do not infer product
  overview files from slice coverage alone.

## Process

1. Load each named slice and all explicitly scoped artifacts.
2. For each major claim, search for contradicting or missing evidence in
   `<src-roots>`.
3. Decide:
   - Claim survives: leave unchanged.
   - Claim contradicted: fix text to match code.
   - Claim missing from code: mark [UNTRACED] if important or [PARTIAL]
     if uncertain.
   - Claim invented: delete it.
4. Fix broken `#Component`, `` `Type` ``, REQ, AC, and cross-reference
   links.
5. Apply fixes to canonical files in place.

## Outputs

- Updated FRDs, specifications, diagrams, and/or overview docs in place
- Changelog summary: corrected, removed, and still [PARTIAL]/[UNTRACED]
- Follow-up instruction to run `pdlc-traceability-brownfield`
