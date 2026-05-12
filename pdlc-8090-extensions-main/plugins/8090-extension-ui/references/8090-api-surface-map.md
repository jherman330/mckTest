# 8090 API Surface Map

Use the REST client for all operations. The legacy surface names below are API
or UI labels; prefer Requirements, Blueprints, and Work Orders in user-facing
output.

| Operation | REST Surface | Legacy Surface | Auth |
|-----------|--------------|----------------|------|
| Read/list work orders | `get_work_order()`, `list_work_orders_grouped()` | Planner | Cognito JWT |
| Read/list blueprints | `get_blueprint()`, `list_blueprints()` | Foundry | Cognito JWT |
| Read/list requirements | `get_requirement()`, `list_requirements_tree()` | Refinery | Cognito JWT |
| Read/list artifacts | `list_artifacts()`, `get_artifact()`, `download_artifact()` | Common | Cognito JWT |
| Write requirements | `save_requirement()` | Refinery | Cognito JWT |
| Write blueprints | `save_blueprint()` | Foundry | Cognito JWT |
| Write work orders | `set_status()`, `set_phase()`, `set_assignee()`, `update_title()`, `set_type()`, `set_parent()`, `link_blueprints()`, `update_work_order_description()`, `update_work_orders([ops])` | Planner | Cognito JWT |
| Create work orders | `create_work_order()`, `create_work_order_v2()`, `create_full_work_order()` | Planner | Cognito JWT |
| Phase configuration | `get_phase_configuration()`, `get_phase_options()` | Planner | Cognito JWT |
| Codebase repository | `get_repository()`, `connect_repository()`, `update_repository()`, `reindex_repository()`, `get_setup_state()` | Common | Cognito JWT |
| Tasks polling | `list_recent_task_statuses()`, `wait_for_task()` | Common | Cognito JWT |
| WO dependencies | Read dependency fields via `get_work_order()` | Planner | Cognito JWT |
| PR linkage | `list_linked_pull_requests()`; writes are managed by the GitHub webhook | Planner | Cognito JWT |
| Notifications | `list_notifications()`, `mark_notifications_read()`, `mark_notifications_unread()` | Common | Cognito JWT |
| Features | `create_feature()`, `rename_feature()` | Refinery | Cognito JWT |
| Artifact upload | `upload_artifact()`, `upload_text_artifact()` | Common | Cognito JWT |
| Artifact rename | Not supported; `rename_artifact()` raises `NotImplementedError` | Common | None |
| System diagrams | `list_system_diagrams()`, `create_system_diagram()` | Foundry | Cognito JWT |
| User identity | `initialize_user()` | Common | Cognito JWT |
| Agent chat | `chat_with_agent("foundry-agent", ...)` or another agent name | Agent | Cognito JWT |
| Blueprint/requirement comments | `get_blueprint_comment_threads()`, `create_comment_thread()`, `reply_to_comment_thread()`, `resolve_comment_thread()`, `flag_comment_thread()`, `unflag_comment_thread()`, `delete_comment_thread()` | Foundry/Refinery | Cognito JWT |
| Work-order comments/activity | `get_work_order_activity()`, `create_work_order_comment()`, `edit_work_order_comment()`, `delete_work_order_comment()` | Planner | Cognito JWT |
| Flagged comments | `list_flagged_comments()` | Common | Cognito JWT |
| Search | `lib/search.py` helpers | All | Cognito JWT |
| Validator feedback | `submit_feedback()` | Validator | X-App-Key |
| Requirements settings | `get_refinery_settings()`, `save_refinery_settings()`, `reset_refinery_settings()` | Settings | Cognito JWT |
| Blueprints settings | `get_blueprint_configuration()`, `update_blueprint_configuration()`, category CRUD/reorder helpers | Settings | Cognito JWT |
| Work Orders settings | `get_planner_settings()`, `save_planner_settings()`, `reset_planner_settings()` | Settings | Cognito JWT |
| Extraction templates | `list_extraction_templates()` | Settings | Cognito JWT |
| Custom skills | `get_custom_skills()`, `create_custom_skill()`, `update_custom_skill()`, `delete_custom_skill()` | Settings | Cognito JWT |
| Agent hooks | `list_agent_hooks()`, `toggle_agent_hook()`, `run_agent_hook()` | Settings | Cognito JWT |

## Work Order Notes

- Status values: `backlog`, `ready`, `in_progress`, `in_review`, `completed`,
  `blocked`.
- `create_work_order()` accepts only `title`, `markdown`, `status`, and
  `parent_id`. To set phase, blueprint, assignee, or type, use
  `create_full_work_order(phase_id=..., assignee_id=...)` or follow up with
  the per-field setters.
- Phase writes are UUID-only. Resolve UUIDs with `get_phase_options()` and call
  `set_phase(work_order_id, phase_id)`.
- `acceptance_criteria` is usually `null`; criteria live in markdown inside the
  work-order description.
- Use `create_work_order_comment()` for notes, gap analyses, and reviews. Do
  not append to `description` for comments.
- PR linkage on v0.35.3+ is server-managed via GitHub webhook. Include `WO-N`
  in the PR title or description; the plugin has no direct PR link write.

## Read Content Sanitization

API markdown may contain ProseMirror serializer artifacts, including escaped
heading numbers and empty link URLs. When writing API-fetched markdown to disk,
sanitize with ProseMirror data when available:

```python
from markdown_sanitizer import sanitize_api_markdown

data = resp.json()
clean_md = sanitize_api_markdown(
    data["content_markdown"],
    doc_prosemirror=data.get("content_prosemirror"),
)
```

Passing the ProseMirror dict recovers link URLs from link mark `href`
attributes. Without it, only heading escapes are fixed.

## Deprecated Or Unsupported Shapes

- `patch_blueprint()` was removed; use `save_blueprint()`.
- The composite `update_work_order(...)` was removed; use per-field setters or
  `update_work_orders([ops])`.
- `save_foundry_settings()` raises `NotImplementedError`; use blueprint
  configuration/category helpers.
- `list_blueprint_templates()` returns HTTP 410 Gone.
- Per-message comment edit/delete is not supported by v0.35.3; delete the
  thread or post a correction reply.
