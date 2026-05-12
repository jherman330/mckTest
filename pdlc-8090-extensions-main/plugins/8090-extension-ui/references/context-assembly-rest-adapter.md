# REST Context Assembly Adapter

This adapter maps the shared
`pdlc-8090-context-assembly` contract to the `8090-extension-ui` REST API
client. Use it with
`plugins/8090-pdlc-artifacts/references/work-order-context-assembly.md` and
`plugins/8090-pdlc-artifacts/references/work-order-context-adapter-contract.md`.

## Transport

`transport = "rest"`

All operations must use `plugins/8090-extension-ui/lib/api_client_8090.py`.
Do not bypass the client with MCP tools, browser automation, direct HTTP, or
clipboard/manual API calls.

## Required Guardrails

Before REST context assembly:

1. Resolve plugin path through `8090-client-initialization.md`.
2. Run `scripts/api_staleness_check.py`.
3. Run session boot through `lib/boot.py`.
4. Verify Cognito auth, readiness, and REST liveness.
5. Preserve ProseMirror/markdown sanitization for fetched editor content.

## Operation Mapping

| Shared operation | REST client behavior |
|------------------|----------------------|
| `resolve_work_order(ref)` | Use `list_work_orders_grouped()` to find number/title matches, `get_work_order()` for UUIDs, then confirm with `get_work_order_detail()`. |
| `read_work_order_detail(work_order_id)` | Use `get_work_order_detail(work_order_id)` as the canonical detail source. |
| `list_linked_contexts(detail)` | Extract `detail["linked_contexts"]`; do not use deprecated planner `blueprint_id` fields. |
| `read_requirement(requirement_id)` | Use `get_requirement(requirement_id)`. Normalize `content_markdown` when present. |
| `read_blueprint(blueprint_id)` | Use `get_blueprint(blueprint_id)`. Normalize `content_markdown` or `markdown_text`. |
| `search_requirements(query)` | Use `list_requirements_tree()` plus client-side filtering, or existing search helpers where available. |
| `search_blueprints(query)` | Use `list_blueprints()` plus client-side filtering, or existing search helpers where available. |
| `read_text_artifacts(query)` | Use `list_artifacts(name=...)`, `get_artifact()`, and `download_artifact()` for `supported_by_agent` or text-readable artifacts. |
| `record_source_provenance(source)` | Use strings such as `REST get_work_order_detail(<id>)`, `REST get_requirement(<id>)`, and `REST download_artifact(<id>)`. |

## Linked Context Extraction

`get_work_order_detail().linked_contexts` is the canonical source for linked
Requirements, Blueprints, and artifacts.

Preserve when present:

- `context_type`
- `context_entity_id`
- `context_entity_title`
- `artifact_type`
- `file_type`
- parent/child relationships
- blocking and blocked-by dependencies
- linked pull request metadata

## Read-Only Pull Versus Execution Context

- `pull WO-<n>` loads and summarizes context for the conversation.
- `implement/work on WO-<n>` uses shared context assembly to create durable
  `.agents/work/wo-execution/WO-<n>/` state before planning and implementation.

Do not write execution state for a read-only pull unless the user explicitly
requests execution-ready context.

## Adapter Limitations

- Search fallbacks depend on tree/list APIs and may be less precise than linked
  context ids.
- Binary artifacts are reported as `unreadable` unless `download_artifact()`
  returns safe text content.
- REST bootstrap or staleness failure blocks implementation context assembly
  until the user explicitly accepts the documented risk.
