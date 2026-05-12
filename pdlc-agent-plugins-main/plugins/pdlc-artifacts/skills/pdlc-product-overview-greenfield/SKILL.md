---
name: pdlc-product-overview-greenfield
description: |
  Author the six product overview narrative documents for a new product,
  service, or platform from stakeholder intent and discovery context.
  Triggers: "greenfield product overview", "write product overview",
  "create product context", "define product vision",
  "author product overview docs", "product overview from intent".
---

# Product Overview — Greenfield

Author the six executive-readable Product Overview documents for a product
that is being defined, modernized, or planned. This is an intent-first
workflow: documents capture what the product is meant to achieve, why it
matters, who it serves, and which constraints shape it.

## When to Activate

- Human asks to create or author product overview documents for a new product,
  service, platform, or major capability
- A project needs foundational context before FRDs or specifications are
  written
- `<docs-root>/product/product-overview/` is empty or missing overview
  documents and the source of truth is stakeholder intent rather than code
- Human wants executive-readable context for stakeholder alignment, product
  vision, business justification, success criteria, or personas

**Skip this skill for:** reverse-engineering product overviews from an
existing codebase. Use `../pdlc-product-overview-brownfield/SKILL.md` when
code evidence is the ground truth.

## Operating Rules

> **RULE-GREENFIELD** — Stakeholder intent is the primary source. Separate
> confirmed facts from assumptions and open questions.

> **RULE-NO-FICTIONAL-METRICS** — Do not invent precise metrics. Use numbers
> only when provided or clearly marked as assumptions requiring confirmation.

> **RULE-DRAFT-FIRST** — Draft missing overview documents under
> `.agents/work/YYYYMMDD_HHMM-product-overview-<document>.md` and present them
> for human approval before writing to `<docs-root>/product/product-overview/`.

> **RULE-LOADFIRST** — Before writing any overview document, check whether it
> already exists. If it does, load it and reconcile with the new intent rather
> than overwriting blindly.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Product or domain name** — the product, service, platform, or capability
  being defined
- **Problem or opportunity** — the business problem, user pain, or strategic
  opportunity the product addresses
- **Target users or personas** — primary user groups and stakeholder roles
- **Intended capabilities or scope boundaries** — what the product should and
  should not cover

## Optional Inputs

- Slice files as additional context for scope, naming, journeys, or known
  boundaries. Do not require a slice to author Product Overview documents.
- Current state or legacy landscape
- Known integrations, dependent services, and consuming systems
- Multi-tenant, multi-brand, multi-market, or deployment context
- Success criteria, KPIs, targets, and measurement methods
- Non-functional constraints: security, performance, reliability,
  accessibility, compliance, scalability, observability
- Discovery notes, strategy docs, architecture sketches, interview summaries,
  roadmap notes, or competitive analysis

## Product Overview Document Set

Product Overview documents sit at the top of the PDLC documentation hierarchy:

```text
Product Overview Documents (this skill)
    -> Feature Requirements Documents
        -> Feature Specifications
            -> Work Items
```

Generate one or more of these documents under
`<docs-root>/product/product-overview/`:

| Document | Purpose |
|---|---|
| `business-problem.md` | Why the product should exist and what problem it solves |
| `current-state.md` | How the problem is handled today and why that is insufficient |
| `personas.md` | Who the product serves, their goals, pain points, and success criteria |
| `product-description.md` | What the product is, its core capabilities, user journeys, and differentiators |
| `success-metrics.md` | How success will be measured and what outcomes matter |
| `technical-requirements.md` | Cross-cutting constraints that apply across features |

## Process

### Step 1: Confirm scope and document targets

Ask which documents are in scope when the human has not requested all six.
If the docs root is missing, stop and ask for it. If the product scope is too
broad, ask the human to narrow the first pass to one product, service,
platform, or major capability.

### Step 2: Load existing context

Read any provided discovery materials and existing files under
`<docs-root>/product/product-overview/`. Preserve useful prose that still
matches current intent. Identify contradictions, assumptions, and open
questions before drafting. If slice files are provided, treat them as
additional context only; use their scope, journeys, and boundaries to inform
the narrative without making them required inputs or hard evidence gates.

### Step 3: Gather missing inputs

Use the smallest necessary set of questions to fill critical gaps:

1. What business domain or user problem does this product address?
2. What current workflow, legacy system, or unmet need exists today?
3. Which users or stakeholders does the product serve?
4. What are the major capabilities or scope boundaries?
5. What systems, services, or external parties does it integrate with?
6. Does it need multi-tenant, multi-brand, regional, or market-specific
   behavior?
7. How will success be measured?
8. What non-functional constraints are already known?

When answers are incomplete, proceed with clearly labeled assumptions only if
the human approves that approach.

### Step 4: Draft the requested documents

Use `../_references/pdlc-artifacts/templates/product-overview.md` as the
structural baseline. The richer guidance below may be used to expand each
document while staying aligned to the template.

#### Business Problem

- Problem statement: 2-3 paragraphs explaining core pain points and why they
  matter
- Impact: affected users, operational cost, revenue risk, compliance risk,
  delay, error rates, or competitive disadvantage
- Root causes: systemic factors that make the problem persist
- Strategic imperative: why solving it matters now

#### Current State

- Existing solutions, manual processes, workarounds, or legacy systems
- Operational constraints such as performance, locking, workflow gaps,
  fragmented ownership, or support burden
- User experience limitations and data/reporting challenges
- Migration considerations and business continuity risks, if applicable

#### Personas

- 3-5 primary personas when possible
- For each persona: description, goals, pain points, success criteria, and
  usage context
- Secondary personas only when they have distinct needs but lower frequency or
  lower product influence

#### Product Description

- Overview: 2-3 paragraphs that establish purpose and value proposition
- Core capabilities: major functional areas, grouped by user value
- User journey: primary end-to-end flow and important secondary flows
- Differentiators: why this product improves on current alternatives
- Optional diagrams: Mermaid diagrams for product context, service
  dependencies, user flows, lifecycle states, or domain relationships
- Optional configuration context: reference data, tenant/brand/market rules,
  and configurable policies

#### Success Metrics

- North Star metric or strategic goals
- KPIs with definitions, targets, and measurement methods
- Leading indicators that predict adoption or outcome improvement
- Anti-metrics that must not regress
- Revenue, cost, risk, satisfaction, reliability, or operational impact when
  relevant

#### Technical Requirements

- Authentication and authorization constraints
- Security, privacy, compliance, and data handling requirements
- Performance, scalability, reliability, and availability targets
- Integration, observability, accessibility, and configuration constraints
- Business rules that apply across multiple features

### Step 5: Review before final write

For missing files, present drafts from `.agents/work/` and wait for approval
before writing final documents. For existing files, summarize proposed
reconciliation changes before applying them unless the human explicitly asked
for direct updates.

## Style Guidelines

- Write for product owners, architects, executives, and development leads
- Use plain language with enough technical depth to guide downstream work
- Keep requirements implementation-agnostic; do not prescribe classes,
  endpoints, schemas, or frameworks in Product Overview prose
- Quantify impact and targets when numbers are known
- Clearly distinguish current-state baselines from target-state goals
- Define ownership and boundaries at the service or capability level without
  over-designing implementation
- Use Mermaid for architecture, flow, or lifecycle diagrams when a diagram
  makes the narrative easier to understand
- Avoid ticket-system IDs, story keys, and internal tracking references unless
  the human explicitly requests them

## Output

- One or more Product Overview documents under
  `<docs-root>/product/product-overview/`
- Drafts for new documents under `.agents/work/` before final approval
- A short summary of assumptions and open questions when inputs are incomplete

## Verification

- Each requested document follows
  `../_references/pdlc-artifacts/templates/product-overview.md`
- Confirmed facts, assumptions, and open questions are clearly distinguishable
- Metrics are provided by the human, derived from supplied material, or marked
  as placeholders needing confirmation
- Product Overview content describes WHAT and WHY; design and implementation
  details are deferred to downstream specifications
- Existing files are loaded before update and not overwritten blindly
- No traceability files are modified by this skill

## Escalation

Stop and ask the human if:

- `<docs-root>` is not specified
- Product scope spans multiple unrelated products or domains
- Required business context is absent and assumptions would drive the document
- The human asks for code-grounded claims or reverse engineering from source
  code — switch to `../pdlc-product-overview-brownfield/SKILL.md`
- Existing overview documents contradict the new intent in ways that require a
  product decision

## Reference

> **Methodology**: `../pdlc-product-authoring/SKILL.md` — Product-phase
> writing rules, conventions, quality checklist, and examples
> **Conventions**:
> `../_references/pdlc-artifacts/greenfield-conventions.md` — Greenfield
> operating rules, evidence model, workflow sequence, and Product Overview rules
> **Template**: `../_references/pdlc-artifacts/templates/product-overview.md`

Reference paths use installed locations under `../_references/pdlc-artifacts/`.
In a source checkout, the same files live under
`plugins/pdlc-artifacts/references/`.
