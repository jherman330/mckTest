# API Client & Artifact Writer

## Overview

PDLC agents need to read from and write to the 8090 Software Factory
platform as part of the product development lifecycle. The API Client &
Artifact Writer feature provides programmatic access to every artifact type
managed by Software Factory — requirements, blueprints, work orders,
features, file artifacts, and system diagrams — through a single,
type-aware save interface backed by a comprehensive REST client.

Without this feature, agents would have to manually construct HTTP requests
for each endpoint, handle the platform's format asymmetries between artifact
types, manage authentication token lifecycles, and coordinate with the
collaborative editing layer. The feature absorbs all of that complexity so
agents can focus on content authorship and lifecycle orchestration rather
than transport mechanics.

## Terminology

- **Artifact**: Any document or file managed by 8090 Software Factory
  (requirement, blueprint, work order, feature, file artifact, or system
  diagram).
- **Artifact Type**: A classifier that determines which platform module
  and endpoint an artifact belongs to (e.g. `requirement`, `blueprint`,
  `work_order`, `feature`, `artifact`, `system_diagram`).
- **Rich-Text Format**: The structured document format (ProseMirror JSON)
  used internally by the platform's web editors; distinct from the markdown
  representation agents author in.
- **Collaborative Editor Layer**: The real-time editing subsystem that keeps
  web-based users' views in sync when content changes outside the browser.
- **Version Identifier**: A server-assigned value that must accompany
  requirement saves to prevent write conflicts from concurrent edits.
- **Presigned URL**: A time-limited, pre-authorized URL issued by the
  platform for direct file uploads to cloud storage.
- **Capability**: A named operation (read, write, list, delete) scoped to a
  platform module, used for runtime discovery of available actions.
- **Save Result**: A structured response returned after every save or rename
  operation, containing success/failure status, identifiers, and diagnostic
  detail.

## Requirements

### REQ-APIC-001: Platform Read Access

**User Story:** As a PDLC agent, I want to retrieve artifacts and artifact
lists from the 8090 platform, so that I can inspect current state before
making changes.

**Acceptance Criteria:**

- **AC-APIC-001.1:** When an agent requests a single artifact by type and
  identifier, the system shall return the artifact's full content and
  metadata.
- **AC-APIC-001.2:** When an agent requests a listing of artifacts within a
  module (requirements, blueprints, work orders, file artifacts, system
  diagrams, API keys, conversations), the system shall return a collection
  of summaries.
- **AC-APIC-001.3:** When listing work orders, the system shall support
  grouping by phase and filtering by status.
- **AC-APIC-001.4:** When reading a file artifact, the system shall support
  retrieving the full content or a specific line range (1-indexed,
  inclusive).
- **AC-APIC-001.5:** When retrieving a requirement, the response shall
  include the version identifier needed for subsequent saves.

---

### REQ-APIC-002: Unified Save Interface

**User Story:** As a PDLC agent, I want a single entry point to save any
artifact type, so that I do not need to know which endpoint or payload
format each type requires.

**Acceptance Criteria:**

- **AC-APIC-002.1:** When the agent provides an artifact type, identifier,
  and markdown content, the system shall route the save to the correct
  platform module without the agent specifying endpoint details.
- **AC-APIC-002.2:** The system shall support saving these artifact types:
  requirement, blueprint, work order, feature, artifact (file), and system
  diagram.
- **AC-APIC-002.3:** When the agent provides an unrecognized artifact type,
  the system shall reject the request with a descriptive error.
- **AC-APIC-002.4:** When the agent provides empty or whitespace-only
  content for a content-bearing artifact type, the system shall reject the
  request before contacting the platform.

---

### REQ-APIC-003: Rich-Text Format Transparency

**User Story:** As a PDLC agent, I want to author content in markdown and
have it converted to the platform's rich-text format automatically, so that
I never need to produce rich-text JSON manually.

**Acceptance Criteria:**

- **AC-APIC-003.1:** When saving a requirement or blueprint, the system
  shall convert the provided markdown to rich-text format before
  transmission.
- **AC-APIC-003.2:** When saving a requirement, the rich-text payload shall
  be serialized as a JSON string (double-serialized), matching the
  platform's expectation for that module.
- **AC-APIC-003.3:** When saving a blueprint, the rich-text payload shall be
  sent as a JSON object (not double-serialized), matching the platform's
  expectation for that module.
- **AC-APIC-003.4:** When the rich-text payload does not match the expected
  serialization for the target module, the system shall reject the request
  before sending it to the platform.

---

### REQ-APIC-004: Pre-Save Content Validation

**User Story:** As a PDLC agent, I want the system to optionally validate
my content before saving, so that I catch quality issues before they reach
the platform.

**Acceptance Criteria:**

- **AC-APIC-004.1:** When validation is enabled and the content produces
  warning-level findings, the system shall reject the save and return the
  validation findings in the result.
- **AC-APIC-004.2:** When validation is enabled, the system shall check
  round-trip fidelity of the markdown-to-rich-text conversion for
  requirements and blueprints before saving.
- **AC-APIC-004.3:** When validation is disabled, the system shall skip all
  content checks and proceed directly to save.
- **AC-APIC-004.4:** Validation shall be a per-session opt-in; disabling it
  shall not reduce any other safety guarantees.

---

### REQ-APIC-005: Collaborative Editor Synchronization

**User Story:** As a PDLC agent, I want my saves to be reflected in the
platform's web editors immediately, so that human collaborators see my
changes without refreshing.

**Acceptance Criteria:**

- **AC-APIC-005.1:** After a successful requirement or blueprint save, the
  system shall attempt to push the updated content to the collaborative
  editing layer.
- **AC-APIC-005.2:** When the collaborative sync fails, the save result
  shall still report success (the content is persisted) but shall include
  a diagnostic message about the sync failure.
- **AC-APIC-005.3:** Collaborative sync shall not be attempted for work
  orders, file artifacts, features, or system diagrams.

---

### REQ-APIC-006: Rename Operations

**User Story:** As a PDLC agent, I want to rename artifacts and features
independently of content changes, so that I can correct titles without
triggering the full save pipeline.

**Acceptance Criteria:**

- **AC-APIC-006.1:** When renaming a file artifact, the system shall update
  only the artifact's display name and return the updated artifact metadata.
- **AC-APIC-006.2:** When renaming a feature, the system shall update the
  feature title and the platform shall cascade the rename to linked
  requirement and blueprint titles.
- **AC-APIC-006.3:** Rename operations shall not invoke content validation,
  rich-text conversion, or collaborative editor synchronization.
- **AC-APIC-006.4:** When required identifiers or names are missing from a
  rename request, the system shall reject the request with a descriptive
  error.

---

### REQ-APIC-007: File Artifact Upload

**User Story:** As a PDLC agent, I want to upload local files to the
platform's artifact storage, so that project documents and deliverables are
centrally managed.

**Acceptance Criteria:**

- **AC-APIC-007.1:** When uploading a file, the system shall register the
  file's metadata with the platform and then upload the file content to
  cloud storage via a presigned URL.
- **AC-APIC-007.2:** When uploading in-memory text content (no file on
  disk), the system shall accept the content as a string and handle the
  upload transparently.
- **AC-APIC-007.3:** The system shall automatically detect the file's MIME
  type from its name; if detection fails, a generic binary type shall be
  used.
- **AC-APIC-007.4:** When the metadata registration succeeds but the cloud
  storage upload fails, the system shall report the failure with the
  storage-level error details.
- **AC-APIC-007.5:** The system shall support placing uploaded artifacts
  into a specified parent folder.

---

### REQ-APIC-008: Transient Failure Recovery

**User Story:** As a PDLC agent, I want the system to retry transient
server errors automatically, so that momentary platform outages do not
require manual intervention.

**Acceptance Criteria:**

- **AC-APIC-008.1:** When the platform returns a server error (HTTP 500,
  502, 503, or 504), the system shall wait briefly and retry the request.
  The retry count is configurable via the `max_retries` parameter
  (default 1).
- **AC-APIC-008.2:** When the platform returns a client error other than an
  authentication error or version conflict, the system shall return the
  failure immediately without retrying.
- **AC-APIC-008.3:** When the retry also fails, the system shall return the
  failure from the retry attempt.
- **AC-APIC-008.4:** When a network error occurs (connection refused, DNS
  failure, timeout), the system shall return a result with HTTP status
  code 0, the error message as the response body, and a `NETWORK_ERROR`
  recovery hint.

---

### REQ-APIC-009: Version Conflict Resolution

**User Story:** As a PDLC agent, I want the system to handle version
conflicts when saving requirements, so that concurrent edits do not silently
overwrite each other.

**Acceptance Criteria:**

- **AC-APIC-009.1:** When saving a requirement without an explicit version
  identifier, the system shall automatically fetch the current version
  identifier before saving.
- **AC-APIC-009.2:** When a requirement save fails due to a version
  conflict (HTTP 409), the system shall re-fetch the current version
  identifier and retry once.

---

### REQ-APIC-010: Authentication & Token Management

**User Story:** As a PDLC agent, I want the system to manage authentication
tokens and warn me before they expire, so that I can avoid mid-operation
auth failures.

**Acceptance Criteria:**

- **AC-APIC-010.1:** The system shall attach the appropriate authentication
  credential to every platform request (bearer token for standard
  operations, API key for feedback operations).
- **AC-APIC-010.2:** The system shall detect token expiry and report whether
  the token is expired or near expiry (within a safety buffer).
- **AC-APIC-010.3:** The system shall report remaining token lifetime in
  seconds when the expiry time is known.
- **AC-APIC-010.4:** When the platform returns an authentication error
  (HTTP 401 or 403), the system shall append a recovery hint explaining
  how to refresh the credential.

---

### REQ-APIC-011: Credential Safety

**User Story:** As a PDLC agent, I want authentication credentials to be
redacted from all diagnostic output, so that secrets are never leaked into
logs or error messages.

**Acceptance Criteria:**

- **AC-APIC-011.1:** When logging request details, the system shall replace
  authentication header values with a redaction placeholder.
- **AC-APIC-011.2:** Redaction shall apply to all sensitive headers
  (authorization tokens and API keys) in both success and failure logs.

---

### REQ-APIC-012: Structured Operation Results

**User Story:** As a PDLC agent, I want every save and rename operation to
return a structured result, so that I can programmatically determine the
outcome and take appropriate follow-up action.

**Acceptance Criteria:**

- **AC-APIC-012.1:** Every save or rename operation shall return a result
  containing: success flag, artifact type, artifact identifier, HTTP status
  code, and a detail message.
- **AC-APIC-012.2:** When validation is performed, the result shall include
  the validation findings alongside the other fields.
- **AC-APIC-012.3:** When a save succeeds but a secondary action fails
  (e.g. collaborative sync), the result shall report overall success with a
  diagnostic detail describing the secondary failure.

---

### REQ-APIC-013: Capability Discovery

**User Story:** As a PDLC agent, I want to query which operations the
client supports at runtime, so that I can adapt my workflow to the
available capabilities.

**Acceptance Criteria:**

- **AC-APIC-013.1:** When querying for a specific operation and module
  combination, the system shall indicate whether the capability exists and
  provide a description of it.
- **AC-APIC-013.2:** When the requested capability does not exist, the
  system shall return a suggestion for how to find the correct capability.
- **AC-APIC-013.3:** The system shall provide a complete listing of all
  registered capabilities with operation type, module, and description.

---

### REQ-APIC-014: Feature Creation

**User Story:** As a PDLC agent, I want to create new features on the
platform, so that I can programmatically establish requirements and linked
blueprints as part of product planning.

**Acceptance Criteria:**

- **AC-APIC-014.1:** When creating a feature, the system shall create both
  a requirement document and a linked blueprint on the platform in a single
  operation.
- **AC-APIC-014.2:** When markdown content is provided alongside the
  feature creation, the system shall save that content to the newly created
  requirement document automatically.
- **AC-APIC-014.3:** The system shall support placing new features under a
  specified parent node in the requirements tree.
- **AC-APIC-014.4:** When the feature is created but the subsequent
  requirement content save fails, the result shall report success for the
  feature creation with a diagnostic detail about the content save failure.
- **AC-APIC-014.5:** Feature save shall always create a new feature;
  any provided `artifact_id` shall be ignored with a logged warning.
- **AC-APIC-014.6:** When creating a feature, if the specified parent node
  is not found, the system shall fall back to
  `_find_requirement_doc_for_feature()` to locate a suitable parent.

---

### REQ-APIC-015: System Diagram Management

**User Story:** As a PDLC agent, I want to create and list system diagrams,
so that I can manage architectural visualizations as part of the project's
design artifacts.

**Acceptance Criteria:**

- **AC-APIC-015.1:** When creating a system diagram, the system shall
  require a title and diagram skeleton content.
- **AC-APIC-015.2:** When optional markdown content is provided alongside
  diagram creation, the system shall write the blueprint content to the
  new diagram's `blueprint_id` via `patch_blueprint()`.
- **AC-APIC-015.3:** When listing system diagrams, the system shall return
  only diagram entries, filtered from the broader navigation tree.

---

### REQ-APIC-016: Post-Save Verification

**User Story:** As a PDLC agent, I want the system to verify that saved
requirement content was persisted correctly, so that I can detect silent
write failures.

**Acceptance Criteria:**

- **AC-APIC-016.1:** After saving a requirement or blueprint, the system
  shall read back the stored content and compare it against the submitted
  content.
- **AC-APIC-016.2:** When the read-back content does not match the
  submitted content, the result shall include a verification warning.

### REQ-APIC-017: Automatic Token Refresh

**User Story:** As a PDLC agent, I want the system to silently refresh
expired tokens, so that long-running multi-artifact saves do not fail
mid-operation due to token expiry.

**Acceptance Criteria:**

- **AC-APIC-017.1:** Before each request, the system shall check token
  expiry and attempt a silent refresh if the token is expired or within
  the safety buffer.
- **AC-APIC-017.2:** On HTTP 401 or 403, the system shall attempt a
  silent token refresh and retry the request once.
- **AC-APIC-017.3:** Token refresh operations shall be serialized via a
  threading lock to prevent concurrent refresh races.
- **AC-APIC-017.4:** Automatic refresh shall be disableable via
  `auto_refresh=False` on the client constructor.

---

## Feature Behavior & Rules

### Artifact Type Routing Defaults

The save interface determines the appropriate platform module and operation
based solely on the artifact type. Agents do not specify endpoints, HTTP
methods, or payload schemas. Unknown artifact types are rejected before any
network activity.

### Validation and Save Pipeline Independence

Content validation, rich-text conversion, collaborative sync, and rename are
independent stages. Rename bypasses the entire content pipeline. Validation
is opt-in and does not affect the other stages when disabled. Collaborative
sync is best-effort and never causes a save to report failure.

### Version Identifier Auto-Resolution

For requirements, the version identifier is automatically fetched if not
explicitly provided. This prevents the agent from needing to track version
identifiers across read-modify-write cycles. A version conflict triggers
exactly one automatic re-fetch and retry.

### Authentication Scope

Standard platform operations use bearer token authentication. The feedback
submission module uses a separate API key credential. Both credential types
are redacted in all diagnostic output. Token expiry detection applies only
to the bearer token.

### Upload Atomicity

File artifact uploads are a two-step process: metadata registration followed
by content upload. If the first step succeeds but the second fails, the
platform may have a registered artifact with no content. The save result
reports this partial failure with storage-level error details.

### Feature-Rename Cascading

Renaming a feature cascades to the linked requirement document and blueprint
titles on the platform side. The client sends the rename to the feature
node only; cascading is a platform responsibility.
