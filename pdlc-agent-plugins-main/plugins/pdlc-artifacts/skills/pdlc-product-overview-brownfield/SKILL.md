---
name: pdlc-product-overview-brownfield
description: |
  Reverse-engineer the six product overview narrative documents from
  an existing codebase, grounding each in code evidence.
  Triggers: "reverse engineer product overview",
  "product overview from code", "extract product narratives",
  "document product context from code", "infer product overview".
---

# Product Overview — Brownfield

Reverse-engineer the six executive-readable product overview documents
from source code evidence. Each document describes a different dimension
of the product (why it exists, who uses it, how it works) and is grounded
in code rather than intent.

## When to Activate

- Human asks to reverse-engineer or extract product overview documents
  from code
- `<docs-root>/product/product-overview/` is empty or missing documents
- Existing overview documents are out of sync with the codebase

**Skip this skill for:** forward-writing product overviews for a product
that doesn't exist yet. Use the greenfield product-overview skill for
intent-first documentation.

## Operating Rules

> **RULE-BROWNFIELD** — Code is ground truth. Product overviews describe
> what the product actually does, not what was intended.

> **RULE-LOADFIRST** — Before writing any overview document, check whether
> it already exists. If it does, load it and reconcile. Only create what
> is missing.

> **RULE-PLANNED-LABEL** — Behavior not yet reflected in code must be
> isolated under a clearly labeled subsection (e.g. **Planned / not in
> code**). Never mix planned behavior into reverse-engineered narratives
> as if it were shipped.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Source root(s)** (`<src-roots>`) — one or more source code paths

## Additional Context

- **Slice file(s)** — optional `<docs-root>/slices/slice-<slug>.md` files that
  provide feature names, known code anchors, boundaries, journeys, or ID
  prefixes. Use them to prioritize evidence, not as required input.
- Existing product docs, README files, architecture notes, runbooks, or support
  materials that help frame code-grounded product context

## Process

### Step 1: Establish evidence scope

Use `<src-roots>` as the required evidence scope. If slice files are provided,
read them and use the union of **Code anchors** as the first paths to inspect
inside `<src-roots>`. You may also cite repo-root `README.md`, top-level docs,
or entrypoints to frame product context, but product claims must remain
grounded in code evidence.

If multiple slices are listed and their concerns overlap, deduplicate
narratives and name which slices each subsection supports. If no slices are
provided, infer product-level boundaries from source layout, entrypoints,
configuration, tests, and existing docs.

### Step 2: Apply decision gate per overview document

For each of the six overview documents, check for an existing file at
`<docs-root>/product/product-overview/<document>.md`:

- **File exists →** Load it. Keep structure and headings aligned with
  `../_references/pdlc-artifacts/templates/product-overview.md`. Revise only what code
  supports, contradicts, or leaves ambiguous. Add citations, fix wrong
  claims, expand thin sections, mark [PARTIAL]. Preserve good prose that still
  matches evidence.
- **File missing →** Draft it in
  `.agents/work/YYYYMMDD_HHMM-product-overview-<document>.md` from
  `../_references/pdlc-artifacts/templates/product-overview.md` using the
  evidence-gathering approach below. Present the draft for human approval
  before writing the approved content to
  `<docs-root>/product/product-overview/<document>.md`.

### Step 3: Gather evidence before writing

For each document, gather evidence from `<src-roots>` before changing
any text. When slice anchors are available, inspect them first. Stop when you
have 2+ corroborating sources per claim. Leave sections sparse rather than
speculating when evidence is thin.

| Document | Primary evidence | Secondary evidence |
|---|---|---|
| Business Problem | README.md, CONTRIBUTING.md, TODO/FIXME comments | Issue tracker patterns, commit messages |
| Current State | Integration code, config files | Migration scripts, adapter patterns |
| Personas | Auth/authz code, API routes, CLI commands | UI components, test fixtures |
| Product Description | Entry points, public API surface | Feature flags, help text |
| Success Metrics | Analytics/telemetry code, dashboards | Logging statements, test assertions |
| Technical Requirements | Security configs, infrastructure code | Performance tests, CI/CD pipelines |

### Step 4: Write with evidence discipline

- Write in plain language, executive-readable
- Cite evidence: link to files/lines that support each claim
- Mark uncertain inferences with "Inferred:" prefix and [PARTIAL] status
- At the top of each document (or in a short front matter block), note
  the `<src-roots>` used and any slice files supplied as additional context
- At the end of each document, include a brief evidence summary listing
  key source files

## Output

- Up to six product overview documents under
  `<docs-root>/product/product-overview/` (each either reconciled or
  created after draft approval). Not all six need to be produced in a
  single session — the human may request a subset.

## Verification

- Each document created or updated cites at least two source files
- No document contains claims without code evidence (uncited claims are
  marked [PARTIAL] or removed)
- No traceability files are modified (RULE-TRACE-SEPARATE applies if any
  related FRDs change as a side effect)
- `../_references/pdlc-artifacts/templates/product-overview.md` structure is preserved in
  each document

## Escalation

Stop and ask the human if:
- No `<src-roots>` are provided
- Evidence for a document type is entirely absent (e.g., no telemetry
  code exists) — ask the human whether to skip or stub that document
- A partial run is acceptable — confirm which of the six documents to
  produce in this session

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-product-overview.md`
> **Methodology**: `../pdlc-product-authoring/SKILL.md` — writing rules,
> conventions, quality checklist, and examples
> **Template**: `../_references/pdlc-artifacts/templates/product-overview.md`
> **Conventions**: `../_references/pdlc-artifacts/brownfield-conventions.md` — Decision Gate
> Pattern and Operating Rules sections

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
