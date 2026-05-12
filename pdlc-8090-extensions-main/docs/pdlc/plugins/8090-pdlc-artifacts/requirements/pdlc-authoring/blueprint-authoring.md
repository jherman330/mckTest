# Blueprint Authoring

## Overview

Blueprint Authoring enables architects and engineers to create, manage, and evolve technical blueprint documents that describe how a system is structured and how it behaves. Blueprints translate upstream requirements into architectural designs organized by type — feature blueprints that compose shared capabilities, component blueprints that define reusable cross-feature services, container blueprints that document deployable units, and system diagrams that visualize architecture. Each blueprint type follows a structured template with required sections, ensuring consistency and completeness across the entire architecture documentation surface.

Beyond initial authoring, Blueprint Authoring supports the full lifecycle of architecture documentation. Engineers need to detect when the codebase has drifted from documented designs, synchronize blueprints between their local working environment and 8090 Software Factory's collaborative Foundry surface, and maintain traceable cross-references between blueprints. The feature enforces a composition-first philosophy where feature designs reuse shared capabilities rather than duplicating them, and requires that every blueprint be grounded in upstream requirements so that architecture decisions remain connected to business intent.

## Terminology

- **Blueprint**: A technical design document describing how the system is structured and behaves to satisfy requirements. Blueprints are code-grounded — their components map to real runtime components.
- **Feature Blueprint**: A blueprint (Feature category) that describes how shared capabilities from Component Blueprints compose — plus any feature-specific components — to satisfy a Feature Requirements Document.
- **Component Blueprint**: A blueprint (Foundation category) documenting a reusable system capability — a logical grouping of components providing a cross-feature service (e.g., authentication, notifications).
- **Container Blueprint**: A blueprint (Foundation category) documenting a single C4 container — a separately deployable or runnable unit (e.g., API server, database, background worker).
- **System Diagram**: A blueprint (Foundation category) providing a visual architecture representation using structured diagram notation.
- **Composition**: The practice of wiring shared capabilities from Component Blueprints into a Feature Blueprint rather than duplicating component definitions.
- **Mention**: A cross-reference syntax that creates navigable links between blueprints — component mentions for runtime components, element mentions for data shapes, and document mentions for platform entities.
- **Back Drift**: Divergence where the codebase has changed but the corresponding blueprints have not been updated to reflect those changes.
- **Forward Drift**: Divergence where a blueprint in 8090 Software Factory differs from the local working copy, or vice versa.
- **Local Working Copy**: The blueprint files stored in the project's documentation directory, which serve as the active working version mediating between the codebase and 8090 Software Factory.
- **Foundry**: The module within 8090 Software Factory where blueprints are collaboratively authored and reviewed by both engineers and non-engineers.

## Requirements

### REQ-BPAUTH-001: Blueprint Type Support
**User Story:** As an architect, I want to author blueprints of different types appropriate to the level of abstraction I am documenting, so that I can describe features, reusable capabilities, deployable units, and system topology each in a fit-for-purpose format.

**Acceptance Criteria:**
- **AC-BPAUTH-001.1:** When a user requests a new blueprint, the system shall support creation of exactly four blueprint types: Feature Blueprint, Component Blueprint, Container Blueprint, and System Diagram.
- **AC-BPAUTH-001.2:** When a Feature Blueprint is created, the system shall classify it under the "Feature" category.
- **AC-BPAUTH-001.3:** When a Component Blueprint, Container Blueprint, or System Diagram is created, the system shall classify it under the "Foundation" category.
- **AC-BPAUTH-001.4:** When a blueprint is created, the system shall apply the template corresponding to the selected blueprint type.

### REQ-BPAUTH-002: Template-Guided Structure
**User Story:** As an engineer, I want each blueprint to follow a consistent structure with required sections, so that I can rely on architectural documents having predictable organization and completeness.

**Acceptance Criteria:**
- **AC-BPAUTH-002.1:** When a Feature Blueprint is authored, it shall contain the following sections: Feature Summary, Component Blueprint Composition, Feature-Specific Components, System Contracts (with Key Contracts and Integration Contracts), and Architecture Decision Records.
- **AC-BPAUTH-002.2:** When a Component Blueprint is authored, it shall contain the following sections: Capability Summary, Core Components (with component blocks and relationship paragraphs), System Contracts, and Architecture Decision Records.
- **AC-BPAUTH-002.3:** When a Container Blueprint is authored, it shall contain the following sections: Container Summary, Infrastructure (with Technology Stack, Runtime Environment, and Configuration), Entry Points and Boundaries (with Inbound, Outbound, and Cross-Cutting Concerns), System Contracts, and Architecture Decision Records.
- **AC-BPAUTH-002.4:** When a System Diagram is authored, it shall contain the following sections: Diagram Purpose, Diagram, Legend, Key Relationships, and Notes.
- **AC-BPAUTH-002.5:** When a blueprint title heading is generated, it shall follow the pattern "[Name] — [Type] Blueprint" (e.g., "Checkout — Feature Blueprint").

### REQ-BPAUTH-003: Requirements Grounding
**User Story:** As an architect, I want blueprints to be grounded in upstream requirements, so that every architectural decision traces back to a documented business need.

**Acceptance Criteria:**
- **AC-BPAUTH-003.1:** When a new blueprint is authored, the system shall read the corresponding upstream requirement document before generating content.
- **AC-BPAUTH-003.2:** When a Feature Blueprint is authored, its Feature Summary shall reference the corresponding Feature Requirements Document.
- **AC-BPAUTH-003.3:** When requirements are too vague to produce a meaningful blueprint, the system shall prompt the user for clarification before proceeding.
- **AC-BPAUTH-003.4:** When no upstream requirements exist for the requested feature, the system shall proceed with authoring based on the user's stated intent without blocking.

### REQ-BPAUTH-004: Composition-First Design
**User Story:** As an architect, I want feature blueprints to compose shared capabilities from existing component blueprints rather than redefining them, so that the architecture reflects actual reuse and avoids duplication.

**Acceptance Criteria:**
- **AC-BPAUTH-004.1:** When a Feature Blueprint is authored, the system shall identify which existing Component Blueprints provide shared capabilities needed by the feature and document each in a Component Blueprint Composition section.
- **AC-BPAUTH-004.2:** When a shared capability is composed into a Feature Blueprint, the composition description shall specify which components are used, how they are configured or scoped for the feature, and what data flows through them.
- **AC-BPAUTH-004.3:** When a component is already defined in a Component Blueprint, the Feature Blueprint shall not redefine it but shall describe how the feature uses it.
- **AC-BPAUTH-004.4:** When a feature requires components not covered by any existing Component Blueprint, those feature-specific components shall be fully defined within the Feature Blueprint.
- **AC-BPAUTH-004.5:** When a proposed Feature Blueprint would duplicate responsibilities already documented in a Component Blueprint, the system should warn the user and suggest composing the existing capability instead.

### REQ-BPAUTH-005: Cross-Blueprint Referencing
**User Story:** As an engineer reading a blueprint, I want standardized cross-references to components, data shapes, and related documents, so that I can navigate the architecture documentation without ambiguity.

**Acceptance Criteria:**
- **AC-BPAUTH-005.1:** When a blueprint references a runtime component (a unit that processes, orchestrates, renders, or fetches), it shall use the component mention syntax.
- **AC-BPAUTH-005.2:** When a blueprint references a data shape (schema, type, configuration, enum, or model), it shall use the element mention syntax.
- **AC-BPAUTH-005.3:** When a blueprint references another document or platform entity, it shall use the document mention syntax.
- **AC-BPAUTH-005.4:** When components or elements are mentioned, their names shall use PascalCase matching the identity used in the codebase.

### REQ-BPAUTH-006: Component and Model Declarations
**User Story:** As an engineer, I want blueprints to declare components and data models in structured blocks, so that runtime components and domain models are clearly distinguished and machine-parseable.

**Acceptance Criteria:**
- **AC-BPAUTH-006.1:** When a runtime component is documented in a blueprint, it shall be declared in a structured component block containing a name, container assignment, and list of responsibilities.
- **AC-BPAUTH-006.2:** When a canonical domain model central to implementation is documented, it shall be declared in a structured model block containing a name, storage system, description, fields with types and constraints, and invariant rules.
- **AC-BPAUTH-006.3:** When component blocks appear in a Component Blueprint, they shall be organized into logical groups with relationship paragraphs between them describing the interaction direction, data flow, and rationale.
- **AC-BPAUTH-006.4:** When a relationship paragraph is written between components, it shall name both components, state the direction of dependency, identify data or contracts crossing the boundary, and explain why the interaction exists.

### REQ-BPAUTH-007: Draft-and-Approve Workflow
**User Story:** As a user, I want to review and approve blueprint drafts before they are finalized, so that I maintain control over architectural decisions committed to the project documentation.

**Acceptance Criteria:**
- **AC-BPAUTH-007.1:** When a new blueprint is generated, the system shall write it first as a working draft in the agent's temporary working area.
- **AC-BPAUTH-007.2:** When a draft is written, the system shall present the draft to the user and shall not proceed to finalization without explicit user approval.
- **AC-BPAUTH-007.3:** When the user approves a draft, the system shall write the blueprint to the appropriate project documentation directory based on its scope and type.
- **AC-BPAUTH-007.4:** When the user rejects a draft or requests changes, the system shall revise the draft and re-present it for approval.

### REQ-BPAUTH-008: Scope Classification
**User Story:** As an architect, I want blueprints to be automatically classified by scope and stored in the correct directory, so that project-level and plugin-level architecture documentation stays organized.

**Acceptance Criteria:**
- **AC-BPAUTH-008.1:** When a blueprint is finalized, the system shall determine whether it is project-scoped or plugin-scoped and place it in the corresponding documentation directory.
- **AC-BPAUTH-008.2:** When a blueprint is a Feature Blueprint, the system shall place it in the features subdirectory under the appropriate scope.
- **AC-BPAUTH-008.3:** When a blueprint is a Component Blueprint or Container Blueprint, the system shall place it in the foundation subdirectory under the appropriate scope.
- **AC-BPAUTH-008.4:** When a blueprint is a System Diagram, the system shall place it in the system-diagrams subdirectory under the appropriate scope.
- **AC-BPAUTH-008.5:** When a blueprint file is named, it shall use a kebab-case slug derived from its title.

### REQ-BPAUTH-009: Local File Conventions
**User Story:** As an engineer, I want blueprint files to follow consistent naming and heading conventions, so that local files can be reliably matched to their counterparts in 8090 Software Factory.

**Acceptance Criteria:**
- **AC-BPAUTH-009.1:** When a blueprint file is created locally, its filename shall be a kebab-case slug with a `.md` extension.
- **AC-BPAUTH-009.2:** When a blueprint file is created, its first H1 heading shall follow the pattern "[Name] — [Type] Blueprint" where the name matches the corresponding title in 8090 Software Factory's Foundry sidebar.
- **AC-BPAUTH-009.3:** When a local blueprint file is the active working copy, it shall be treated as the authoritative version for authoring and editing purposes, with 8090 serving as the collaboration surface.

### REQ-BPAUTH-010: Back-Drift Detection
**User Story:** As an architect, I want to detect when the codebase has diverged from documented blueprints, so that I can keep architecture documentation accurate as the system evolves.

**Acceptance Criteria:**
- **AC-BPAUTH-010.1:** When back-drift detection is triggered, the system shall inventory all blueprint files in the project documentation directories and present a summary to the user.
- **AC-BPAUTH-010.2:** When the user selects blueprints for drift analysis, the system shall compare the selected blueprints against the current codebase to identify divergences.
- **AC-BPAUTH-010.3:** When divergences are found, the system shall produce a gap analysis identifying new components in code, changed components, components missing from code, and contradictions between blueprint and code.
- **AC-BPAUTH-010.4:** When a gap analysis is produced, the system shall present proposed blueprint updates to the user for approval before modifying any blueprint files.

### REQ-BPAUTH-011: Push Synchronization (Local to Platform)
**User Story:** As an architect, I want to push my local blueprint changes to 8090 Software Factory, so that collaborators on the platform can see the latest architectural designs.

**Acceptance Criteria:**
- **AC-BPAUTH-011.1:** When push synchronization is triggered, the system shall discover all local blueprint files and read the current state of corresponding blueprints on the platform.
- **AC-BPAUTH-011.2:** When a local blueprint matches a platform blueprint and both are identical, the system shall skip that blueprint.
- **AC-BPAUTH-011.3:** When a local blueprint matches a platform blueprint but they have diverged, the system shall merge the two versions additively — local content enriches the platform version and platform content enriches the local version.
- **AC-BPAUTH-011.4:** When a local blueprint has no match on the platform, the system shall treat it as a new blueprint to be created.
- **AC-BPAUTH-011.5:** When contradictions are found during merge, the system shall present both versions to the user for resolution rather than choosing automatically.
- **AC-BPAUTH-011.6:** When merged content is ready, the system shall present a before-and-after comparison and require per-artifact user approval before pushing.
- **AC-BPAUTH-011.7:** When the platform synchronization service has not been activated in the current session, the system shall inform the user that push is unavailable rather than failing silently.

### REQ-BPAUTH-012: Pull Synchronization (Platform to Local)
**User Story:** As an engineer, I want to pull blueprint updates from 8090 Software Factory into my local files, so that changes made by collaborators on the platform are reflected in my working environment.

**Acceptance Criteria:**
- **AC-BPAUTH-012.1:** When pull synchronization is triggered, the system shall read blueprints from the platform and compare them against existing local files.
- **AC-BPAUTH-012.2:** When a platform blueprint spans multiple components or concerns, the system shall decompose it into separate local files classified by type.
- **AC-BPAUTH-012.3:** When differences are found between platform and local versions, the system shall present a diff and require per-file user approval before overwriting local files.
- **AC-BPAUTH-012.4:** When the platform synchronization service has not been activated in the current session, the system shall inform the user that pull is unavailable.

### REQ-BPAUTH-013: Ambiguous Synchronization Direction
**User Story:** As a user, I want the system to clarify the synchronization direction when I give an ambiguous command, so that I do not accidentally overwrite content in the wrong direction.

**Acceptance Criteria:**
- **AC-BPAUTH-013.1:** When a user requests blueprint synchronization without specifying a direction, the system shall ask whether the user intends to push local changes to the platform or pull platform content to local files.

### REQ-BPAUTH-014: Quality Validation
**User Story:** As an architect, I want blueprints to be validated against a quality checklist before finalization, so that published blueprints meet the project's architectural documentation standards.

**Acceptance Criteria:**
- **AC-BPAUTH-014.1:** Before a blueprint is finalized, the system shall verify that the correct blueprint type and category have been selected.
- **AC-BPAUTH-014.2:** Before a blueprint is finalized, the system shall verify that all required sections for the chosen blueprint type are present.
- **AC-BPAUTH-014.3:** Before a blueprint is finalized, the system shall verify that runtime components are declared in component blocks and canonical domain models are declared in model blocks.
- **AC-BPAUTH-014.4:** Before a blueprint is finalized, the system shall verify that cross-reference mention syntax is used correctly — component mentions for runtime components, element mentions for data shapes, and document mentions for platform entities.
- **AC-BPAUTH-014.5:** Before a blueprint is finalized, the system shall verify that relationship paragraphs exist between component blocks, naming both components, stating direction, and explaining rationale.
- **AC-BPAUTH-014.6:** Before a blueprint is finalized, the system shall verify that system contracts (Key Contracts and Integration Contracts) are documented.
- **AC-BPAUTH-014.7:** Before a blueprint is finalized, the system shall verify that each major requirement theme from the upstream requirements has a clear technical path through the blueprint.

### REQ-BPAUTH-015: Anti-Pattern Prevention
**User Story:** As an architect, I want the system to detect common blueprint anti-patterns during authoring, so that I avoid architectural documentation mistakes that undermine the value of blueprints.

**Acceptance Criteria:**
- **AC-BPAUTH-015.1:** When a blueprint defines components that do not correspond to real runtime components in the codebase, the system should warn the user about architecture fiction.
- **AC-BPAUTH-015.2:** When a Feature Blueprint redefines components that already exist in a Component Blueprint, the system shall warn the user and recommend referencing the existing definition instead.
- **AC-BPAUTH-015.3:** When a blueprint duplicates content from another blueprint rather than referencing it, the system should warn the user and recommend using a cross-reference.
- **AC-BPAUTH-015.4:** When a push to the platform is requested, the system shall read the current platform state before writing, rather than overwriting blindly.

### REQ-BPAUTH-016: Architecture Decision Records
**User Story:** As an architect, I want to capture non-obvious design decisions within blueprints using a structured format, so that future engineers understand the context and trade-offs behind architectural choices.

**Acceptance Criteria:**
- **AC-BPAUTH-016.1:** When a non-obvious design choice is made within a blueprint, it shall be recorded as an Architecture Decision Record containing Context (why the decision was needed), Decision (what was chosen), and Consequences (trade-offs and implications).
- **AC-BPAUTH-016.2:** When multiple ADRs exist within a single blueprint, they shall be numbered sequentially (ADR-001, ADR-002, etc.).

### REQ-BPAUTH-017: Blueprint Updates
**User Story:** As an engineer, I want to update existing blueprints as the system evolves, so that architecture documentation remains a living artifact that reflects the current state of the system.

**Acceptance Criteria:**
- **AC-BPAUTH-017.1:** When a user requests an update to an existing blueprint, the system shall read the current blueprint content before making changes.
- **AC-BPAUTH-017.2:** When a blueprint is updated, the system shall preserve the existing structure and sections, modifying only the content relevant to the requested change.
- **AC-BPAUTH-017.3:** When a blueprint is updated, the system shall present the changes to the user for approval before overwriting the existing file.

### REQ-BPAUTH-018: Downstream Work Order Impact Analysis
**User Story:** As an architect, I want the system to identify affected work order plans when a blueprint changes, so that I can keep implementation plans aligned with the current design.

**Acceptance Criteria:**
- **AC-BPAUTH-018.1:** When a blueprint is modified, the system shall identify all work order plans that reference the changed blueprint.
- **AC-BPAUTH-018.2:** When affected work orders are found, the system shall analyze the impact and report new blueprint sections with no corresponding work order, changed sections that contradict existing work order scope, and removed sections with orphaned work orders.
- **AC-BPAUTH-018.3:** When the impact analysis is complete, the system shall generate a gap analysis and present proposed work order plan updates to the user for approval.
- **AC-BPAUTH-018.4:** When the user approves proposed updates, the system shall apply only the approved changes to the local work order plans.

### REQ-BPAUTH-019: Beat Completeness Verification
**User Story:** As an architect, I want every blueprint validated against the beat taxonomy, so that no structural beat is missing from the artifact.

**Acceptance Criteria:**
- **AC-BPAUTH-019.1:** Before a blueprint is finalized, the system shall load the beat taxonomy from `references/beat-taxonomy.md` and verify that all required beats for the blueprint type are present.
- **AC-BPAUTH-019.2:** When a required beat is missing, the system shall flag it and prompt the user to add the missing content before finalization.

### REQ-BPAUTH-020: Dimensional Quality Scoring
**User Story:** As an architect, I want every blueprint scored against engineering quality dimensions, so that I can objectively assess and improve artifact quality before publishing.

**Acceptance Criteria:**
- **AC-BPAUTH-020.1:** Before a blueprint is finalized, the system shall score it against the eight engineering dimensions defined in `references/engineering-dimensions.md`: Precision, Atomicity, Traceability, Testability, Implementability, Abstraction Fidelity, Coherence, and Completeness.
- **AC-BPAUTH-020.2:** When any dimension scores below the minimum threshold, the system shall identify the deficient areas and recommend specific improvements.
