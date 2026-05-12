# Push Protocol

## Steps

**Steps 0–7 (Changeset Analysis):** → `references/8090-changeset-analysis.md`

After the shared changeset analysis completes:

7a. **Handle new features** (no upstream match):
   `client.create_feature(title="<Name>", parent_id=None)` — creates feature node +
   scaffolded requirement + auto-linked blueprint.
7b. **Generate gap analysis** → `.agents/work/{timestamp}-drift-{type}-{id}.md`
   per artifact. Sections: Executive Summary, Contradictions, Missing Reflections,
   Obsolete Sections, Proposed Updates (with BEFORE/AFTER diffs).
   - **Requirements**: goal alignment, user story validity, acceptance criteria
   - **Blueprints**: component inventory, dependency graph, API contract accuracy
   - **Work Orders**: file list accuracy, change descriptions, scope additions
7c. **Validate content** via `lib/content_validator.py`:
   - Warning-level → soft-block (user must acknowledge per artifact: Yes / No / Fix first)
   - Info-level → shown in summary, no block
8. **Present reports + request approval** (per-artifact approve/reject):
   - **This gate is mandatory and non-overridable.** Human-in-the-loop
     approval is required for every artifact write. If the user requests
     bulk approval ("just push everything"), the agent must still present
     the per-artifact summary and obtain explicit confirmation.
   - Role advisories (informational): requirement → requirements_author, blueprint → architect
   - REQ-ID traceability: scan for `REQ-[A-Z]+-\d+`, cross-reference, annotate
   - Content preview gate: show first 3 + last 2 lines before each write, confirm
   - For substantial new content, consider using 8090's Blueprints/Requirements agents instead (legacy: Foundry/Refinery)
9. **Obtain Cognito token** — see `8090-credential-resolution.md`.
10. **Apply approved changes** via ArtifactWriter — see `8090-write-operations.md`.
11. **Generate push summary** → `.agents/work/{timestamp}-push-summary.md`:
    Applied Changes, Rejected Changes, Failed Changes tables.

## Work order writes (v0.35.3 contract)

When creating **tracking** work orders under an existing parent (for example feedback or child scope tied to a parent WO), pass **`parent_id`** to `create_work_order(...)` so the hierarchy matches the product.

The legacy composite `update_work_order(wo_id, status=..., phase=..., ...)` was removed in v0.35.3. Field updates now go through one of three paths:

1. **Per-field setters** (`set_status`, `set_phase`, `set_assignee`, `update_title`, `set_type`, `set_parent`, `link_blueprints`, `update_work_order_description`) — each is a single, narrowly-scoped server call. This is the right tool for "change one thing".
2. **`update_work_orders([ops])`** — the v2 envelope endpoint, used when you need to apply multiple field changes atomically. Build operations via `client._build_work_order_operation(...)` selecting from `WOOperationType.ALL`.
3. **`update_work_order_description(wo_id, markdown=..., save_source=..., agent_name=...)`** — the dedicated description PATCH; accepts agent attribution metadata that the envelope ops do not carry.

The split pushes "do not clobber unrelated fields" into the contract itself: a setter only touches its named field, and an envelope op operates on its named property. There is no "full PUT" path that risks accidentally stomping `blocked_by_ids`, `linked_contexts`, PR links, or any other server-owned field.

## Feedback-to-WO Linkage

After feedback submission, optionally offer to create a tracking work order:
```python
resp = client.create_work_order(
    title=f"[Feedback] {feedback_type}: {description[:80]}",
    markdown=wo_description,
    parent_id=None,  # pass the parent work order UUID when creating a child under that parent
)
wo_id = resp.json()["id"]

# Link a blueprint context after create. The legacy
# update_work_order(wo_id, blueprint_id=...) route was removed in v0.35.3;
# blueprint context links are now managed through a dedicated method.
client.link_blueprints(wo_id, [blueprint_id])
```

## Push Receipt Tracking

After each successful push, append to `.agents/work/8090-push-receipts.json`:

```json
{
  "artifact_type": "blueprint",
  "artifact_id": "abc-123",
  "title": "Persistent Agent Memory",
  "timestamp": "2026-03-15T15:30:00Z",
  "changeset_hash": "sha256:abcdef...",
  "push_method": "api_patch",
  "status": "success"
}
```

**Post-push**: compute `sha256(markdown.encode())`, append receipt. Create file if missing.
**Pull-time**: compare fetched content hash against latest receipt. Warn if different.
**Privacy**: no tokens, emails, or credentials in receipts.
