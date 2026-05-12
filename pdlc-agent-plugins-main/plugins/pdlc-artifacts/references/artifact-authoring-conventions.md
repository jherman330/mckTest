# Artifact Authoring Conventions

Shared conventions for PDLC artifact authoring across greenfield
(intent-first) and brownfield (code-first) workflows.

For evidence-model-specific rules, see:

- `references/greenfield-conventions.md`
- `references/brownfield-conventions.md`

---

## Shared Operating Rules

The following rules apply to all PDLC artifact authoring tasks unless a
workflow-specific convention explicitly narrows them.

> **RULE-DRAFT-FIRST** — New artifact files follow a draft-review-approve
> cycle. Draft under `.agents/work/YYYYMMDD_HHMM-<type>-<slug>.md`, present the
> draft for human approval, then write the approved content to the canonical
> docs path.

> **RULE-LOADFIRST** — Before updating an existing artifact, load it completely
> and reconcile it with the current source of truth. Preserve stable IDs and
> structure where they still describe the same behavior or decision.

> **RULE-SINGLE-FILE** — Each artifact has exactly one canonical path. Edit
> that file directly. Never create scratch copies, "v2" files, or candidate
> drafts in the docs tree for side-by-side comparison.

> **RULE-NO-HOW-IN-REQUIREMENTS** — Product Overview docs and FRDs describe
> user value, observable behavior, business rules, constraints, permissions,
> and error outcomes. Implementation designs belong in Design artifacts.

> **RULE-TRACE-SEPARATE** — Product and Design authoring tasks do not update
> files under `<docs-root>/traceability/`. Traceability maintenance is a
> separate workflow once code-grounded evidence exists.

---

## Shared Artifact Guardrails

**One artifact, one canonical path:** Do not create duplicate versions in the
docs tree. Use `.agents/work/` for unapproved drafts and the canonical docs path
for approved content.

**One feature per FRD:** A Feature Requirements Document represents one feature.
If scope contains multiple independent capabilities, split it into separate
FRDs.

**Foundation is feature-agnostic:** Foundation specifications describe shared
architecture, deployable units, and reusable capabilities. Feature-specific
workflows, UI behavior, validation, and business logic belong in feature
specifications or blueprints.

**Design composes before specializing:** Feature specifications and blueprints
should compose existing foundation specifications and shared capabilities
before defining feature-specific components, contracts, or data shapes.

**Work items are atomic:** Each work item does one thing. Test: "Can I describe
this in one sentence without 'and' or 'also'?" If not, split it.

**Read before write:** Read Product Overview docs before FRDs, FRDs before
feature specifications/blueprints, and specifications/blueprints before work
items. Read existing local files before overwriting them.

---

## Shared File Naming Conventions

All artifact paths are relative to `<docs-root>/`.

| Artifact Type | Path Pattern | Notes |
|---|---|---|
| Product Overview | `product/product-overview/<document>.md` | Six narrative overview docs |
| FRD | `product/features/<slug>.md` | One feature per file |
| System diagram | `design/system-diagrams/<name>.md` | One architecture perspective per file |
| Container specification | `design/building-blocks/<name>-container.md` | Deployable or runnable unit |
| Component specification | `design/building-blocks/<name>-component.md` | Shared reusable capability |
| Feature specification / blueprint | `design/features/<slug>.md` | Design for one feature |
| Work item file | `implementation/work-items/<feature-slug>-wi-<N>-<short-slug>.md` | One atomic work item per file |
| INDEX | `INDEX.md` | Navigation hub at docs root |

Brownfield workflows additionally use `slices/` and `traceability/`; greenfield
work may leave those folders empty until code-grounded validation begins.

---

## Shared Verification Checklist

Before finalizing artifacts, verify:

- New files went through draft-review-approve
- Existing files were loaded before reconciliation
- Product docs do not prescribe implementation details
- FRDs represent one feature and use stable REQ/AC IDs
- Design artifacts compose shared foundation specs when they exist
- Work items are atomic and derived from approved Product/Design artifacts
- `INDEX.md` links only to files that exist
