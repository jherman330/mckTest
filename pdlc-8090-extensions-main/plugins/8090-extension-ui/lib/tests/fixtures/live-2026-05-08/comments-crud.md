# Comments — full CRUD verified by direct API probes against
# /v2/project/{pid}/{module}/{document_id}/comments/...
# where {module} ∈ {requirements, blueprints} (ALSO observed in URL: /work-orders/...)

# Captured by:
# - UI: posting a new comment from the Refinery comments panel
# - Direct probes: reply, resolve/unresolve, flag/unflag, delete

# ----------------------------------------------------------------
# CREATE THREAD
# ----------------------------------------------------------------
POST /v2/project/{pid}/{module}/{doc_id}/comments/threads
Body:
{
  "thread_id": "<client-generated uuid>",   // REQUIRED — client UUID, must be unique
  "first_message_content": "<string>",      // REQUIRED
  "is_flagged": false,                       // REQUIRED (defaults false in UI)
  "mention_data": null                       // null | {...} (mention shape TBD)
}
Response 201:
{
  "id": "<thread uuid = thread_id>",
  "blueprint_id": null,                      // populated when module=blueprints
  "requirements_document_id": "<doc_id>",   // populated when module=requirements
  "created_by_attribution_id": "<uuid>",
  "created_by_name": "Iz Evans",
  "created_by_type": "user" | "agent",
  "created_at": "<iso8601>",
  "updated_at": "<iso8601>",
  "is_resolved": false,
  "resolved_by_attribution_id": null,
  "resolved_by_name": null,
  "resolved_at": null,
  "is_flagged": false,
  "flagged_category": null,
  "flagged_by_attribution_id": null,
  "flagged_at": null,
  "messages": [
    {
      "id": "<msg uuid>",
      "thread_id": "<thread uuid>",
      "created_by_attribution_id": "<uuid>",
      "created_by_name": "Iz Evans",
      "created_by_type": "user" | "agent",
      "content": "<string>",
      "edited_at": null | "<iso8601>",
      "created_at": "<iso8601>",
      "updated_at": "<iso8601>"
    }
  ]
}

# ----------------------------------------------------------------
# REPLY (add message to thread)
# ----------------------------------------------------------------
POST /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/messages
Body: {"content": "<string>"}
Response 201: single message object (NOT wrapped in thread)

# Note: the server returns 201 not 200. Plugin should accept both.

# ----------------------------------------------------------------
# RESOLVE / UNRESOLVE  (verb: PATCH, not POST)
# ----------------------------------------------------------------
PATCH /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/resolve
PATCH /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/unresolve
Body: {} (no body required)
Response 200: full updated thread object

# ----------------------------------------------------------------
# FLAG / UNFLAG  (verb: PATCH)
# ----------------------------------------------------------------
PATCH /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/flag
PATCH /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/unflag
Body for flag: {} (server-determined category? My probe with {category:"bogus"} did not
                  populate flagged_category — likely the field is set by another mechanism,
                  perhaps an agent-only API or a separate endpoint. UI walkthrough did NOT
                  exercise flag-by-user; flagged threads in this project were created by
                  foundry_agent. NEEDS FURTHER INVESTIGATION.)
Body for unflag: {}
Response 200: full updated thread object

# ----------------------------------------------------------------
# EDIT MESSAGE — NOT IMPLEMENTED ON SERVER
# ----------------------------------------------------------------
PATCH /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/messages/{mid}
=> 404 Not Found
# IMPLICATION: plugin's edit_comment_message helper would call a non-existent endpoint.
# Server has no route for this. Either:
#   (a) edits aren't supported (UI doesn't allow them?), OR
#   (b) different verb/path. Walkthrough didn't see an "edit" UI affordance.
# RECOMMENDATION: remove edit-message capability from plugin.

# ----------------------------------------------------------------
# DELETE MESSAGE — NOT IMPLEMENTED ON SERVER
# ----------------------------------------------------------------
DELETE /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}/messages/{mid}
=> 404 Not Found
# Same as above. Probably not supported.

# ----------------------------------------------------------------
# DELETE THREAD
# ----------------------------------------------------------------
DELETE /v2/project/{pid}/{module}/{doc_id}/comments/threads/{tid}
Response: 204 No Content

# ----------------------------------------------------------------
# LIST THREADS
# ----------------------------------------------------------------
GET /v2/project/{pid}/{module}/{doc_id}/comments/threads?is_resolved=<bool>
Response: {"threads": [<thread object>, ...]}
# UI default: is_resolved=false (only open threads)

# ----------------------------------------------------------------
# FLAGGED COMMENTS (project-wide)
# ----------------------------------------------------------------
GET /v2/project/{pid}/flagged-comments
Response: {"items": [
  {"id":"...", "module":"foundry"|"refinery"|..., "preview":"...",
   "entity_title":"...", "actor_name":"...", "created_at":"...", "path":"..."}
]}
# Note: response uses old module names "foundry"/"refinery" in the `module` field
# even though URLs use "blueprints"/"requirements". DO NOT confuse these.
