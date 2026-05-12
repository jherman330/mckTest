---
name: pdlc-foundation-specifications-greenfield
description: |
  Author foundation-level specifications from stakeholder intent —
  system diagrams, container specifications, and component specifications.
  Detects mode from user intent; can also be set explicitly.
  Triggers: "greenfield system diagrams",
  "design system architecture", "target container topology",
  "planned architecture diagrams", "define containers",
  "greenfield container specifications",
  "container specifications from intent", "planned deployable units",
  "document target containers", "greenfield component specifications",
  "component specifications from intent", "shared capabilities from intent",
  "design shared components", "foundation specifications from intent".
---

# Foundation Specifications — Greenfield

Author foundation-level design specifications from stakeholder intent,
Product Overview documents, FRDs, discovery notes, and architecture decisions.
This skill covers three artifact types, selected by **mode**:

| Mode | Artifact | Output path |
|------|----------|-------------|
| `diagrams` | System diagrams (Mermaid) | `<docs-root>/design/system-diagrams/` |
| `containers` | Container specifications (deployable units) | `<docs-root>/design/building-blocks/<name>-container.md` |
| `components` | Component specifications (shared capabilities) | `<docs-root>/design/building-blocks/<name>-component.md` |

**Recommended execution order:** diagrams -> containers -> components. Diagrams
establish intended topology; container specifications establish deployment and
runtime boundaries; component specifications define shared capabilities that
feature blueprints compose.

---

## Mode Detection

Detect mode from the user's request:

| Keywords | Mode |
|----------|------|
| "system diagrams", "architecture diagrams", "container topology", "target architecture" | `diagrams` |
| "container specifications", "deployable units", "document containers" | `containers` |
| "component specifications", "shared capabilities", "shared components" | `components` |

If the request is ambiguous, ask which mode to use. If the user says "all
foundation specifications" or "full foundation pass", run all three modes in
the order above.

---

## Operating Rules

> **RULE-GREENFIELD** — Stakeholder intent and approved upstream docs are the
> primary source. Separate confirmed facts from assumptions and open questions.

> **RULE-DRAFT-FIRST** — Draft missing foundation artifacts under
> `.agents/work/YYYYMMDD_HHMM-<type>-<slug>.md` and present them for human
> approval before writing to the final docs path.

> **RULE-LOADFIRST** — Before writing any diagram, container specification, or
> component specification, check whether the target file exists. If it does,
> load it completely and reconcile against current intent.

> **RULE-NO-CODE-FICTION** — Do not claim runtime evidence that has not been
> validated. Intended containers and components may be named from design intent,
> but uncertain design choices must be labeled as assumptions or open questions.

> **RULE-FEATURE-AGNOSTIC** — Foundation specifications describe shared
> architecture, deployable units, and reusable capabilities. Feature-specific
> workflows, UI details, and business logic belong in feature blueprints.

> **RULE-TRACE-SEPARATE** — Do not update `<docs-root>/traceability/` files
> here. Greenfield foundation specs may include requirement or capability
> references, but traceability maintenance is a separate step.

---

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Product, platform, or domain name** — the system being designed
- **Mode** — `diagrams`, `containers`, `components`, or full foundation pass
- **Architecture intent or capability scope** — what topology, deployable unit,
  or shared capability should be specified
- **Upstream context** — Product Overview docs, FRDs, discovery notes,
  stakeholder decisions, or architecture sketches

## Optional Inputs

- Target deployment model, runtime platform, hosting, or environment constraints
- Known applications, services, workers, databases, queues, caches, and external
  integrations
- Security, privacy, compliance, accessibility, reliability, observability, and
  performance constraints
- Existing ADRs or architecture decisions
- Feature blueprints that will compose the foundation capabilities
- Non-goals and deferred architecture decisions

---

## Mode: diagrams

Design intended system topology and produce or reconcile Mermaid diagrams.

### When to Activate

- `<docs-root>/design/system-diagrams/` is empty for a planned product,
  platform, or major capability
- Stakeholders need target architecture alignment before container or feature
  design
- Product Overview or FRDs imply multiple deployable units, integrations, or
  cross-system flows

### Process

1. **Load upstream context.** Read Product Overview docs, relevant FRDs,
   discovery notes, architecture sketches, and existing diagrams under
   `<docs-root>/design/system-diagrams/`.

2. **Identify intended containers and actors.** From stakeholder intent and
   approved docs, list:
   - Users, personas, and external actors
   - Browser/mobile/client applications
   - API services, backend services, and background workers
   - Datastores, caches, queues, object stores, and search indexes
   - External systems, SaaS dependencies, and integration partners
   - Environments or tenant/brand/market boundaries when architecturally
     important

   Mark each item as confirmed, assumed, or open.

3. **Choose diagram perspectives.** Produce at minimum `system-overview.md`
   with target C4 container-level topology. Add diagrams only when they clarify
   the design:

   | Diagram type | Purpose |
   |---|---|
   | System Architecture | C4 container topology and external dependencies |
   | Entity Relationship Diagram | Cross-container domain relationships |
   | Flow Diagram | End-to-end product or data flows spanning containers |
   | Component Interaction | Shared capability wiring where container view is too coarse |

4. **Draft or reconcile diagrams.** Use
   `../_references/pdlc-artifacts/templates/system-diagram.md`:
   - **Exists ->** Load and reconcile with current intent.
   - **Missing ->** Draft in `.agents/work/YYYYMMDD_HHMM-system-diagram-<name>.md`
     and present for approval before final write.

5. **Capture assumptions.** Include explicit assumptions and open questions for
   uncertain topology, ownership, or integration decisions.

### Output

- Updated or approved diagram files under `<docs-root>/design/system-diagrams/`
- Confirmed/assumed/open topology list

### Verification

- `system-overview.md` exists when a full topology pass is requested
- Every depicted container or external system is grounded in supplied intent,
  upstream docs, or a labeled assumption
- Diagram labels are consistent with container specification names when those
  specs exist
- Mermaid syntax is valid
- Open architecture questions are explicit
- No traceability files modified

---

## Mode: containers

Author container specifications for planned deployable or runnable units.

### When to Activate

- `<docs-root>/design/building-blocks/` is missing target container specs
- Architecture decisions define new applications, services, workers, or
  infrastructure units
- Feature blueprints need stable service/runtime boundaries to compose

### Process

1. **Load upstream and existing context.** Read Product Overview docs, relevant
   FRDs, architecture sketches, existing system diagrams, and existing
   `<docs-root>/design/building-blocks/<name>-container.md` files.

2. **Identify container boundaries.** A container is a deployable or runnable
   unit, such as:
   - Web app, mobile app backend, API server, or BFF
   - Domain service or shared platform service
   - Background worker, scheduler, or event consumer
   - Database, cache, queue, object store, or search service when owned or
     configured as part of the system
   - CI/CD pipeline or operational container when it has meaningful contracts

   Do not create container specs for feature groups, user journeys, or internal
   classes.

3. **Gather design detail per container.** Capture:
   - Purpose, primary consumers, and ownership
   - Runtime, framework, hosting, scaling, configuration, and secrets
   - Inbound protocols, outbound dependencies, and exposed contracts
   - Cross-cutting concerns: auth, validation, logging, tracing, rate limiting,
     error handling, privacy, accessibility, and resiliency
   - ADRs for non-obvious technical choices

4. **Apply decision gate per container.** Check for
   `<docs-root>/design/building-blocks/<name>-container.md`:
   - **Exists ->** Load and reconcile. Preserve correct decisions and update
     stale assumptions.
   - **Missing ->** Draft in `.agents/work/YYYYMMDD_HHMM-container-<name>.md`
     using `../_references/pdlc-artifacts/templates/container-specification.md`.
     Final filename: `<name>-container.md` matching the intended deployable
     unit name. Present for approval.

5. **Apply design syntax.** Use `#PascalCase` for runtime components and
   `` `CamelOrSnakeTypes` `` for schemas, DTOs, events, models, and contracts.

### Output

- Container specification files under `<docs-root>/design/building-blocks/`,
  named `<name>-container.md`

### Verification

- One specification file per requested or approved target container
- Each container is a deployable or runnable unit, not a feature group
- Inbound/outbound boundaries and key contracts are documented
- Security, configuration, observability, reliability, and error handling are
  covered when relevant
- Assumptions and open questions are explicit
- No traceability files modified

---

## Mode: components

Author component specifications for shared capabilities the product or planned
features will compose. Run after containers mode when container boundaries are
needed for component ownership.

### When to Activate

- `<docs-root>/design/building-blocks/` is missing shared capability specs
- Multiple planned features need the same auth, notification, persistence,
  search, scheduling, reporting, integration, or UI platform capability
- A feature blueprint would otherwise redefine shared architecture

### Process

1. **Load upstream and existing context.** Read Product Overview docs, relevant
   FRDs, approved feature blueprints, container specs, and existing component
   specs.

2. **Identify shared capabilities.** Look for capabilities that two or more
   features use or are expected to use:
   - Authentication, authorization, identity, and permissions
   - Notification, messaging, eventing, and integration gateways
   - Persistence gateways, repositories, domain services, search, or reporting
   - Shared frontend platform capabilities such as API clients, form providers,
     query/cache providers, routing, branding, or accessibility shells
   - Cross-feature workflows or services with stable contracts

   Exclude feature-specific UI, one-off business rules, and internal helpers
   with no reusable contract.

3. **Gather design detail per capability.** Capture:
   - Capability purpose and consumers
   - Core runtime components, their containers, and responsibilities
   - Relationship paragraphs that explain data flow and interaction direction
   - Key contracts, integration contracts, events, APIs, invariants, retry
     behavior, idempotency, ordering, and failure behavior
   - ADRs for trade-offs and design choices

4. **Apply decision gate per component.** Check for
   `<docs-root>/design/building-blocks/<name>-component.md`:
   - **Exists ->** Load and reconcile. Preserve stable component names and
     contracts when intent has not changed.
   - **Missing ->** Draft in `.agents/work/YYYYMMDD_HHMM-component-<name>.md`
     using `../_references/pdlc-artifacts/templates/component-specification.md`.
     Final filename: `<name>-component.md` (kebab-case). Present for approval.

5. **Keep composition clean.** Component specs define shared capabilities.
   Feature blueprints reference them through component composition instead of
   copying their internal design.

### Output

- Component specification files under `<docs-root>/design/building-blocks/`,
  named `<name>-component.md`

### Verification

- One specification file per requested or approved shared capability
- Capability is reusable across features or explicitly intended as shared
- Each runtime component appears once with clear responsibilities
- Relationship paragraphs connect components and explain data flow
- Contracts, events, APIs, invariants, and failure behavior are documented when
  relevant
- Assumptions and open questions are explicit
- No feature-specific components placed in `building-blocks/`
- No traceability files modified

---

## Escalation

Stop and ask the human if:

- `<docs-root>` is not specified
- The requested scope mixes unrelated products, platforms, or domains
- Core architecture intent is missing and assumptions would determine topology
- The human asks to ground claims in source code — switch to
  `../pdlc-foundation-specifications-brownfield/SKILL.md`
- A requested container is not deployable or runnable
- A requested component is feature-specific and belongs in a feature blueprint
- Existing foundation specs contradict new intent in ways that require an
  architecture decision

## Reference

> **Methodology**: `../pdlc-design-authoring/SKILL.md` — Specification
> conventions, composition-first principle, mention syntax, and quality
> checklist
> **Conventions**:
> `../_references/pdlc-artifacts/greenfield-conventions.md` — Greenfield
> operating rules, evidence model, workflow sequence, and foundation rules
> **Greenfield Product**: `../pdlc-product-greenfield/SKILL.md` — intent-first
> requirements discipline and assumption handling
> **Feature Blueprints**: `../pdlc-feature-blueprint/SKILL.md` — downstream
> implementation-ready feature design and composition rules
> **Templates**:
>   `../_references/pdlc-artifacts/templates/system-diagram.md`
>   `../_references/pdlc-artifacts/templates/container-specification.md`
>   `../_references/pdlc-artifacts/templates/component-specification.md`
> **Examples**: `../_references/pdlc-artifacts/examples/e-commerce-component-specification-brownfield.md`
> **Syntax**: `../_references/pdlc-artifacts/syntax-guide.md`

Reference paths use installed locations under `../_references/pdlc-artifacts/`.
In a source checkout, the same files live under
`plugins/pdlc-artifacts/references/`.
