# Brownfield Operating Rules

Shared rules for all brownfield/code-first recipes.

- **RULE-BROWNFIELD** — Code is ground truth. Treat prose intent as
  hypothesis until corroborated by code or explicitly labeled planned.
- **RULE-LOADFIRST** — Before writing Product or Design artifacts, check
  whether the target file exists. If it does, load it completely and
  reconcile in place. Create only missing files or sections.
- **RULE-SINGLE-FILE** — Each artifact has one canonical path. Edit that
  file directly. Do not create `v2`, scratch copies, or side-by-side
  candidates.
- **RULE-TRACE-SEPARATE** — Only `pdlc-traceability-brownfield` modifies
  files under `<docs-root>/traceability/`.
- **RULE-PLANNED-LABEL** — Behavior not reflected in code must live under
  a clearly labeled `Planned / not in code` section.

Before using any recipe, load the compact runtime surfaces:

1. `../brownfield/core-rules.md`
2. `../syntax/core-ids-and-mentions.md`

Load deep references only when the task needs them:

- `../brownfield-conventions.md` for full document taxonomy, slice
  conventions, or edge-case workflow rules.
- `../brownfield-syntax-guide.md` for detailed examples, structured block
  syntax, or discipline checklist review.
- `../methodology.md` for the full PDLC artifact model.

Replace `<docs-root>`, `<src-roots>`, `<slug>`, `<feature-name>`, and
`<PREFIX>` before executing recipe steps.
