# Rename Operations

## Overview

PDLC agents working inside an IDE frequently need to rename artifacts (files
and folders) and features within 8090 Software Factory as part of routine
project housekeeping — correcting typos, aligning names with evolving
terminology, or reflecting scope changes. Today these renames require
switching to the 8090 web UI, which breaks flow and introduces context-switch
overhead. The Rename Operations feature lets an agent rename both artifacts
and features directly from the IDE using natural-language commands, keeping
the agent in the same tool context where it already reads and writes project
content.

Feature renames carry an additional dimension: renaming a feature
automatically cascades to the titles of its linked requirement document and
blueprint. This cascade is valuable — it keeps the three entities in sync —
but it is also surprising if an agent is unaware of it. The feature therefore
requires an explicit user warning before any feature rename executes.

Delete operations are **explicitly excluded** from this feature. Deletions
are destructive, irreversible, and must remain a human-only action performed
through the 8090 web interface.

## Terminology

- **Artifact**: A file or folder stored in the 8090 Artifacts module.
- **Feature**: A top-level node in the 8090 requirements tree that groups a
  requirement document and a blueprint under a single title.
- **Feature Node ID**: The unique identifier for a feature in the
  requirements tree. Distinct from the requirement document ID and the
  blueprint ID.
- **Cascade**: The server-side behavior where renaming a feature
  automatically updates the titles of the linked requirement document and
  blueprint.
- **Requirements Tree**: The hierarchical listing of all features and their
  associated requirement documents and blueprints within a project.

## Requirements

### REQ-REN-001: Rename an Artifact

**User Story:** As a PDLC agent, I want to rename a file or folder in 8090
Software Factory, so that I can correct names or align artifacts with current
project conventions without leaving the IDE.

**Acceptance Criteria:**

- **AC-REN-001.1:** When a user provides an artifact identifier and a new
  name, the system shall update the artifact's display name in 8090.
- **AC-REN-001.2:** When the rename succeeds, the system shall return
  confirmation including the artifact's identifier and updated name.
- **AC-REN-001.3:** When the target artifact does not exist, the system shall
  return an error indicating the artifact was not found.
- **AC-REN-001.4:** When the new name is invalid (e.g. contains disallowed
  characters or exceeds length limits), the system shall return a validation
  error describing the constraint that was violated.
- **AC-REN-001.5:** The rename operation shall work identically for both file
  and folder artifact types.

### REQ-REN-002: Rename a Feature

**User Story:** As a PDLC agent, I want to rename a feature in 8090 Software
Factory, so that the feature title reflects the current scope and all linked
artifacts stay in sync.

**Acceptance Criteria:**

- **AC-REN-002.1:** When a user provides a feature node identifier and a new
  title, the system shall update the feature's title in 8090.
- **AC-REN-002.2:** When the rename succeeds, the system shall also update
  the titles of the linked requirement document and blueprint (server-side
  cascade).
- **AC-REN-002.3:** When the rename succeeds, the system shall return
  confirmation including the feature identifier and updated title.
- **AC-REN-002.4:** When the target feature node does not exist, the system
  shall return an error indicating the feature was not found.
- **AC-REN-002.5:** When the user provides a feature name rather than a
  direct identifier, the system shall resolve the identifier by looking up
  the requirements tree.

### REQ-REN-003: Cascade Warning for Feature Rename

**User Story:** As a PDLC agent user, I want to be warned before a feature
rename executes, so that I understand the rename will also change the linked
requirement document title and blueprint title.

**Acceptance Criteria:**

- **AC-REN-003.1:** Before executing a feature rename, the system shall
  display a warning stating that the rename will cascade to the linked
  requirement document and blueprint titles.
- **AC-REN-003.2:** The warning shall be presented before any request is sent
  to the server — the system shall not rename first and warn after.
- **AC-REN-003.3:** The warning should include the current feature title and
  the proposed new title.

### REQ-REN-004: Natural-Language Trigger Phrases

**User Story:** As a PDLC agent, I want to invoke rename operations using
natural-language commands, so that I do not need to memorize specific command
syntax.

**Acceptance Criteria:**

- **AC-REN-004.1:** The system shall recognize the following phrases as
  artifact rename triggers: "rename artifact", "rename file", "rename
  folder", "change artifact name".
- **AC-REN-004.2:** The system shall recognize the following phrases as
  feature rename triggers: "rename feature", "change feature name".
- **AC-REN-004.3:** When a trigger phrase is detected, the system shall
  prompt the user for any missing information (target identifier, new name or
  title) before proceeding.

### REQ-REN-005: Feature Disambiguation

**User Story:** As a PDLC agent, I want the system to help me choose the
correct feature when multiple features match a partial name, so that I do not
accidentally rename the wrong feature.

**Acceptance Criteria:**

- **AC-REN-005.1:** When a user-supplied feature name matches exactly one
  feature in the requirements tree, the system shall proceed with that
  feature.
- **AC-REN-005.2:** When a user-supplied feature name matches more than one
  feature, the system shall present all matching features and ask the user to
  select one.
- **AC-REN-005.3:** When a user-supplied feature name matches zero features,
  the system shall return an error indicating no matching feature was found
  and suggest verifying the name.

### REQ-REN-006: Exclusion of Delete Operations

**User Story:** As a PDLC process owner, I want the system to refuse delete
requests, so that irreversible destructive actions can only be performed by a
human through the web interface.

**Acceptance Criteria:**

- **AC-REN-006.1:** The system shall not provide any mechanism to delete
  artifacts, features, or any other entities in 8090.
- **AC-REN-006.2:** If a user requests a delete operation, the system shall
  respond with a message explaining that deletions must be performed through
  the 8090 web interface.

### REQ-REN-007: Command-Line Access

**User Story:** As a PDLC agent, I want to perform rename operations from a
command-line interface, so that I can script renames or invoke them outside
the skill-based workflow.

**Acceptance Criteria:**

- **AC-REN-007.1:** The system shall provide a command-line entry point that
  accepts the entity type (artifact or feature), the target identifier, and
  the new name or title.
- **AC-REN-007.2:** On success, the CLI shall print the updated entity
  details and exit with code 0.
- **AC-REN-007.3:** On failure, the CLI shall print the error to standard
  error and exit with a non-zero code.
- **AC-REN-007.4:** For feature renames, the CLI shall print a note about the
  cascade effect after a successful rename.

### REQ-REN-008: Authentication Prerequisite

**User Story:** As a PDLC agent, I want the system to verify authentication
before attempting a rename, so that I receive a clear error rather than an
opaque failure.

**Acceptance Criteria:**

- **AC-REN-008.1:** The system shall require a valid authentication
  credential before executing any rename operation.
- **AC-REN-008.2:** When the credential is missing or expired, the system
  shall return an error with instructions for obtaining or refreshing the
  credential.
- **AC-REN-008.3:** When the server rejects the credential (authorization
  failure), the system shall return a descriptive error distinguishing it
  from a "not found" or validation error.

## Feature Behavior & Rules

### Artifact vs. Feature Rename

Artifact renames and feature renames are independent operations with
different scopes. An artifact rename changes a single entity's display name.
A feature rename changes the feature node title and cascades to two
additional entities (requirement document title and blueprint title). The
system treats these as two separate operations, not a single polymorphic
action, because their side-effect profiles differ.

### No Content Modification

Rename operations change only names and titles. They shall not modify
artifact contents, requirement document bodies, blueprint bodies, or any
other content. Content editing is handled by separate features.

### Idempotency

Renaming an entity to its current name shall succeed without error. The
system shall not reject a no-op rename.

### Conflict Handling

If the server reports a conflict (e.g. the artifact was modified between
read and rename), the system shall surface the conflict to the user and
suggest re-fetching the entity before retrying.

### Feature Node ID vs. Document ID

The identifier required for a feature rename is the feature node ID from the
requirements tree — not the requirement document ID and not the blueprint
ID. These are distinct identifiers. When the user provides a feature name
rather than an ID, the system resolves the correct node ID from the
requirements tree automatically (see REQ-REN-005).

### Rate and Scope Boundaries

- Batch rename (renaming multiple entities in a single command) is not
  supported. Each rename is a single-entity operation.
- The system shall not chain renames — renaming one entity shall not trigger
  automatic renames of other entities, except for the server-side cascade
  defined in REQ-REN-002.
