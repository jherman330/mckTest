# Brownfield Feature Specification Recipe

Load `brownfield-operating-rules.md` first.

Use after a slice FRD exists and foundation specifications have been
created or identified.

## Inputs

- Slice: `<docs-root>/slices/slice-<slug>.md`
- FRD: `<docs-root>/product/features/<slug>.md`
- Relevant component/container specifications under
  `<docs-root>/design/building-blocks/`
- Source roots: `<src-roots>`

## Decision Gate

Target: `<docs-root>/design/features/<slug>.md`

- **File exists** — Load it completely. Align it with the current FRD and
  code: composition list, component boundaries, data flow,
  configuration, and `#` / backtick mentions.
- **File missing** — Draft under `.agents/work/` using
  `../templates/feature-specification.md`; write the canonical file only
  after approval.

## Composition-First Rules

1. List shared component specifications composed by the feature.
2. Describe data flow, configuration, and boundaries between composed
   components.
3. Document feature-specific components only after shared composition.
4. Cross-link to the FRD where helpful.
5. Use `#PascalCase` for runtime components and `` `TypeName` `` for
   schemas, DTOs, models, and enums.

## Outputs

- Reconciled or approved feature specification at
  `<docs-root>/design/features/<slug>.md`
- Follow-up instruction to run `pdlc-traceability-brownfield` when
  specification coverage or REQ/AC links changed
