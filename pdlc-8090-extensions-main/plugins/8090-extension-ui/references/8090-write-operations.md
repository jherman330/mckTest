# Write Operations

## Unified Write (preferred)

```python
import sys; sys.path.insert(0, "plugins/8090-extension-ui/lib")
from api_client_8090 import SoftwareFactoryClient
from artifact_writer import ArtifactWriter

client = SoftwareFactoryClient(token, project_id, org_id=org_id)
writer = ArtifactWriter(client)

result = writer.save("requirement", doc_id, updated_markdown)
result = writer.save("blueprint", blueprint_id, updated_markdown)
result = writer.save("work_order", wo_id, updated_description)
```

> **Two-Phase Write**: REST save persists to document store; Yjs WebSocket sync
> updates the TipTap editor. `ArtifactWriter.save()` handles both automatically.
> Raw `client.save_requirement()` / `client.save_blueprint()` won't be visible
> in the editor until page refresh. Always prefer ArtifactWriter.

## Requirements (legacy/API: Refinery) — Low-Level

Critical traps (cause 422):
1. `version_id` = GET response's **top-level `id` field** (naming mismatch)
2. `content_prosemirror` must be a JSON **string** (`json.dumps()`), not an object
3. All 4 fields required: `version_id`, `requirements_document_id`,
   `content_markdown`, `content_prosemirror`

| Error | Action |
|-------|--------|
| 409 Conflict | Re-fetch `version_id`, retry once |
| 422 | Check all 4 fields — likely missing or wrong prosemirror format |

## Blueprints (legacy/API: Foundry) — Low-Level

Critical traps (cause 422 / 405):
1. `version_id` = GET response's **top-level `id` field** (same naming mismatch as requirements)
2. `content_prosemirror` must be a JSON **string** (`json.dumps()`), not an object — same as requirements as of v0.31.0
3. All 4 fields required: `version_id`, `blueprint_document_id`, `content_markdown`, `content_prosemirror`

Endpoint: `POST /v2/project/{project_id}/blueprints/document/save`

Body:
```json
{
  "version_id": "<from GET .id>",
  "blueprint_document_id": "<document UUID, NOT the sidebar node ID>",
  "content_markdown": "<markdown>",
  "content_prosemirror": "<json.dumps(prosemirror_doc)>"
}
```

| Error | Action |
|-------|--------|
| 409 Conflict | Re-fetch `version_id`, retry once |
| 422 | Check all 4 fields — likely missing or wrong prosemirror format |
| 405 | You're hitting the old PATCH endpoint — switch to POST .../save |

> **Note**: The old `PATCH /v2/project/{pid}/blueprints/document/{bid}`
> endpoint has been read-only since v0.31.0. The `patch_blueprint()`
> deprecation shim was removed in v0.35.3 alignment — call
> `client.save_blueprint(...)` directly.

## Work Orders — REST

- **Edit a single field** (existing): use one of the per-field setters —
  `client.set_status(wo_id, "in_progress")`, `client.set_phase(wo_id, phase_id)`,
  `client.set_assignee(wo_id, user_id)`, `client.update_title(wo_id, "...")`,
  `client.set_type(wo_id, "...")`, `client.set_parent(wo_id, parent_id)`,
  `client.link_blueprints(wo_id, [blueprint_id])`,
  `client.update_work_order_description(wo_id, markdown=...)` — all Cognito JWT.
- **Edit multiple fields atomically**: `client.update_work_orders([ops])` —
  the v2 envelope endpoint accepts a list of operations from
  `WOOperationType.ALL` (built via `client._build_work_order_operation(...)`).
  This is the only way to apply more than one field change in a single API
  call as of v0.35.3.
- **Create** (new): `client.create_work_order(title, markdown, status="backlog", *, parent_id: str | None = None)` — Cognito JWT. Use **`parent_id`** when creating a **child** work order under an existing parent (v0.29.0+). Omit or pass `None` for top-level work orders. Link blueprints after create via `client.link_blueprints(wo_id, [blueprint_id])` (the legacy `update_work_order(blueprint_id=...)` route was removed in v0.35.3).

### v0.29.0 — product-visible fields (contract TBD)

The following appear in work order detail in the product as of v0.29.0; **JSON field names and write paths are not yet confirmed** in the OpenAPI / contract notes tracked here — prefer read-only handling until documented:

- **Dependencies**: **Blocked by** and **Blocking** in the UI.
- **Pull requests**: **Development** (or similar) section for PR linking when a GitHub repository is connected to the project.

### Phase configuration (v0.29.0+)

`client.get_phase_configuration()` may return phase rows that include **start and end dates** in addition to phase numbers and labels. Consumers should tolerate extra date fields and surface them when presenting phase context to users or agents.

### v0.31.0 — Work Order Context Links

The scalar `blueprint_id` field on the planner GET endpoint is **deprecated** and returns `null` as of v0.31.0. Blueprint links have been migrated to a multi-link context system.

**Read path**: Use `get_work_order_detail()` which returns `linked_contexts`:
```json
[{"context_type": "blueprint", "context_entity_id": "uuid", "context_entity_title": "Name", "artifact_type": null, "file_type": null}]
```

The grouped list endpoint (`list_work_orders_grouped()`) returns the same data under the field name `contexts` (not `linked_contexts`).

**Write path — v2 Operations API**: Use `WOOperationType` convenience methods:

```python
from api_client_8090 import SoftwareFactoryClient, WOOperationType

client = SoftwareFactoryClient(token, project_id, org_id=org_id)

# Link/unlink blueprints, requirements, artifacts, labels
client.link_blueprints("wo-id", ["bp-1", "bp-2"], actor_id="user-id")
client.unlink_blueprint("wo-id", "bp-1", actor_id="user-id")
client.link_requirements("wo-id", ["req-1"], actor_id="user-id")
client.link_artifacts("wo-id", ["art-1"], actor_id="user-id")
client.link_labels("wo-id", ["label-1"], actor_id="user-id")

# Dependencies
client.add_dependency("wo-id", "blocker-wo-id", actor_id="user-id")
client.remove_dependency("wo-id", "blocker-wo-id", actor_id="user-id")

# Priority
client.update_priority("wo-id", "high", actor_id="user-id")
```

All convenience methods compose a single-operation call to the `/v2/project/{pid}/work-orders/update` endpoint.

**Full v2 operation type enumeration** (24 types):

| Operation | Patch Shape | Target Extra |
|-----------|-------------|--------------|
| `CreateWorkOrder` | `{title, status, description_*}` | — |
| `UpdateTitle` | `{title}` | — |
| `UpdateStatus` | `{status}` | — |
| `SetType` / `ClearType` | `{type}` / `{}` | — |
| `SetPhase` / `ClearPhase` | `{phase_id}` / `{}` | — |
| `SetAssignee` / `ClearAssignee` | `{assignee_id}` / `{}` | — |
| `SetParent` / `ClearParent` | `{parent_id}` / `{}` | — |
| `AddBlockedBy` | `{blocked_by_work_order_ids: []}` | — |
| `RemoveBlockedBy` | `{}` | `{blocked_by_work_order_id}` |
| `ReplaceBlockedBy` | `{blocked_by_work_order_ids: []}` | — |
| `LinkBlueprints` | `{blueprint_ids: []}` | — |
| `UnlinkBlueprint` | `{}` | `{blueprint_id}` |
| `LinkRequirements` | `{requirements_ids: []}` | — |
| `UnlinkRequirement` | `{}` | `{requirement_id}` |
| `LinkArtifacts` | `{artifact_ids: []}` | — |
| `UnlinkArtifact` | `{}` | `{artifact_id}` |
| `LinkLabels` | `{label_ids: []}` | — |
| `UnlinkLabel` | `{}` | `{label_id}` |
| `UpdatePriority` | `{priority}` | — |
| `UpdateSortOrder` | `{sort_order}` | — |

### Work Order Labels

```python
client.list_labels()                     # GET  .../work-orders/labels
client.create_label("Bug", "red")        # POST .../work-orders/labels
client.delete_label("label-uuid")        # DELETE .../work-orders/labels/{id}
```

Valid colors: `gray`, `brown`, `orange`, `yellow`, `green`, `blue`, `purple`, `pink`, `red`.

### Phase Management

```python
client.list_phases()                             # GET  /planner/{pid}/phases
client.create_phase("Phase 4",                   # POST /planner/{pid}/phases
                    start_date="2026-05-01",
                    end_date="2026-06-01")
```

### Document Versioning

```python
# Blueprints
client.list_blueprint_versions("bp-id")
client.rename_blueprint_version("bp-id", 3, "v3-approved")

# Requirements
client.list_requirement_versions("doc-id")
client.rename_requirement_version("doc-id", 5, "final-review")
```

Version numbers are integers (not UUIDs). The API auto-assigns version numbers.

### Blueprint Templates

`client.list_blueprint_templates()` was retired in v0.35.3 alignment —
the `GET /foundry-old/templates` endpoint returns HTTP 410 Gone with no
documented successor. The method now raises `NotImplementedError`. For
the categories surface, use `get_blueprint_configuration()` or
`list_blueprint_categories()` instead.

**New fields on grouped list items**: `contexts` (array), `blocked_by_ids` (array), `parent_id` (string|null), `is_deleted` (bool), `phase_start_date` (string), `phase_end_date` (string).

## Comments — Blueprint & Requirement

Thread-based comments on blueprints and requirements:
- **Create thread**: `client.create_comment_thread(document_id, "Comment text", module="blueprints", is_flagged=False)`
- **Reply**: `client.reply_to_comment_thread(document_id, thread_id, "Reply text", module="blueprints")`
- **Resolve**: `client.resolve_comment_thread(document_id, thread_id, module="blueprints")`
- **Flag/Unflag**: `client.flag_comment_thread(document_id, thread_id, module="blueprints")` / `unflag_comment_thread(..., module="blueprints")`
- **Delete entire thread**: `client.delete_comment_thread(document_id, thread_id, module="blueprints")`

> Per-message edit/delete (`edit_comment_message`/`delete_comment_message`)
> is **not supported** by the v0.35.3 server. To "edit" a message, post
> a correction reply; to "delete" it, delete the entire thread.

Works for both Blueprints (legacy/API: Foundry) and Requirements
(legacy/API: Refinery). The default module is `blueprints`; pass
`module="requirements"` when targeting a Requirements document.

## Comments — Work Order

Flat comments in the work order activity feed:
- **Create**: `client.create_work_order_comment(work_order_id, "Comment text")` — ProseMirror auto-generated
- **Edit**: `client.edit_work_order_comment(work_order_id, comment_id, "Updated")`
- **Delete**: `client.delete_work_order_comment(work_order_id, comment_id)`
- **Activity feed**: `client.get_work_order_activity(work_order_id)` — returns mutations + comments

## Flagged Comments

- **List all flagged**: `client.list_flagged_comments()` — cross-module view of all flagged threads

## ProseMirror Conversion

Use `lib/prosemirror.py`. **DO NOT hand-construct ProseMirror JSON.**

| Markdown | ProseMirror |
|----------|-------------|
| Paragraph | `{"type":"paragraph","content":[{"type":"text","text":"..."}]}` |
| `# H1` | `{"type":"heading","attrs":{"level":1},...}` |
| `- item` | `{"type":"bulletList","content":[{"type":"listItem",...}]}` |
| `**bold**` | `{"type":"text","marks":[{"type":"bold"}],"text":"..."}` |

Wrap in: `{"type":"doc","content":[...]}`

## Push Utilities

| Utility | Path | Purpose |
|---------|------|---------|
| ArtifactWriter | `lib/artifact_writer.py` | Unified save — routes to correct API, handles ProseMirror format asymmetry |
| API client | `lib/api_client_8090.py` | Full REST client for all 60+ API operations (read + write) |
| Search | `lib/search.py` | Client-side search (fetch-all + local regex) for blueprints, requirements, work orders, artifacts |
| SSE parser | `lib/sse.py` | W3C Server-Sent Events parser for Blueprints agent chat (legacy/API: Foundry) |
| Schema validator | `lib/schema_validator.py` | Response shape validation against OpenAPI spec (drift detection) |
| ProseMirror | `lib/prosemirror.py` | Markdown → TipTap ProseMirror JSON |
| Secret provider | `lib/secret_provider.py` | Pluggable secret retrieval |
| Content validator | `lib/content_validator.py` | Validate against 8090 templates |
| Preflight | `lib/preflight.py` | Readiness probes (GREEN/YELLOW/RED) |
| Changelog monitor | `lib/changelog_monitor.py` | Classify 8090 changelog changes |
| API staleness check | `scripts/api_staleness_check.py` | Gate on stale API contract |
| State tracker | `lib/state_tracker.py` | Track push/pull state for resume/audit |
| Snapshot | `lib/snapshot.py` | Pre-push snapshots for rollback |
| Rename CLI | `scripts/rename.py` | Rename artifacts and features from the command line |
| Project config | `lib/project_config.py` | URL parser, platform detection |

**Guardrails**:
- Before writing to any artifact, confirm the target artifact ID with the user. Never infer an artifact ID from context without verification.
- DO NOT hand-construct ProseMirror — use `lib/prosemirror.py`
- DO NOT pass auth tokens as CLI arguments
- DO NOT confuse blueprint *content* edits with blueprint *links* on a work order. Content edits go through `client.save_blueprint(blueprint_document_id, markdown=...)`. Link/unlink uses `client.link_blueprints(wo_id, [blueprint_id])` / `client.unlink_blueprint(wo_id, blueprint_id)` (the legacy `update_work_order(blueprint_id=...)` route was removed in v0.35.3).
- See `references/8090-push-guardrails.md` for full mistake catalog
