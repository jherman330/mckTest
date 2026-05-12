# 8090 Web App Endpoint Survey and API Client Alignment Report

**Date:** 2026-04-03
**Project:** `10647487-1e3c-48c9-bb40-e52672205321`
**Scope:** Playwright-driven endpoint capture + client/openapi reconciliation

## 1) What I ran
- Navigated the app for this project through:
  - `/common`
  - `/blueprints`
  - `/blueprints/<blueprint-id>`
  - `/work-orders`
  - `/refinery`
  - `/validator`
  - `/validator/inbox`
  - `/settings`
- Captured browser network traffic via Playwright to `api.factory.8090.dev`.
- Extracted client-side route strings from the compiled app bundle:
  - `https://factory.8090.ai/assets/index-C7nPFrWT.js`

## 2) Confirmed behavior from actual traffic
- Blueprints module still uses `v2/project`-scoped endpoints in runtime:
  - `GET /v2/project/{project_id}/blueprints/document/tree`
  - `GET /v2/project/{project_id}/blueprints/document/{blueprint_id}`
  - `PATCH /v2/project/{project_id}/blueprints/document/{blueprint_id}`
  - `GET /v2/project/{project_id}/blueprints/document/needs-sync`
  - `GET /v2/project/{project_id}/blueprints/blueprintv2_init/status`
  - `POST /v2/project/{project_id}/blueprints/agent/alerts`
- Comment endpoints for blueprint/requirement documents are being hit under `foundry-old`:
  - `/foundry-old/{document_id}/comments/threads`
  - `/foundry-old/{document_id}/comments/threads/{thread_id}/...`
  - `/foundry-old/{document_id}/comments/messages/{message_id}`
- Work-orders and requirements endpoints observed:
  - `GET /v2/project/{project_id}/work-orders/list/grouped`
  - `GET /v2/project/{project_id}/work-orders/{work_order_id}/detail` (from capture notes)
  - `GET /v2/project/{project_id}/requirements/document/tree`
  - `GET /v2/project/{project_id}/requirements/document?requirements_document_id=...`
- Common modules observed:
  - `/common/initialize-user`
  - `/common/projects`
  - `/common/notifications`
  - `/common/tasks/status`
  - `/common/codebase/repository`
  - `/common/conversations`
- In `/validator` views:
  - UI calls `GET /validator/actions?...` (inbox/filter view)
  - Feedback submit path remains `POST /v1/integration/validator/feedback` in current client spec.

## 3) Header/auth notes
- Browser traffic confirms required header set includes:
  - `Authorization: Bearer <token>`
  - `x-sofa-client-session-id`
  - `x-sofa-active-org-id`
  - `traceparent`
- Direct manual `fetch` attempts with localStorage token from inspect context failed with `401` on some `v2` paths, indicating token rollover/session coupling and non-trivial refresh/cookie behavior not reproduced by raw requests in this environment.

## 4) Repository changes applied
- Updated client implementation:
  - `lib/_mixin_blueprints.py`
    - `get_blueprint` / `patch_blueprint` -> `v2/project/{project_id}/blueprints/document/{blueprint_id}`
    - `list_blueprints` -> `v2/project/{project_id}/blueprints/document/tree`
    - `get_blueprint_sync_status` -> `v2/project/{project_id}/blueprints/document/needs-sync`
    - `get_blueprint_init_status` -> `v2/project/{project_id}/blueprints/blueprintv2_init/status`
- Updated tests for URL construction:
  - `lib/tests/test_api_client.py`
  - `lib/tests/test_api_client_reads.py`
- Updated OpenAPI contract:
  - `artifacts/openapi-8090-factory.json`
    - Added/updated blueprint v2 endpoints to match runtime calls
    - Shifted blueprint comment threads path base to `foundry-old`
    - Added comment-thread/messsage operations for get/create/reply/edit/delete/resolve/flag/unflag
- Updated work-order and validator write-path coverage:
  - `lib/_mixin_work_orders.py`
    - Added operation-envelope helpers:
      - `_build_work_order_operation`
      - `_build_work_order_actor`
    - Added operation-write methods:
      - `create_work_order_v2(...)` (`POST /v2/project/{project_id}/work-orders/create`)
      - `update_work_orders(operations=...)` (`POST /v2/project/{project_id}/work-orders/update`)
    - Added planner-scoped write methods:
      - `update_work_order_status(...)`
      - `assign_work_order(...)`
      - `unassign_work_order(...)`
      - `update_work_order_phase(...)`
      - `update_work_order_sequence(...)`
      - `bulk_update_work_order_status(...)`
      - `bulk_assign_work_orders(...)`
      - `bulk_update_work_order_phase(...)`
      - `bulk_delete_work_orders(...)`
      - `delete_work_order_preflight(...)`
      - `delete_work_order_execute(...)`
      - `restore_work_order(...)`
  - `lib/_mixin_feedback.py`
    - Added:
      - `list_validator_actions(...)` (`GET /validator/actions`)
      - `get_validator_configuration(...)` (`GET /validator/configuration/{project_id}`)
      - `generate_feedback_tasks(...)` (`POST /validator/{project_id}/feedback/generate`)
      - Validation for `sort_by`, `sort_direction`, `limit`, `offset` in `list_validator_actions`
  - `lib/api_client_8090.py`
    - Extended `CAPABILITIES` mappings:
      - `work_order_v2_create`, `work_order_operations`, `work_order_status`, `work_order_assign`, `work_order_unassign`, `work_order_phase`, `work_order_sequence`
      - `validator_actions`, `validator_configuration`, `validator_generate`
- OpenAPI contract updates (`artifacts/openapi-8090-factory.json`):
  - Added planner work-order write paths:
    - `PUT /planner/{project_id}/work-orders/{work_order_id}/assign`
    - `PUT /planner/{project_id}/work-orders/{work_order_id}/unassign`
    - `PUT /planner/{project_id}/work-orders/{work_order_id}/status`
    - `PUT /planner/{project_id}/work-orders/{work_order_id}/phase`
    - `PUT /planner/{project_id}/work-orders/{work_order_id}/sequence`
    - `POST /planner/{project_id}/work-orders/bulk/status`
    - `POST /planner/{project_id}/work-orders/bulk/assign`
    - `POST /planner/{project_id}/work-orders/bulk/phase`
    - `POST /planner/{project_id}/work-orders/bulk/delete`
  - Added operation-envelope work-order CRUD:
    - `POST /v2/project/{project_id}/work-orders/create`
    - `POST /v2/project/{project_id}/work-orders/update`
    - `POST /v2/project/{project_id}/work-orders/{work_order_id}/delete-preflight`
    - `POST /v2/project/{project_id}/work-orders/{work_order_id}/delete-execute`
    - `POST /v2/project/{project_id}/work-orders/{work_order_id}/restore`
  - Added validator paths:
    - `GET /validator/actions`
    - `GET /validator/configuration/{project_id}`
    - `POST /validator/{project_id}/feedback/generate`
  - Added schema artifacts:
    - `WorkOrderOperation`, `WorkOrderOperationTarget`, `WorkOrderActor`
    - `WorkOrderOperationsRequest`, `WorkOrderOperationsRequestMetadata`, `WorkOrderOperationsResponse`
    - `ValidatorAction`, `ValidatorConfiguration`

## 5) Open items / follow-up
- `blueprintsv2/needs-sync` and `blueprintv2_init/status` legacy `/foundry/projects/{project_id}`-scoped paths remain in docs for compatibility; runtime evidence supports `v2/project` scope for active web calls.
- `/v2/project/{project_id}/work-orders/{work_order_id}/delete-preflight`, `/delete-execute`, and `/restore` were confirmed in JS bundle relative references; direct network verification with full `/v2` prefix remains to be hardened.
- `POST /planner/{project_id}/work-orders/bulk/*` path shapes are now confirmed from direct endpoint validation for `bulk/delete` (`work_order_ids` payload + response counters).
- `POST /v2/project/{project_id}/work-orders/{work_order_id}/delete-preflight|delete-execute|restore` are now direct-validated against live API:
  - `delete-preflight` accepts `{}` and returns `{target_work_order_id,target_work_order_number,warnings,confirmation_token}`.
  - `delete-execute` requires `confirmation_token` plus `actor.actor_type` + `actor.actor_id`; valid actor enum is `'User'` or `'WorkOrderAgent'`.
  - `restore` accepts body with `actor` and optional `request_id`; returns `action/status/event_id`.
- Bulk write-family endpoints are now fully confirmed and locked:
  - `POST /planner/{project_id}/work-orders/bulk/status`
    - Requires `work_order_ids` and `status`.
    - Returns `success_count`, `failure_count`, `failed_ids`, `message`.
  - `POST /planner/{project_id}/work-orders/bulk/assign`
    - Requires `work_order_ids`; `assignee_user_id` optional (omitted to unassign).
    - Returns `success_count`, `failure_count`, `failed_ids`, `message`.
  - `POST /planner/{project_id}/work-orders/bulk/phase`
    - Requires `work_order_ids`; `phase_id` optional (omitted to clear phase).
    - Returns `success_count`, `failure_count`, `failed_ids`, `message`.
