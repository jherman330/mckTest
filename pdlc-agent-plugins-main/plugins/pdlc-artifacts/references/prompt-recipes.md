# Brownfield Prompt Recipe Index

Brownfield recipes are split by workflow so agents load only the recipe
needed for the current task. Code remains ground truth for every recipe.

## Always Load First

- `recipes/brownfield-operating-rules.md`
- `brownfield/core-rules.md`
- `syntax/core-ids-and-mentions.md`

## Load Conditionally

- `brownfield-conventions.md` for full document taxonomy, slice
  conventions, or edge-case workflow rules.
- `brownfield-syntax-guide.md` for detailed examples, structured block
  syntax, or discipline checklist review.
- `methodology.md` for the full PDLC artifact model.

## Recipe Router

| Task | Load |
|---|---|
| Bootstrap session, create docs tree, establish slice scope, refresh INDEX, or run discipline review | `recipes/brownfield-index.md` |
| Reverse-engineer or reconcile product overview narratives | `recipes/brownfield-product-overview.md` |
| Reverse-engineer or reconcile a Feature Requirements Document | `recipes/brownfield-frd.md` |
| Reverse-engineer or reconcile a feature specification | `recipes/brownfield-feature-specification.md` |
| Reverse-engineer system diagrams, container specs, or component specs | `recipes/brownfield-foundation-specifications.md` |
| Update or audit traceability matrices | `recipes/brownfield-traceability.md` |
| Run a skeptic pass / second reverse-engineering review | `recipes/brownfield-skeptic-pass.md` |
| Plan work items for approved planned changes | `recipes/brownfield-work-items.md` |

## Non-Negotiable Vocabulary

- `RULE-BROWNFIELD`: code is ground truth.
- `RULE-LOADFIRST`: load and reconcile existing canonical files before
  creating anything new.
- `RULE-SINGLE-FILE`: one canonical artifact path.
- `RULE-TRACE-SEPARATE`: only `pdlc-traceability-brownfield` modifies
  traceability files.
- `RULE-PLANNED-LABEL`: planned behavior must be isolated under
  `Planned / not in code`.
- Status markers: [TRACED], [PARTIAL], [UNTRACED].

Do not load the whole `recipes/` directory. Pick the single recipe that
matches the active skill or user request.
