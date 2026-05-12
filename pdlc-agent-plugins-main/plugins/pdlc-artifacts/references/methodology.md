# Document Taxonomy & Conventions

All output must conform to the formats, conventions, and writing standards
described in this file and the accompanying templates and syntax guide.

## System Overview

The PDLC pipeline has four core phases:

1. **Product** — Requirements layer. The single source of truth for product
 intent and the foundation for architecture and implementation. Transforms
 raw ideas, artifacts, and feedback into clear, structured requirements.
2. **Design** — Architecture layer. Specifications translate requirements into
 technical specs.
3. **Implementation** — Execution layer. Work Items are implementation tasks
 derived from specifications.
4. **Validator** — Feedback layer. Captures user feedback and loops it back
 upstream.

Requirements describe *what* must be true from the user and business
perspective. Specifications describe *how* the system is structured and behaves
to make that true. Together they form a complete product definition that is
testable in both directions: each Specification traces upward to Requirements
and downward to real code symbols and runtime interactions.

Product documents can be authored from two sources. Greenfield Product
Overview documents and FRDs are intent-first: they capture stakeholder goals,
assumptions, personas, constraints, business rules, and success criteria before
implementation exists. Brownfield Product documents are code-first and must
ground significant claims in source evidence. Both use the same templates and
ID conventions.

## Document Taxonomy

### Product Documents (Requirements)

Product organizes requirements into two document types:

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
 for that functionality. FRDs are tightly aligned with Feature Specifications in
 Design to ensure product and technical intent stay in sync.

| Document Type | Scope | Created |
|---|---|---|
| Product Overview: Business Problem | Why the product exists | Auto-initialized |
| Product Overview: Current State | Status quo being improved | Auto-initialized |
| Product Overview: Personas | Users, goals, success criteria | Auto-initialized |
| Product Overview: Product Description | What the product is, how parts fit | Auto-initialized |
| Product Overview: Success Metrics | KPIs and measurement criteria | Auto-initialized |
| Product Overview: Technical Requirements | Cross-cutting constraints (auth, security, perf) | Auto-initialized |
| Feature Requirements Document (FRD) | Per-feature requirements | User-created |

### Design Documents (Specifications)

| Specification Type | Category | Purpose |
|---|---|---|
| Container Specification | Foundation | C4 container: deployable unit (web app, API, DB, worker) |
| Component Specification | Foundation | Reusable system capability spanning components |
| Feature Specification | Feature | Composition of capabilities to satisfy an FRD |
| System Diagram | Foundation | Visual architecture (Mermaid) |

### Implementation Documents (Work Items)

| Section | Purpose |
|---|---|
| Summary | What is being built/changed (2-3 sentences) |
| In Scope | Responsibilities owned by this work item |
| Out of Scope | Explicitly excluded/deferred items |
| Requirements | Verbatim copy of applicable REQ/AC from FRD |
| Specifications | Source specification references with one-line summaries |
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
| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-NNN.N | [Precondition / context] | [Action or trigger] | The system shall/should/may [expected outcome] |
```

- Uses parent REQ number + dot + sub-number
- **shall** = mandatory, **should** = recommended, **may** = optional — in the Then column

### User Story Format

```
As a [role], I want to [action], so that I can [outcome].
```

### Mention Syntax (Specifications only)

Three mention types: `#ComponentName` for runtime components,
`` `ElementName` `` for data shapes/contracts, `@SystemEntity` for
documents and platform entities.

Specifications use `component` blocks for runtime nodes and `model` blocks
for canonical domain models. See `syntax-guide.md` for the full decision
tree, block syntax, authoring checklist, and examples.

## Writing Principles

1. **Requirements are implementation-agnostic.** They define WHAT and WHY,
 never HOW.
2. **Specifications are code-grounded.** Components map to real runtime
 components; elements map to real schemas/types.
3. **Composition-first architecture.** Feature Specifications compose shared
 capabilities from Component Specifications; feature-specific components are
 the exception, not the norm.
4. **Structured + narrative.** Blocks are nodes; prose paragraphs between
 them are edges describing relationships.
5. **Implementable.** A Feature Specification provides enough architectural
 clarity for implementation without material ambiguity.
6. **Markdown-native.** Specifications and Requirements are markdown documents
 with lightweight structured conventions.
7. **Living artifacts.** Specifications evolve with the system as architecture
 and requirements change.
8. **Plain language.** Product Overview docs should be understandable by
 anyone in the company.
9. **Testable criteria.** Every AC must be specific enough to write a test
 for.
10. **Atomic criteria.** One behavior per AC. Split compound behaviors.

## Document Creation Workflow

Documents are created in a specific sequence as a product moves from
requirements through architecture to implementation:

1. **Product Manager defines features** in Product. Each feature
 auto-initializes a Feature Requirements Document (FRD) and a
 corresponding Feature Specification.
2. **Product Manager writes structured requirements** into FRDs using the
 REQ/AC format.
3. **Engineer reads requirements and identifies shared system capabilities**,
 then creates Component Specifications for reusable cross-feature systems.
 Container Specifications are typically established early and evolve as
 infrastructure grows.
4. **Engineer writes Feature Specifications** that compose Component Specification
 capabilities and add feature-specific components where needed.
5. **Components migrate over time.** Components often start in Feature
 Specifications and are refactored into Component Specifications when reuse
 emerges across features — this lifecycle is expected.
6. **Implementation generates Work Items** from Feature Specifications, breaking them
 into atomic implementation tasks.

## File Organization

Reference the templates directory for document-specific templates:

- `templates/product-overview.md` — Product Overview document templates
- `templates/feature-requirements.md` — FRD template
- `templates/container-specification.md` — Container Specification template
- `templates/component-specification.md` — Component Specification template
- `templates/feature-specification.md` — Feature Specification template
- `templates/system-diagram.md` — System Diagram template
- `templates/work-item.md` — Work Item template
- `syntax-guide.md` — Complete syntax and naming reference (includes
 authoring checklist)
- `examples/` — Worked examples demonstrating proper format
- `traceability/requirements-traceability.md` — Instructions for linking
 requirements to source code
- `traceability/specification-traceability.md` — Instructions for linking
 specifications to source code

## Documentation Organization

When managing PDLC documentation files in the local filesystem, organize
documents to best fit the following:

- product/product-overview
- product/features
- design/foundation
- design/system-diagrams
- design/features
- implementation/
  - work-items/

Work item plans use one file per atomic work item:
`<feature-slug>-wi-<N>-<short-slug>.md` under
`implementation/work-items/`.
