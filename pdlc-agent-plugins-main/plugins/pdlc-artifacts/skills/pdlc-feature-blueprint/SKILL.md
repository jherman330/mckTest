---
name: pdlc-feature-blueprint
description: |
  Author implementation-ready feature blueprints that combine domain model,
  workflow, UI, API, service, data, contract, ADR, and traceability detail in
  one artifact. Use when asked to create, adapt, write, or review a feature
  blueprint. Triggers: "feature blueprint", "write blueprint", "blueprint a
  feature", "adapt blueprint".
disable-model-invocation: false
---

# Feature Blueprint Authoring

Create one implementation-ready Feature Blueprint for a feature. Do not split
work into parent and child feature documents: child features are not a
supported concept. A feature blueprint may contain domain-level patterns and
specific implementation details in the same artifact.

---

## Purpose

Feature Blueprints describe how a feature works end-to-end: domain model,
state transitions, mechanisms, UI components, backend components, APIs, data
schemas, system contracts, integration events, ADRs, and requirement
traceability.

Use a Feature Blueprint when the team needs enough technical detail for
developers or agents to implement a user-facing capability without inventing
architecture.

---

## When To Use

- Creating a new feature design from requirements or stakeholder intent
- Turning rough feature notes into an implementation-ready technical artifact
- Defining state machines, domain entities, workflows, UI components, backend
  services, and API contracts for one feature
- Documenting feature-specific business logic, validation, caching, events, and
  error handling
- Reviewing a blueprint for completeness before implementation

---

## Required Context

Before authoring, determine the evidence mode:

### Intent-First Mode

Use intent-first mode when no source roots or existing implementation are
provided.

1. Read approved FRDs, Product Overview docs, foundation specifications, and
   system diagrams when available.
2. Treat approved Product and Design artifacts as the source of truth.
3. Name intended components, contracts, dependencies, and data shapes only from
   approved intent or clearly labeled assumptions.
4. Do not require code inspection, claim runtime evidence, or invent current
   implementation details.

### Code-Grounded Mode

Use code-grounded mode when source roots, existing implementation, or runtime
artifacts are provided.

1. Read the corresponding requirements or product notes when available.
2. Inspect existing specifications, APIs, components, domain models, and
   service boundaries.
3. Treat current code as a constraint on shipped behavior and label planned
   behavior that is not yet represented in code.
4. Identify shared capabilities the feature composes instead of redefining
   them.

In either mode, ask only when feature scope, service ownership, or critical
constraints are ambiguous enough to change the design. If no upstream
requirements exist, proceed from user intent and clearly state assumptions in
the draft.

---

## Document Structure

Use this structure by default. Omit sections only when not applicable, and say
why if omission could surprise a reviewer.

1. **Feature Summary** — 1-2 paragraphs describing user value, key flows,
   service ownership, and feature boundaries.
2. **Component Blueprint Composition** — how the feature uses shared platform
   capabilities such as `#ApiClient`, `#AuthProvider`, `#QueryClientProvider`,
   `#FormProvider`, `#BrandProvider`, or project-specific capabilities.
3. **State Machine** — Mermaid state diagram and state definitions when the
   feature has meaningful lifecycle state.
4. **Domain Model** — entities, attributes, relationships, ownership, storage,
   and invariants.
5. **Mechanisms and Workflows** — key mechanisms, sagas, orchestration steps,
   compensation steps, and workflow ordering.
6. **Feature-Specific Components** — frontend and backend components with
   responsibilities and relationship prose.
7. **Data Model** — request/response schemas, feature-specific tables,
   client-side state, validation schemas, and cache keys.
8. **System Contracts** — key contracts, integration contracts, events
   published/consumed, and REST API endpoints.
9. **Architecture Decision Records** — important technical decisions in
   Context / Decision / Consequences format.
10. **Traceability Matrix** — local requirement and acceptance-criteria IDs,
    short descriptions, and blueprint coverage. Do not use Jira, ARGO, or
    ticket IDs.

---

## Template

Load `../_references/pdlc-artifacts/templates/feature-blueprint.md` when
drafting the document body. Keep this skill focused on required sections,
writing rules, and validation behavior.

---

## Writing Rules

### General

- Keep the artifact feature-scoped. Do not create "parent feature" or "child
  feature" sections.
- Use technical, implementation-ready prose for developers and coding agents.
- No Jira, ARGO, or ticket references. Trace by local `REQ-*` and `AC-*`
  IDs; include short descriptions only as readable labels.
- Use `#ComponentName` for runtime components, `` `ElementName` `` for data
  shapes/contracts, and `@FeatureName` or `@CapabilityName` for document
  references.
- Use fenced code blocks with language hints: `component`, `model`, `json`,
  `sql`, `mermaid`.
- Define each component, entity, event list, and state enum exactly once.
  Cross-reference instead of duplicating definitions.

### Component Responsibilities

- Each feature-specific component block should list 6-12 specific
  responsibilities.
- Responsibilities should be testable and concrete: endpoint called, schema
  validated, state updated, event emitted, cache invalidated, or error returned.
- Relationship paragraphs after component blocks describe interactions and
  data flow. They should not merely restate responsibilities.

### Frontend / Backend Separation

Frontend components must not claim server-side responsibilities:

- No database writes from browser components
- No direct Kafka/MSK event publishing from browser components
- No direct calls from browser components to backend-owned services such as
  Inventory, Pricing, or Payment unless that is an explicit public API
- No saga orchestration from browser components

Frontend components should:

- Call the feature's API endpoints
- Handle API responses and local UI state
- Manage client-side caching and invalidation
- Display validation, loading, and error states

Name frontend coordination components as `*Orchestrator` when they coordinate
multi-step client behavior, and keep backend workflow ownership explicit.

### API and Data Consistency

- GET requests must not have request bodies. Use query parameters or redesign
  as POST.
- Keep `#ApiClient`, Data Model, and REST API Endpoints method/path references
  consistent.
- Every entity referenced in API responses, status polling, audit/history
  endpoints, or foreign keys must have a Domain Model definition.
- State enums must include terminal states and transition documentation.
- State whether foreign keys are relationally enforced or logical references
  across stores/services.

### Workflow Completeness

- All write operations should specify idempotency behavior.
- Workflows that place holds must define expiration, release, and compensation.
- If a hold requires a paired lock or reservation, document both as one
  correctness contract.
- Payment workflows must include authorization, capture after successful state
  change, void on failure, and refund for downgrade/return flows when
  applicable.
- Compensation steps must be ordered and tied to failure points.

### Integration Contracts

- Distinguish external HTTP integrations from internal in-process components.
- Use HTTP method/path syntax for external services.
- Use function call syntax for internal components.
- Document all events published and consumed with trigger, payload fields, and
  consumers/producers.
- Define expected error responses and user-facing error messages.

---

## Pre-Submission Checklist

Before finalizing any blueprint, verify:

### Scope and References

- [ ] Artifact is one Feature Blueprint, not parent/child feature split
- [ ] All `@FeatureName` / `@CapabilityName` references point to known docs or
      are listed as assumptions
- [ ] Shared capabilities are composed, not redefined
- [ ] No duplicate component, entity, state, or event definitions

### Frontend / Backend Separation

- [ ] No frontend component updates database state directly
- [ ] No frontend component publishes backend events directly
- [ ] No frontend component calls backend-owned internal services directly
- [ ] Frontend orchestrators only call public feature/service APIs
- [ ] Backend controllers/services document all server-side coordination

### Workflow Completeness

- [ ] Every hold/reservation/lock flow has required paired steps and
      compensation
- [ ] Payment authorization, capture, void, and refund flows are complete where
      applicable
- [ ] Saga/workflow steps are numbered and ordered
- [ ] Idempotency is documented for writes

### Data and API Completeness

- [ ] Every entity referenced by APIs is defined
- [ ] Every entity has ownership and storage location
- [ ] State enums include terminal states and transition paths
- [ ] HTTP methods match request body requirements
- [ ] `#ApiClient`, Data Model, and REST API Endpoints agree
- [ ] Validation rules and error responses are documented

### Traceability

- [ ] Local `REQ-*` and `AC-*` IDs map to blueprint coverage without ticket IDs
- [ ] Contracts cover invariants, integrations, events, and failure behavior
- [ ] ADRs capture non-obvious trade-offs

---

## Workflow

### Author New Feature Blueprint

1. Determine evidence mode from the provided inputs.
2. In intent-first mode, read approved Product, FRD, foundation, and diagram
   artifacts; label assumptions and open questions.
3. In code-grounded mode, also inspect components, APIs, models, service
   boundaries, events, storage, and tests.
4. Decide feature scope and assumptions.
5. Draft using the template and writing rules above.
6. Save draft to `.agents/work/YYYYMMDD_HHMM-feature-blueprint-<slug>.md`.
7. Present summary and ask for approval before moving into canonical docs.
8. On approval, write to
   `<docs-root>/design/features/<feature-slug>.md` or the approved
   project-specific blueprint location.

### Adapt Source Blueprint Material

When adapting older parent/child blueprint guidance:

1. Merge parent-level domain sections and child-level implementation sections
   into one Feature Blueprint.
2. Rename "parent feature" language to "feature domain", "shared mechanism",
   or "domain-level section" only when needed.
3. Rename "child feature" language to "feature-specific flow", "capability",
   or "implementation section" only when needed.
4. Remove any section whose only purpose is listing child features.
5. Preserve useful completeness rules: service ownership, state machines,
   hold/payment workflow correctness, HTTP method consistency, entity
   completeness, frontend/backend separation, events, ADRs, and traceability.

---

## Reference

> **Conventions**:
> `../_references/pdlc-artifacts/greenfield-conventions.md` — Greenfield
> operating rules, evidence model, workflow sequence, and feature blueprint
> rules
> **Template**: `../_references/pdlc-artifacts/templates/feature-blueprint.md`
> **Design Methodology**: `../pdlc-design-authoring/SKILL.md` — specification
> composition, contracts, ADRs, mention syntax, and quality checklist

Reference paths use installed locations under `../_references/pdlc-artifacts/`.
In a source checkout, the same files live under
`plugins/pdlc-artifacts/references/`.

---

## Anti-Patterns

| Anti-Pattern | Do Instead |
|---|---|
| Splitting one feature into parent and child blueprint files | Write one feature blueprint with domain and implementation sections |
| Frontend component owns database/event/saga work | Put ownership in backend components and expose API contracts |
| GET endpoint with JSON body | Use query params or POST |
| Repeating entity/event definitions in multiple sections | Define once and cross-reference |
| Ticket IDs in traceability | Use local `REQ-*` and `AC-*` IDs |
| Vague component responsibilities | Name exact APIs, schemas, state changes, events, and errors |
