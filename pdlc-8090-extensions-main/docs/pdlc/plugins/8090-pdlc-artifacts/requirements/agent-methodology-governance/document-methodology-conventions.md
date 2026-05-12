# Document Methodology & Conventions

## Overview

PDLC artifacts — requirements, blueprints, work orders, and diagrams — are only
useful when they are consistent, navigable, and unambiguous. Today, document
authors must remember formatting rules, ID schemes, mention syntax, and quality
standards while writing. Consumers must interpret documents that may use
inconsistent terminology, irregular structure, or unclear obligation language.
The Document Methodology & Conventions feature establishes a single, coherent
set of authoring standards that every PDLC artifact must follow, so that any
author can produce high-quality documents and any reader can understand them
without guesswork.

This feature covers the full surface area of document conventions: writing
principles that separate requirements from architecture, a modal verb standard
that distinguishes mandatory from optional behaviors, structured identification
schemes that make every requirement and acceptance criterion traceable, mention
syntax that creates navigable cross-document references, structured block
declarations for components and models, prescribed section structures for each
document type, relationship documentation rules, architecture decision records,
diagram standards, and a pre-finalization verification checklist. Together these
conventions ensure that the entire PDLC artifact corpus remains internally
consistent, machine-parseable where needed, and readable by all stakeholders.

## Terminology

- **Artifact**: Any document produced within the PDLC pipeline — requirements,
  blueprints, work orders, or diagrams.
- **Mention**: An inline reference in a document that links to another entity
  (component, element, or system entity) using a defined syntax convention.
- **Component**: A runtime unit that performs work — a service, controller,
  hook, strategy, or provider.
- **Element**: A data shape or contract — a schema, type, model, enum, config,
  or request/response structure.
- **System Entity**: A platform-level document or artifact such as a
  requirements document, blueprint, or work order.
- **Modal Verb**: A verb (shall, should, may) that conveys the obligation level
  of a stated behavior.
- **Acceptance Criterion (AC)**: A single, testable behavior that a requirement
  must exhibit to be considered satisfied.
- **ADR (Architecture Decision Record)**: A structured record of a non-obvious
  design choice, its context, and its consequences.
- **Coverage ID**: A traceability identifier used in work orders to map
  implementation tasks back to specific requirements and acceptance criteria.

## Requirements

### REQ-METH-001: Writing Principles

**User Story:** As a document author, I want a defined set of writing principles
that govern all PDLC artifacts, so that I can produce documents that are
consistent in tone, scope, and intent regardless of document type.

**Acceptance Criteria:**

- **AC-METH-001.1:** When authoring a requirements document, the author shall
  describe what must be true and why, without specifying how the system achieves
  it.
- **AC-METH-001.2:** When authoring a blueprint, the author shall ground all
  components and elements in real runtime identities and data shapes.
- **AC-METH-001.3:** When authoring a product overview document, the author
  shall use plain language understandable by any stakeholder regardless of
  technical background.
- **AC-METH-001.4:** When authoring any blueprint, the author shall combine
  structured blocks with narrative paragraphs that describe the relationships
  between them.
- **AC-METH-001.5:** When authoring a feature blueprint, the author shall
  provide enough architectural clarity for implementation without material
  ambiguity.
- **AC-METH-001.6:** All PDLC artifacts shall be authored in markdown format
  using the defined conventions.
- **AC-METH-001.7:** All PDLC artifacts shall be treated as living documents
  that evolve as requirements and architecture change.

### REQ-METH-002: Modal Verb Standard

**User Story:** As a document reader, I want obligation levels to be
communicated through consistent verb usage, so that I can distinguish mandatory
behaviors from recommended or optional ones without ambiguity.

**Acceptance Criteria:**

- **AC-METH-002.1:** When stating a mandatory behavior, the document shall use
  the verb "shall."
- **AC-METH-002.2:** When stating a recommended behavior, the document shall
  use the verb "should."
- **AC-METH-002.3:** When stating an optional behavior, the document shall use
  the verb "may."
- **AC-METH-002.4:** The modal verb standard shall apply uniformly across all
  PDLC artifact types.

### REQ-METH-003: Requirement Identification Scheme

**User Story:** As a product manager, I want every requirement and acceptance
criterion to carry a unique, predictable identifier, so that I can trace
requirements through blueprints, work orders, and implementation.

**Acceptance Criteria:**

- **AC-METH-003.1:** Each requirement shall be assigned an identifier in the
  format `REQ-{PREFIX}-{NNN}`, where PREFIX is a short abbreviation derived
  from the feature name and NNN is a zero-padded three-digit sequence number.
- **AC-METH-003.2:** Each acceptance criterion shall be assigned an identifier
  in the format `AC-{PREFIX}-{NNN}.{N}`, inheriting the parent requirement
  number with a dot-separated sub-number.
- **AC-METH-003.3:** The feature prefix shall be a 2–5 character abbreviation
  derived from the feature name.
- **AC-METH-003.4:** Requirement sequence numbers shall be assigned
  sequentially within a feature, starting at 001.
- **AC-METH-003.5:** When a feature has child features, the child requirement
  identifier shall append a child suffix to the parent prefix in the format
  `REQ-{PARENT_PREFIX}-{CHILD_SUFFIX}-{NNN}`.

### REQ-METH-004: User Story Format

**User Story:** As a document author, I want a standardized user story
structure, so that every requirement clearly communicates who benefits, what
they need, and why they need it.

**Acceptance Criteria:**

- **AC-METH-004.1:** Each requirement shall include a user story in the format
  "As a [role], I want to [action], so that I can [outcome]."
- **AC-METH-004.2:** The role in the user story shall identify a specific
  persona or stakeholder type.
- **AC-METH-004.3:** The action in the user story shall describe the capability
  the user needs.
- **AC-METH-004.4:** The outcome in the user story shall describe the goal or
  value the user achieves.

### REQ-METH-005: Acceptance Criteria Quality Standards

**User Story:** As a test author, I want every acceptance criterion to be
specific and singular in scope, so that I can write a discrete test for each
one without ambiguity.

**Acceptance Criteria:**

- **AC-METH-005.1:** Each acceptance criterion shall be specific enough that a
  test can be written to verify it.
- **AC-METH-005.2:** Each acceptance criterion shall cover exactly one
  behavior; compound behaviors shall be split into separate criteria.
- **AC-METH-005.3:** Each acceptance criterion shall follow the pattern
  "When [condition], the system shall [behavior]."

### REQ-METH-006: Mention Syntax for Cross-Document References

**User Story:** As a blueprint author, I want a defined syntax for referencing
components, data shapes, and platform documents inline, so that readers can
navigate between related artifacts without confusion about what is being
referenced.

**Acceptance Criteria:**

- **AC-METH-006.1:** When referencing a runtime component, the author shall use
  the component mention syntax to distinguish it from other reference types.
- **AC-METH-006.2:** When referencing a data shape or contract, the author
  shall use the element mention syntax.
- **AC-METH-006.3:** When referencing a platform document or artifact, the
  author shall use the system entity mention syntax.
- **AC-METH-006.4:** Component mentions shall use PascalCase matching the
  component's code identity.
- **AC-METH-006.5:** Each mention type shall be visually distinct from the
  other two types so that readers can determine the reference category at a
  glance.
- **AC-METH-006.6:** Component mentions defined in one document shall be
  referenceable from any other document.

### REQ-METH-007: Structured Component Declarations

**User Story:** As an engineer, I want a standardized block format for
declaring components in blueprints, so that every component's identity,
deployment context, and responsibilities are captured consistently.

**Acceptance Criteria:**

- **AC-METH-007.1:** Each component declaration shall include a name that uses
  PascalCase and matches the component's runtime code identity.
- **AC-METH-007.2:** Each component declaration shall specify the container or
  containers in which the component is deployed.
- **AC-METH-007.3:** Each component declaration shall list the component's
  responsibilities as discrete items.
- **AC-METH-007.4:** Responsibility descriptions within a component declaration
  shall use mention syntax to reference collaborating components and data
  shapes.

### REQ-METH-008: Structured Model Declarations

**User Story:** As an engineer, I want a standardized block format for
declaring domain models in blueprints, so that canonical data shapes are
documented with their storage context, fields, and invariants.

**Acceptance Criteria:**

- **AC-METH-008.1:** Each model declaration shall include a PascalCase name.
- **AC-METH-008.2:** Each model declaration shall specify the persistence store
  where the model is stored.
- **AC-METH-008.3:** Each model declaration shall include a short description
  of the model's purpose.
- **AC-METH-008.4:** Each model declaration shall list fields with their types
  and nullability.
- **AC-METH-008.5:** Each model declaration should include constraints that
  describe invariant rules enforced by domain logic.
- **AC-METH-008.6:** Model declarations shall only be used for canonical domain
  models that are central to implementation.

### REQ-METH-009: Document Section Structure

**User Story:** As a document consumer, I want every document of a given type
to follow the same section structure, so that I can find information in a
predictable location regardless of which specific document I am reading.

**Acceptance Criteria:**

- **AC-METH-009.1:** Each container blueprint shall include sections for
  container summary, infrastructure, entry points and boundaries, system
  contracts, and architecture decision records.
- **AC-METH-009.2:** Each component blueprint shall include sections for
  capability summary, core components, system contracts, and architecture
  decision records.
- **AC-METH-009.3:** Each feature blueprint shall include sections for feature
  summary, component blueprint composition, feature-specific components,
  system contracts, and architecture decision records.
- **AC-METH-009.4:** Each system diagram shall include sections for diagram
  purpose, diagram, legend, key relationships, and notes.
- **AC-METH-009.5:** Each feature requirements document shall include an
  overview, terminology definitions, requirements with user stories and
  acceptance criteria.

### REQ-METH-010: Relationship Documentation

**User Story:** As a blueprint reader, I want component interactions to be
described in structured narrative paragraphs, so that I can understand why two
components interact, not just that they do.

**Acceptance Criteria:**

- **AC-METH-010.1:** Each relationship paragraph shall name both participating
  components using mention syntax.
- **AC-METH-010.2:** Each relationship paragraph shall state the direction of
  the dependency or invocation.
- **AC-METH-010.3:** Each relationship paragraph shall explain why the
  interaction exists, not only what it does.
- **AC-METH-010.4:** Each relationship paragraph shall reference the data
  shapes or contracts exchanged using mention syntax.
- **AC-METH-010.5:** Each relationship paragraph shall cover exactly one
  relationship in 2–4 sentences.
- **AC-METH-010.6:** Relationship paragraphs shall not restate information
  already captured in component block declarations.

### REQ-METH-011: Architecture Decision Records

**User Story:** As an engineer reviewing a blueprint, I want non-obvious design
decisions to be recorded with their context and trade-offs, so that I can
understand why a particular approach was chosen and what alternatives were
considered.

**Acceptance Criteria:**

- **AC-METH-011.1:** Each ADR shall include a context section explaining why
  the decision was needed.
- **AC-METH-011.2:** Each ADR shall include a decision section stating what was
  chosen and how it works.
- **AC-METH-011.3:** Each ADR shall include a consequences section describing
  trade-offs, benefits, risks, and implications.
- **AC-METH-011.4:** ADRs shall be numbered sequentially within each blueprint.
- **AC-METH-011.5:** ADRs shall only be created for non-obvious design choices
  and trade-offs; routine or self-evident decisions should not have ADRs.

### REQ-METH-012: Diagram Standards

**User Story:** As a stakeholder reviewing system architecture, I want visual
diagrams to follow consistent conventions, so that I can interpret any diagram
in the system without learning a new notation each time.

**Acceptance Criteria:**

- **AC-METH-012.1:** All architectural diagrams shall be authored in a
  text-based diagramming notation that can be rendered from markdown.
- **AC-METH-012.2:** Diagram edges shall be labeled with the protocol, data
  shape, or action they represent.
- **AC-METH-012.3:** Related nodes in a diagram shall be grouped to match the
  container structure defined in container blueprints.
- **AC-METH-012.4:** Each diagram shall represent a single architectural
  perspective; multiple perspectives shall use separate diagrams.
- **AC-METH-012.5:** Diagrams shall be accompanied by a key relationships
  section that uses mention syntax to reference the data shapes shown.

### REQ-METH-013: Coverage Identification Scheme

**User Story:** As a planner, I want work order test specifications to carry
identifiers that trace directly to requirements and acceptance criteria, so
that I can verify full coverage of the requirements in implementation tasks.

**Acceptance Criteria:**

- **AC-METH-013.1:** Each coverage identifier shall map directly from the
  corresponding requirement or acceptance criterion identifier.
- **AC-METH-013.2:** Coverage identifiers at the requirement level shall follow
  the format `COV_{PREFIX}_{NNN}`.
- **AC-METH-013.3:** Coverage identifiers at the acceptance criterion level
  shall follow the format `@COV_{PREFIX}_{NNN}.{N}`.

### REQ-METH-014: Authoring Verification

**User Story:** As a document author, I want a pre-finalization checklist that
covers all convention requirements, so that I can verify completeness before
publishing a document.

**Acceptance Criteria:**

- **AC-METH-014.1:** The authoring checklist shall verify that the correct
  document type and category have been selected.
- **AC-METH-014.2:** The authoring checklist shall verify that all required
  sections for the chosen document type are present.
- **AC-METH-014.3:** The authoring checklist shall verify that component and
  model blocks are declared where applicable.
- **AC-METH-014.4:** The authoring checklist shall verify that mention syntax
  is used correctly throughout the document.
- **AC-METH-014.5:** The authoring checklist shall verify that relationship
  paragraphs are written between component declarations.
- **AC-METH-014.6:** The authoring checklist shall verify that system contracts
  are documented.
- **AC-METH-014.7:** The authoring checklist shall verify that non-obvious
  design decisions are recorded as ADRs.
- **AC-METH-014.8:** For feature blueprints, the authoring checklist shall
  verify that each major requirement theme has a clear technical path through
  the blueprint.
