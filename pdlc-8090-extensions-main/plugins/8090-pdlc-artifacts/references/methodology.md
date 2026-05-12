# 8090 Software Factory — Document Taxonomy & Conventions

All output must conform to the formats, conventions, and writing standards
described in this file and the accompanying templates and syntax guide.

## System Overview

Software Factory has four core artifact surfaces forming a pipeline:

1. **Requirements** — The single source of truth for product
   intent and the foundation for architecture and implementation. Transforms
   raw ideas, artifacts, and feedback into clear, structured requirements.
2. **Blueprints** — Architecture layer. Blueprints translate requirements into
   technical specs.
3. **Work Orders** — Execution layer. Work Orders are implementation tasks
   derived from blueprints.
4. **Validator** — Feedback layer. Captures user feedback and loops it back
   upstream.

Legacy module names remain accepted as synonyms for backward compatibility:
Refinery = Requirements, Foundry = Blueprints, Planner = Work Orders. Prefer
the canonical names in new user-facing content. See
`interoperability-glossary.md`.

Requirements describe *what* must be true from the user and business
perspective. Blueprints describe *how* the system is structured and behaves
to make that true. Together they form a complete product definition that is
testable in both directions: each Blueprint traces upward to Requirements
and downward to real code symbols and runtime interactions.

## Document Taxonomy

### Requirements Documents (legacy: Refinery)

Requirements organizes product intent into two document types:

- **Product Overview Documents** capture the high-level *why* and *what* for
  the entire product. The *why* is the business motivation: problems being
  solved, KPIs not being met, North Star goals. The *what* is the product
  description: what the product is and how its parts fit together. These
  documents give anyone — executive, product manager, or engineer — the
  context they need before looking at specific features.
- **Feature Requirements Documents (FRDs)** capture the localized *why* and
  *what* for individual features. The *why* is the user story: as a user, I
  need this capability so I can accomplish a specific goal. The *what* is the
  acceptance criteria: the specific behaviors the system must exhibit. Each
  FRD represents a single feature and acts as the authoritative specification
  for that functionality. FRDs are tightly aligned with Feature Blueprints to
  ensure product and technical intent stay in sync.

| Document Type | Scope | Created |
|---|---|---|
| Product Overview: Business Problem | Why the product exists | Auto-initialized |
| Product Overview: Current State | Status quo being improved | Auto-initialized |
| Product Overview: Personas | Users, goals, success criteria | Auto-initialized |
| Product Overview: Product Description | What the product is, how parts fit | Auto-initialized |
| Product Overview: Success Metrics | KPIs and measurement criteria | Auto-initialized |
| Product Overview: Technical Requirements | Cross-cutting constraints (auth, security, perf) | Auto-initialized |
| Feature Requirements Document (FRD) | Per-feature requirements | User-created |

### Blueprint Documents (legacy: Foundry)

| Blueprint Type | Category | Purpose |
|---|---|---|
| Container Blueprint | Foundation | C4 container: deployable unit (web app, API, DB, worker) |
| Component Blueprint | Foundation | Reusable system capability spanning components |
| Feature Blueprint | Feature | Composition of capabilities to satisfy an FRD |
| System Diagram | Foundation | Visual architecture (Mermaid) |

### Work Order Documents (legacy: Planner)

| Section | Purpose |
|---|---|
| Summary | What is being built/changed (2-3 sentences) |
| In Scope | Responsibilities owned by this work order |
| Out of Scope | Explicitly excluded/deferred items |
| Requirements | Verbatim copy of applicable REQ/AC from FRD |
| Blueprints | Source blueprint references with one-line summaries |
| E2E Acceptance Tests | Structured test specs with COV_ IDs |

## Key Conventions

### Requirement ID Format

```
REQ-[PREFIX]-NNN: Requirement Name
```

- PREFIX: Short abbreviation derived from feature name (e.g., CHK for
  Checkout, AUTH for Authentication)
- NNN: Zero-padded sequence number (001, 002, ...)
- Child features append suffix: REQ-AUTH-PR-001 (Password Reset under Auth)

### Acceptance Criteria Format

```
AC-[PREFIX]-NNN.N: When [condition], the system shall [behavior].
```

- Uses parent REQ number + dot + sub-number
- **shall** = mandatory, **should** = recommended, **may** = optional

### User Story Format

```
As a [role], I want to [action], so that I can [outcome].
```

### Mention Syntax (Blueprints only)

Three mention types: `#ComponentName` for runtime components,
`` `ElementName` `` for data shapes/contracts, `@SystemEntity` for
documents and platform entities.

Blueprints use `component` blocks for runtime nodes and `model` blocks
for canonical domain models. See `syntax-guide.md` for the full decision
tree, block syntax, authoring checklist, and examples.

## Writing Principles

1. **Requirements are implementation-agnostic.** They define WHAT and WHY,
   never HOW.
2. **Blueprints are code-grounded.** Components map to real runtime
   components; elements map to real schemas/types.
3. **Composition-first architecture.** Feature Blueprints compose shared
   capabilities from Component Blueprints; feature-specific components are
   the exception, not the norm.
4. **Structured + narrative.** Blocks are nodes; prose paragraphs between
   them are edges describing relationships.
5. **Implementable.** A Feature Blueprint provides enough architectural
   clarity for implementation without material ambiguity.
6. **Markdown-native.** Blueprints and Requirements are markdown documents
   with lightweight structured conventions.
7. **Living artifacts.** Blueprints evolve with the system as architecture
   and requirements change.
8. **Plain language.** Product Overview docs should be understandable by
   anyone in the company.
9. **Testable criteria.** Every AC must be specific enough to write a test
   for.
10. **Atomic criteria.** One behavior per AC. Split compound behaviors.

## Document Creation Workflow

Documents are created in a specific sequence as a product moves from
requirements through architecture to implementation:

1. **Product Manager defines features** in Requirements. Each feature
   auto-initializes a Feature Requirements Document (FRD) and a
   corresponding Feature Blueprint.
2. **Product Manager writes structured requirements** into FRDs using the
   REQ/AC format.
3. **Engineer reads requirements and identifies shared system capabilities**,
   then creates Component Blueprints for reusable cross-feature systems.
   Container Blueprints are typically established early and evolve as
   infrastructure grows.
4. **Engineer writes Feature Blueprints** that compose Component Blueprint
   capabilities and add feature-specific components where needed.
5. **Components migrate over time.** Components often start in Feature
   Blueprints and are refactored into Component Blueprints when reuse
   emerges across features — this lifecycle is expected.
6. **Work Orders are generated** from Feature Blueprints, breaking them
   into atomic implementation tasks.

## File Organization

Reference the templates directory for document-specific templates:

- `templates/product-overview.md` — Product Overview document templates
- `templates/feature-requirements.md` — FRD template
- `templates/container-blueprint.md` — Container Blueprint template
- `templates/component-blueprint.md` — Component Blueprint template
- `templates/feature-blueprint.md` — Feature Blueprint template
- `templates/system-diagram.md` — System Diagram template
- `templates/work-order.md` — Work Order template
- `syntax-guide.md` — Complete syntax and naming reference (includes
  authoring checklist)
- `examples/` — Worked examples demonstrating proper format
- `traceability/requirements-traceability.md` — Instructions for linking
  requirements to source code
- `traceability/blueprint-traceability.md` — Instructions for linking
  blueprints to source code

## Documentation Organization

When managing Software Factory files in the local filesystem, organize
documents to best fit the following:

- requirements/product-overview
- requirements/features
- blueprints/foundation
- blueprints/system-diagrams
- blueprints/features
- planner/

Work order plans use one file per feature: `<feature-slug>-workorders.md`
under `planner/`.
