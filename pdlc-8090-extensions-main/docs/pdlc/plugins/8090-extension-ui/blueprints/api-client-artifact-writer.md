# Blueprint: API Client & Artifact Writer

## Overview

The write path consists of two layers: `api_client_8090.py` provides
low-level HTTP methods for each 8090 endpoint, while `artifact_writer.py`
provides a unified `save()` interface that routes to the correct API,
handles ProseMirror format asymmetry, runs content validation, and syncs
to the collaborative editor layer.

## Architecture

### Two-Layer Design

```mermaid
flowchart TD
    SKILL[Skill / Agent] --> AW[ArtifactWriter.save]
    AW --> |"requirement"| SR[_save_requirement]
    AW --> |"blueprint"| SB[_save_blueprint]
    AW --> |"work_order"| SW[_save_work_order]
    AW --> |"feature"| SF[_save_feature]
    AW --> |"artifact"| SA[_save_artifact]
    AW --> |"system_diagram"| SD[_save_system_diagram]

    SR --> CLIENT[SoftwareFactoryClient]
    SB --> CLIENT
    SF --> CLIENT
    SA --> CLIENT
    SD --> CLIENT
    SW --> CLIENT

    CLIENT --> HTTP[urllib.request]
    HTTP --> API[8090 REST API]

    SR --> COLLAB[sync_to_editor]
    SB --> COLLAB
    COLLAB --> YJS[Yjs WebSocket]
```

### SoftwareFactoryClient

Stdlib-only HTTP client using `urllib.request`. Key design choices:

- **No external HTTP library** — avoids dependency management across
  plugin installs
- **Capability registry** — `CAPABILITIES` dict maps `(operation, module)`
  tuples to method names, enabling runtime capability discovery via
  `check_capability()` and `list_capabilities()`
- **Token expiry awareness** — JWT `exp` claim is parsed from the token
  at construction time; `token_is_expired` checks a 300-second buffer
- **Auth header redaction** — all error logs redact `Authorization` and
  `X-App-Key` headers

### API Endpoint Map

The client covers 150+ operations across 11 mixins. Key endpoints by category:

**Write Operations:**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `save_requirement` | `/v2/project/{pid}/requirements/document/save` | POST | Cognito |
| `patch_blueprint` | `/v2/project/{pid}/blueprints/document/{bid}` | PATCH | Cognito |
| `update_work_order` | `/planner/{pid}/work-orders/{woid}` | PUT | Cognito |
| `create_work_order` | `/planner/{pid}/work-orders/` | POST | Cognito |
| `create_work_order_v2` | `/v2/project/{pid}/work-orders` | POST | Cognito |
| `update_work_orders` | `/planner/{pid}/work-orders` | PUT | Cognito |
| `update_work_order_status` | `/planner/{pid}/work-orders/{wid}/status` | PATCH | Cognito |
| `update_work_order_phase` | `/planner/{pid}/work-orders/{wid}/phase` | PATCH | Cognito |
| `update_work_order_sequence` | `/planner/{pid}/work-orders/{wid}/sequence` | PATCH | Cognito |
| `update_work_order_description` | `/planner/{pid}/work-orders/{wid}/description` | PATCH | Cognito |
| `assign_work_order` | `/planner/{pid}/work-orders/{wid}/assign` | POST | Cognito |
| `unassign_work_order` | `/planner/{pid}/work-orders/{wid}/unassign` | POST | Cognito |
| `restore_work_order` | `/planner/{pid}/work-orders/{wid}/restore` | POST | Cognito |
| `delete_work_order_execute` | `/planner/{pid}/work-orders/{wid}` | DELETE | Cognito |
| `link_pull_request` | removed; PR links are webhook-managed from `WO-N` PR mentions | — | — |
| `unlink_pull_request` | removed; remove the `WO-N` mention or close the PR | — | — |
| `create_work_order_comment` | `/planner/{pid}/work-orders/{wid}/comments` | POST | Cognito |
| `edit_work_order_comment` | `/planner/{pid}/work-orders/{wid}/comments/{cid}` | PATCH | Cognito |
| `delete_work_order_comment` | `/planner/{pid}/work-orders/{wid}/comments/{cid}` | DELETE | Cognito |
| `create_feature` | `/v2/project/{pid}/requirements/feature-node/create` | POST | Cognito |
| `rename_feature` | `/v2/project/{pid}/requirements/feature-node/{nid}/rename` | PATCH | Cognito |
| `upload_artifact` | `/common/artifacts?project_id={pid}` | POST + PUT (S3) | Cognito |
| `upload_text_artifact` | `/common/project/{pid}/artifacts/text` | POST | Cognito |
| `create_artifact_folder` | `/common/project/{pid}/artifacts/folders` | POST | Cognito |
| `rename_artifact` | unsupported; server has no artifact rename endpoint | — | — |
| `create_system_diagram` | `/foundry-old/projects/{pid}/blueprintsv2/diagrams` | POST | Cognito |
| `submit_feedback` | `/v1/integration/validator/feedback` | POST | X-App-Key |

**Read Operations:**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `get_requirement` | `/v2/project/{pid}/requirements/document/{did}` | GET | Cognito |
| `list_requirements_tree` | `/v2/project/{pid}/requirements/document/tree` | GET | Cognito |
| `get_blueprint` | `/v2/project/{pid}/blueprints/document/{bid}` | GET | Cognito |
| `list_blueprints` | `/v2/project/{pid}/blueprints/document/tree` | GET | Cognito |
| `get_work_order` | `/planner/{pid}/work-orders/{woid}` | GET | Cognito |
| `get_work_order_detail` | `/planner/{pid}/work-orders/{wid}` | GET | Cognito |
| `list_work_orders_grouped` | `/v2/project/{pid}/work-orders/list/grouped` | GET | Cognito |
| `get_work_order_activity` | `/planner/{pid}/work-orders/{wid}/activity` | GET | Cognito |
| `list_linked_pull_requests` | `/planner/{pid}/work-orders/{wid}/pull-requests` | GET | Cognito |
| `delete_work_order_preflight` | `/planner/{pid}/work-orders/{wid}/delete-preflight` | GET | Cognito |
| `get_phase_configuration` | `/planner/{pid}/phase-config` | GET | Cognito |
| `get_assignee_options` | `/planner/{pid}/assignees` | GET | Cognito |
| `get_phase_options` | `/planner/{pid}/phases` | GET | Cognito |
| `list_artifacts` | `/common/artifacts?project_id={pid}` | GET | Cognito |
| `get_artifact` / `download_artifact` | `/common/artifacts/{aid}` | GET | Cognito |
| `download_artifact` | `/common/project/{pid}/artifacts/{aid}/download` | GET | Cognito |
| `read_artifact_lines` | `/common/artifacts/{aid}/lines` | GET | Cognito |
| `list_system_diagrams` | delegates to `list_blueprints` → `/v2/project/{pid}/blueprints/document/tree` (filtered) | GET | Cognito |
| `get_project` | `/common/projects/{pid}` | GET | Cognito |
| `list_projects` | `/common/projects` | GET | Cognito |
| `get_refinery_versions` | `/refinery/projects/{pid}/versions` | GET | Cognito |
| `initialize_user` | `/common/initialize-user` | POST | Cognito |

**Agent & Collaboration:**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `chat_with_foundry_agent` | `/v2/project/{pid}/agents/foundry-agent/chat` | POST (SSE) | Cognito |
| `get_work_orders_agent_alerts` | `/planner/{pid}/work-orders/agent/alerts` | POST | Cognito |
| `list_conversations` | `/common/conversations?project_id={pid}` | GET | Cognito |
| `get_conversation` | `/v2/project/{pid}/conversations/{cid}` | GET | Cognito |
| `get_custom_skills` | `/v2/project/{pid}/custom-skills?module={module}` | GET | Cognito |
| `record_edit_suggestion_event` | `/common/conversations/{cid}/edit-events` | POST | Cognito |
| `get_foundry_agent_alerts` | `/foundry-old/projects/{pid}/agent/alerts` | GET | Cognito |

**API Key Management:**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `list_api_keys` | `/common/external-api-keys?project_id={pid}` | GET | Cognito |
| `create_api_key` | `/common/external-api-keys` (project_id in body) | POST | Cognito |
| `delete_api_key` | `/common/external-api-keys/{kid}?project_id={pid}` | DELETE | Cognito |

**Blueprint Metadata:**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `get_blueprint_sync_status` | `/v2/project/{pid}/blueprints/document/needs-sync` | GET | Cognito |
| `get_blueprint_init_status` | `/v2/project/{pid}/blueprints/blueprintv2_init/status` | GET | Cognito |
| `get_blueprint_comment_threads` | `/foundry-old/{bid}/comments/threads` | GET | Cognito |

**Bulk Work Order Operations (WorkOrdersMixin):**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `bulk_update_work_order_status` | `/planner/{pid}/work-orders/bulk/status` | PATCH | Cognito |
| `bulk_assign_work_orders` | `/planner/{pid}/work-orders/bulk/assign` | POST | Cognito |
| `bulk_update_work_order_phase` | `/planner/{pid}/work-orders/bulk/phase` | PATCH | Cognito |
| `bulk_delete_work_orders` | `/planner/{pid}/work-orders/bulk` | DELETE | Cognito |

**Comments (CommentsMixin):**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `list_comments`, `create_comment`, `resolve_comment` | *(various)* | *(various)* | Cognito |
| `create_comment_thread` | `/foundry-old/{bid}/comments/threads` | POST | Cognito |
| `reply_to_comment_thread` | `/foundry-old/{bid}/comments/threads/{tid}/reply` | POST | Cognito |
| `edit_comment_message` | `/foundry-old/{bid}/comments/messages/{mid}` | PATCH | Cognito |
| `delete_comment_message` | `/foundry-old/{bid}/comments/messages/{mid}` | DELETE | Cognito |
| `resolve_comment_thread` | `/foundry-old/{bid}/comments/threads/{tid}/resolve` | POST | Cognito |
| `flag_comment_thread` | `/foundry-old/{bid}/comments/threads/{tid}/flag` | POST | Cognito |
| `unflag_comment_thread` | `/foundry-old/{bid}/comments/threads/{tid}/unflag` | POST | Cognito |
| `list_flagged_comments` | `/foundry-old/{bid}/comments/flagged` | GET | Cognito |

**Settings (SettingsMixin):**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `get_refinery_settings` | `/common/project/{pid}/settings/refinery` | GET | Cognito |
| `save_refinery_settings` | `/common/project/{pid}/settings/refinery` | PUT | Cognito |
| `reset_refinery_settings` | `/common/project/{pid}/settings/refinery/reset` | POST | Cognito |
| `get_foundry_settings` | `/common/project/{pid}/settings/foundry` | GET | Cognito |
| `save_foundry_settings` | `/common/project/{pid}/settings/foundry` | PUT | Cognito |
| `get_planner_settings` | `/common/project/{pid}/settings/planner` | GET | Cognito |
| `save_planner_settings` | `/common/project/{pid}/settings/planner` | PUT | Cognito |
| `reset_planner_settings` | `/common/project/{pid}/settings/planner/reset` | POST | Cognito |
| `list_extraction_templates` | `/common/project/{pid}/settings/planner/templates` | GET | Cognito |
| `create_custom_skill` | `/v2/project/{pid}/custom-skills` | POST | Cognito |
| `update_custom_skill` | `/v2/project/{pid}/custom-skills/{sid}` | PUT | Cognito |
| `delete_custom_skill` | `/v2/project/{pid}/custom-skills/{sid}` | DELETE | Cognito |
| `list_agent_hooks` | `/v2/project/{pid}/agent-hooks` | GET | Cognito |
| `toggle_agent_hook` | `/v2/project/{pid}/agent-hooks/{hid}/toggle` | POST | Cognito |
| `run_agent_hook` | `/v2/project/{pid}/agent-hooks/{hid}/run` | POST | Cognito |

**Feedback & Validation (FeedbackMixin):**

| Method | Endpoint | Verb | Auth |
|--------|----------|------|------|
| `submit_feedback`, `get_feedback_status` | `/v1/integration/validator/feedback` | POST | X-App-Key |
| `list_validator_actions` | `/common/project/{pid}/validator/actions` | GET | Cognito |
| `get_validator_configuration` | `/common/project/{pid}/validator/config` | GET | Cognito |
| `generate_feedback_tasks` | `/common/project/{pid}/validator/generate` | POST | Cognito |

**Notifications:**

| Method | Category | Auth |
|--------|----------|------|
| `list_notifications`, `mark_notifications_read`, `mark_notifications_unread` | Notifications | Cognito |

> The full API surface is defined by the `CAPABILITIES` dict in
> `api_client_8090.py`. The tables above cover the most-used endpoints;
> consult `list_capabilities()` for the authoritative runtime list.

### ProseMirror Format Asymmetry

As of API v0.31.0, both modules use a unified format:

| Artifact | Field | Expected Type |
|----------|-------|---------------|
| Requirement | `content_prosemirror` | JSON **string** (`json.dumps(dict)`) |
| Blueprint   | `content_prosemirror` | JSON **string** (`json.dumps(dict)`) |

Serialization is handled inside the mixins (`save_requirement()` /
`save_blueprint()`); callers pass markdown only.

> **Obsolete**: blueprints previously used `doc_prosemirror` as a dict.
> The runtime `_validate_prosemirror_format()` guard that enforced the
> asymmetry was removed when the formats unified.

### ArtifactWriter

Unified save interface with these responsibilities:

1. **Routing** — `match artifact_type` dispatches to the correct save method.
   Supported types: `requirement`, `blueprint`, `work_order`, `feature`,
   `artifact`, `system_diagram`.
2. **Validation** — Optional pre-save validation via `content_validator.py`;
   warning-level findings reject the save with validation result attached
3. **Collaborative sync** — After successful REST write, calls
   `sync_to_editor()` to update the TipTap collaborative editing layer via
   Yjs WebSocket. This is best-effort; failures are logged but don't fail
   the save.
4. **Rename** — Separate `rename()` method for artifact and feature renames.
   Renames share none of the content pipeline (no ProseMirror, no collab
   sync, no validation).
5. **Work order routing** — `_save_work_order` uses
   `client.update_work_order()` (REST). Raises `ValueError` if the
   client method is unavailable.
6. **SaveResult** — Returns a dataclass with `success`, `artifact_type`,
   `artifact_id`, `status_code`, `detail`, and optional `validation`

### Artifact Upload Flow

File artifacts use a two-step presigned URL flow:

```mermaid
sequenceDiagram
    participant W as ArtifactWriter
    participant C as SoftwareFactoryClient
    participant API as 8090 API
    participant S3 as S3

    W->>C: upload_artifact(file_path, name)
    C->>API: POST /common/artifacts (metadata)
    API-->>C: {presigned_url, artifact}
    C->>S3: PUT presigned_url (file bytes)
    S3-->>C: 200
    C-->>W: SaveResult(success=true)
```

### Retry and Error Handling

The maximum number of HTTP calls per request is 2 + `max_retries`
(pre-request auth check, one auth-refresh retry on 401/403, plus
`max_retries` retries on 5xx). *(Reconciled 2026-04-06 — aligned spec
to implementation.)*

| Status | Behavior |
|--------|----------|
| 2xx | Return success |
| 401, 403 | Refresh token (if `auto_refresh`), retry once |
| 409 (requirements) | Re-fetch `version_id`, retry once |
| 500-504 | Wait 3s, retry up to `max_retries` times (default 1) |
| Other 4xx | Return failure, no retry |

### Requirements `version_id` Trap

The 8090 API has a naming mismatch: `save_requirement` requires a
`version_id` parameter, but this value is the **top-level `id` field**
from the GET response, NOT a field literally called `version_id`.
`get_requirement_version_id()` encapsulates this trap.

### Utility Methods

Non-HTTP helpers on `SoftwareFactoryClient`:

| Method | Description |
|--------|-------------|
| `get_document_ws_url` | Constructs a `wss://` WebSocket URL for collaborative editing (no HTTP request; pure URL construction) |
| `from_provider(provider, project_id, org_id)` | Classmethod — creates a client instance from a `SecretProvider`, resolving credentials automatically |
| `for_feedback(app_key)` | Classmethod — creates a feedback-only client authenticated with an X-App-Key (no Cognito session required) |
| `create_full_work_order()` | Convenience method that chains `create_work_order_v2` + `update_work_order` into a single call |

### Supporting Modules

Implementation modules that exist in `plugins/8090-extension-ui/lib/`
but have no dedicated PDLC documentation yet:

| Module | Purpose |
|--------|---------|
| `code_analyzer.py` | Code-to-docs coverage analysis |
| `drift_detector.py` | Drift detection between local docs and 8090 |
| `health_checker.py` | Foundry health checks (placeholders, duplicates, stale mappings) |
| `sync_inventory.py` | Local file inventory scanner |
| `sync_helpers.py` | Shared sync utilities (`SyncItem`, `SyncPlan`, fuzzy matching) |
| `markdown_sanitizer.py` | ProseMirror → markdown cleanup |
| `jwt_utils.py` | JWT decoding without external dependencies |
| `ssl_context.py` | Shared SSL context configuration |
| `collation.py` | Parent-child document ordering |
| `slicing.py` | Content slicing utilities |
| `disk_writer.py` | Local file writing for pulled content |
| `snapshot.py` | Pre-push snapshot capture and rollback |

## Dependencies

- Python stdlib only (`urllib.request`, `json`, `base64`, `logging`)
- `prosemirror.py` for markdown → ProseMirror conversion
- `content_validator.py` for optional pre-save validation
- `collab_sync.py` for Yjs collaborative editor sync
