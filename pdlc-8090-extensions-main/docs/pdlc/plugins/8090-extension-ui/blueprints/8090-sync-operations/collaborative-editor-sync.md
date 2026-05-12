# Collaborative Editor Sync — Feature Blueprint

## Feature Summary

Collaborative Editor Sync bridges the gap between REST API writes and the 8090
TipTap collaborative editor by pushing content into the Yjs CRDT layer over
WebSocket. This blueprint describes the two-module architecture: a protocol
implementation (`yjs_sync.py`) that handles the WebSocket CRDT mechanics, and a
facade (`collab_sync.py`) that provides a clean synchronous API for the rest of
the codebase.

## Component Blueprint Composition

### @Yjs Sync Client (`lib/yjs_sync.py`)

Low-level async WebSocket client implementing the Yjs binary sync protocol
against 8090's collaboration server. Handles the three-phase sync-delete-insert
cycle: exchange state vectors with the server, delete all existing content from
the CRDT document, then insert new content. Uses `pycrdt` for CRDT manipulation
and `websockets` for the transport layer. Both are optional dependencies —
their absence triggers graceful degradation. (FR-1, FR-2, FR-4, FR-5, FR-7)

### @ProseMirror-to-Yjs Converter (`lib/yjs_sync.py::prosemirror_to_yjs`)

Transforms ProseMirror JSON document trees into `pycrdt` XmlFragment children.
Maps block nodes to XmlElement, text nodes to XmlText with format marks, and
void nodes to attribute-only elements. The fragment key `"default"` matches
TipTap's convention for the root document fragment. (FR-3)

### @Collab Sync Facade (`lib/collab_sync.py`)

Thin orchestration layer that wraps `yjs_sync.push_content_sync()` in a typed
`SyncResult` dataclass with wall-clock timing and structured logging. Imports
from `yjs_sync` are deferred to function body to avoid import-time failures
when optional deps are missing. All exceptions are caught — the facade never
raises. This is intentional: the collab sync is a non-critical path since the
REST write has already persisted content. (FR-6)

### @Yjs Node Bridge (`scripts/yjs-sync.mjs`)

Legacy Node.js WebSocket bridge that predates the pure-Python implementation.
Retained as a fallback path but no longer the primary sync mechanism. Requires
`scripts/setup-yjs.sh` to install Node.js dependencies. (FR-5)

## Solution Design

### Data Model

#### SyncResult (Facade Output)

```python
@dataclass
class SyncResult:
    success: bool
    detail: str = ""
    duration_seconds: float = 0.0
```

#### Push Result (Protocol Output)

```python
{
    "success": bool,
    "detail": str,
    "nodes": int,            # on success
    "delete_bytes": int,     # on success
    "insert_bytes": int,     # on success
}
```

#### Key Constants

```python
WS_BASE = "wss://api.factory.8090.dev/ws"
SUBPROTOCOL = "sofa-ws-protocol"
MSG_SYNC = 0           # Yjs message type
SYNC_STEP1 = 0         # State vector exchange
SYNC_STEP2 = 1         # Diff response
SYNC_UPDATE = 2        # Incremental update
TOKEN_MIN_REMAINING_SECONDS = 30
RETRY_DELAY_SECONDS = 2
```

### Architecture

```mermaid
sequenceDiagram
    participant Caller as ArtifactWriter / Caller
    participant Facade as collab_sync.py
    participant YJS as yjs_sync.py
    participant WS as 8090 WS Server

    Caller->>Facade: sync_to_editor(project_id, doc_id, pm_json, token)
    Facade->>Facade: _check_deps() → pycrdt + websockets available?
    alt deps missing
        Facade-->>Caller: SyncResult(success=False, detail="skipping")
    else deps available
        Facade->>YJS: push_content_sync(...)
        YJS->>YJS: _check_token_expiry(token) → ≥30s remaining?
        YJS->>WS: WebSocket connect (Cognito JWT in sub-protocol)
        WS-->>YJS: Connection established

        Note over YJS,WS: Phase 1 — Sync
        YJS->>WS: SYNC_STEP1 (local state vector)
        WS-->>YJS: SYNC_STEP1 (server state vector)
        YJS->>WS: SYNC_STEP2 (diff for server)
        WS-->>YJS: SYNC_STEP2 (diff for client)

        Note over YJS,WS: Phase 2 — Delete
        YJS->>YJS: Clear XmlFragment["default"]
        YJS->>WS: SYNC_UPDATE (delete diff)
        WS-->>YJS: Echo

        Note over YJS,WS: Phase 3 — Insert
        YJS->>YJS: prosemirror_to_yjs(pm_doc)
        YJS->>WS: SYNC_UPDATE (insert diff)
        WS-->>YJS: Echo
        YJS->>YJS: Sleep 1s (settle)

        YJS-->>Facade: {"success": true, "nodes": N, ...}
        Facade-->>Caller: SyncResult(success=True, duration_seconds=X)
    end
```

### Module Relationship

```mermaid
graph TD
    CALLER["Callers<br/>(artifact_writer, etc.)"] --> FACADE["collab_sync.py<br/>sync_to_editor()"]
    FACADE -->|lazy import| CHECK["yjs_sync._check_deps()"]
    FACADE -->|lazy import| PUSH["yjs_sync.push_content_sync()"]
    PUSH --> ASYNC["yjs_sync.push_to_yjs()<br/>(async)"]
    ASYNC --> PROTO["_sync_delete_insert()<br/>3-phase Yjs protocol"]
    ASYNC --> CONV["prosemirror_to_yjs()<br/>PM JSON → pycrdt XML"]
    PUSH -->|retry| PUSH

    style FACADE fill:#2d6a4f,color:#fff
    style ASYNC fill:#1b4332,color:#fff
```

The separation follows a ports-and-adapters pattern: `collab_sync` is the port
(stable interface), `yjs_sync` is the adapter (protocol-specific, can change
independently). Callers never import `yjs_sync` directly.

## System Contracts

### Key Contracts

| Contract | Description | Enforced By | Req |
|----------|-------------|-------------|-----|
| Separate delete and insert | Delete and insert must be sent as two distinct SYNC_UPDATE messages | `_sync_delete_insert()` | FR-1 |
| Non-fatal failure | Sync failure never aborts the calling operation — REST write already persisted | `collab_sync.sync_to_editor()` catches all exceptions | FR-6 |
| Optional deps | `pycrdt` and `websockets` are optional; their absence degrades gracefully | `_check_deps()` import guard | FR-5 |
| Token freshness | JWT must have ≥30s remaining before WebSocket connect | `_check_token_expiry()` | FR-2 |

### Integration Contracts

| Surface | Contract | Detail |
|---------|----------|--------|
| 8090 WS Server | WebSocket URL | `wss://api.factory.8090.dev/ws/project/{id}/{doc_type_path}/{doc_id}?organization_id={org_id}` |
| 8090 WS Server | Auth sub-protocol | `sofa-ws-protocol, base64.websocket.bearer.<base64(token)>` |
| 8090 WS Server | Doc type paths | `foundry_document` for blueprints, `requirements_document` for requirements |
| pycrdt | CRDT library | `Doc`, `XmlFragment`, `XmlElement`, `XmlText` for Yjs document manipulation |
| websockets | Transport | Async WebSocket client for the Yjs binary protocol |

## Architecture Decision Records

### ADR-001: Pure-Python Yjs Over Node.js Sidecar

**Context:** The initial implementation used a Node.js script (`yjs-sync.mjs`)
as a sidecar process, requiring Node.js dependencies and cross-process IPC.
This added deployment complexity and failure modes.

**Decision:** Rewrite the Yjs sync client in pure Python using `pycrdt` (a
Python binding for the Yjs CRDT library) and `websockets`. The Node.js bridge
is retained as a legacy fallback but is no longer the primary path.

**Consequences:** Single-language stack, no Node.js dependency for the primary
path. Trade-off: `pycrdt` and `websockets` are optional pip dependencies that
may not be available in all environments — hence the graceful degradation.

### ADR-002: Three-Phase Sync-Delete-Insert Protocol

**Context:** Attempting to combine delete and insert into a single Yjs sync
update message causes the 8090 server to silently drop the update.

**Decision:** The sync protocol is split into three explicit phases: (1) sync
state vectors, (2) delete all existing content, (3) insert new content. Each
phase sends its own SYNC_UPDATE message and waits for server echo.

**Consequences:** Three round-trips instead of one, adding ~3-5 seconds of
latency. This is acceptable because the operation is non-blocking (REST write
already completed) and runs after the user-visible operation has finished.
