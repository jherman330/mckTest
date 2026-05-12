# Work Order Lifecycle Operations

> **Documentation note:** This requirements document is **backfill** — all acceptance criteria below are marked **Implemented** and describe behavior already shipped in the `8090-extension-ui` plugin.

## Overview

Work Order Lifecycle Operations provides CLI scripts and API client methods for
managing work orders beyond basic CRUD — splitting partially-completed work
orders, applying batch status updates, managing comments, linking pull requests,
and handling delete/restore workflows. These operations extend the Planner
module of 8090 Software Factory with automation capabilities that eliminate
manual browser interactions for bulk and multi-step work order management.

Without these operations, splitting a work order requires manually creating a
new WO, copying scope, cross-referencing the original, and marking it complete
— a four-step process prone to inconsistency. Batch status updates require
clicking through each work order individually in the 8090 UI.

## Terminology

- **WO Split**: Dividing a partially-completed work order into a "completed"
  original (with accepted scope) and a new backlog WO carrying the remaining
  acceptance criteria.
- **Batch Mode**: Processing multiple work orders from a JSON file in a single
  CLI invocation, with per-item error isolation.
- **Dry Run**: Preview mode that displays planned changes without making API
  calls, requiring no credentials.
- **PR Linkage**: Associating a GitHub pull request with a work order to
  track implementation progress.
- **Backlog WO**: A new work order created during a split that inherits the
  original's phase, blueprint, and context but carries only the remaining scope.

## Requirements

---

### REQ-WOLO-001: Work Order Split

**User Story:** As a developer, I want to split a partially-completed work
order into completed and remaining portions, so that accepted work is recorded
as done while outstanding scope is tracked in a new backlog work order.

**Acceptance Criteria:**

- **AC-WOLO-001.1:** When a work order is split, the system shall create a new
  backlog WO with the remaining scope as its description, inheriting the
  original's phase number and blueprint linkage. *(Implemented)*
- **AC-WOLO-001.2:** When the new WO is created, the system shall add a
  cross-reference comment to the original WO documenting the split with the
  new WO number. *(Implemented)*
- **AC-WOLO-001.3:** When the split completes, the system shall mark the
  original WO as completed. *(Implemented)*
- **AC-WOLO-001.4:** When the original WO lacks a direct `phase.number`, the
  system shall resolve it by scanning grouped work orders for a matching
  `phase_id`. *(Implemented)*
- **AC-WOLO-001.5:** When the original WO lacks a direct `blueprint_id`, the
  system shall resolve it from the work order detail's `linked_contexts`. *(Implemented)*

---

### REQ-WOLO-002: Batch Status Updates

**User Story:** As a developer, I want to update the status and add comments
to multiple work orders in a single command, so that bulk transitions (e.g.,
marking a sprint's WOs as complete) do not require individual browser clicks.

**Acceptance Criteria:**

- **AC-WOLO-002.1:** When a batch file is provided, the system shall process
  each entry sequentially with per-item error isolation — a failure on one
  entry shall not abort remaining entries. *(Implemented)*
- **AC-WOLO-002.2:** When `--dry-run` is specified, the system shall preview
  all planned changes without instantiating an API client or making any API
  calls. *(Implemented)*
- **AC-WOLO-002.3:** When both status and comment are specified for an entry,
  the system shall apply the status update first and skip the comment if the
  status update fails. *(Implemented)*

---

### REQ-WOLO-003: Work Order CRUD API Surface

**User Story:** As an agent, I want a comprehensive API client surface for
work order operations, so that any work order manipulation can be performed
programmatically without browser interaction.

**Acceptance Criteria:**

- **AC-WOLO-003.1:** The API client shall support create, read, update, and
  delete (with preflight confirmation) for individual work orders. *(Implemented)*
- **AC-WOLO-003.2:** The API client shall support bulk operations for status,
  assignment, phase, and delete across multiple work orders. *(Implemented)*
- **AC-WOLO-003.3:** The API client shall auto-generate ProseMirror JSON from
  markdown for all description and comment writes. *(Implemented)*
- **AC-WOLO-003.4:** The API client shall support both legacy (`/planner/`)
  and v2 (`/v2/project/`) endpoint families. *(Implemented)*

---

### REQ-WOLO-004: PR Linkage

**User Story:** As a developer, I want to link GitHub pull requests to work
orders, so that implementation progress is visible in the 8090 Planner.

**Acceptance Criteria:**

- **AC-WOLO-004.1:** The system shall support linking a PR by number and
  repository full name to a work order. *(Implemented)*
- **AC-WOLO-004.2:** The system shall support unlinking a PR from a work order. *(Implemented)*
- **AC-WOLO-004.3:** The system shall support listing all linked PRs for a
  work order. *(Implemented)*

---

### REQ-WOLO-005: Work Order Comments

**User Story:** As a developer, I want to create, edit, and delete comments
on work orders programmatically, so that status updates and cross-references
can be automated.

**Acceptance Criteria:**

- **AC-WOLO-005.1:** The system shall support creating comments with markdown
  content, auto-converting to ProseMirror format. *(Implemented)*
- **AC-WOLO-005.2:** The system shall support editing and deleting existing
  comments by comment ID. *(Implemented)*

---

---

### REQ-WOLO-006: Grouped Work Order Parsing

**User Story:** As a PDLC agent, I want grouped work order API responses
parsed into typed dataclasses, so that I can work with structured objects
rather than raw JSON dictionaries.

**Acceptance Criteria:**

- **AC-WOLO-006.1:** `parse_grouped_work_orders()` shall convert the raw
  grouped response into a list of typed dataclasses, each representing a
  phase group with its contained work orders. *(Implemented)*
- **AC-WOLO-006.2:** Each parsed group shall expose a `flatten()` method
  that returns all work orders across all groups as a single flat list. *(Implemented)*

---

## Feature Behavior & Rules

**Split Is a Four-Step Atomic Sequence.** The split operation follows a strict
order: fetch original → create backlog WO → comment on original → mark original
complete. If any step after creation fails, the backlog WO still exists and the
original remains in its prior state — this is a safe failure mode since no data
is lost.

**Batch Entries Are Isolated.** Each entry in a batch file is processed
independently. A failure on one entry increments an error counter and continues
to the next. The final exit code is 1 if any entry failed, 0 if all succeeded.

**Dry Run Requires No Credentials.** The `--dry-run` flag defers API client
instantiation, so it can be run without credentials or network access. Comment
text is truncated to 60 characters in preview output.

**Dual API Endpoint Families.** The work order mixin uses both legacy
(`/planner/{project_id}/work-orders/`) and v2
(`/v2/project/{project_id}/work-orders/`) endpoints. CRUD operations use a mix;
newer capabilities (operation-based creates, activity, comments, delete
preflight/execute, PR linkage) exclusively use v2.

**Auto-Generated ProseMirror.** All methods that accept markdown content
automatically generate `description_prosemirror` or `content_prosemirror` via
the `prosemirror` module. Callers never need to handle ProseMirror format
directly.
