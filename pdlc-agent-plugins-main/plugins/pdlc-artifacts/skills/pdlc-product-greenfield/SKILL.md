---
name: pdlc-product-greenfield
description: |
  Author Feature Requirements Documents (FRDs) from stakeholder intent,
  Product Overview documents, discovery notes, and human input.
  Triggers: "greenfield requirements", "write feature requirements",
  "author FRD", "create requirements from product overview",
  "requirements from intent", "define acceptance criteria".
---

# Product — Greenfield

Author Feature Requirements Documents (FRDs) for features that are being
planned or defined. Requirements describe WHAT users and systems need, and WHY
those behaviors matter. They do not prescribe HOW the implementation works.

## When to Activate

- Human asks to write or refine feature requirements for planned work
- Human asks to turn Product Overview docs, discovery notes, or stakeholder
  intent into requirements
- `<docs-root>/product/features/<slug>.md` is missing and the source of truth
  is product intent rather than code
- Human needs user stories, acceptance criteria, constraints, business rules,
  permissions, or error scenarios for a feature

**Skip this skill for:** reverse-engineering requirements from an existing
codebase. Use `../pdlc-product-brownfield/SKILL.md` when source code is the
ground truth.

## Operating Rules

> **RULE-GREENFIELD** — Stakeholder intent is the primary source. Separate
> confirmed facts from assumptions and open questions.

> **RULE-ONE-FEATURE** — One FRD represents one feature. Do not create
> multi-feature requirements documents or feature-group containers.

> **RULE-NO-HOW** — Requirements describe observable behavior, user value,
> business rules, constraints, permissions, and error outcomes. Implementation
> designs belong in Design specifications.

> **RULE-DRAFT-FIRST** — Draft new FRDs under
> `.agents/work/YYYYMMDD_HHMM-product-<slug>.md` and present them for human
> approval before writing to `<docs-root>/product/features/<slug>.md`.

> **RULE-LOADFIRST** — Before updating an existing FRD, load it completely.
> Preserve REQ/AC IDs when the behavior they describe still has the same
> meaning.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Feature name and scope** — the single feature being specified
- **ID prefix** — short feature prefix, or permission to derive one
- **Target personas or users** — who needs the feature
- **User goal or business outcome** — why the feature matters
- **Intended behavior or capabilities** — what the feature must enable

## Optional Inputs

- Product Overview docs under `<docs-root>/product/product-overview/`
- Discovery notes, interviews, product briefs, support notes, strategy docs,
  or roadmap notes
- Channels or contexts where personas use the feature
- Hard constraints and non-goals
- Business rules and configurable policies
- Permissions by role or persona
- Error scenarios and edge cases
- Integration expectations and external dependencies
- Non-functional expectations that affect acceptance criteria

## Document Hierarchy

FRDs sit between Product Overview docs and Design specifications:

```text
Product Overview Documents
    -> Feature Requirements Documents (this skill)
        -> Feature Specifications
            -> Work Items
```

Product Overview docs provide business context, personas, success metrics, and
core capabilities. FRDs provide structured user stories, acceptance criteria,
business rules, constraints, permissions, and error scenarios for a single
feature. Design specifications translate those requirements into architecture
and component behavior.

## Process

### Step 1: Confirm one-feature scope

If the request describes a broad feature group, do not create a grouped
requirements document. Ask the human to choose one feature boundary or propose
separate FRDs. Keep together only behaviors that are independently incomplete
without each other and can be explained as one feature.

### Step 2: Load upstream and existing context

Read any provided Product Overview documents, discovery notes, and existing
FRD at `<docs-root>/product/features/<slug>.md`.

Use Product Overview docs for:

- Business context and success metrics
- Persona names and channels
- Current-state constraints and target outcomes
- Product capabilities that the feature supports

### Step 3: Gather missing inputs

Ask the smallest useful set of questions:

1. What single feature is this FRD for?
2. Which personas use it, and through which channels or contexts?
3. What user goal or business outcome does it support?
4. What behaviors must be true for the feature to be accepted?
5. What hard constraints, business rules, or permissions apply?
6. What can go wrong, and how should the system respond?
7. What ID prefix should be used, or should one be derived from the feature
   name?

When inputs are incomplete, draft with clearly labeled assumptions only if the
human approves that approach.

### Step 4: Draft to the canonical FRD template

Use `../_references/pdlc-artifacts/templates/feature-requirements.md`.

Every FRD has these top-level sections:

1. `Overview`
2. `Terminology`
3. `Requirements`
4. `Feature Behavior & Rules`

Within those sections, use the richer supporting patterns when relevant:

- Personas and channels clarify who uses the feature
- Constraints capture hard limits and non-negotiable boundaries
- Business rules capture configurable policies or decision tables
- Permissions clarify which roles can perform which actions
- Error scenarios define expected behavior when things go wrong
- Acceptance criteria patterns help cover CRUD, validation, conditional,
  integration, and multi-actor cases

### Step 5: Write requirements to standard

- Use `REQ-<PREFIX>-###` / `AC-<PREFIX>-###.#` format
- Each requirement has one user story
- Each requirement has at least one acceptance criterion
- Each AC is atomic, testable, and unambiguous
- Use **shall** for mandatory behavior, **should** for recommended behavior,
  and **may** for optional behavior
- Avoid implementation details: class names, endpoint names, schemas,
  frameworks, database tables, and component designs
- Avoid ticket-system IDs unless the human explicitly requests them

### Step 6: Review before final write

For new FRDs, present the draft from `.agents/work/` and wait for approval
before writing final content to `<docs-root>/product/features/<slug>.md`.

For existing FRDs, summarize proposed updates and preserve stable IDs. Do not
reuse retired REQ/AC IDs for different behavior.

## Output

- Draft FRD at `.agents/work/YYYYMMDD_HHMM-product-<slug>.md`
- Approved FRD at `<docs-root>/product/features/<slug>.md`
- Optional summary of assumptions, open questions, and recommended follow-up
  FRDs when the original scope was broader than one feature

## Verification

- FRD represents one feature, not a feature group
- FRD follows `../_references/pdlc-artifacts/templates/feature-requirements.md`
- PREFIX is resolved and used consistently in all REQ/AC IDs
- Every REQ has a user story and at least one testable AC
- ACs are atomic and use correct modal verbs
- Personas, channels, constraints, business rules, permissions, and error
  scenarios are included when relevant
- No HOW content appears in requirements
- Existing REQ/AC IDs are preserved when behavior meaning is unchanged
- No traceability files are modified by this skill

## Escalation

Stop and ask the human if:

- `<docs-root>` is not specified
- The requested scope contains multiple independent features
- Required business context is missing and assumptions would drive core
  requirements
- The user asks to ground claims in source code — switch to
  `../pdlc-product-brownfield/SKILL.md`
- Existing FRD IDs conflict with the requested changes
- A requirement cannot be made testable without a product decision

## Reference

> **Methodology**: `../pdlc-product-authoring/SKILL.md` — Product-phase
> writing rules, conventions, quality checklist, beat completeness,
> dimensional scoring, and downstream consistency protocol
> **Conventions**:
> `../_references/pdlc-artifacts/greenfield-conventions.md` — Greenfield
> operating rules, evidence model, workflow sequence, and FRD rules
> **Template**: `../_references/pdlc-artifacts/templates/feature-requirements.md`
> **Examples**: `../_references/pdlc-artifacts/examples/e-commerce-frd.md`
> **Syntax**: `../_references/pdlc-artifacts/syntax-guide.md` — ID conventions
> and modal verb usage

Reference paths use installed locations under `../_references/pdlc-artifacts/`.
In a source checkout, the same files live under
`plugins/pdlc-artifacts/references/`.
