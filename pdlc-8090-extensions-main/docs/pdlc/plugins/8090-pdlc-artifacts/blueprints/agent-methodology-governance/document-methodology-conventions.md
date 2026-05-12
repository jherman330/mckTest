# Document Methodology & Conventions — Feature Blueprint

## Feature Summary

The Document Methodology & Conventions feature establishes the authoring
standard that governs every PDLC artifact — requirements, blueprints, work
orders, and diagrams. It provides a specification architecture composed of
layered reference documents, a syntax system for structured declarations and
cross-document references, and an enforcement model based on checklists and
modal verb obligations. Together these ensure that any author can produce
consistent, navigable, unambiguous documents and any reader can interpret them
without guesswork, as described in
@Document Methodology & Conventions Requirements.

## Feature-Specific Components

### Architecture

#### Specification Document Hierarchy

The methodology is implemented as a four-tier reference document architecture.
Each tier has a distinct scope and audience, and documents at lower tiers
inherit constraints from higher tiers.

**Tier 1 — Master Specification** (`methodology.md`)
The root document defining the PDLC pipeline modules (Refinery, Foundry,
Planner, Validator), the document taxonomy, key conventions, writing
principles, and the document creation workflow. This is the single
authoritative source that all other reference documents defer to.
(REQ-METH-001, REQ-METH-009)

**Tier 2 — Syntax & Conventions Reference** (`syntax-guide.md`)
A focused companion to the master specification, extracting all syntax rules
into a standalone lookup reference: mention syntax decision tree, requirement
ID conventions, component and model block syntax, blueprint section headers,
ADR format, modal verb table, relationship paragraph rules, Mermaid diagram
conventions, and the authoring checklist. Authors consult this document during
writing; the master specification provides the rationale.
(REQ-METH-002, REQ-METH-003, REQ-METH-006, REQ-METH-007, REQ-METH-008,
REQ-METH-011, REQ-METH-012, REQ-METH-014)

**Tier 3 — Document-Type Templates** (`templates/`)
Seven templates codify the prescribed section structure for each document
type. Each template contains the required section headers, placeholder
guidance for each section, and type-specific writing rules. Templates enforce
REQ-METH-009 by making the expected structure concrete and copy-pasteable.

| Template | Document Type | Blueprint Category |
|---|---|---|
| `product-overview.md` | Product Overview | Refinery |
| `feature-requirements.md` | Feature Requirements Document | Refinery |
| `container-blueprint.md` | Container Blueprint | Foundation |
| `component-blueprint.md` | Component Blueprint | Foundation |
| `feature-blueprint.md` | Feature Blueprint | Feature |
| `system-diagram.md` | System Diagram | Foundation |
| `work-order.md` | Work Order | Planner |

**Tier 4 — Worked Examples** (`examples/`)
Concrete, fully-authored documents demonstrating proper format application.
Examples serve as the empirical complement to templates — where templates show
structure, examples show voice, density, and judgment. The example corpus
currently covers an e-commerce domain with FRD, component blueprint, feature
blueprint, and work order examples.

#### Supporting Documents

Two additional document families sit alongside the four-tier hierarchy:

- **Traceability guides** (`traceability/`) instruct authors on linking
  requirements and blueprints to source code, extending the ID traceability
  chain (REQ-METH-003, REQ-METH-013) from specification into implementation.
- **Agent role specifications** (`agent-roles/`) define behavioral contracts
  for AI agents operating within each PDLC phase, ensuring that automated
  authoring follows the same conventions as human authoring.

#### Information Flow Between Tiers

The tiers form a refinement chain. The master specification defines rules in
narrative form. The syntax guide extracts those rules into lookup tables and
code-fenced syntax blocks. Templates embed the rules as structural scaffolding
for a specific document type. Examples instantiate the scaffolding with
real content. An author's workflow typically moves from template (copy
structure) → syntax guide (look up conventions) → master specification
(resolve ambiguity) → example (calibrate judgment).

### Syntax Specification

The syntax system defines six formal constructs that authors use to create
structured, machine-parseable, and cross-referenceable documents.

#### Mention Syntax (REQ-METH-006)

Three visually distinct inline reference types create a navigable link layer
across blueprint documents. The type system is exhaustive — every
referenceable entity falls into exactly one category, determined by a fixed
decision tree (AC-METH-006.5).

| Mention Type | Syntax | References | Visual Signal |
|---|---|---|---|
| Component | `#ComponentName` | Runtime units that perform work | Hash prefix |
| Element | `` `ElementName` `` | Data shapes and contracts | Backtick delimiters |
| System Entity | `@SystemEntity` | Platform documents and artifacts | At-sign prefix |

**Decision tree** (from `syntax-guide.md`):

1. Does the entity perform work (processes, orchestrates, renders, fetches)?
   → Component mention (`#ComponentName`)
2. Does it describe shape (schema, type, config, enum, model)?
   → Element mention (`` `ElementName` ``)
3. Is it a platform document or artifact?
   → System entity mention (`@SystemEntity`)

Component mentions use PascalCase matching the component's code identity
(AC-METH-006.4). Components defined in any blueprint are referenceable from
any other blueprint (AC-METH-006.6), creating a cross-document reference
graph without introducing blueprint-to-blueprint dependency. Element mentions
do not create cross-blueprint dependencies — they reference data shapes that
exist independently of any single blueprint.

#### Component Block Syntax (REQ-METH-007)

Component declarations use a fenced code block with the `component` language
identifier. Each block captures three mandatory fields:

```
name:            PascalCase matching the runtime code identity (AC-METH-007.1)
container:       C4 container name(s) from Container Blueprints (AC-METH-007.2)
responsibilities: Tab-indented bullets describing what the component does
                  (AC-METH-007.3), using mention syntax for collaborators
                  and data shapes (AC-METH-007.4)
```

Responsibility descriptions serve as the connective tissue between component
declarations and relationship paragraphs — they name what a component does,
while relationship paragraphs describe why two components interact.

#### Model Block Syntax (REQ-METH-008)

Model declarations use a fenced code block with the `model` language
identifier. Fields:

```
name:        PascalCase (AC-METH-008.1)
store:       Persistence target — Postgres, S3, DynamoDb, CacheMemory,
             Redis, or Elasticsearch (AC-METH-008.2)
description: Short purpose statement (AC-METH-008.3)
fields:      Tab-indented list with type and nullability (AC-METH-008.4)
constraints: Tab-indented invariant rules (AC-METH-008.5, recommended)
```

Model blocks are reserved for canonical domain models central to
implementation (AC-METH-008.6). Models are referenced using element mention
syntax (`` `ModelName` ``), not component mention syntax, because models
describe shape rather than performing work.

#### Requirement Identification Scheme (REQ-METH-003)

A three-level hierarchical ID scheme provides traceability from requirements
through blueprints to work orders.

| Level | Format | Example |
|---|---|---|
| Requirement | `REQ-{PREFIX}-{NNN}` | `REQ-CHK-001` |
| Acceptance Criterion | `AC-{PREFIX}-{NNN}.{N}` | `AC-CHK-001.2` |
| Child Feature | `REQ-{PARENT}-{CHILD}-{NNN}` | `REQ-AUTH-PR-001` |

The prefix is a 2–5 character abbreviation derived from the feature name
(AC-METH-003.3). Sequence numbers are zero-padded and assigned sequentially
starting at 001 (AC-METH-003.4). Acceptance criteria inherit their parent
requirement number with a dot-separated sub-number (AC-METH-003.2).

#### Coverage Identification Scheme (REQ-METH-013)

Coverage IDs in work orders map directly from requirement and acceptance
criterion IDs, substituting hyphens for underscores:

| Level | Format | Example |
|---|---|---|
| Requirement-level | `COV_{PREFIX}_{NNN}` | `COV_CHK_001` |
| Criterion-level | `@COV_{PREFIX}_{NNN}.{N}` | `@COV_CHK_001.1` |

This mapping is mechanical — no judgment is required. The underscore
substitution distinguishes coverage IDs from requirement IDs in contexts where
both appear (AC-METH-013.1).

#### User Story Format (REQ-METH-004)

Every requirement includes a user story in the fixed template:

```
As a [role], I want to [action], so that I can [outcome].
```

The role identifies a specific persona or stakeholder type (AC-METH-004.2),
the action describes the needed capability (AC-METH-004.3), and the outcome
describes the goal or value achieved (AC-METH-004.4).

#### Modal Verb Standard (REQ-METH-002)

Three modal verbs encode obligation levels uniformly across all artifact
types (AC-METH-002.4):

| Verb | Obligation | Meaning |
|---|---|---|
| **shall** | Mandatory | Required behavior; must be implemented |
| **should** | Recommended | Expected but may be omitted with justification |
| **may** | Optional | Permitted but not required |

This standard applies in acceptance criteria, component responsibilities,
relationship paragraphs, and any other context where obligation is expressed.

### Enforcement Model

The methodology has no runtime enforcement mechanism — it operates through
specification conformance. Enforcement is achieved through four reinforcing
layers.

#### Layer 1: Template Conformance (REQ-METH-009)

Templates prescribe the exact section structure for each document type.
Authors begin from a template, inheriting the required sections. Deviation
from the template structure constitutes a convention violation.

Prescribed section structures per document type:

| Document Type | Required Sections |
|---|---|
| Container Blueprint | Container Summary, Infrastructure, Entry Points and Boundaries, System Contracts, Architecture Decision Records (AC-METH-009.1) |
| Component Blueprint | Capability Summary, Core Components, System Contracts, Architecture Decision Records (AC-METH-009.2) |
| Feature Blueprint | Feature Summary, Component Blueprint Composition, Feature-Specific Components, System Contracts, Architecture Decision Records (AC-METH-009.3) |
| System Diagram | Diagram Purpose, Diagram, Legend, Key Relationships, Notes (AC-METH-009.4) |
| Feature Requirements | Overview, Terminology, Requirements (with user stories and AC) (AC-METH-009.5) |

#### Layer 2: Writing Principles (REQ-METH-001)

Ten writing principles constrain authoring judgment at a level above syntax.
These principles establish the scope boundary between requirements and
blueprints (AC-METH-001.1, AC-METH-001.2), mandate markdown-native authoring
(AC-METH-001.6), require structured-plus-narrative composition
(AC-METH-001.4), and set quality expectations for architectural clarity
(AC-METH-001.5) and plain language (AC-METH-001.3).

The principles are codified as a numbered list in `methodology.md` and serve
as the interpretive framework when syntax rules alone cannot resolve an
authoring question.

#### Layer 3: Quality Standards (REQ-METH-005, REQ-METH-010)

Two rule sets constrain the quality of individual content units:

**Acceptance criteria quality** (REQ-METH-005): Each criterion shall be
testable (AC-METH-005.1), atomic — covering exactly one behavior
(AC-METH-005.2) — and follow the "When [condition], the system shall
[behavior]" pattern (AC-METH-005.3).

**Relationship paragraph quality** (REQ-METH-010): Each paragraph shall name
both participating components using mention syntax (AC-METH-010.1), state
dependency direction (AC-METH-010.2), explain why the interaction exists
(AC-METH-010.3), reference exchanged data shapes (AC-METH-010.4), cover
exactly one relationship in 2–4 sentences (AC-METH-010.5), and avoid
restating component block responsibilities (AC-METH-010.6).

#### Layer 4: Authoring Checklist (REQ-METH-014)

The pre-finalization checklist in `syntax-guide.md` is the terminal
enforcement point. It verifies eight dimensions before a document is
published:

1. Document type and category selected (AC-METH-014.1)
2. Required sections present for chosen type (AC-METH-014.2)
3. Component and model blocks declared (AC-METH-014.3)
4. Mention syntax used correctly (AC-METH-014.4)
5. Relationship paragraphs written between declarations (AC-METH-014.5)
6. System contracts documented (AC-METH-014.6)
7. Non-obvious design decisions recorded as ADRs (AC-METH-014.7)
8. Requirement alignment confirmed — each major requirement theme has a clear
   technical path through the blueprint (AC-METH-014.8, feature blueprints
   only)

The checklist is cumulative — it references rules from all three preceding
layers. It is the author's final gate before a document enters review.

## System Contracts

### Key Contracts

**Exhaustive mention type system.** The three mention types (component,
element, system entity) partition the universe of referenceable entities into
mutually exclusive categories. The decision tree guarantees that every entity
maps to exactly one type. No fourth mention type exists, and no entity is
unclassifiable. (REQ-METH-006)

**Traceability chain integrity.** The requirement ID → acceptance criterion
ID → coverage ID chain is a mechanical mapping. Breaking the format at any
stage severs traceability across the pipeline. The hyphen-to-underscore
transformation from REQ/AC IDs to COV IDs is the only permitted format
variation. (REQ-METH-003, REQ-METH-013)

**Scope boundary invariant.** Requirements documents shall never contain
architecture or implementation guidance. Blueprint documents shall always
trace back to requirements. This separation is enforced by writing principle
#1 (requirements are implementation-agnostic) and writing principle #2
(blueprints are code-grounded). (REQ-METH-001)

**Living document semantics.** All artifacts are living documents that evolve
as requirements and architecture change (AC-METH-001.7). No artifact is
considered frozen after publication — but changes must maintain convention
conformance.

### Integration Contracts

**Template-to-syntax-guide alignment.** Template section headers shall match
the prescribed structures in `syntax-guide.md`. If a template is updated, the
corresponding section header list in the syntax guide must be updated in
parallel. (REQ-METH-009)

**Cross-blueprint component references.** A `#ComponentName` mention in any
blueprint resolves to the component block definition in any other blueprint.
This creates a reference graph but does not create a structural dependency
between blueprints — the referencing document does not need to import or
include the defining document. (AC-METH-006.6)

**Modal verb uniformity.** The shall/should/may standard applies identically
across all artifact types — requirements, blueprints, work orders, and
diagrams. No artifact type defines its own obligation vocabulary.
(AC-METH-002.4)

**ADR scope constraint.** ADRs are created only for non-obvious design choices
(AC-METH-011.5). The absence of an ADR for a routine decision is correct
behavior, not an omission. ADRs are numbered sequentially within each
blueprint (AC-METH-011.4) — the numbering namespace is per-document, not
global.

## Architecture Decision Records

### ADR-001: Layered Reference Documents Over a Single Monolithic Specification

**Context:** The methodology must serve both as a comprehensive specification
and as a quick-reference during active authoring. A single document would
either be too long for quick lookup or too abbreviated for comprehensive
coverage. The system also needs to support template-driven authoring where
authors start from a scaffolded structure rather than a blank page.

**Decision:** The specification is split into four tiers — master
specification, syntax reference, document-type templates, and worked examples
— each serving a distinct purpose and audience. The master specification
(`methodology.md`) provides rationale and workflow context. The syntax guide
(`syntax-guide.md`) extracts all rules into lookup-optimized tables and code
blocks. Templates provide copy-pasteable section scaffolding. Examples
demonstrate calibrated judgment. (REQ-METH-009, REQ-METH-014)

**Consequences:** Authors can consult the right document for their current
task without scanning the entire specification. However, changes to a
convention must be propagated across multiple documents — a rule change in the
master specification may require updates to the syntax guide, one or more
templates, and potentially examples. This propagation cost is accepted because
the alternative (a monolithic document) would degrade authoring ergonomics.

### ADR-002: Three-Type Mention System With Fixed Decision Tree

**Context:** Blueprints reference many kinds of entities — services, schemas,
documents, types, controllers, enums. Without a structured reference syntax,
readers cannot distinguish a data shape reference from a component reference
from a document link. An unconstrained set of mention types would create
ambiguity about which type to use. (REQ-METH-006)

**Decision:** Exactly three mention types are defined, distinguished by visual
prefix: `#` for components, backticks for elements, `@` for system entities.
A decision tree resolves ambiguity: entities that perform work are components,
entities that describe shape are elements, entities that are platform
documents are system entities. The categories are mutually exclusive and
exhaustive. (AC-METH-006.1 through AC-METH-006.5)

**Consequences:** The three-type system is simple to learn and apply. The
fixed decision tree eliminates subjective judgment about mention type
selection. The trade-off is that some entities may feel like they belong to
multiple categories (e.g., a config object that is used as a parameter) — the
decision tree resolves these cases by prioritizing shape over behavior, but
authors must apply the tree rather than intuition.

### ADR-003: Convention Enforcement Through Checklists Rather Than Tooling

**Context:** The methodology defines many rules — section structure, mention
syntax, ID formats, quality standards. Enforcement could be automated through
linters or validators, or it could rely on author discipline guided by
checklists. (REQ-METH-014)

**Decision:** Enforcement is checklist-based. The authoring checklist in
`syntax-guide.md` is the terminal verification gate. No automated tooling
validates convention conformance at this time. Templates provide structural
guardrails, and the checklist provides a systematic verification procedure.

**Consequences:** The checklist approach has zero infrastructure cost and works
immediately for any author. It relies on author discipline, which means
convention violations can slip through if the checklist is skipped. Future
automated validation could be layered on top without changing the underlying
conventions — the checklist dimensions map directly to verifiable rules.
The modal verb standard (REQ-METH-002) and ID format (REQ-METH-003) are
particularly amenable to automated checking.

### ADR-004: Composition-First Architecture for Feature Blueprints

**Context:** Feature blueprints could define all their components
independently, or they could compose shared capabilities from component
blueprints. Defining everything independently leads to duplication and drift
when multiple features use the same system capability. (REQ-METH-009.3)

**Decision:** Feature blueprints follow a composition-first model — they wire
and configure capabilities from component blueprints rather than defining
feature-specific components as the default. Feature-specific components are
permitted but are the exception. The "Component Blueprint Composition" section
is a required section in every feature blueprint, appearing before
"Feature-Specific Components." Components may start as feature-specific and migrate to component
blueprints when cross-feature reuse emerges; this lifecycle is expected and
documented as normal behavior.

**Consequences:** Shared capabilities are defined once in component blueprints
and composed many times in feature blueprints, reducing duplication and drift.
Authors must understand the component blueprint landscape before writing
feature blueprints, which increases onboarding cost but improves architectural
coherence. The migration path from feature-specific to shared component is
explicit, preventing premature abstraction.
