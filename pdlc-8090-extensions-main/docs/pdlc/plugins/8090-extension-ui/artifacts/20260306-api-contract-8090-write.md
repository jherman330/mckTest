20260306-api-contract-8090-write.md# 8090 Software Factory — Write API Contract

**Created**: 2026-03-06
**Status**: Verified via Playwright network capture (updated 2026-03-24: comment endpoints, WO detail/description added)
**API Base URL**: `https://api.factory.8090.dev`
**Auth**: Cognito JWT — `Authorization: Bearer {accessToken}` (from localStorage `CognitoIdentityServiceProvider.{clientId}.{userId}.accessToken`)

---

## 1. Foundry — Blueprint Mutation

### Update Blueprint Content

**Endpoint**: `PATCH /foundry/projects/{project_id}/blueprintsv2/{blueprint_id}?reason={reason}`

**Auth**: `Authorization: Bearer {accessToken}`
**Content-Type**: `application/json`

**Query Parameters**:

| Param | Values | Notes |
|-------|--------|-------|
| `reason` | `debounce`, `blur` | `debounce` = auto-save during editing; `blur` = save on focus loss / accept |

**Request Body**:
```json
{
  "markdown_text": "Full markdown content of the blueprint",
  "doc_prosemirror": {
    "type": "doc",
    "content": [
      {
        "type": "paragraph",
        "content": [
          {"type": "text", "text": "Paragraph text here"}
        ]
      }
    ]
  }
}
```

**Response**: `200 OK`

**Notes**:
- Full document replace (not delta/patch).
- Both `markdown_text` and `doc_prosemirror` are sent. The ProseMirror JSON is the structured representation used by the TipTap/ProseMirror editor.
- The `reason` query param is for analytics/audit; functionally both values trigger the same save.
- No version/ETag for optimistic concurrency on blueprints (unlike requirements).
- The Foundry Agent Chat Panel triggers this same PATCH via the AI agent's tool call during the accept flow.

### Read Blueprint

**Endpoint**: `GET /foundry/projects/{project_id}/blueprintsv2/{blueprint_id}`

### List Blueprint Navigation Tree

**Endpoint**: `GET /foundry/projects/{project_id}/blueprintsv2/navigator-blueprints`

### Agent Chat (Foundry Agent)

**Endpoint**: `POST /v2/project/{project_id}/agents/foundry-agent/chat`

**Notes**: Multi-turn conversation with the Foundry AI agent. The agent internally calls the PATCH endpoint to apply edits. Accept/Reject is tracked via `POST /v2/project/{project_id}/agents/edit-suggestions/events` (returns 204 No Content).

---

## 2. Refinery — Requirements Mutation

### Save Requirement Document

**Endpoint**: `POST /v2/project/{project_id}/requirements/document/save`

**Auth**: `Authorization: Bearer {accessToken}`
**Content-Type**: `application/json`

**Request Body**:
```json
{
  "version_id": "b3377340-ee08-4f05-8e70-99ea1f88bfcc",
  "requirements_document_id": "d2eb273c-d05c-4f42-9e84-97b89bb24518",
  "content_markdown": "## **The Problem**\n\nFull markdown content...",
  "content_prosemirror": "{\"type\":\"doc\",\"content\":[{\"type\":\"paragraph\",\"content\":[{\"type\":\"text\",\"text\":\"...\"}]}]}"
}
```

**Response**: `200 OK`

**Notes**:
- Full document replace (not delta/patch).
- **`content_prosemirror` IS required** (not optional). Must be a **JSON-encoded string** (double-serialized — `json.dumps(prosemirror_dict)`), NOT a raw JSON object. The API returns 422 if this field is missing or sent as an object.
- **`requirements_document_id`** must be included in the POST body (in addition to the version_id).
- **`version_id`** is obtained from the `id` field (NOT `version_id`) of the GET response at `GET /v2/project/{project_id}/requirements/document?requirements_document_id={id}`. The response object's top-level `id` is what you pass as `version_id` in the save request.
- If the version_id is stale (another user edited since), the save likely fails with a conflict error.

> **Correction log (2026-03-06)**: Original contract stated requirements use `content_markdown` only. Integration testing revealed three corrections: (1) `content_prosemirror` is required, (2) it must be a JSON string not an object, (3) `version_id` maps to the GET response's `id` field.

### Read Requirement Document

**Endpoint**: `GET /v2/project/{project_id}/requirements/document?requirements_document_id={id}`

### List Requirements Tree

**Endpoint**: `GET /v2/project/{project_id}/requirements/document/tree`

### Get Versions

**Endpoint**: `GET /requirements/versions?project_id={project_id}`

---

## 3. Planner — Work Order Mutation

### Create Work Order

**Endpoint**: `POST /planner/{project_id}/work-orders/`

**Auth**: `Authorization: Bearer {accessToken}`
**Content-Type**: `application/json`

**Request Body**:
```json
{
  "title": "Work order title",
  "description": "Plain text description",
  "description_prosemirror": {
    "type": "doc",
    "content": [
      {
        "type": "paragraph",
        "content": [{"type": "text", "text": "Description text"}]
      }
    ]
  },
  "project_id": "80e8d2b8-d139-437a-95c2-d5bb54c5a914",
  "status": "backlog",
  "implementation_plan": {
    "files": []
  }
}
```

**Response**: `200 OK` (returns created work order with `id` field)

### Update Work Order

**Endpoint**: `PUT /planner/{project_id}/work-orders/{work_order_id}`

**Auth**: `Authorization: Bearer {accessToken}`
**Content-Type**: `application/json`

**Request Body** (partial update — only include fields being changed):
```json
{
  "description": "Updated description text",
  "description_prosemirror": {
    "type": "doc",
    "content": [
      {
        "type": "paragraph",
        "content": [{"type": "text", "text": "Updated description"}]
      }
    ]
  }
}
```

**Response**: `200 OK`

**Notes**:
- The UI sends both `description` (plain text) and `description_prosemirror` (structured).
- Supports partial update — only changed fields need to be in the body.
- The REST `update_work_order()` client likely calls this same endpoint (or a similar internal one). Both use `project_id` and `work_order_id` as path parameters.

### Work Order Detail (v0.29.0)

**Endpoint**: `GET /v2/project/{project_id}/work-orders/{work_order_id}/detail`

The detail view (discovered 2026-03-24) returns the full work order including:
- **Parent** field — `parent_id` in response
- **Child Work Orders** section — children listed with "Link Existing" and "Create"
- **Dependencies** section — "Blocked by" and "Blocking" relationships
- **Development** section — PR links (requires connected GitHub repo)

**Dependency link/unlink API**: NOT YET CAPTURED. Manual browser DevTools inspection required.

**PR link API**: BLOCKED. Requires a GitHub repository connected to the 8090 project.

### Work Order Description Update

**Endpoint**: `PATCH /v2/project/{project_id}/work-orders/{work_order_id}/description`

Separate endpoint for updating just the description (v0.29.0+).

### UI API Details (captured)

| Aspect | UI API (captured) |
|--------|-------------------|
| Base URL | `api.factory.8090.dev/planner/{pid}/work-orders/{woid}` |
| Method | `PUT` |
| Auth | Cognito accessToken |
| Fields | title, description, description_prosemirror, status, implementation_plan, assignee, phase, blueprint |
| Prosemirror | Sent alongside plain text |

**Conclusion**: The REST API works. Continue using the REST client for work orders — it handles token management and aligns with this endpoint.

---

## 3a. Work Order Context Links (v0.31.0)

As of v0.31.0, work order context links (blueprints, features, artifacts) have migrated from the scalar `blueprint_id` field to a multi-link context system.

### Detail Endpoint Response Shape

`GET /v2/project/{project_id}/work-orders/{work_order_id}/detail`

New fields (in addition to those documented above):

| Field | Type | Description |
|-------|------|-------------|
| `linked_contexts` | array | Multi-link context array (replaces `blueprint_id`) |
| `relationships` | object | `{parent, children, blocked_by, blocking}` |
| `linked_pull_requests` | array | Linked GitHub PRs |
| `latest_description_version_id` | string | Version tracking |
| `latest_description_version_number` | int | Version tracking |

Context object shape:
```json
{
  "context_type": "blueprint",
  "context_entity_id": "uuid",
  "context_entity_title": "Display Name",
  "artifact_type": null,
  "file_type": null
}
```

`context_type` values: `"blueprint"`, `"feature"`, `"artifact"`.

### Grouped List Response Shape Changes

`GET /v2/project/{project_id}/work-orders/list/grouped`

| Field | Type | Notes |
|-------|------|-------|
| `contexts` | array | Same shape as `linked_contexts` (different name) |
| `blocked_by_ids` | array | UUID strings of blocking WOs |
| `parent_id` | string/null | Parent WO UUID |
| `is_deleted` | bool | Soft-delete flag |
| `phase_start_date` | string | ISO date from phase config |
| `phase_end_date` | string | ISO date from phase config |

### Deprecated Fields

| Endpoint | Field | Status | Replacement |
|----------|-------|--------|-------------|
| Planner GET | `blueprint_id` | Returns `null` | Detail: `linked_contexts` |
| Planner GET | `blueprint` | Returns `null` | Detail: `linked_contexts` |
| Grouped List | `blueprint_id` | Removed | `contexts` array |

### Context Link Write API

**Not yet captured.** The `update_work_order(blueprint_id=...)` PUT path may still create a context link for backward compatibility. The UI may use a separate endpoint for context management. Playwright capture required to confirm.

---

## 4. Common Endpoints

### Initialize User

**Endpoint**: `POST /common/initialize-user`
**Notes**: Called on every page load. Establishes the user session.

### List Projects

**Endpoint**: `GET /common/projects`

### Agent Alerts

**Endpoint**: `POST /{module}/agent/alerts`
**Notes**: Called for each module (foundry, requirements). Returns pending alerts/notifications.

### Edit Suggestion Events

**Endpoint**: `POST /v2/project/{project_id}/agents/edit-suggestions/events`
**Response**: `204 No Content`
**Notes**: Records accept/reject events for tracked changes. Called when user clicks Accept/Reject on an agent-suggested edit.

### Conversations

**Endpoint**: `GET /common/conversations/?project_id={pid}&page=1&page_size=1&agent_id={agent_id}`
**Endpoint**: `GET /v2/project/{pid}/conversations/{conversation_id}`

---

## 5. Auth Mechanism

| Aspect | Detail |
|--------|--------|
| Provider | AWS Cognito (us-west-2) |
| Client ID | `3fukmv0l6hb1bqm2rekvekmkn6` |
| Token storage | localStorage (`CognitoIdentityServiceProvider.{clientId}.{userId}.{tokenType}`) |
| Token types | `accessToken` (used in Authorization header), `idToken`, `refreshToken` |
| Token format | JWT (RS256) |
| Expiry | `exp` claim in JWT (typically 1 hour) |
| Refresh | Cognito SDK handles automatic refresh via `refreshToken` |
| Header | `Authorization: Bearer {accessToken}` |

---

## 6. Feasibility Assessment

### Can we replace Playwright with direct API calls for push operations?

**YES — for all three modules, with a caveat for Refinery and Foundry.**

> **Collaborative Layer Caveat (2026-03-18)**: The REST API writes to the
> document store but NOT to the TipTap collaborative editing layer (Yjs CRDT).
> The editor UI reads from the Yjs layer. A REST-only save will persist content
> for REST reads and export, but the editor may show stale/placeholder content
> until the Yjs layer is synced. The `lib/collab_sync.py` module handles this
> by connecting to `wss://api.factory.8090.dev/ws` as a Yjs client after each
> REST save. See `docs/20260318-yjs-websocket-discovery.md` for the full
> protocol details.

| Module | Feasibility | Complexity | Recommendation |
|--------|-------------|------------|----------------|
| **Foundry (Blueprints)** | HIGH | MEDIUM — requires constructing ProseMirror JSON alongside markdown | Direct PATCH is viable. Need to build `markdown_text` + `doc_prosemirror` body. A markdown-to-ProseMirror converter would be needed, OR send only `markdown_text` and test if the backend accepts it without `doc_prosemirror`. |
| **Refinery (Requirements)** | HIGH | MEDIUM — requires ProseMirror JSON (as string) + version_id from GET | Direct POST is viable. Need `content_markdown` + `content_prosemirror` (JSON string) + `version_id` (from GET `id` field) + `requirements_document_id`. |
| **Planner (Work Orders)** | HIGH (already solved) | NONE — REST `update_work_order()` already works | Continue using REST. No change needed. |

### Key Advantages of Direct API

1. **Eliminates Playwright entirely for push** — no browser automation, no selector fragility, no UI state management
2. **Token cost reduction** — no snapshot/click/type/verify loops (estimated 5-10x fewer tokens per push operation)
3. **Speed** — direct HTTP calls vs. multi-step browser automation
4. **Reliability** — no UI selector breakage from 8090 platform updates

### Key Risks of Direct API

1. **Undocumented API** — endpoints may change without notice
2. **ProseMirror JSON construction** — Foundry and Planner require structured editor format alongside plain text. Need to either:
   - Build a markdown-to-ProseMirror converter (complexity)
   - Test if the backend accepts markdown-only without ProseMirror (unknown)
   - Use a simple paragraph-per-line ProseMirror structure (sufficient for most edits)
3. **Cognito token management** — need to obtain and refresh tokens. The REST client handles token management; ad-hoc direct calls still expose token lifecycle if not routed through the client.
4. **Version concurrency (Refinery)** — must fetch current `version_id` before saving. If someone else edits concurrently, save will fail.

### Recommended Approach

**Hybrid strategy (updated from D-03 in solution design)**:
- **Requirements (Refinery)**: Direct POST to `/v2/project/{pid}/requirements/document/save` — simplest, markdown-only, high value
- **Blueprints (Foundry)**: Direct PATCH to `/foundry/projects/{pid}/blueprintsv2/{bid}` — test if `markdown_text` alone works without `doc_prosemirror`; if not, build minimal ProseMirror structure
- **Work Orders (Planner)**: Continue using REST `update_work_order()` — already works, same endpoint as the UI

**Auth strategy**: Reuse the Cognito tokens from the browser session. When Playwright is used for auth, extract the `accessToken` from localStorage and use it for subsequent direct API calls. This avoids needing a separate auth flow.

---

## 7. Verified Integration Results (2026-03-06)

All three push paths have been integration-tested successfully:

| Test | Result | Notes |
|------|--------|-------|
| Blueprint PATCH with markdown + ProseMirror | **200 OK** | Both fields required. ProseMirror sent as JSON object (not string). |
| Blueprint PATCH markdown-only (no ProseMirror) | **Not tested** | Unknown if backend accepts without `doc_prosemirror`. |
| Requirements POST with all 4 fields | **200 OK** | `content_prosemirror` must be a JSON-encoded **string**. `version_id` = GET response `id` field. |
| Requirements POST without ProseMirror | **422** | `content_prosemirror` is required. |
| Requirements POST with ProseMirror as object | **422** | Must be a string, not a JSON object. |
| Work Orders via REST `update_work_order()` | **200 OK** | Unchanged — REST API works. |

**Artifacts pushed during integration test** (8 total):
- 4 blueprints: Progressive Context Disclosure, AGENTS.md Core System, Platform Integration, 8090 SF Integration (v2)
- 4 requirements: Progressive Context Disclosure, AGENTS.md Core System, Platform Integration, 8090 SF Integration (v2)

## 8. Create Feature Endpoint (Discovered 2026-03-06)

### Create Feature Requirement Node

**Endpoint**: `POST /v2/project/{project_id}/requirements/feature-node/create`

**Auth**: `Authorization: Bearer {accessToken}`
**Content-Type**: `application/json`

**Request Body**:
```json
{
  "title": "Feature Name",
  "parent_id": null
}
```

**Response**: `200 OK`
```json
{
  "id": "tree-node-uuid",
  "requirements_document_id": "document-uuid",
  ...
}
```

**Notes**:
- Creates both a feature tree node AND a requirements document with scaffolded template content.
- The `requirements_document_id` from the response is what you use for subsequent `POST /save` calls.
- **8090 also auto-creates a matching Foundry blueprint** linked to the feature. The blueprint ID can be found via `GET /foundry/projects/{pid}/blueprintsv2/navigator-blueprints` or REST `list_blueprints()`.
- `parent_id: null` creates a top-level feature. Set to another feature's tree node ID to create a sub-feature.
- The UI triggers this from the "+" button next to "Feature Requirements" in the Refinery sidebar.

> **Discovery method**: Playwright fetch interceptor on the 8090 Refinery UI (2026-03-06).

## 10. Common — Artifact Upload (Discovered 2026-03-17)

### Upload Flow — Two-Step Presigned URL

Artifact upload uses a two-step presigned URL flow:

1. **Register metadata** → receive presigned S3 URL
2. **Upload file content** directly to S3 via presigned PUT

### Step 1: Register Artifact Metadata

**Endpoint**: `POST /common/artifacts?project_id={project_id}`

**Auth**: `Authorization: Bearer {accessToken}`
**Content-Type**: `application/json`

**Request Body**:
```json
{
  "name": "filename.txt",
  "artifact_type": "file",
  "file_type": "text/plain",
  "size": 1024,
  "parent_folder_id": null,
  "api_base_url": "https://api.factory.8090.dev"
}
```

**Response**: `200 OK`
```json
{
  "artifact": {
    "id": "uuid",
    "name": "filename.txt",
    "file_type": "text/plain",
    "artifact_type": "file",
    "s3_uri": "s3://sf-platform-prod-8090/common/artifacts/...",
    "size": 1024,
    "supported_by_agent": true
  },
  "presigned_url": "https://sf-platform-prod-8090.s3.amazonaws.com/..."
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Filename including extension |
| `artifact_type` | Yes | `"file"` for files, `"folder"` for folders |
| `file_type` | Yes | MIME type (e.g., `"text/plain"`, `"image/png"`) |
| `size` | Yes | File size in bytes |
| `parent_folder_id` | No | UUID of parent folder, or `null` for root |
| `api_base_url` | Yes | `"https://api.factory.8090.dev"` |

### Step 2: Upload to S3

**Endpoint**: `presigned_url` from Step 1 response
**Method**: `PUT`
**Content-Type**: Must match `file_type` from Step 1
**Body**: Raw file bytes
**Auth**: None (presigned URL contains its own auth)

**Response**: `200 OK` (empty body)

### Create Folder

Same endpoint as file upload with different body:

```json
{
  "name": "Folder Name",
  "artifact_type": "folder",
  "file_type": null,
  "size": 0,
  "parent_folder_id": null,
  "api_base_url": "https://api.factory.8090.dev"
}
```

### Implementation Notes

- Max file size: 50 MB
- Text files get `supported_by_agent: true` after async processing
- S3 bucket: `sf-platform-prod-8090` (us-west-2)
- No ProseMirror conversion needed (unlike blueprints/requirements)
- Client methods: `upload_artifact()`, `upload_text_artifact()`, `create_artifact_folder()`

> **Discovery method**: Playwright network interceptor on 8090 UI (2026-03-17).

---

## 9. Comments — Blueprint & Requirement (Thread-Based)

**Discovered**: 2026-03-24 via Playwright network capture

Foundry and Refinery share a thread-based comment system. The same API
structure serves both; the thread response includes `blueprint_id` and
`requirements_document_id` fields (one populated, the other `null`).

### List Threads (existing)

**Endpoint**: `GET /foundry/{document_id}/comments/threads`
**Response**: Array of thread objects with nested `messages` array.

### Create Thread

**Endpoint**: `POST /foundry/{document_id}/comments/threads`
**Request Body**:
```json
{
  "thread_id": "<client-generated UUID>",
  "first_message_content": "Comment text",
  "is_flagged": false,
  "flagged_category": null,
  "mention_data": null
}
```
**Response**: `201 Created` — full thread object with nested messages.

### Reply to Thread

**Endpoint**: `POST /foundry/{document_id}/comments/threads/{thread_id}/messages`
**Request Body**: `{ "content": "Reply text", "mention_data": null }`
**Response**: `201 Created` — message object.

### Edit Message

**Endpoint**: `PUT /foundry/{document_id}/comments/messages/{message_id}`
**Request Body**: `{ "content": "Updated text", "mention_data": null }`
**Response**: `200 OK` — updated message with `edited_at` set.

### Delete Message

**Endpoint**: `DELETE /foundry/{document_id}/comments/messages/{message_id}`
**Response**: `204 No Content`

### Resolve / Flag / Unflag Thread

**Resolve**: `PATCH /foundry/{document_id}/comments/threads/{thread_id}/resolve`
**Flag**: `PATCH /foundry/{document_id}/comments/threads/{thread_id}/flag`
**Unflag**: `PATCH /foundry/{document_id}/comments/threads/{thread_id}/unflag`
**Response**: `200 OK` — thread object with state toggled.

---

## 9a. Comments — Work Order (Activity-Based)

**Discovered**: 2026-03-24 via Playwright network capture

### List Activity

**Endpoint**: `GET /v2/project/{project_id}/work-orders/{work_order_id}/activity`
**Response**: `{ "items": [...] }` — mutations + comments interleaved.

### Create / Edit / Delete Comment

**Create**: `POST /v2/project/{project_id}/work-orders/{work_order_id}/comments`
**Edit**: `PUT .../comments/{comment_id}`
**Delete**: `DELETE .../comments/{comment_id}`

Create/edit body requires both `content` (plain text) and `content_prosemirror` (JSON object).

---

## 9b. Flagged Comments (Cross-Module)

**Endpoint**: `GET /v2/project/{project_id}/flagged-comments`
**Response**: `{ "items": [...] }` — flagged threads across all modules.

---

## 11. Remaining Investigation

1. **Token refresh** — current approach extracts accessToken from browser localStorage; need to handle expiry for long-running batch operations
2. **Blueprint markdown-only test** — verify if `doc_prosemirror` can be omitted from blueprint PATCH
3. **Delete/rename feature** — API endpoint unknown; may need Playwright capture

---

## 10. Collaborative Editor Layer (Yjs) — Discovered 2026-03-18

The 8090 Refinery and Foundry editors use TipTap with a Yjs CRDT collaborative
editing layer. The REST API writes to the **document store** (database), but
the TipTap editor reads from a **separate Yjs state** served via WebSocket.

### WebSocket Connection

| Property | Value |
|----------|-------|
| URL pattern | `wss://api.factory.8090.dev/ws/project/{project_id}/{doc_type_segment}/{document_id}?organization_id={org_id}` |
| Requirement segment | `requirements_document` |
| Blueprint segment | `foundry_document` |
| Sub-protocol header | `Sec-WebSocket-Protocol: sofa-ws-protocol, base64.websocket.bearer.{base64(cognito_jwt)}` |
| Server response protocol | `sofa-ws-protocol` |

### Yjs Document Schema

| Shared Type | Yjs Type | Purpose |
|-------------|----------|---------|
| `"default"` | `YXmlFragment` | TipTap document content (ProseMirror as Yjs XML) |
| `"metadata"` | `YMap` | Document metadata |

### Sync-Delete-Insert Algorithm

The server silently drops combined delete+insert updates. They must be sent
as **two separate sync update messages**:

1. **Sync**: Exchange state vectors (step 1/step 2) to get server's current state
2. **Delete**: Send an update that deletes all content from the `YXmlFragment`
3. **Insert**: Send an update that adds the new ProseMirror-as-Yjs-XML content
4. **Verify**: Both updates should be echoed back by the server

### Implementation

`lib/yjs_sync.py` provides the pure-Python implementation using `pycrdt` + `websockets`.
`lib/collab_sync.py` wraps it as a post-save step called automatically by `ArtifactWriter`.
