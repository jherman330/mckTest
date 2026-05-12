# Brownfield Core Rules

Runtime rules for code-first PDLC documentation. Load this before task-specific
brownfield recipes; load the deeper convention and syntax guides only when a
task needs detail not covered here.

## Ground Truth

- Code is ground truth. Prose intent from READMEs, ADRs, tickets, or comments is
  hypothesis until corroborated by source evidence or explicitly labeled
  **Planned / not in code**.
- Existing artifacts are reconciled against source roots. Correct contradictions,
  tighten unsupported claims, add missing required sections, and mark uncertain
  content `[PARTIAL]` or `[UNTRACED]`.
- Planned behavior must stay isolated in clearly labeled sections. Do not mix it
  into reverse-engineered REQ/AC or specifications as shipped behavior.

## Scope Discipline

- Slice files are routing aids, not hard fences. Use them for prefix, source
  anchors, and known scope; call out meaningful source evidence that crosses the
  slice instead of silently omitting it.
- When a request says only "reverse engineer", ask whether the user wants
  Product (FRD), Design (specification), or the full brownfield pipeline.
- Run traceability as a separate step after changes to requirements,
  acceptance criteria, specifications, or diagrams.

## Load Discipline

- Load task-specific recipes first, then exact templates or examples only when
  drafting, repairing, or resolving ambiguity.
- Prefer exact files over directories. For large docs trees, read index files,
  slice files, or named artifacts first, then expand only to referenced files.
- Use `brownfield-syntax-guide.md` only for detailed mention syntax, ID formats,
  structured blocks, or authoring checklist questions.
