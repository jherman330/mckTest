# API Client Types

> Read the smallest relevant symbol definition before using 8090 API client
> types. Do not load whole runtime files to confirm one field name.

## Symbol-Level Read Before Write

Before instantiating, inspecting, or pattern-matching an API client type, read
the exact class, dataclass, property, or constant definition. Do not guess
attribute names.

Key types and their source files:

| Type | File | Read |
|------|------|------|
| `ApiResponse` | `lib/api_client_8090.py` | `ApiResponse` class only |
| `SaveResult` | `lib/artifact_writer.py` | `SaveResult` dataclass only |
| `AuthResult` | `lib/cognito_auth.py` | `AuthResult` dataclass only |
| `GroupedWorkOrderResponse` | `lib/_mixin_work_orders.py` | dataclass and `.work_orders` only |

## Common Gotchas

**Applies to:** All code using ApiResponse or SaveResult

**Rule:**
- `ApiResponse.status` — NOT `.status_code` (raises `AttributeError` with hint)
- `ApiResponse.body` — NOT `.text` or `.content` (raises `AttributeError` with hint)
- `SaveResult.success` — NOT `.status` (field does not exist)
- `ArtifactWriter(client, validate=False)` — validation is off by default
- `ArtifactWriter.save()` returns `SaveResult`, not `ApiResponse`

## v2 Operation Types

| Type | File | Key Fields |
|------|------|------------|
| `WOOperationType` | `lib/_mixin_work_orders.py` | Read only the `WOOperationType` class |
| `Label` | API schema | `.id`, `.title`, `.color`, `.usage_count` |
| `DocumentVersion` | API schema | `.id`, `.version_number`, `.version_name`, `.attribution` |
| `Phase` | API schema | `.id`, `.number`, `.name`, `.start_date`, `.end_date` |
| `BlueprintTemplate` | API schema | `.id`, `.name`, `.description`, `.template` |

**Rule:** Import `WOOperationType` from `api_client_8090` for operation type
constants. Use the class attributes (e.g. `WOOperationType.ADD_BLOCKED_BY`)
rather than raw strings for IDE autocompletion and grep-ability.

## Context Discipline

Search for `class ApiResponse`, `class SaveResult`,
`class GroupedWorkOrderResponse`, or `class WOOperationType`, then read a narrow
range around that symbol. Read helper/property code only if the symbol delegates
there. Avoid tests and lockfiles for type confirmation.

## Mapping Key Convention

**Applies to:** Sync mapping files (`.sync-mapping.json`)

**Rule:** Use `blueprint_id` in all new mapping entries. Legacy files may
contain `bp_id` which is read for backward compatibility, but never write
new `bp_id` keys.
