---
name: pdlc-work-items
description: |
  Generate atomic PDLC work items from approved FRDs and feature
  specifications/blueprints. Works for intent-first and code-grounded
  planning. Triggers: "work items", "generate work items", "plan work
  items", "implementation plan", "decompose specification", "work items
  from FRD", "work items from blueprint", "work items from code".
---

# PDLC Work Items

Generate atomic implementation work items from approved requirements and
specifications. Work items are downstream of Product and Design artifacts; they
turn "what and why" plus "how" into independently executable implementation
tasks.

Use this skill for both intent-first and code-grounded planning. The difference
is not greenfield vs. brownfield; the difference is what evidence is available.

## When to Activate

- Human asks to generate, plan, or decompose implementation work items
- An FRD exists under `<docs-root>/product/features/<slug>.md` or another
  approved requirements path
- A feature specification or blueprint exists under
  `<docs-root>/design/features/<slug>.md` or another approved design path
- Human wants implementation-ready task files for agents or developers

**Skip this skill for:** reverse-engineering FRDs/specifications from existing
code. Use the Product, Design, traceability, and skeptic-pass brownfield skills
first when current-state documentation does not exist or is not trusted.

## Operating Rules

> **RULE-WORK-ITEMS** — Work items are grounded in approved requirements and
> specifications. Copy applicable FRD user stories and acceptance criteria
> verbatim into each work item's Requirements section.

> **RULE-EVIDENCE-MODE** — If source roots or code evidence are provided, use
> the existing codebase as implementation-planning ground truth. If no code
> evidence is provided, use approved product/design intent as the source of
> truth.

> **RULE-PLANNED-SEPARATE** — Planned behavior not represented in current code
> must be clearly labeled **Planned / not in code** and must not be treated as
> [TRACED] until code exists and traceability is refreshed.

> **RULE-SLICE-CONTEXT** — Slice files are optional context for prefix,
> original scope, and known anchors. A slice is a map, not a hard
> implementation fence.

> **RULE-DRAFT-FIRST** — Draft the full work item set under
> `.agents/work/YYYYMMDD_HHMM-implementation-<feature-slug>.md` and present it for
> human approval before writing final work item files.

> **RULE-THIN-ORCHESTRATION** — Use
> `../pdlc-implementation-authoring/SKILL.md` for work item structure, scoping,
> splitting, sequencing, coverage IDs, and validation.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Feature slug and name** — the feature or planned change being decomposed
- **FRD path** — `<docs-root>/product/features/<slug>.md` or another approved
  requirements artifact
- **Feature specification or blueprint path** —
  `<docs-root>/design/features/<slug>.md` or another approved design artifact

## Optional Inputs

- **Source root(s)** — one or more source code paths for code-grounded planning
- **Approved planned-change delta** — human-approved text or Product/Design
  authoring output for future behavior, labeled **Planned / not in code**
  when stored in docs
- **Slice file** — `<docs-root>/slices/slice-<slug>.md` for prefix, original
  scope, and known anchors
- Foundation specifications under `<docs-root>/design/building-blocks/`
- System diagrams under `<docs-root>/design/system-diagrams/`
- Implementation constraints, target branch naming, sequencing preference, or
  release boundaries
- Existing work item drafts or approved work item files to reconcile against
- Test root or test-location convention for E2E acceptance specs; infer from
  the project when possible, otherwise use `<test-root>/...`

## Process

### Step 1: Load required inputs progressively

Read the named FRD and specification or blueprint first. Then load only the
optional context files needed to resolve references or sequencing constraints:

- FRD — requirements, acceptance criteria, personas, constraints, permissions,
  and error scenarios
- Feature specification or blueprint — components, workflows, APIs, data
  contracts, ADRs, and requirement coverage
- Source roots, if provided — current implementation shape, tests, integration
  points, and constraints
- Slice file, if provided — PREFIX, original scope, and known code anchors
- Relevant foundation specs and diagrams when referenced by the design
- Existing work item drafts or final work items for the same feature

The FRD defines WHAT and WHY. The specification or blueprint defines HOW. The
codebase, when provided, constrains how the work should be sequenced and where
implementation should land.

### Step 2: Determine evidence mode

Use **code-grounded mode** when source roots or code evidence are provided:

- Validate implementation planning against current code and tests
- Treat current-state code as ground truth for shipped behavior
- Treat planned behavior absent from code as **Planned / not in code**
- If the change crosses the optional slice boundary, call that out and ask
  whether to expand scope or split into slice-aligned work items

Use **intent-grounded mode** when no source roots are provided:

- Treat approved Product and Design artifacts as source of truth
- Do not require code evidence or traceability status
- If components, contracts, dependencies, or data models are uncertain, stop
  and resolve design assumptions before creating final work items

### Step 3: Check readiness

Before decomposition, verify:

- FRD represents one feature or coherent planned change and has stable REQ/AC
  IDs
- Design artifact is approved or explicitly authorized as the source for work
  item planning
- Design covers core components, contracts, data models, workflows, failure
  behavior, and ADRs needed for implementation
- Referenced foundation specs are composed, not duplicated
- Planned-change deltas are approved and clearly labeled
- Assumptions are labeled and do not decide core implementation scope

If the design is too thin to decompose safely, ask whether to flesh out the
specification/blueprint first or proceed with explicitly approved assumptions.

### Step 4: Decompose using implementation-authoring rules

Follow `../pdlc-implementation-authoring/SKILL.md`:

- One responsibility per work item
- Vertical slices preferred
- Each work item touches 5-7 files maximum
- System remains runnable after each work item
- Dependencies are explicit and only on merged predecessor work
- E2E acceptance tests use `COV_<PREFIX>_<NNN>` IDs mapped to REQ/AC IDs
- E2E file paths use the supplied or inferred test root; if unknown, use
  `<test-root>/...` and do not assume a repository-specific path

For each work item include:

- **Summary** — 2-3 sentences describing outcome and system impact
- **In Scope** — responsibilities owned by this work item
- **Out of Scope** — adjacent/deferred work
- **Requirements** — verbatim applicable FRD REQ/AC text; planned deltas
  clearly labeled **Planned / not in code**
- **Specifications** — blueprint/spec and foundation spec references with
  one-line summaries
- **Dependencies** — Requires/Blocks
- **E2E Acceptance Tests** — structured COV-tagged test specs
- **Technical Notes** — implementation guardrails, component mentions,
  contract references, and gotchas

### Step 5: Draft and approve

Draft the complete work item set in
`.agents/work/YYYYMMDD_HHMM-implementation-<feature-slug>.md` using
`../_references/pdlc-artifacts/templates/work-item.md`.

Present the draft for human approval. On approval, write each work item as a
separate file under `<docs-root>/implementation/work-items/`:

`<feature-slug>-wi-<N>-<short-slug>.md`

### Step 6: Include sequencing notes

If work items have dependencies, include a sequencing note that explains order
and why. Suggest branch names only when the repository or human has a naming
convention.

## Output

- Draft work item set at `.agents/work/YYYYMMDD_HHMM-implementation-<feature-slug>.md`
- Approved work item files under `<docs-root>/implementation/work-items/`,
  named `<feature-slug>-wi-<N>-<short-slug>.md`
- Sequencing notes when dependencies exist

## Verification

- Every work item follows `../_references/pdlc-artifacts/templates/work-item.md`
- Requirements sections copy applicable FRD REQ/AC text verbatim
- Planned behavior absent from current code is labeled **Planned / not in code**
- Every work item references at least one approved design artifact
- Work items are atomic, runnable after merge, and scoped to 5-7 files maximum
- Dependencies are explicit; no work item assumes unmerged work
- E2E tests include COV IDs mapped to covered REQ/AC IDs
- Slice files, when present, are used as context rather than hard fences

## Escalation

Stop and ask the human if:

- `<docs-root>` is not specified
- FRD or design artifact is missing
- FRD scope contains multiple independent features
- Design artifact is too thin to produce implementation-ready work items
- A core component, contract, or data model is only an unlabeled assumption
- The planned-change delta is not approved or is mixed into traced
  current-state requirements
- A work item would require touching more than 7 files
- Code-grounded work crosses the optional slice boundary and scope expansion
  has not been approved

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-work-items.md`
> **Methodology**: `../pdlc-implementation-authoring/SKILL.md` — work item
> structure, scoping rules, splitting strategies, validation checklist, beat
> completeness, and dimensional scoring
> **Greenfield Conventions**:
> `../_references/pdlc-artifacts/greenfield-conventions.md` — intent-first
> evidence model, workflow sequence, and work item rules
> **Design Methodology**: `../pdlc-design-authoring/SKILL.md` — specification
> composition, contracts, ADRs, and mention syntax
> **Template**: `../_references/pdlc-artifacts/templates/work-item.md`
> **Examples**: `../_references/pdlc-artifacts/examples/e-commerce-work-item.md`
> **Syntax**: `../_references/pdlc-artifacts/syntax-guide.md` — coverage ID
> conventions
> **Brownfield Core Rules**:
> `../_references/pdlc-artifacts/brownfield/core-rules.md`
> **Brownfield Core Syntax**:
> `../_references/pdlc-artifacts/syntax/core-ids-and-mentions.md`

Reference paths use installed locations under `../_references/pdlc-artifacts/`.
In a source checkout, the same files live under
`plugins/pdlc-artifacts/references/`.
