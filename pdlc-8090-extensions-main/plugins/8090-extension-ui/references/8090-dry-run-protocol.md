# Dry-Run Protocol

Build the same JSON bodies and parameters a real push would send; **do not**
execute Requirements/Blueprints/Work Orders **writes** (legacy/API:
Refinery/Foundry/Planner; no POST to requirement save, POST to blueprint save,
or work-order PUT/POST).

1. Run Inspect (or reuse existing reports).
2. **Cognito JWT**: Write endpoints require `Authorization: Bearer <token>`. Resolve the same bearer the apply phase will use and compare token expiry to `artifact_count * 3 + 30` seconds so you do not approve a plan that would fail on 401/403 as soon as apply runs. Dry-run still performs **no** write HTTP calls; the token gate exists so credential readiness matches a real push.
3. For each approved artifact, assemble payloads:
   - **Requirements**: `version_id`, `requirements_document_id`, `content_markdown`, `content_prosemirror` — `content_prosemirror` must be a JSON **string** (double-serialized ProseMirror).
   - **Blueprints** (v0.31.0+): `version_id`, `blueprint_document_id`, `content_markdown`, `content_prosemirror` — same shape as requirements; `content_prosemirror` must be a JSON **string**.
   - **Work orders**: parameters for whichever write path the change uses — per-field setters (`set_status`, `set_phase`, `set_assignee`, `update_title`, `set_type`, `set_parent`, `link_blueprints`, `update_work_order_description`), v2 envelope batches via `update_work_orders([ops])`, or create payloads (`create_work_order` / `create_work_order_v2` / `create_full_work_order`). The legacy composite `update_work_order(...)` was removed in v0.35.3.

Minimal body construction (same shapes as `SoftwareFactoryClient.save_requirement` / `save_blueprint`):

```python
from prosemirror import markdown_to_prosemirror
import json

pm = markdown_to_prosemirror(markdown)
req_body = {
    "version_id": version_id,
    "requirements_document_id": doc_id,
    "content_markdown": markdown,
    "content_prosemirror": json.dumps(pm),
}
bp_body = {
    "version_id": version_id,
    "blueprint_document_id": bp_doc_id,
    "content_markdown": markdown,
    "content_prosemirror": json.dumps(pm),
}
```

4. **Stale `version_id`** (requirements **and** blueprints): If Inspect warns of conflict or you expect a **409** on save, **re-fetch before retry**: call `client.get_requirement(document_id)` or `client.get_blueprint(blueprint_document_id)` and use the response’s **top-level `id`** as `version_id` (this is the value `save_requirement` / `save_blueprint` needs — not a nested field named `version_id`). Rebuild the body with that id.
5. Optionally validate locally (e.g. `isinstance(req_body["content_prosemirror"], str)` and `isinstance(bp_body["content_prosemirror"], str)` — both modules use the string form as of v0.31.0).
6. Write report → `.agents/work/{timestamp}-dry-run-push.md` (still **no**
   Requirements/Blueprints/Work Orders write HTTP; legacy/API:
   Refinery/Foundry/Planner).
