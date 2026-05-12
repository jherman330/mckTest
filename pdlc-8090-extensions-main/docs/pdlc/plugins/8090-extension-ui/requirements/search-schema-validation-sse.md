# Search, Schema Validation & SSE

## Overview

PDLC agents working with 8090 Software Factory need to locate information
scattered across requirements, blueprints, work orders, and artifacts. Without
a unified search capability, agents must retrieve and manually scan each entity
one at a time — an expensive and error-prone workflow. The Search sub-feature
gives agents a single interaction pattern for finding content across all entity
types, returning results in a consistent shape with surrounding context so that
matches can be understood without re-fetching entire documents.

As the 8090 platform evolves, API responses may drift from their published
contract — fields appear, disappear, or change type. Silent drift causes
downstream failures that are difficult to diagnose. The Schema Validation
sub-feature lets agents proactively detect contract drift and surface it with
clear severity levels, enabling early remediation before breaking changes reach
production workflows. Meanwhile, the SSE sub-feature enables agents to
communicate with the 8090 Foundry Agent through its real-time chat interface.
Agents need to consume streamed responses — including text, reasoning traces,
and tool-call requests — and assemble them into a coherent result they can act
on.

## Terminology

- **Entity**: A first-class object in 8090 Software Factory — requirement,
  blueprint, work order, or artifact.
- **Drift**: A divergence between the actual shape of an API response and its
  published contract.
- **Severity**: The impact classification of a drift finding — WARNING for
  additive (non-breaking) changes, ERROR for breaking changes.
- **SSE (Server-Sent Events)**: A W3C standard for one-way server-to-client
  streaming over HTTP.
- **Foundry Agent**: The AI assistant available through the 8090 Software
  Factory chat endpoint that produces streamed SSE responses.
- **Delta**: An incremental text fragment delivered as part of a streamed
  response.

## Requirements

### REQ-SSS-001: Cross-Entity Full-Text Search

**User Story:** As a PDLC agent, I want to search for a text pattern across
all entity types in a project, so that I can locate relevant content without
knowing which entity contains it.

**Acceptance Criteria:**

- **AC-SSS-001.1:** When a search is performed with a pattern, the system
  shall return results from requirements, blueprints, work orders, and
  artifacts.
- **AC-SSS-001.2:** When search results are returned, each result shall
  include the entity identifier, entity title (or name), and the list of
  individual matches within that entity.
- **AC-SSS-001.3:** When results span multiple entity types, the result shape
  shall be consistent — every result shall carry its entity identifier and
  display name regardless of entity type.

### REQ-SSS-002: Regex Pattern Matching with Context

**User Story:** As a PDLC agent, I want to search using regular expression
patterns and receive surrounding context lines, so that I can understand
matches in situ without fetching the full document.

**Acceptance Criteria:**

- **AC-SSS-002.1:** When a search pattern is provided, the system shall
  interpret it as a case-insensitive regular expression.
- **AC-SSS-002.2:** When a match is found, the result shall include the
  matching line, its line number, and a configurable number of context lines
  before and after the match.
- **AC-SSS-002.3:** When the pattern is not a valid regular expression, the
  core `search_with_context()` function shall raise `ValueError`. Orchestration
  functions (e.g. `search_all_entities()`) catch this error and return an empty
  result set, so callers at the orchestration layer never see the exception.
- **AC-SSS-002.4:** When the number of context lines is not specified, the
  system shall default to two lines of context before and after each match.
- **AC-SSS-002.5:** When the search pattern exceeds 500 characters, the
  system shall reject it with a descriptive error before executing the
  search.

### REQ-SSS-003: Requirements Search with Type Filtering

**User Story:** As a PDLC agent, I want to filter requirement searches by
document type, so that I can narrow results to a specific category of
requirements.

**Acceptance Criteria:**

- **AC-SSS-003.1:** When a document type filter is provided, the system shall
  return only requirements matching that document type.
- **AC-SSS-003.2:** When no document type filter is provided, the system shall
  search all requirement documents.

### REQ-SSS-004: Work Order Search by Title

**User Story:** As a PDLC agent, I want to search work orders by title, so
that I can quickly find work orders relevant to a topic.

**Acceptance Criteria:**

- **AC-SSS-004.1:** When a work order search is performed, the system shall
  match against work order titles using case-insensitive substring matching.
- **AC-SSS-004.2:** When matches are found, each result shall include the
  work order's identifying metadata.

### REQ-SSS-005: API Response Validation Against Published Contract

**User Story:** As a PDLC agent, I want to validate an API response against
the platform's published API contract, so that I can detect when the API has
changed in ways that may break my workflows.

**Acceptance Criteria:**

- **AC-SSS-005.1:** When a response is validated, the system shall compare
  its structure against the corresponding schema in the published API
  contract.
- **AC-SSS-005.2:** When the response contains a field not present in the
  contract, the system shall report it as a WARNING-severity drift finding.
- **AC-SSS-005.3:** When a required field defined in the contract is absent
  from the response, the system shall report it as an ERROR-severity drift
  finding.
- **AC-SSS-005.4:** When a field's data type does not match the type declared
  in the contract, the system shall report it as an ERROR-severity drift
  finding.
- **AC-SSS-005.5:** When an integer value appears where a number is expected,
  the system shall treat it as compatible (not a mismatch).

### REQ-SSS-006: Drift Report Aggregation

**User Story:** As a PDLC agent, I want drift findings aggregated into a
single report per endpoint, so that I can assess the overall health of an
API contract at a glance.

**Acceptance Criteria:**

- **AC-SSS-006.1:** When validation completes, the system shall produce a
  report that includes the endpoint identifier and all drift findings.
- **AC-SSS-006.2:** When the report is produced, it shall indicate whether
  any ERROR-severity findings exist.
- **AC-SSS-006.3:** When the report is produced, it shall provide counts of
  ERROR and WARNING findings separately.

### REQ-SSS-007: Nested and Polymorphic Schema Support

**User Story:** As a PDLC agent, I want schema validation to handle nested
objects, arrays, nullable fields, and polymorphic schemas, so that validation
covers the full complexity of the API contract.

**Acceptance Criteria:**

- **AC-SSS-007.1:** When the contract defines nested object properties, the
  system shall validate each nested level and report drift with the full
  property path.
- **AC-SSS-007.2:** When the contract defines an array, the system shall
  validate the structure of array items against the item schema.
- **AC-SSS-007.3:** When a field is marked as nullable in the contract and its
  value is null, the system shall not report a drift finding.
- **AC-SSS-007.4:** When the contract uses a polymorphic schema (e.g.,
  anyOf/oneOf), the system shall accept the response if it conforms to any
  one of the variant schemas.

### REQ-SSS-008: W3C-Compliant SSE Parsing

**User Story:** As a PDLC agent, I want to parse Server-Sent Events streams
that conform to the W3C specification, so that I can reliably consume
real-time data from the 8090 platform.

**Acceptance Criteria:**

- **AC-SSS-008.1:** When an SSE stream is received, the system shall parse
  events delimited by blank lines per the W3C EventSource specification.
- **AC-SSS-008.2:** When an event line starts with a colon, the system shall
  treat it as a comment and discard it.
- **AC-SSS-008.3:** When an event contains multiple `data` fields, the system
  shall concatenate their values with newlines.
- **AC-SSS-008.4:** When an event omits the `event` field, the system shall
  default the event type to "message".
- **AC-SSS-008.5:** When an event includes `id` or `retry` fields, the system
  shall capture them in the parsed result.
- **AC-SSS-008.6:** When an event has empty data, the system shall not emit
  that event.

### REQ-SSS-009: Complete-Text and Streaming Parse Modes

**User Story:** As a PDLC agent, I want to parse SSE data from both a
complete text body and a live byte stream, so that I can work with responses
regardless of how they are delivered.

**Acceptance Criteria:**

- **AC-SSS-009.1:** When a complete SSE text body is provided, the system
  shall return all parsed events as a collection.
- **AC-SSS-009.2:** When an HTTP response stream is provided, the system
  shall yield parsed events incrementally as they arrive.

### REQ-SSS-010: Foundry Agent Response Assembly

**User Story:** As a PDLC agent, I want the system to assemble streamed SSE
deltas from the Foundry Agent into a coherent response containing the full
content text, reasoning trace, and any tool-call requests, so that I can act
on the response without manual stream reassembly.

**Acceptance Criteria:**

- **AC-SSS-010.1:** When content deltas are received across multiple events,
  the system shall concatenate them into a single content string.
- **AC-SSS-010.2:** When thinking deltas are received, the system shall
  concatenate them into a single reasoning-trace string.
- **AC-SSS-010.3:** When a complete tool-call event is received, the system
  shall capture the tool identifier, tool name, and parsed arguments.
- **AC-SSS-010.4:** When streamed tool-call argument chunks are received, the
  system shall track them by tool identifier for later reassembly.
- **AC-SSS-010.5:** When a completion-details event is received, the system
  shall capture the model identifier used for the response.
- **AC-SSS-010.6:** When a context-usage event is received, the system shall
  capture the current and maximum token counts.

### REQ-SSS-011: Stream Completion Signaling

**User Story:** As a PDLC agent, I want to know whether a Foundry Agent
response has fully completed or is waiting for tool results, so that I can
decide whether to present the response or continue the conversation.

**Acceptance Criteria:**

- **AC-SSS-011.1:** When the stream ends with a "stop" signal, the assembled
  response shall indicate that the response is complete.
- **AC-SSS-011.2:** When the stream ends with a "pending tools" signal, the
  assembled response shall indicate that tool execution is required before
  the conversation can continue.

### REQ-SSS-012: Conversation and Trace Correlation

**User Story:** As a PDLC agent, I want each assembled Foundry Agent response
to carry its conversation and trace identifiers, so that I can correlate
responses across multi-turn interactions and support debugging.

**Acceptance Criteria:**

- **AC-SSS-012.1:** When a response is assembled, the system shall include
  the conversation identifier provided by the platform.
- **AC-SSS-012.2:** When a response is assembled, the system shall include
  the trace identifier provided by the platform.

## Feature Behavior & Rules

1. **Search scope is per-project.** All search operations run within the
   context of the currently authenticated project. Cross-project search is
   not supported.

2. **Artifact search is expensive.** Searching artifacts requires downloading
   the content of every text-compatible artifact. The system should warn the
   caller before performing this operation on large projects.

3. **Schema validation is offline.** Validation compares a response body that
   the caller has already obtained against a locally available API contract.
   The system does not make additional network calls during validation.

4. **Drift severity is non-configurable.** Extra fields are always WARNING;
   missing required fields and type mismatches are always ERROR. These
   severity mappings are fixed and not user-adjustable.

5. **SSE parsing is protocol-generic.** The parser handles any W3C-compliant
   SSE stream. Foundry Agent–specific interpretation (event type semantics,
   delta assembly) is layered on top and does not alter the core parsing
   behavior.

6. **Malformed SSE data is skipped.** If an SSE event's data field cannot be
   parsed as valid JSON during Foundry Agent response assembly, the event is
   silently skipped and processing continues with the next event.

7. **Multiple content parts are merged.** When the Foundry Agent sends content
   or thinking deltas across multiple part identifiers, they are all
   concatenated into the final content or thinking string. Part ordering
   follows stream arrival order.

8. **No external dependencies.** All three sub-capabilities operate using only
   the language standard library. No third-party packages are required.
