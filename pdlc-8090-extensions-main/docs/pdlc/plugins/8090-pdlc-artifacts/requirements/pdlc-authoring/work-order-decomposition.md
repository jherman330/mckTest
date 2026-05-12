# Work Order Decomposition

## Overview

Work order decomposition transforms technical blueprints into atomic, independently executable units of implementation work. Each work order traces back to a blueprint (how) and a requirement (what/why), scoping a single change that an agent or developer can complete and commit without depending on uncommitted work from other work orders. The system must remain runnable after every work order is merged, enabling continuous integration and reducing the blast radius of any individual change.

Teams need this capability because blueprints describe complete features that are too large to implement in a single pass. Without structured decomposition, implementation work drifts from its specification, scope creep compounds across changes, and dependencies between tasks remain implicit — leading to rework, failed builds, and stalled delivery. Work order decomposition also bridges the gap between local development plans and the 8090 Software Factory Planner, keeping both representations in sync so that non-engineering stakeholders can track progress and contribute without disrupting the implementation workflow.

## Terminology

- **Work Order**: An atomic unit of implementation work scoped for a single agent or developer to complete in one session, producing a single commit.
- **Blueprint**: A technical design document describing how a feature or component will be implemented; the primary input for decomposition.
- **Requirement**: A product-level specification describing what users need and why; provides acceptance criteria that work orders must satisfy.
- **Coverage ID**: A traceability identifier (e.g., `COV_CHK_001`) linking a work order back to the requirement and acceptance criterion it satisfies.
- **Drift**: A divergence between two representations of the same plan — either between the local work order plan and the 8090 Planner, or between the plan and the actual implementation.
- **Back Drift**: Drift that occurs when implementation diverges from the original work order plan (e.g., completed work, scope changes, or newly discovered work).
- **Vertical Slice**: A decomposition strategy that cuts a feature end-to-end across layers (UI, API, data) rather than decomposing by architectural layer.
- **Phase**: A sequencing group within a plan; work orders with no dependencies belong to phase 1, their dependents to phase 2, and so on.

## Requirements

### REQ-WDEC-001: Blueprint Decomposition
**User Story:** As a planner, I want to decompose a blueprint into a set of atomic work orders, so that each unit of work can be independently assigned, implemented, and tracked.

**Acceptance Criteria:**
- **AC-WDEC-001.1:** When the user requests decomposition of a blueprint, the system shall read the blueprint and its associated requirement before generating any work orders.
- **AC-WDEC-001.5:** Before decomposition begins, the system shall verify blueprint currency by comparing the REQ-IDs referenced in the blueprint against the current Feature Requirements Document. When the blueprint references retired, renumbered, or missing REQ-IDs, the system shall warn the user that the blueprint may be stale and recommend reconciliation before proceeding.
- **AC-WDEC-001.2:** When the blueprint lacks sufficient implementation detail to decompose (e.g., missing component blocks or contracts), the system shall prompt the user to confirm whether to proceed with assumptions or flesh out the blueprint first.
- **AC-WDEC-001.3:** When decomposition would produce more than fifteen work orders, the system shall prompt the user to consider splitting the feature into smaller features before proceeding.
- **AC-WDEC-001.4:** When work orders are generated, the system shall write a draft to a temporary working location and present it to the user before persisting to the canonical plan location.

### REQ-WDEC-002: Work Order Structure
**User Story:** As an implementer, I want every work order to follow a consistent structure, so that I can begin implementation without asking clarifying questions.

**Acceptance Criteria:**
- **AC-WDEC-002.1:** Every work order description shall include: a single-sentence title, a summary, an in-scope list, an out-of-scope list, verbatim requirements and acceptance criteria, blueprint references, and end-to-end acceptance test specifications.
- **AC-WDEC-002.2:** The work order title shall describe the work in one sentence without using "and" or "also."
- **AC-WDEC-002.3:** Requirements and acceptance criteria included in a work order shall be copied verbatim from the source requirements document with identical formatting and identifiers.
- **AC-WDEC-002.4:** The out-of-scope section shall explicitly name excluded or deferred items and reference the adjacent work order that owns them, when known.

### REQ-WDEC-003: Single Responsibility
**User Story:** As a planner, I want each work order to address exactly one concern, so that changes are reviewable, testable, and revertible in isolation.

**Acceptance Criteria:**
- **AC-WDEC-003.1:** When a proposed work order cannot be described in one sentence without using "and" or "also," the system shall split it into multiple work orders.
- **AC-WDEC-003.2:** When a work order combines a refactoring with a new feature, the system shall separate them into distinct work orders with an explicit dependency from the feature to the refactoring.

### REQ-WDEC-004: Atomicity and Size Constraints
**User Story:** As an implementer, I want each work order to be completable in a single session and committable as one change, so that I can finish and merge without depending on uncommitted work.

**Acceptance Criteria:**
- **AC-WDEC-004.1:** Each work order shall be scoped to modify no more than seven files.
- **AC-WDEC-004.2:** Each work order shall be scoped to be completable in under forty-five minutes of agent execution time.
- **AC-WDEC-004.3:** Each work order shall produce exactly one commit representing one reviewable change.
- **AC-WDEC-004.4:** When a proposed work order exceeds the file or time constraints, the system shall recommend splitting it and explain why.

### REQ-WDEC-005: Dependency Sequencing
**User Story:** As a planner, I want work orders sequenced so the system remains runnable after each one is merged, so that integration risk is minimized and work can proceed in parallel where possible.

**Acceptance Criteria:**
- **AC-WDEC-005.1:** Every work order shall explicitly declare its dependencies using "Requires" (work orders that must be merged before it starts) and "Blocks" (work orders that cannot start until it is merged).
- **AC-WDEC-005.2:** No work order shall depend on uncommitted work from another work order.
- **AC-WDEC-005.3:** When the system detects a circular dependency between two or more work orders, it shall warn the user and propose extracting the shared concern into a separate work order.
- **AC-WDEC-005.4:** Work orders shall be assigned to phases based on their dependency depth — work orders with no dependencies in phase 1, their direct dependents in phase 2, and so on.

### REQ-WDEC-006: Scope Boundary Enforcement
**User Story:** As a planner, I want work order scope strictly bounded to what the blueprint specifies, so that scope creep, premature optimization, and speculative work are prevented.

**Acceptance Criteria:**
- **AC-WDEC-006.1:** A work order shall include only: implementation of one feature slice, tests for that implementation, direct documentation updates, and schema migrations required for that work order alone.
- **AC-WDEC-006.2:** A work order shall not include: refactoring outside specified files, functionality not in the blueprint, performance optimizations not explicitly requested, or unrelated code cleanup.
- **AC-WDEC-006.3:** When additional work is discovered during decomposition that falls outside the blueprint, the system shall create a separate backlog work order for the discovered need rather than expanding an existing work order's scope.

### REQ-WDEC-007: Requirement Traceability
**User Story:** As a quality reviewer, I want every work order traced back to the requirement it satisfies, so that I can verify full coverage and identify gaps.

**Acceptance Criteria:**
- **AC-WDEC-007.1:** Every work order shall include coverage identifiers that map to the requirement and acceptance criterion identifiers it satisfies.
- **AC-WDEC-007.2:** End-to-end acceptance test specifications within a work order shall reference coverage identifiers that correspond to the acceptance criteria under test.
- **AC-WDEC-007.3:** When a requirement has no corresponding work order, the system should flag the uncovered requirement during validation.

### REQ-WDEC-008: Splitting Strategies
**User Story:** As a planner, I want guidance on how to split oversized work orders, so that I can decompose consistently using proven patterns.

**Acceptance Criteria:**
- **AC-WDEC-008.1:** The system shall support vertical-slice splitting, where features are divided end-to-end across layers rather than by architectural layer.
- **AC-WDEC-008.2:** The system shall support operation-based splitting, where CRUD features are divided by individual operation (create, read, update, delete).
- **AC-WDEC-008.3:** The system shall support safety-based splitting, where risky changes are divided into stages (add behind flag, enable flag, remove old path).
- **AC-WDEC-008.4:** When a work order exceeds size constraints, the system shall recommend the most appropriate splitting strategy based on the nature of the work.

### REQ-WDEC-009: Implementation Drift Detection
**User Story:** As a planner, I want to detect when the implementation has diverged from the work order plan, so that I can reconcile the plan and keep it accurate.

**Acceptance Criteria:**
- **AC-WDEC-009.1:** When the user requests drift detection, the system shall compare the current codebase against the selected work order plans and identify completed work, scope changes, and newly discovered work.
- **AC-WDEC-009.2:** The system shall produce a gap analysis that includes: an executive summary, completed work, scope changes, new work discovered, and proposed updates to the plan.
- **AC-WDEC-009.3:** The system shall not update work order plan files until the user has reviewed and approved the proposed changes.

### REQ-WDEC-010: Push Synchronization
**User Story:** As a planner, I want to push local work order plans to the 8090 Software Factory Planner, so that stakeholders outside the IDE can view and collaborate on the plan.

**Acceptance Criteria:**
- **AC-WDEC-010.1:** When the user requests a push, the system shall compare local work order plans against the 8090 Planner state and classify each work order as new, diverged, identical, or unmatched.
- **AC-WDEC-010.2:** For each work order classified as new or diverged, the system shall present the planned operation (create or update) to the user for per-work-order approval before executing.
- **AC-WDEC-010.3:** The system shall not push any work order without explicit user approval.
- **AC-WDEC-010.4:** Push synchronization shall require an active connection to the 8090 Software Factory; if unavailable, the system shall inform the user and operate on local files only.

### REQ-WDEC-011: Pull Synchronization
**User Story:** As a planner, I want to pull work order plans from the 8090 Software Factory Planner into my local environment, so that I can work with the latest plan state in my IDE.

**Acceptance Criteria:**
- **AC-WDEC-011.1:** When the user requests a pull, the system shall retrieve work orders from the 8090 Planner, group them by associated blueprint, and generate local plan files.
- **AC-WDEC-011.2:** When local plan files already exist for the same feature, the system shall present the differences to the user for per-file approval before overwriting.
- **AC-WDEC-011.3:** Pull synchronization shall require an active connection to the 8090 Software Factory; if unavailable, the system shall inform the user.

### REQ-WDEC-012: Validation and Quality Gates
**User Story:** As a planner, I want every work order validated against quality criteria before it is finalized, so that poorly scoped work does not enter the implementation pipeline.

**Acceptance Criteria:**
- **AC-WDEC-012.1:** Before finalizing a work order, the system shall verify that it is describable in one sentence without "and," modifies no more than seven files, is completable in under forty-five minutes, leaves the system runnable, has no dependencies on uncommitted work, has specific and testable acceptance criteria, contains only blueprint-specified work, and includes coverage identifiers.
- **AC-WDEC-012.2:** When any validation check fails, the system shall flag the failing criterion and recommend revising or splitting the work order before finalizing.
- **AC-WDEC-012.3:** When a work order would touch more than seven files, the system shall warn the user and suggest splitting.

### REQ-WDEC-013: User Approval Workflow
**User Story:** As a planner, I want to review and approve every generated work order before it is persisted or pushed, so that I retain control over the plan.

**Acceptance Criteria:**
- **AC-WDEC-013.1:** After generating work orders, the system shall present the complete draft to the user and wait for approval before writing to the persistent plan location.
- **AC-WDEC-013.2:** The system shall not create or update work orders in the 8090 Software Factory without per-work-order user approval.
- **AC-WDEC-013.3:** When the user requests synchronization without specifying direction, the system shall ask whether to push local changes or pull remote changes before proceeding.

### REQ-WDEC-014: Beat Completeness Verification
**User Story:** As a planner, I want every work order plan validated against the beat taxonomy, so that no structural beat is missing from the artifact.

**Acceptance Criteria:**
- **AC-WDEC-014.1:** Before a work order plan is finalized, the system shall load the beat taxonomy from `references/beat-taxonomy.md` and verify that all required beats for work order artifacts are present.
- **AC-WDEC-014.2:** When a required beat is missing, the system shall flag it and prompt the user to add the missing content before finalization.

### REQ-WDEC-015: Dimensional Quality Scoring
**User Story:** As a planner, I want every work order plan scored against engineering quality dimensions, so that I can objectively assess and improve artifact quality before publishing.

**Acceptance Criteria:**
- **AC-WDEC-015.1:** Before a work order plan is finalized, the system shall score it against the eight engineering dimensions defined in `references/engineering-dimensions.md`: Precision, Atomicity, Traceability, Testability, Implementability, Abstraction Fidelity, Coherence, and Completeness.
- **AC-WDEC-015.2:** When any dimension scores below the minimum threshold, the system shall identify the deficient areas and recommend specific improvements.
