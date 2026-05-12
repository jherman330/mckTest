# 8090 Sync Operations — Feature Blueprint

## Feature Summary

8090 Sync Operations provides bidirectional synchronization between the local development environment and the 8090 Software Factory platform. It enables agents to pull upstream PDLC knowledge chains (requirements, blueprints, work orders) into conversation context and push implementation drift back to the platform via REST API. The feature group serves plugin developers and AI coding agents who need to keep local artifacts aligned with the 8090 platform, addressing requirements across session bootstrap, forward sync, backward sync, manifest-driven doc sync, and operational safety.

## Component Blueprint Composition

- **@API Staleness Gate** — Mandatory pre-operation gate that verifies the reverse-engineered API contract against the 8090 changelog, halting all operations if the contract is stale.
- **@Backward Sync (Push)** — Detects implementation drift via three-layer git diff, generates per-artifact gap analysis, and writes approved changes to 8090 through four operating modes (full push, inspect-only, apply, dry-run).
- **@Content Validation** — Advisory soft-block validation of PDLC artifacts against 8090 platform templates using regex-based pattern matching across requirements, blueprints, work orders, and system diagrams.
- **@Doc Sync Pipeline** — Manifest-driven synchronization that reconciles local PDLC files against upstream 8090 state via `sync-manifest.json`, orchestrating content-hash comparison, validation, snapshot, and write phases.
- **@Forward Sync (Pull)** — Read-only fetch of a work order and its full upstream knowledge chain (requirement → blueprint → work order → artifacts) into agent context with quality tagging and platform constraints injection.
- **@Operation State Machine** — Durable JSON-based state tracker (`OperationStateTracker`) that records progress, transition history, and per-artifact status for both push and pull operations, enabling resume-after-interrupt and post-operation audit.
- **@ProseMirror Conversion** — Stdlib-only markdown-to-ProseMirror JSON converter that produces TipTap-compatible document structures required by all 8090 write endpoints.

## Cross-Cutting Concerns

**Pipeline sequencing.** All sync operations follow a common stage pattern: preflight check (API staleness + auth + liveness) → upstream fetch → local computation → optional write. The `OperationStateTracker` enforces this sequencing via `PushState` and `PullState` enums, persisting progress to `.agents/work/8090-operation-state.json` at each stage boundary.

**`SoftwareFactoryClient` dependency.** Every child that touches the 8090 API routes through `api_client_8090.py`, which handles Cognito Bearer auth, org headers, retry on 5xx, and structured `ApiResponse` envelopes. The client is stdlib-only (`urllib.request`) to work in sandboxed environments.

**ProseMirror format (v0.31.0+).** Both requirements and blueprints accept `content_prosemirror` as a JSON string (double-serialized via `json.dumps(dict)`). This unification — previously an asymmetry where blueprints used `doc_prosemirror` as a dict — landed in API v0.31.0 and is handled transparently by `ArtifactWriter`, which consumes the dict output of `prosemirror.py` and serializes it consistently for both artifact types. See `references/8090-write-operations.md`.

**Error recovery.** All sync operations use a shared error recovery model: 401/403 triggers token refresh (1 retry), 409 triggers version re-fetch (1 retry), other 4xx skips the artifact, 5xx waits 3 seconds and retries once. A single artifact failure never aborts an entire operation.

**Snapshot safety.** Both push and doc-sync pipelines capture pre-write snapshots to `.agents/work/` with SHA-256 content hashes before any API mutation, enabling manual rollback.

## System Contracts

### Key Contracts

- **API staleness gate is mandatory.** Every sync operation must pass the staleness check (exit 0) before proceeding. Exit 1 halts the agent.
- **Single active operation.** Only one `8090-operation-state.json` may exist at a time. Its presence signals an in-progress or interrupted operation.
- **Atomic state persistence.** State writes use tmp-file-then-replace to prevent partial writes on crash.
- **Empty content rejection.** `ArtifactWriter.save()` raises `ValueError` on empty or whitespace-only markdown for all artifact types.

### Integration Contracts

- **REST API only.** All 8090 reads and writes use `SoftwareFactoryClient` via stdlib `urllib`. No MCP tools, no browser automation.
- **Cognito JWT auth.** All endpoints require `Authorization: Bearer {token}` with a 300-second expiry buffer.
- **Git CLI dependency.** Push operations require `git` for three-layer diff and root branch detection. Pull operations do not require Git.

## Architecture Decision Records

### ADR-001: Shared Operation State Machine Across Push and Pull

**Context:** Push and pull are structurally different operations (read-write vs. read-only) but both need durable progress tracking, resume capability, and audit records. Separate tracking mechanisms would duplicate persistence logic and create inconsistent audit formats.

**Decision:** A single `OperationStateTracker` class with operation-type-specific enum validation (`PushState`, `PullState`) serves both flows. The state file location, atomic write mechanism, and audit record format are shared; only the valid state sequences differ.

**Consequences:** Resume detection is a single file-existence check regardless of operation type. Adding a new operation type requires only a new state enum. Trade-off: the tracker validates enum membership but does not yet enforce sequential ordering within an enum.
