---
name: pdlc-design-authoring
description: |
  Author and manage technical specifications as local PDLC files.
  Triggers: "write specification", "author specification", "design feature",
  "save specification", "update specification", "edit specification",
  "author design", "design authoring", "architect feature".
disable-model-invocation: false
---

# Design Authoring

Author technical specifications following PDLC Design-phase conventions. Local
files under `<docs-root>/` are the working copy aligned with the codebase.

Specifications are downstream of requirements. Always read the corresponding
requirement document before authoring or updating a specification.

---

## What Is a Specification?

Specifications describe *how* the system is structured and behaves to satisfy
requirements. They are code-grounded — components map to real runtime
components, elements map to real schemas and types. Architecture fiction
(components that sound good but don't exist in code) is the primary failure
mode.

Four specification types:

| Type | Category | Purpose |
|------|----------|---------|
| Container Specification | Foundation | C4 container — a deployable unit (API server, DB, worker) |
| Component Specification | Foundation | Reusable capability spanning components (auth, notifications) |
| Feature Specification | Feature | Composes shared capabilities to satisfy an FRD |
| System Diagram | Foundation | Visual architecture using Mermaid |

---

## Mention Syntax

Three mention types: `#ComponentName` for runtime components that do work,
`` `ElementName` `` for data shapes and contracts, `@SystemEntity` for
platform documents. Always PascalCase matching code identity.

Use `component` blocks for runtime nodes and `model` blocks for canonical
domain models. See `../_references/pdlc-artifacts/syntax-guide.md` for the full decision tree,
block syntax, and examples.

---

## Feature Specification Structure

Feature Specifications are **composition-first**: identify which Component
Specifications provide shared capabilities this feature needs, document how
the feature uses them, then add feature-specific components only for
what's left.

When drafting or repairing the document body, load
`../_references/pdlc-artifacts/templates/feature-specification.md`.

### Other Specification Structures

**Component Specification**: Capability Summary → Core Components (with
component blocks and relationship paragraphs) → System Contracts → ADRs

**Container Specification**: Container Summary → Infrastructure → Entry Points
and Boundaries → System Contracts → ADRs

**System Diagram**: Diagram Purpose → Mermaid Diagram → Legend → Key
Relationships → Notes

---

## Conventions

### Composition-First Principle

Before writing feature-specific implementation:

1. Identify which Component Specifications provide shared capabilities
2. Document each in the Component Specification Composition section
3. Reference components with `#` mentions and data shapes with backtick
   mentions
4. Do NOT redefine components from Component Specifications — describe HOW
   the feature USES them (scoping, configuration, data flow)
5. Feature-specific components get full `component` blocks in this document

### Relationship Paragraphs

Specification prose between component blocks describes relationships:

1. Name BOTH components early with `#` mentions — make the edge explicit
2. State direction (who depends on whom, who calls whom)
3. Use `#Component` and `` `Element` `` mentions for data flow
4. Explain WHY the interaction exists, not just WHAT
5. One relationship per paragraph, 2-4 sentences
6. Do NOT restate component block responsibilities

### Writing Principles

- Specifications are code-grounded — components map to real runtime components
- Structured + narrative — blocks are nodes, prose paragraphs are edges
- Implementable — enough architectural clarity for implementation without
  material ambiguity
- Living artifacts — evolve with the system as architecture changes

### ADR Format

```
### ADR-NNN: [Title]
**Context:** [Why the decision was needed]
**Decision:** [What was chosen, how it works]
**Consequences:** [Trade-offs, benefits, risks]
```

Number sequentially within each specification. Only for non-obvious design
choices and trade-offs.

---

## Example

Load
`../_references/pdlc-artifacts/examples/e-commerce-feature-specification-brownfield.md`
only when tone, composition structure, or mention granularity is unclear.

---

## Authoring Checklist

Before finalizing any specification, run the full checklist in
`../_references/pdlc-artifacts/syntax-guide.md` (Authoring Checklist section). Key items:
type/category chosen, baseline sections present, component and model blocks
declared, mention syntax correct, composition paragraphs written with
direction and WHY, system contracts complete, ADRs documented, and
requirement alignment confirmed.

### Beat Completeness And Dimensional Scoring

Load `../_references/pdlc-artifacts/beat-taxonomy.md` and
`../_references/pdlc-artifacts/engineering-dimensions.md` when performing a
formal quality pass. Mandatory vocabulary stays inline: missing
`component_defined` is Critical; missing `capability_composed` or
`contract_established` is Significant; low Implementability is the
architecture-fiction failure mode.

---

## Local Files as Working Memory

Local specification files under `<docs-root>/` are the working copy that mediates
between design intent and the codebase.

```
Design (specifications)  ←→  Local files in <docs-root>/  ←→  Implementation
```

---

### When to Challenge

Before proceeding, evaluate whether the input is sufficient:

| Trigger | Response |
|---------|----------|
| No upstream requirements exist for the feature | When the Socratic overlay is off, proceed silently — trust the user's intent. When the overlay is active, ask: "What user need or product goal motivates this feature? I will design from your answer." |
| Requirements are too vague to specify (e.g., "make it secure", "handle errors gracefully") | Ask: "What specific security threats or error scenarios should the specification address?" |
| Feature scope spans multiple bounded contexts without clear boundaries | Ask: "This touches multiple subsystems. Should I specify the full scope or focus on [specific area]?" |
| Specification would duplicate an existing Component Specification's responsibilities | Warn: "This overlaps with [Component Specification]. Should I compose it instead of creating new components?" |

> If `pdlc-agent-guardrails` is installed, central push-back principles
> are available at
> `../_references/pdlc-agent-guardrails/push-back-principles.md`.

> When the Socratic overlay is active and `pdlc-agent-guardrails` is
> installed, see
> `../_references/pdlc-agent-guardrails/socratic-method.md` for
> recursive interrogation of design trade-offs. Each row in the
> table above becomes a starting gambit; ADRs are interrogated
> against the four ADR sub-fields (Context evidence, Decision
> rejected alternatives, Consequence reversal triggers).
>
> **Recursive escalation:** When a row in this table receives a vague
> answer (definition not given, scope not bounded, alternative not
> named, consequence not characterized), this skill sets
> `socratic_mode_active=true` and re-enters the row using the
> methodology in `socratic-method.md`. The loader does not detect
> this transition; it is the skill's responsibility to flip the
> boolean.
>
> **Off transition:** This skill is also responsible for setting
> `socratic_mode_active=false` when its escalation completes, per
> the Skill-Driven Activation and Off Transition contract in
> `pdlc-socratic-mode.md`. Specifically: set the boolean back to
> false when the user supplies a non-vague answer to the
> escalation gambit and the row that triggered the escalation is
> resolved, when the design-authoring workflow exits, when the
> user signals deactivation, or when the recursive cap is reached.
> The overlay does not persist into the next skill invocation in
> the same session unless that skill's own context re-triggers
> activation.

---

## Workflows

### Author New Specification

Trigger: "write specification for ...", "design ...", "architect feature"

1. **Read upstream requirements** — a specification MUST be grounded in
   requirements. Read from local `<docs-root>/` first.
2. **Gather context**: codebase analysis, existing local specifications
3. **Determine scope**: project feature, plugin-scoped, foundation, or
   system diagram — determines the target directory under `design/`
4. **Generate** following the Document Structure and Conventions above
5. **Write draft** to `.agents/work/YYYYMMDD_HHMM-design-<slug>.md`
6. **Present draft** to user. Do not proceed without approval.
7. **On approval**, write to `<docs-root>/design/features/<slug>.md`
   (or `design/building-blocks/`, `design/system-diagrams/` as appropriate)

### Reconcile Back Drift (implementation → specifications)

Trigger: "reconcile specifications", "back drift specifications",
"implementation drift"

1. **Inventory**: scan `<docs-root>/design/` (or `<docs-root>/*/design/`
   when scope subdirectories are used) for local specification files. List
   them with a brief summary of each.
2. **User selects scope**: which features or components to analyze.
3. **Analyze**: compare the selected local specification files against the
   current codebase. Use inference to identify implementation changes
   that need to be reflected in specifications (new components, changed
   responsibilities, modified data models, new relationships).
4. **Generate gap analysis** →
   `.agents/work/YYYYMMDD_HHMM-drift-design-<slug>.md` with sections:
   Executive Summary, New in Code, Changed in Code, Missing from Code,
   Contradictions, Proposed Updates.
5. **On approval**, update the local specification files under `<docs-root>/`.

### Local File Conventions

- **Naming**: kebab-case slug (e.g., `doc-sync-pipeline.md`)
- **File header**: First H1 follows the template for that specification type.
  Load the exact template needed: `feature-specification.md`,
  `component-specification.md`, or `container-specification.md`.
  Examples: `# <Feature Name> — Feature Specification`, `# <Capability Name> —
  Component Specification`.

---

## Anti-Patterns

| Anti-Pattern | Do Instead |
|---|---|
| Writing a specification without reading requirements | Always ground in upstream requirements |
| Architecture fiction (components that don't exist in code) | Only document real components with real code identities |
| Redefining components from Component Specifications | Reference with `#` mention, describe how the feature uses them |
| Duplicating content from other specifications | Reference by name |

---

## Downstream Work Item Consistency

After any specification change (author or reconcile), check whether linked
work item plans need updating. This cascade covers work items only —
requirement impact is noted but not acted upon.

### When to Check

Run this protocol after completing any of these workflows:
- Author New Specification (step 7)
- Reconcile Back Drift (step 5)

### Cascade Protocol

1. **Identify affected work item plans**: For each changed specification,
   find linked work item plans. Locally: match by specification name across
   `<docs-root>/implementation/work-items/` (or
   `<docs-root>/*/implementation/work-items/` when scope subdirectories are
   used).
2. **Read work item plans**: Fetch the full content of each affected plan
   from local files.
3. **Analyze impact via inference**: Compare the specification changes against
   each work item plan. Identify:
   - New components or responsibilities with no corresponding work item
   - Changed component responsibilities that invalidate existing WI scope
   - Removed components with orphaned work items
   - Contract changes that affect WI acceptance criteria or technical notes
   - Model changes that affect WI data assumptions
4. **Generate gap analysis**: Write a downstream impact report to
   `.agents/work/YYYYMMDD_HHMM-downstream-implementation-<slug>.md` with
   sections: Affected Work Item Plans, Impact Summary (per plan),
   Proposed Updates (scope changes, new WIs, deprecated WIs),
   Requirement Notes (informational — upstream requirement impact
   observed but not acted upon).
5. **Present to user**: Show the gap analysis and ask for per-plan approval.
6. **On approval**: Update the local work item plan files under
   `<docs-root>/implementation/work-items/`.

### Skip Conditions

- **Cosmetic-only changes**: Formatting, wording, or structural
  reorganization that does not alter the semantic design — skip.
- **No work item plans exist**: The specification has not been decomposed
  into work items yet — note this in the gap analysis but do not create
  work items (that is the **pdlc-implementation-authoring** skill's responsibility).

---

## Further Reading

For deep dives beyond what's inline above:

- `../_references/pdlc-artifacts/templates/feature-specification.md` — full Feature Specification
  template with writing rules
- `../_references/pdlc-artifacts/templates/component-specification.md` — Component Specification
  template with grouping guidance
- `../_references/pdlc-artifacts/templates/container-specification.md` — Container Specification
  template
- `../_references/pdlc-artifacts/templates/system-diagram.md` — System Diagram template with
  Mermaid conventions
- `../_references/pdlc-artifacts/examples/e-commerce-feature-specification.md` — complete worked
  Feature Specification
- `../_references/pdlc-artifacts/examples/e-commerce-component-specification.md` — complete worked
  Component Specification
- `../_references/pdlc-artifacts/syntax-guide.md` — full syntax reference with all conventions
- `../_references/pdlc-artifacts/methodology.md` — document taxonomy and creation workflow
- `../_references/pdlc-artifacts/traceability/specification-traceability.md` — linking specifications
  back to source code (brownfield reverse engineering)
- `../pdlc-product-authoring/SKILL.md` — upstream requirements authoring
- `../pdlc-implementation-authoring/SKILL.md` — downstream work item decomposition

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
