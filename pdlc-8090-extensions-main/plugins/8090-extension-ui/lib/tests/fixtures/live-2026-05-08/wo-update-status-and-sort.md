# POST /v2/project/{pid}/work-orders/update — drag WO from Backlog → Ready (board view)

REQUEST:
{
  "request_id": "4b21b181-d092-417b-9771-42edc699f999",
  "actor": {
    "actor_type": "User",
    "actor_id": "a8d1f390-8001-7065-34a4-059c13e7b2d3"
  },
  "operations": [
    {
      "operation_id": "01a8affa-27c1-4875-bdf3-9f9fa3d894a3",
      "operation_type": "UpdateStatus",
      "target": {"work_order_id": "da9c44d2-ecff-45ae-a115-f3cff319d2d9"},
      "patch": {"status": "ready"}
    },
    {
      "operation_id": "3b62be6b-67ab-4e59-bb78-497574e287b9",
      "operation_type": "UpdateSortOrder",
      "target": {"work_order_id": "da9c44d2-ecff-45ae-a115-f3cff319d2d9"},
      "patch": {"after_id": "a260f263-bd10-4525-b2f9-f1c2b35118c4",
                "before_id": "c5c7ba78-e592-4a16-be49-c0aeb5452f7e"}
    }
  ]
}

RESPONSE 200:
{
  "request_id": "4b21b181-d092-417b-9771-42edc699f999",
  "status": "Succeeded",
  "results": [
    {"operation_id": "01a8affa-...", "operation_type": "UpdateStatus", "status": "succeeded",
     "work_order_id": "da9c44d2-...", "message": null},
    {"operation_id": "3b62be6b-...", "operation_type": "UpdateSortOrder", "status": "succeeded",
     "work_order_id": "da9c44d2-...", "message": null}
  ]
}

# CRITICAL FINDINGS:
# 1. Status values are LOWERCASE strings: "ready", "backlog", "in_progress", "completed" (verify others)
# 2. UpdateSortOrder uses RELATIVE positioning: {after_id, before_id} — NOT a fractional string sort key.
#    Either or both can be null when at list edges (verify).
# 3. Top-level body has request_id (client-generated UUID), actor {actor_type, actor_id}, operations[]
# 4. Each op has operation_id (client UUID), operation_type, target {work_order_id}, patch {...}
# 5. Server echoes request_id and per-operation status (succeeded|failed) + message.
# 6. Status field is "Succeeded" (capitalized) at top level vs "succeeded" per op — server convention.
