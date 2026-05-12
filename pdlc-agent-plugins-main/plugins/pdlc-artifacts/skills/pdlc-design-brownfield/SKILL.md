---
name: pdlc-design-brownfield
description: |
  Reverse-engineer a feature specification from an existing codebase,
  composing shared component specifications and documenting feature-specific
  design.
  Triggers: "reverse engineer feature specification",
  "feature specification from code",
  "compose components from code",
  "specification feature from code",
  "document feature design from code".
---

# Design — Brownfield

Reverse-engineer a feature specification from source code. Feature specifications
are composition-first: they list which shared component specifications are
composed and how, then document feature-specific components. This skill
produces one feature specification per slice.

## When to Activate

- Human asks to reverse-engineer or extract a feature specification from code
- `<docs-root>/design/features/<slug>.md` is missing or out of date
- Code has changed and the existing specification needs reconciling

**Skip this skill for:** forward-writing feature specifications for features
not yet built. Use greenfield design/foundation skills for intent-first
specifications.
Run `pdlc-foundation-specifications-brownfield` (containers and components
modes) before this skill so the shared foundation specifications are
available for composition.

## Operating Rules

> **RULE-BROWNFIELD** — Code is ground truth. Feature specifications describe
> the architecture that actually exists in code.

> **RULE-LOADFIRST** — Before writing, check whether the feature specification
> already exists. If it does, load it completely and reconcile in place.

> **RULE-SINGLE-FILE** — The feature specification at
> `<docs-root>/design/features/<slug>.md` is the single working document.
> Edit it directly. No scratch copies.

> **RULE-TRACE-SEPARATE** — After the specification changes coverage of
> components or REQ/AC, run `pdlc-traceability-brownfield` as a separate
> step. Do not update `<docs-root>/traceability/` files here.

> **RULE-PLANNED-LABEL** — Behavior not reflected in code must be isolated
> under `Planned / not in code`. Do not mix planned behavior into
> code-grounded specification claims.

Use [TRACED]/[PARTIAL]/[UNTRACED] honestly for code-grounded claims whose
evidence is complete, incomplete, or missing. The traceability skill mirrors
those markers into matrices.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Source root(s)** (`<src-roots>`) — one or more source code paths
- **Slice file** — a single `<docs-root>/slices/slice-<slug>.md` that bounds
  the scope and establishes the PREFIX
- **FRD path** — `<docs-root>/product/features/<slug>.md` — the Feature
  Requirements Document for this slice (created by
  `pdlc-product-brownfield`)

## Process

### Step 1: Load slice file and FRD

Read:
- `<docs-root>/slices/slice-<slug>.md` — for scope, code anchors, and PREFIX
- `<docs-root>/product/features/<slug>.md` — for requirements that the
  specification must implement

The feature specification slug matches the FRD slug. The paths differ only by
parent folder: `product/features/` vs `design/features/`.

### Step 2: Identify component specifications in scope

From `<docs-root>/design/building-blocks/`, identify which container and
component specifications are relevant to this slice's code anchors. These are
the candidates for composition in the feature specification.

### Step 3: Apply decision gate

Check for an existing feature specification at
`<docs-root>/design/features/<slug>.md`:

- **File exists →** Load it completely. Align with the current FRD and
  code: update composition lists, `#`/backtick mentions, and boundary
  descriptions. Keep the filename and structure stable.
- **File missing →** Draft it in
  `.agents/work/YYYYMMDD_HHMM-design-<slug>.md` using
  `../_references/pdlc-artifacts/templates/feature-specification.md`.
  Present the draft for human approval before writing the approved content
  to `<docs-root>/design/features/<slug>.md`.

### Step 4: Write composition-first

Follow the composition-first approach throughout:

1. **List which component specifications are composed** — name each specification
   with a path reference, describe the data flow, configuration, and
   boundaries between composed components
2. **Document feature-specific components** — only after the composition
   section; feature-specific components are the exception, not the norm

Cross-link with `@FRD title` style references to the FRD where helpful.
Follow the Design guidance in `../pdlc-design-authoring/SKILL.md`.

Apply mention syntax:
- `#PascalCase` for runtime components that exist in code
- `` `CamelOrSnakeTypes` `` for schemas, DTOs, models, and enums

## Output

- `<docs-root>/design/features/<slug>.md` — Feature Specification (created
  after draft approval, or reconciled directly if existing)

## Verification

- Specification slug matches the FRD slug
- Composition section lists shared component specifications before any
  feature-specific components
- All `#` mentions correspond to components that exist in code or in
  foundation specification files
- No traceability files modified
- `@FRD title` cross-references use the FRD's actual title

## Escalation

Stop and ask the human if:
- No FRD exists for this slice — run `pdlc-product-brownfield` first
- No foundation specifications exist — decide whether to run
  `pdlc-foundation-specifications-brownfield` (containers and components
  modes) first, or proceed with feature-specific components only
- The slice covers multiple distinct features with separate FRDs —
  confirm whether to produce one combined specification or one per FRD

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-feature-specification.md`
> **Methodology**: `../pdlc-design-authoring/SKILL.md` — full document
> structure, composition-first principle, conventions, quality checklist,
> beat completeness, dimensional scoring, and downstream consistency
> protocol
> **Template**: `../_references/pdlc-artifacts/templates/feature-specification.md`
> **Examples**: `../_references/pdlc-artifacts/examples/e-commerce-feature-specification-brownfield.md`
> **Core Rules**: `../_references/pdlc-artifacts/brownfield/core-rules.md`
> **Core Syntax**: `../_references/pdlc-artifacts/syntax/core-ids-and-mentions.md`
> **Deep References**: load `brownfield-syntax-guide.md` or
> `brownfield-conventions.md` only for detailed component/model blocks,
> decision gates, or checklist review.

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
