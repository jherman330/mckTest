# Document Templates & Examples — Feature Blueprint

## Feature Summary

Document Templates & Examples provides a self-contained reference library of structural templates and worked examples that guide consistent PDLC artifact authoring. The library covers every artifact type in the lifecycle — feature requirements, three blueprint variants, work orders, system diagrams, and product overviews — with companion examples set in a shared e-commerce domain that demonstrate cross-artifact traceability. It satisfies the requirements defined in @Document Templates & Examples Requirements.

## Feature-Specific Components

### Template Architecture

The template library is organized as a flat collection of Markdown files under `references/templates/`, one file per artifact type. Each template file follows a consistent meta-structure that separates the template skeleton from authoring guidance (REQ-TMPL-002, REQ-TMPL-003).

**Template file meta-structure.** Every template file contains up to four layers, in order:

1. **Header block** — A prose introduction declaring the artifact category (Feature or Foundation) and a 1–2 sentence description of what the artifact type covers and its relationship to adjacent types. This satisfies REQ-TMPL-005 (category classification) and REQ-TMPL-004.2 (disambiguation from sibling types).

2. **Template skeleton** — A fenced Markdown code block containing the canonical section sequence with inline placeholders and section guidance. This is the authoritative structure that authors copy when creating a new document. Satisfies REQ-TMPL-002.1 (ordered section sequence) and REQ-TMPL-002.2 (inline guidance per section).

3. **Writing rules and quality constraints** — Numbered rules, checklists, or convention tables that govern style, structural decisions, and identification schemes. Satisfies REQ-TMPL-003. Not every template includes all three sub-types; each template includes only the constraints relevant to its artifact type.

4. **Applicability guidance** — "When to Create" and "When NOT to Create" sections defining situational usage criteria. Satisfies REQ-TMPL-004.1. Templates with straightforward applicability (e.g., feature requirements) omit this layer since their usage is unambiguous.

**Template inventory.** Seven template files cover twelve artifact types:

| Template File | Artifact Type(s) | Category | Requirement |
|---|---|---|---|
| `feature-requirements.md` | Feature Requirements Document | Feature | REQ-TMPL-001.1 |
| `feature-blueprint.md` | Feature Blueprint | Feature | REQ-TMPL-001.2 |
| `component-blueprint.md` | Component Blueprint | Foundation | REQ-TMPL-001.2 |
| `container-blueprint.md` | Container Blueprint | Foundation | REQ-TMPL-001.2 |
| `work-order.md` | Work Order | — | REQ-TMPL-001.3 |
| `system-diagram.md` | System Diagram | Foundation | REQ-TMPL-001.4 |
| `product-overview.md` | Business Problem, Current State, Personas, Product Description, Success Metrics, Technical Requirements | — | REQ-TMPL-001.5 |

The `product-overview.md` file is a composite: it contains six sub-templates within a single file, one per product overview facet. Each sub-template has its own template skeleton and, where applicable, its own writing guidance. This design reflects that the six facets are conceptually grouped (all are product overview documents) and individually too small to warrant separate files.

**Template independence.** Each template file is self-contained. Cross-template references exist for context — the work order template mentions that requirements come from an FRD, and the feature blueprint template references component blueprints — but no template requires reading another template to be usable. An author can open any single template file and produce a valid artifact without consulting the rest of the library.

### Section Contracts per Type

Each template defines a mandatory section sequence. The following contracts document the exact sections, their ordering, and their structural requirements.

#### Feature Requirements Document

| # | Section | Content Contract |
|---|---|---|
| 1 | Overview | 1–2 narrative paragraphs: problem and value, no mechanisms |
| 2 | Terminology | Definition list of feature-specific terms only |
| 3 | Requirements | Repeating pattern: `REQ-[PREFIX]-NNN` heading, User Story, Acceptance Criteria list |

**Structural conventions.** Requirement IDs use a short prefix derived from the feature name (e.g., CHK for Checkout), zero-padded to three digits. Acceptance criteria are numbered as parent-dot-child (e.g., AC-CHK-001.1). Child features append a suffix to the parent prefix (e.g., UM-RL for User Roles under User Management). The template demonstrates the repeatable requirement pattern with two full instances plus a fully structured AC sub-pattern (REQ-TMPL-002.3).

**Quality rules.** Five-point checklist enforced: user-centered, testable, atomic, unambiguous, correct modal verbs. Sub-feature decision criteria (split / merge / nest) are stated explicitly in the template (REQ-TMPL-003.2).

#### Feature Blueprint

| # | Section | Content Contract |
|---|---|---|
| 1 | Feature Summary | 2–3 sentences, user-centered, references FRD |
| 2 | Component Blueprint Composition | One `@[Name]` subsection per consumed shared capability |
| 3 | Feature-Specific Components | Component blocks for components that exist only for this feature |
| 4 | System Contracts | Subsections: Key Contracts, Integration Contracts |
| 5 | Architecture Decision Records | Repeating ADR pattern: Context, Decision, Consequences |

**Composition paragraphs.** Each `@[Component Blueprint Name]` subsection must name concrete components with `#Component` mentions, state data flow direction, identify contracts crossing boundaries, and explain rationale. Feature-specific components receive full `component` blocks within Feature-Specific Components; shared components are referenced only, never redefined (REQ-TMPL-003.1 — the "do not redefine" rule is a quality constraint stated in the template).

#### Component Blueprint

| # | Section | Content Contract |
|---|---|---|
| 1 | Capability Summary | 2–3 sentences: capability, key elements, data flow |
| 2 | Core Components | Logical groups containing `component` blocks and relationship paragraphs |
| 3 | System Contracts | Subsections: Key Contracts, Integration Contracts |
| 4 | Architecture Decision Records | Repeating ADR pattern |

**Component block structure.** Each `component` block has three fields: `name`, `container`, and `responsibilities` (list). Relationship paragraphs between component blocks connect them by naming both components with `#` mentions, stating direction, data flow, and rationale. The template specifies one relationship per paragraph. Grouping guidance (Ingestion/Orchestration/Persistence/Presentation or Backend/Frontend or Producer/Consumer) is provided but not prescriptive.

**Applicability.** The template includes both "When to Create" and "When NOT to Create" criteria. A component blueprint is warranted when a capability is shared by 2+ features, has internal multi-component structure, and establishes contracts others reference. It is not warranted for single utilities, feature-specific logic, or already-documented infrastructure (REQ-TMPL-004).

#### Container Blueprint

| # | Section | Content Contract |
|---|---|---|
| 1 | Container Summary | 2–3 sentences: what, role, consumers |
| 2 | Infrastructure | Subsections: Technology Stack, Runtime Environment, Configuration |
| 3 | Entry Points and Boundaries | Subsections: Inbound, Outbound, Cross-Cutting Concerns |
| 4 | System Contracts | Subsections: Key Contracts, Integration Contracts |
| 5 | Architecture Decision Records | Repeating ADR pattern |

**Category and scope.** Foundation category, infrastructure-focused, feature-agnostic. Maps to C4 container concept — a separately deployable or runnable unit. The template differentiates itself from component blueprints by scope: containers describe the deployment envelope; components describe the capabilities hosted within (REQ-TMPL-005.2).

#### Work Order

| # | Section | Content Contract |
|---|---|---|
| 1 | Summary | 2–3 sentences: outcome and system impact |
| 2 | In Scope | Bulleted functional boundaries |
| 3 | Out of Scope | Explicit exclusions with cross-references to owning work orders |
| 4 | Requirements | Verbatim copy from FRD, identical formatting and IDs |
| 5 | Blueprints | Referenced blueprint documents with one-line summaries |
| 6 | E2E Acceptance Tests | `COV_[PREFIX]_[NNN]` structured specs mapping to REQ/AC IDs |

**Verbatim requirement rule.** The template's most distinctive quality constraint: requirements in a work order must be verbatim copies from the FRD with no modifications to wording, IDs, or structure (REQ-TMPL-003.1). This ensures traceability is mechanical, not interpretive.

**E2E test structure.** Coverage IDs follow the pattern `COV_[PREFIX]_[NNN]` mapping directly to requirement IDs. Each coverage block includes file path, tags, priority, and numbered step sequences with sign-in, action, and assertion steps.

#### System Diagram

| # | Section | Content Contract |
|---|---|---|
| 1 | Diagram Purpose | 2–3 sentences: what, which perspective, intended audience |
| 2 | Diagram | Mermaid code block |
| 3 | Legend | Shape/color/line definitions; omit if self-explanatory |
| 4 | Key Relationships | Prose paragraphs on non-obvious interactions |
| 5 | Notes | Constraints, assumptions, scope boundaries; optional |

**Mermaid conventions.** The template prescribes diagram type selection (graph TD/LR for architecture, erDiagram for ERDs, sequenceDiagram for flows), edge labeling with protocol/data shapes, and subgraph grouping aligned with container blueprint names. A diagram type table maps four use cases to recommended Mermaid constructs.

#### Product Overview (Composite)

Six sub-templates, each with its own section contract:

| Sub-Template | Sections |
|---|---|
| Business Problem | Problem Statement, Impact, Root Causes |
| Current State | Existing Solutions, Limitations, Migration Considerations |
| Personas | Repeating: Persona Name — Role Title (Goals, Pain Points, Success Criteria, Usage Context) |
| Product Description | Overview, Key Capabilities, User Journey, Differentiators |
| Success Metrics | North Star Metric, Key Performance Indicators (table), Leading Indicators, Anti-Metrics |
| Technical Requirements | Auth & Authz, Security, Performance, Scalability, Integrations, Reliability, Observability, Accessibility |

The Personas sub-template includes specific writing guidance: make personas feel real, merge personas with identical goals, 3–5 personas is typical (REQ-TMPL-003.1). The repeatable pattern is demonstrated with two instances plus the instruction to repeat (REQ-TMPL-002.3).

### Example Architecture

Worked examples live under `references/examples/`, one file per artifact instance. All examples share a single domain: an e-commerce platform's checkout flow (REQ-TMPL-007.1).

**Example inventory.**

| Example File | Artifact Type | Corresponding Template | Domain Entity |
|---|---|---|---|
| `e-commerce-frd.md` | Feature Requirements | `feature-requirements.md` | Checkout |
| `e-commerce-feature-blueprint.md` | Feature Blueprint | `feature-blueprint.md` | Checkout |
| `e-commerce-component-blueprint.md` | Component Blueprint | `component-blueprint.md` | Notification Delivery |
| `e-commerce-work-order.md` | Work Order | `work-order.md` | Checkout Payment Flow |

This covers four artifact types (REQ-TMPL-006.1). Each example is a complete document that follows its corresponding template structure without omitting any required sections (REQ-TMPL-006.2). Content is substantive — real e-commerce domain concepts like cart items, payment intents, fulfillment holds, and notification channels, not abstract placeholders (REQ-TMPL-006.3).

**Coverage asymmetry.** Three artifact types lack worked examples: container blueprint, system diagram, and product overview. This is by design — the requirement (REQ-TMPL-006.1) mandates examples for the four most-authored types. Container blueprints, system diagrams, and product overviews have sufficient inline guidance in their templates and simpler structural patterns that do not require worked demonstrations.

### Template–Example Coherence Model

The examples form a directed acyclic graph of cross-references within the shared e-commerce domain. This graph demonstrates PDLC artifact traceability in practice (REQ-TMPL-007).

**Cross-reference graph:**

```
e-commerce-frd.md (Checkout FRD)
  ├─ defines REQ-CHK-001, REQ-CHK-002, REQ-CHK-003
  │
  ├──▶ e-commerce-feature-blueprint.md (Checkout Feature Blueprint)
  │     ├─ references @Checkout Requirements (the FRD)
  │     ├─ composes @Identity and Session Management (external, not exampled)
  │     ├─ composes @Order Lifecycle (external, not exampled)
  │     ├─ composes @Notification Delivery ──▶ e-commerce-component-blueprint.md
  │     └─ defines #CheckoutApiController, #CheckoutPage
  │
  ├──▶ e-commerce-component-blueprint.md (Notification Delivery)
  │     ├─ defines #NotificationRouter, #NotificationDeliveryService,
  │     │         #NotificationLogStore, #NotificationStatusClient
  │     └─ referenced by feature blueprint via @Notification Delivery
  │
  └──▶ e-commerce-work-order.md (Checkout Payment Flow)
        ├─ requirements: REQ-CHK-002, REQ-CHK-003 (verbatim from FRD)
        ├─ references: Checkout Feature Blueprint, Identity and Session Management,
        │              Order Lifecycle
        └─ defines: COV_CHK_002, COV_CHK_003 (E2E coverage IDs mapping to REQs)
```

**Verbatim requirement traceability.** The work order example includes REQ-CHK-002 (Payment Submission) and REQ-CHK-003 (Payment Confirmation) with identical IDs, user stories, and acceptance criteria text as the FRD example. This satisfies REQ-TMPL-007.3 and demonstrates the work order template's verbatim-copy rule in practice. An author can diff the two documents and confirm zero content drift.

**Component reference chain.** The feature blueprint example references `#NotificationRouter` from the component blueprint example. This demonstrates the composition-first pattern: the feature blueprint does not redefine the component — it describes how checkout uses the notification capability. The component blueprint, in turn, is feature-agnostic: it never mentions checkout, preserving reusability (REQ-TMPL-007.2).

**Boundary references.** The feature blueprint example also composes `@Identity and Session Management` and `@Order Lifecycle` — two capabilities that do not have corresponding example documents. This is intentional: it demonstrates that real feature blueprints reference capabilities beyond the example set without violating coherence. The coherence requirement (REQ-TMPL-007.2) applies to explicit cross-references between provided examples, and these two references point outward to the hypothetical broader system, not to other examples.

## System Contracts

### Key Contracts

- **Template completeness.** Every artifact type in the PDLC has exactly one template. A new artifact type must have a template authored before any documents of that type are created. (REQ-TMPL-001)
- **Section ordering is authoritative.** The section sequence in a template skeleton defines the canonical order for documents of that artifact type. Authors may not reorder sections. (REQ-TMPL-002.1)
- **Template self-containment.** Each template file is usable in isolation. Cross-template contextual references are permitted; cross-template functional dependencies are not.
- **Quality rule precedence.** When a template's writing rules conflict with general project conventions, the template's rules govern for documents of that artifact type.
- **Example domain consistency.** All examples share a single domain. Introducing a second domain requires explicit justification and internal consistency among the second domain's examples. (REQ-TMPL-007.1)
- **Verbatim requirement copying.** Work order requirements are verbatim reproductions of FRD content — identical IDs, user stories, and acceptance criteria text with no modifications. (REQ-TMPL-007.3)

### Integration Contracts

- **Template consumption.** Templates are consumed by document authors (human or agent) as copy-and-fill-in skeletons. The fenced Markdown code block within each template file is the copyable unit. Content outside the fence (header block, writing rules, applicability guidance) is authoring reference only and is not copied into produced documents.
- **Example consumption.** Examples are consumed as read-only reference documents. Authors consult examples for tone, depth, and content calibration alongside the template for structural compliance. Examples are not copied; they are pattern-matched against.
- **Cross-artifact mention conventions.** Three mention syntaxes are used consistently across templates and examples: `@DocumentName` for blueprint/document references, `#ComponentName` for runtime component references, and `` `Element` `` for data shapes and contracts. These conventions are defined in the feature blueprint and component blueprint templates and demonstrated in their corresponding examples.

## Architecture Decision Records

### ADR-001: Flat File Collection over Registry or Index

**Context:** The template library needs a discovery and organization mechanism. Options considered: (a) a flat directory of Markdown files with naming conventions, (b) a registry file (e.g., `templates.json`) indexing templates with metadata, (c) a hierarchical directory structure grouping templates by category.

**Decision:** Flat file collection under `references/templates/` with one file per artifact type. Category metadata is embedded in each template's header block rather than in an external index.

**Consequences:** Simplest possible structure — no indirection, no sync between index and files, no category directories to navigate. Trade-off: discovering all templates requires listing the directory or reading the plugin documentation; there is no single manifest to query programmatically. Acceptable because the template count is small (7 files) and stable.

### ADR-002: Composite Product Overview File

**Context:** The product overview artifact type contains six sub-types (Business Problem, Current State, Personas, etc.). Options: (a) one file per sub-type (6 files), (b) one composite file containing all six.

**Decision:** Single composite file (`product-overview.md`) containing all six sub-templates. Each sub-template has its own heading, template skeleton, and writing guidance within the file.

**Consequences:** Reduces file count and keeps the six conceptually related facets co-located. Authors creating product overview documents can see all six facets in one read. Trade-off: the file is longer than other template files. Acceptable because each sub-template is compact (10–20 lines of skeleton) and the six facets are always authored together during project initialization.

### ADR-003: Shared Domain for All Examples

**Context:** Worked examples need a domain that is concrete enough to demonstrate realistic content but generic enough that all artifact types can be illustrated within it (REQ-TMPL-007.1).

**Decision:** All examples use an e-commerce platform's checkout flow as the shared domain. The FRD covers checkout (cart review, payment, confirmation). The feature blueprint covers checkout orchestration. The component blueprint covers notification delivery (a cross-cutting capability exercised by checkout). The work order covers payment implementation (a subset of checkout requirements).

**Consequences:** Strong traceability demonstration — requirements flow from FRD to feature blueprint to work order with visible cross-references. The notification delivery component blueprint shows that component blueprints are feature-agnostic while still being referenceable from feature blueprints. Trade-off: the e-commerce domain cannot demonstrate every artifact type equally well (no container blueprint or system diagram examples), but the four most-authored types are covered.

### ADR-004: Coverage Asymmetry — Not Every Type Gets an Example

**Context:** REQ-TMPL-006 requires examples for four artifact types. Three additional types exist (container blueprint, system diagram, product overview) without mandated examples.

**Decision:** Provide examples only for the four most-authored types: feature requirements, feature blueprint, component blueprint, and work order. Rely on template inline guidance for the remaining three.

**Consequences:** Keeps the example set focused and maintainable. The four exampled types are the ones with the most complex structural requirements and the highest authoring frequency, making them the highest-value targets for worked examples. Container blueprints, system diagrams, and product overviews have simpler or more self-evident structures where template guidance alone is sufficient. If future feedback indicates authors struggle with the un-exampled types, additional examples can be added using the existing e-commerce domain.
