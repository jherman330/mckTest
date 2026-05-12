# 8090 Push Operation Guardrails

**Created**: 2026-03-06
**Source**: WO-4 session retrospective -- errors and assumptions made during blueprint push

---

## Pre-Flight Checklist

Before any push operation to 8090 Software Factory:

1. **Read the API contract** -- check `references/20260306-api-contract-8090-write.md`
   before assuming what's possible. Use the REST client (`lib/api_client_8090.py` /
   `SoftwareFactoryClient`) for all 8090 reads and writes.
2. **Read existing reference docs** in the skill's `references/` directory.
   Previous sessions may have already solved the problem.
3. **Pick the right REST operation** from the contract and client methods — work
   order updates, blueprint/requirement saves, and feature creation each use
   distinct endpoints.
4. **Extract auth token** via function call, never CLI argument.

## Work order integrity (v0.29.0+)

- **Dependency chains**: Do not break dependency chains. If a work order has **Blocked by** / **Blocking** relationships (or equivalent API fields), preserve them during updates unless the user explicitly asked to change dependencies and you are using a documented write path.
- **PR links**: Do not overwrite pull-request links on work orders unless the user explicitly instructed that change and you have confirmed how the API represents the Development / PR section.

## Auth Token Handling

- Extract Cognito JWT from browser localStorage via Playwright `page.evaluate()`
- Pass token as a **function parameter** -- never as a CLI argument (visible in `ps`)
- Token expires in ~1 hour (check `exp` claim in JWT for long-running batch operations)
- Use `SoftwareFactoryClient.from_provider(provider, project_id)` from `lib/api_client_8090.py` for credential resolution via `pass`

## ProseMirror Serialization Rules

As of API v0.31.0, both Foundry (Blueprints) and Refinery (Requirements) use the
**same** serialization format for writes:

| Module | Field name | Format | Type in JSON body |
|--------|-----------|--------|-------------------|
| Foundry (Blueprints) | `content_prosemirror` | JSON string (double-serialized) | `str` (via `json.dumps(dict)`) |
| Refinery (Requirements) | `content_prosemirror` | JSON string (double-serialized) | `str` (via `json.dumps(dict)`) |

> **Obsolete**: Prior to v0.31.0, blueprints used `doc_prosemirror` as a JSON
> object (dict). That field name and format are no longer accepted by the save
> endpoint.

- Both fields are **required**. Omitting ProseMirror returns 422.
- Use `lib/prosemirror.py` for markdown-to-ProseMirror conversion.
- **Never hand-construct ProseMirror JSON** -- the structure is complex and error-prone.

## Requirements Version Concurrency

Requirements use optimistic concurrency via `version_id`:

1. `GET /v2/project/{pid}/requirements/document?requirements_document_id={id}`
2. The response's **top-level `id` field** is the version_id (NOT a field called `version_id`)
3. Pass this as `version_id` in the save POST body
4. If another user edited since the GET, save fails with a conflict error

`lib/api_client_8090.py` handles this mapping automatically via `get_requirement()` +
`save_requirement()`.

## Common Mistakes (from WO-4 session)

| Mistake | Consequence | Prevention |
|---------|-------------|------------|
| Skipping the API contract and assuming the client hides write paths | "No API exists" false conclusion; fell back to manual paste | Check API contract doc first |
| Using `update_work_order(...)` with only `blueprint_id` to edit blueprint content | Only links the blueprint, doesn't change content | Use blueprint PATCH / client save methods for content edits |
| Sending ProseMirror as JSON object (for either module) | 422 error | Double-serialize: `json.dumps(prosemirror_dict)` for both requirements and blueprints |
| Using GET response `version_id` field for requirement save | 422 or wrong version | Use GET response top-level `id` field |
| Passing auth token as CLI argument | Visible in `ps` output to all users | Pass as function parameter |
| Not reading existing `references/` docs | Wasted effort re-discovering documented APIs | Always read references/ dir before starting |
| Building ProseMirror converter from scratch | Duplicated effort, incomplete edge case handling | Use `lib/prosemirror.py` |
| Content saved to DB but not visible in editor | REST API updates the document store, but the TipTap editor reads from a separate Yjs CRDT collaborative layer | `lib/collab_sync.py` syncs to the editor via WebSocket after REST save. If sync fails, content is still in the DB and visible via REST reads and export. |

## Comment operation guardrails

- **Resolve is non-reversible**: Once a comment thread is resolved, there is no API to unresolve it. Confirm with the user before resolving threads.
- **Flag/unflag IS reversible**: Flagging and unflagging can be toggled freely.
- **Work order comments require ProseMirror**: Both `content` and `content_prosemirror` must be sent. The client handles this automatically — never hand-construct the ProseMirror body.
- **Thread-based vs flat**: Blueprint/requirement comments are threaded (reply to thread). Work order comments are flat (no threading). Do not attempt to reply to a WO comment — create a new comment instead.
- **Bulk operations**: When resolving or flagging multiple threads, confirm the count with the user first (blast-radius gate).

## Verified Endpoints (updated 2026-04-23)

| Module | Endpoint | Method | Status |
|--------|----------|--------|--------|
| Blueprints (read) | `/v2/project/{pid}/blueprints/document/{bid}` | GET | Verified 200 OK |
| Blueprints (write) | `/v2/project/{pid}/blueprints/document/save` | POST | Verified 200 OK |
| Requirements | `/v2/project/{pid}/requirements/document/save` | POST | Verified 200 OK |
| Features | `/v2/project/{pid}/requirements/feature-node/create` | POST | Verified 200 OK |
| Work Orders | REST `update_work_order()` | (client method) | Verified 200 OK |

> **Note**: `PATCH /v2/project/{pid}/blueprints/document/{bid}` is **read-only**
> (returns 405 Method Not Allowed) as of API v0.31.0. Use the POST save endpoint.

See `references/8090-write-operations.md` for full endpoint documentation including
request/response schemas.
