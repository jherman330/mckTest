# MCP Context Assembly Adapter

This adapter maps the shared
`pdlc-8090-context-assembly` contract to 8090 MCP tools. Use it with
`plugins/8090-pdlc-artifacts/references/work-order-context-assembly.md` and
`plugins/8090-pdlc-artifacts/references/work-order-context-adapter-contract.md`.

## Transport

`transport = "mcp"`

MCP reads are preferred inside `pdlc-8090-execute` because the MCP server
exposes Work Orders, Requirements, and Blueprints directly without requiring
REST session bootstrap.

## Operation Mapping

| Shared operation | MCP behavior |
|------------------|--------------|
| `resolve_work_order(ref)` | Use `read_work_order` for numbers/UUIDs. Use `search_work_orders` for descriptions and ask the user when matches are ambiguous. |
| `read_work_order_detail(work_order_id)` | Use `read_work_order`; preserve `wo_id`, `wo_number`, `title`, `status`, `blueprint_ids`, and `requirement_document_ids`. |
| `list_linked_contexts(detail)` | Convert `requirement_document_ids` to Requirement links and `blueprint_ids` to Blueprint links. |
| `read_requirement(requirement_id)` | Use `read_requirement` and normalize the full returned content to the shared artifact envelope. |
| `read_blueprint(blueprint_id)` | Use `read_blueprint` and normalize the full returned content to the shared artifact envelope. |
| `search_requirements(query)` | Use `search_requirements` or `list_requirements` when needed for fallback resolution. |
| `search_blueprints(query)` | Use `search_blueprints` or `list_blueprints`; required for resolving `@BlueprintName` mentions. |
| `read_text_artifacts(query)` | Not currently a primary MCP execution surface; record unsupported artifact reads as adapter limitations unless MCP artifact tools are installed. |
| `record_source_provenance(source)` | Use strings such as `MCP read_work_order(WO-109)`, `MCP read_requirement(<id>)`, and `MCP read_blueprint(<id>)`. |

## Linked Context Extraction

The MCP Work Order payload exposes upstream documents through:

- `requirement_document_ids`
- `blueprint_ids`

These are semantic links even though their field names differ from the REST
adapter's `linked_contexts` shape.

## Status And Writes

MCP write operations remain local to `pdlc-8090-execute`:

- `edit_work_orders` may set execution status when the user is implementing.
- `complete_work_order` may be called only after all phase certifications,
  review verdicts, test evidence, and user approval are present.

Do not use this adapter to push Requirements or Blueprints. Use the installed
sync transport for those writes.

## Adapter Limitations

- Relationship, dependency, and linked pull request metadata may be absent from
  MCP Work Order payloads.
- Text artifact reads are not guaranteed unless the MCP server exposes artifact
  tools.
- The shared protocol's quality and `@BlueprintName` rules still apply even
  when MCP payloads are narrower than REST detail payloads.
