# Work Order Lifecycle Operations — Feature Blueprint

## Feature Summary

Work Order Lifecycle Operations provides CLI tooling and API client methods for
managing the full work order lifecycle in 8090 Software Factory — splitting
partially-completed WOs, batch status transitions, comments, PR linkage, and
delete/restore. The feature is implemented as two CLI scripts backed by a mixin
class that exposes 30+ API methods covering the entire Planner work order
surface.

## Component Blueprint Composition

### @Work Order Split Script (`scripts/wo_split.py`)

CLI tool for splitting a partially-completed work order. Supports single-WO
mode (positional args) and batch mode (`--batch` with JSON file input). The
split logic is a four-step sequence: fetch original WO metadata (phase,
blueprint), create a new backlog WO with remaining scope, add a cross-reference
comment to the original, and mark the original as completed. Phase resolution
uses a two-tier fallback: direct `phase.number` from the WO dict, then scanning
`list_work_orders_grouped()` for a matching `phase_id`. Blueprint resolution
similarly falls back from legacy `blueprint_id` to `linked_contexts` via the
detail endpoint. (REQ-WOLO-001)

### @Batch Status Script (`scripts/wo_batch_status.py`)

CLI tool for applying status updates and comments to one or more work orders.
Supports single-WO mode (positional + flags) and batch mode (`--batch` with
JSON file). Dry-run mode is credential-free — the API client is not instantiated
until after the dry-run check. Status updates and comments are applied
sequentially within each entry: status first, then comment (skipped if status
fails). (REQ-WOLO-002)

### @Work Orders Mixin (`lib/_mixin_work_orders.py`)

Mixin class providing 30+ API methods organized into six categories: single-WO
CRUD, status/phase/assignment updates, bulk operations, delete with preflight
confirmation, listing and metadata, comments, and GitHub PR linkage. All
description and comment writes auto-generate ProseMirror JSON via
`markdown_to_prosemirror()`. Exposes `WorkOrderGroup` and
`GroupedWorkOrderResponse` dataclasses for structured response parsing.
(REQ-WOLO-003, REQ-WOLO-004, REQ-WOLO-005)

### @Shared Script Utilities (`scripts/_shared.py`)

Common bootstrap module providing `get_client(project_uuid)` for API client
instantiation and `ClientSetupError` for credential/connectivity failures.
Used by both `wo_split.py` and `wo_batch_status.py`. (REQ-WOLO-001,
REQ-WOLO-002)

## Solution Design

### Data Model

#### WorkOrderGroup

```python
@dataclass
class WorkOrderGroup:
    group_key: str
    group_label: str
    items: list[dict]
    total_count: int
    has_more: bool
    offset: int = 0
```

#### GroupedWorkOrderResponse

```python
@dataclass
class GroupedWorkOrderResponse:
    groups: list[WorkOrderGroup]
    total_count: int = 0
    group_by: str = "phase"

    def flatten(self) -> list[dict]:
        """Returns all items from all groups as a flat list."""
```

#### Split Result

```python
{
    "ok": bool,
    "old_wo_id": str,
    "new_wo_number": int,    # on success
    "new_wo_id": str,        # on success
    "error": str,            # on failure
}
```

### API Surface

#### Single Work Order CRUD

| Method | HTTP | Endpoint |
|--------|------|----------|
| `get_work_order` | GET | `/planner/{pid}/work-orders/{woid}` |
| `get_work_order_detail` | GET | `/v2/project/{pid}/work-orders/{woid}/detail` |
| `create_work_order` | POST | `/planner/{pid}/work-orders/` |
| `create_work_order_v2` | POST | `/v2/project/{pid}/work-orders/create` |
| `create_full_work_order` | — | Convenience: create + conditional update |
| `update_work_order` | PUT | `/planner/{pid}/work-orders/{woid}` |
| `update_work_order_description` | PATCH | `/v2/project/{pid}/work-orders/{woid}/description` |

#### Bulk Operations

| Method | HTTP | Endpoint |
|--------|------|----------|
| `bulk_update_work_order_status` | POST | `.../bulk/status` |
| `bulk_assign_work_orders` | POST | `.../bulk/assign` |
| `bulk_update_work_order_phase` | POST | `.../bulk/phase` |
| `bulk_delete_work_orders` | POST | `.../bulk/delete` |

#### Delete (Preflight/Execute)

| Method | HTTP | Endpoint |
|--------|------|----------|
| `delete_work_order_preflight` | POST | `.../delete-preflight` |
| `delete_work_order_execute` | POST | `.../delete-execute` |
| `restore_work_order` | POST | `.../restore` |

#### Comments & PR Linkage

| Method | HTTP | Endpoint |
|--------|------|----------|
| `create_work_order_comment` | POST | `.../comments` |
| `edit_work_order_comment` | PUT | `.../comments/{cid}` |
| `delete_work_order_comment` | DELETE | `.../comments/{cid}` |
| `link_pull_request` | — | Removed; PR links are webhook-managed from `WO-N` PR mentions |
| `unlink_pull_request` | — | Removed; remove the `WO-N` mention or close the PR |
| `list_linked_pull_requests` | GET | `.../github-linkage/prs` |

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant Split as wo_split.py
    participant Shared as _shared.py
    participant Client as ApiClient8090
    participant Mixin as WorkOrdersMixin
    participant API as 8090 REST API

    User->>Split: python wo_split.py <project> <wo_id> --completed-summary "..." --remaining-scope "..."
    Split->>Shared: get_client(project_uuid)
    Shared-->>Split: ApiClient8090 instance

    Split->>Mixin: get_work_order(wo_id)
    Mixin->>API: GET /planner/{pid}/work-orders/{woid}
    API-->>Mixin: WO with title, phase, blueprint

    Split->>Mixin: create_full_work_order(title, markdown, phase, blueprint)
    Mixin->>API: POST /planner/{pid}/work-orders/
    API-->>Mixin: new WO response
    opt phase or blueprint provided
        Mixin->>API: PUT /planner/{pid}/work-orders/{new_woid}
    end

    Split->>Mixin: create_work_order_comment(old_wo_id, cross_ref)
    Mixin->>API: POST /v2/.../comments

    Split->>Mixin: update_work_order(old_wo_id, status="completed")
    Mixin->>API: PUT /planner/{pid}/work-orders/{woid}

    Split-->>User: JSON result {ok, old_wo_id, new_wo_number, new_wo_id}
```

## System Contracts

### Key Contracts

| Contract | Description | Enforced By | Req |
|----------|-------------|-------------|-----|
| Split is four-step atomic | Fetch → create → comment → complete, in strict order | `split_one()` control flow | REQ-WOLO-001 |
| Batch error isolation | One entry's failure does not abort others | Per-entry try/except in main loop | REQ-WOLO-002 |
| Dry-run is credential-free | `--dry-run` never instantiates API client | Client init after dry-run check | REQ-WOLO-002 |
| Auto ProseMirror | All markdown writes auto-generate ProseMirror JSON | `_build_comment_body()`, `update_work_order()` | REQ-WOLO-003 |

### Integration Contracts

| Surface | Contract | Detail |
|---------|----------|--------|
| 8090 REST API | Dual endpoint families | Legacy `/planner/` and v2 `/v2/project/` coexist |
| `_shared.py` | Client bootstrap | `get_client()` resolves credentials and project config |
| `prosemirror.py` | Format conversion | `markdown_to_prosemirror()` called for all content writes |

## Architecture Decision Records

### ADR-001: Convenience Wrapper Over Direct v2 Endpoint

**Context:** The v2 `create` endpoint uses an operation-based payload that is
more complex than needed for simple WO creation. The split script needs to
create a WO with phase and blueprint linkage.

**Decision:** `create_full_work_order()` wraps the legacy `create_work_order()`
with a conditional `update_work_order()` call to set phase, blueprint, and
assignee. This avoids the complexity of the v2 operation payload while
achieving the same result.

**Consequences:** Two API calls instead of one for WOs with phase/blueprint.
Acceptable trade-off since split operations are infrequent. If the update
call fails, the WO is still created — a warning is logged but the operation
continues.
