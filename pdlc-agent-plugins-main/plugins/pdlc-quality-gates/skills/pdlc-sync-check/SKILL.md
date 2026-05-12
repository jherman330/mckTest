---
name: pdlc-sync-check
description: |
  Detect and route drift between specs/docs and implementation. Use after
  completing work, before starting new work, when documentation may be stale,
  or when brownfield docs/code sync is needed. Implements Cap 6 Sync.
  Triggers: "sync check", "check alignment", "verify sync", "detect drift",
  "drift detection", "docs/code drift", "documentation drift",
  "sync docs with code", "sync code with docs".
---

# Sync Check (Cap 6)

Detect and route drift between specifications, documentation, and code.
This skill is the canonical PDLC sync entry point. It supports both
execution-phase sync and brownfield docs-root sync.

Default behavior is **detect-only**: produce a report and routing
recommendation before changing code or canonical docs.

## Modes

- **execution-sync** — compare blueprint/spec/work-order intent against
  implementation. This is the original Cap 6 flow.
- **brownfield-docs-root** — compare a PDLC docs root and slice files against
  source roots from a brownfield project.
- **detect-only** — report drift and stop. Use unless the human explicitly
  asks to reconcile.
- **docs-from-code** — code is accepted as current truth; route stale docs to
  the owning documentation skill.
- **code-from-docs** — docs represent approved planned behavior; route missing
  behavior to implementation planning. Do not edit code silently.
- **bidirectional** — classify each finding, then route current-state docs
  from code and approved planned gaps toward implementation work.

## Inputs

### Execution sync

- Blueprint, specification, or work order describing intended behavior
- Implementation paths: code, tests, schemas, API routes, migrations, or
  other affected files
- Optional mode: `detect-only`, `docs-from-code`, `code-from-docs`, or
  `bidirectional`

### Brownfield docs-root sync

- Docs root (`<docs-root>`)
- Source root(s) (`<src-roots>`)
- One or more slice files (`<docs-root>/slices/slice-<slug>.md`)
- Optional mode: `detect-only`, `docs-from-code`, `code-from-docs`, or
  `bidirectional`

## Process

### Step 1: Identify context

Choose execution sync when the user provides a blueprint, specification, work
order, or implementation batch.

Choose brownfield docs-root sync when the user provides a docs root, source
roots, slice files, or asks to sync existing documentation with code.

### Step 2: Load scoped inputs

For execution sync:

1. Read the blueprint/spec/work order.
2. Read the implementation paths: code, tests, schema, API routes, migrations.
3. Compare each acceptance scenario or documented behavior to implementation.

For brownfield docs-root sync:

1. Load the slice file(s) first.
2. Extract code anchors, ID prefixes, related FRDs, related specifications,
   user journeys, and toggle/config sections.
3. Load only artifacts in scope:
   - product overview docs when the slice touches product narrative
   - FRDs under `<docs-root>/product/features/`
   - feature specifications under `<docs-root>/design/features/`
   - referenced foundation specifications and system diagrams
   - traceability matrices under `<docs-root>/traceability/`
   - `<docs-root>/INDEX.md`
4. Scan code anchors and compare code evidence to documentation claims.

### Step 3: Classify drift

Use the report taxonomy below. The older execution terms map directly:
`Drifted` -> `Docs/Spec Stale`, `Unspecified` -> `Implementation
Undocumented`, and `Missing` -> `Implementation Missing Planned Behavior`.

```markdown
## Sync Report — <Feature or Slice>

### Inputs
- Context:
- Mode:
- Docs/specs:
- Implementation/source roots:
- Slice files:

### Aligned
- Claim/scenario:
  - Evidence:

### Docs/Spec Stale
- Artifact:
  - Docs/spec says:
  - Implementation shows:
  - Recommended action:

### Implementation Missing Planned Behavior
- Requirement/spec:
  - Docs/spec says:
  - Implementation missing:
  - Approval status:
  - Recommended action:

### Implementation Undocumented
- Implementation behavior:
  - Evidence:
  - Recommended artifact/spec:

### Traceability Drift
- Matrix row:
  - Problem:
  - Recommended action:

### Index Drift
- Missing/stale link:
  - Recommended action:

### Unresolved Questions
- Question:
  - Why blocked:
```

### Step 4: Decide direction

- Current-state docs/spec conflicts with code -> update docs/spec unless the
  human explicitly says docs are authoritative.
- Approved planned docs/spec missing in code -> route to implementation work.
- Code behavior with no docs/spec -> add or reconcile docs/spec.
- Docs behavior with no code and no planned label -> mark unresolved and ask
  whether it is planned.
- Traceability mismatch -> route after source docs settle.
- Index mismatch -> refresh after artifact changes are complete.

### Step 5: Report or route

In detect-only mode, present the report and stop.

In reconciliation modes, route findings to the owning skill or implementation
workflow. Do not edit code from docs/spec drift without explicit human
approval.

## Brownfield Routing

When syncing a `pdlc-artifacts` docs root, route by artifact ownership:

| Finding | Route |
|---------|-------|
| Slice scope stale | `pdlc-slice-scope-brownfield` |
| Product overview stale | `pdlc-product-overview-brownfield` |
| Foundation specs or diagrams stale | `pdlc-foundation-specifications-brownfield` |
| FRD stale | `pdlc-product-brownfield` |
| Feature specification stale | `pdlc-design-brownfield` |
| Uncertain or overstated claims | `pdlc-skeptic-pass-brownfield` |
| Traceability drift | `pdlc-traceability-brownfield` |
| Navigation drift | `pdlc-index-refresh` |
| Approved planned implementation gap | `pdlc-work-items` |

Traceability runs after source docs settle. `INDEX.md` refresh runs last.

## When to Run

- After completing each work order batch
- Before starting a new feature
- When resuming work after a break
- When the human suspects drift
- After refactors that may make documentation stale
- Before relying on brownfield docs for implementation planning
- Before turning planned brownfield docs into work items

## Operating Rules

> **RULE-DETECT-FIRST** — Produce a sync report before changing code or
> canonical docs, unless the human explicitly asks for direct reconciliation.

> **RULE-BROWNFIELD-GROUND-TRUTH** — For brownfield current-state docs, code is
> ground truth unless the human explicitly identifies approved planned docs as
> authoritative.

> **RULE-CODE-APPROVAL** — Do not modify source code from docs/spec drift
> without explicit human approval or an approved work item.

> **RULE-ROUTE-NOT-OWN** — In brownfield docs-root mode, this skill routes
> artifact changes to the owning `pdlc-artifacts` skills. It does not directly
> own FRDs, specifications, traceability, or `INDEX.md`.

## The Coherence Gradient

Rate the current state:
- **Locked** — artifact and implementation confirmed consistent
- **Aligned** — no detected drift, continue
- **Drifting** — specific gaps found, fix before continuing
- **Incoherent** — significant divergence, stop and diagnose

## Verification

- Sync report identifies context, mode, inputs, and recommendations.
- Detect-only mode does not modify code or canonical docs.
- Brownfield traceability is routed only after source docs settle.
- Brownfield `INDEX.md` refresh is routed last.
- Planned behavior remains explicitly planned until implementation is approved.
