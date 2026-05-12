# Feature: Collaborative Editor Sync

## Summary

Push content into the 8090 Software Factory collaborative editor via the Yjs
CRDT protocol over WebSocket, ensuring that content written through the REST
API is also visible in the live TipTap editor without requiring a page refresh.

## Problem

The 8090 REST API persists content to the document store, but the TipTap
collaborative editor reads from a separate Yjs CRDT layer. After a REST write,
users see stale content in the editor until they refresh. The collaborative
editor sync bridges this gap by pushing the same content into the Yjs layer
immediately after a successful REST write.

## Functional Requirements

### FR-1: Yjs WebSocket CRDT Protocol

The sync client shall implement the Yjs binary sync protocol over WebSocket:

1. Connect to the 8090 collaboration server at `wss://api.factory.8090.dev/ws`
2. Exchange state vectors with the server (sync step 1 and step 2)
3. Delete existing content from the Yjs document's `default` XmlFragment
4. Insert new content as Yjs XML nodes
5. Send delete and insert as separate sync update messages — the server
   silently drops combined delete+insert updates

All messages use lib0 varuint-length-prefixed binary encoding.

### FR-2: Cognito JWT Authentication

The WebSocket handshake shall authenticate via a dual sub-protocol header:

```
Sec-WebSocket-Protocol: sofa-ws-protocol, base64.websocket.bearer.<base64(token)>
```

Before connecting, the client shall verify the JWT has at least 30 seconds of
remaining life. The organization ID is passed as a query parameter.

### FR-3: ProseMirror-to-Yjs Conversion

ProseMirror JSON documents shall be converted to pycrdt XmlFragment children:

- Block nodes → `XmlElement(node_type)` with attributes
- Text nodes → `XmlText` with format marks (`bold`, `italic`, `code`, `link`,
  `underline`, `strike`)
- Void nodes (`image`, `hardBreak`, `horizontalRule`) → `XmlElement` with
  attributes but no children
- Link marks serialized as JSON strings; boolean marks as flags
- The fragment key is always `"default"` (TipTap convention)

### FR-4: Retry and Timeout Logic

- The sync phase shall loop with 3-second per-message timeouts until synced or
  a global deadline is exceeded (default 15 seconds)
- Echo waits shall timeout after 5 seconds with up to 5 message reads
- On failure, the sync wrapper shall perform one automatic retry after a
  2-second delay
- A 1-second settle delay shall follow successful insert

### FR-5: Pure-Python Implementation

The sync client shall use `pycrdt` and `websockets` as optional dependencies:

- If either dependency is missing, the sync shall degrade gracefully, returning
  a structured failure result without raising
- No Node.js sidecar shall be required for the primary sync path
- A legacy Node.js bridge (`yjs-sync.mjs`) may exist as a fallback

### FR-6: Facade API

A facade module shall provide a clean synchronous entry point:

- Accept `project_id`, `doc_id`, `doc_type`, ProseMirror JSON, token, org_id,
  and timeout in milliseconds
- Return a typed `SyncResult` dataclass with `success`, `detail`, and
  `duration_seconds`
- Never raise exceptions — all errors return as `SyncResult(success=False)`
- Failure is explicitly non-fatal: the REST write has already persisted content

### FR-7: Async/Sync Bridge

When called from a synchronous context:

- If no event loop is running, use `asyncio.run()` directly
- If an event loop is already running (nested context), submit to a
  single-threaded `ThreadPoolExecutor` to avoid event loop conflicts

## Acceptance Criteria

- [x] WebSocket connects to 8090 collaboration server with Cognito JWT auth
- [x] State vector exchange completes before content modification
- [x] Delete and insert sent as separate sync update messages
- [x] ProseMirror JSON converted to Yjs XML nodes with all mark types
- [x] Missing pycrdt/websockets degrades gracefully without raising
- [x] Facade returns typed SyncResult, never raises exceptions
- [x] One automatic retry on failure with 2-second delay
- [x] Async/sync bridge handles nested event loop contexts
