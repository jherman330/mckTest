# work-orders/update — complete operation_type enum + patch shapes
# Captured by:
#   1. UI walkthrough (drag, assign, phase, description)
#   2. Direct API probes (intentionally invalid patches to discover required fields)
#   3. Server validation error messages (which expose the enum exhaustively)

# ----------------------------------------------------------------
# All operation_type values (server enum):
# ----------------------------------------------------------------
# CreateWorkOrder, UpdateTitle, UpdateStatus, SetType, ClearType,
# SetPhase, ClearPhase, SetAssignee, ClearAssignee,
# SetParent, ClearParent,
# AddBlockedBy, RemoveBlockedBy, ReplaceBlockedBy,
# LinkArtifacts, UnlinkArtifact,
# LinkBlueprints, UnlinkBlueprint,
# LinkRequirements, UnlinkRequirement,
# LinkLabels, UnlinkLabel,
# UpdatePriority,
# UpdateSortOrder

# NOT in the envelope (use a different endpoint):
# - description: PATCH /v2/.../work-orders/{wo_id}/description (see wo-description-patch.json)

# ----------------------------------------------------------------
# Envelope (top-level body):
# ----------------------------------------------------------------
# {
#   "request_id": "<client uuid>",
#   "actor": {"actor_type": "User", "actor_id": "<user uuid>"},
#   "operations": [
#     {
#       "operation_id": "<client uuid>",
#       "operation_type": "<from enum>",
#       "target": {"work_order_id": "<wo uuid>"},
#       "patch": { ...op-specific... }
#     }
#   ]
# }
#
# Response:
# {
#   "request_id": "<echoed>",
#   "status": "Succeeded" | "Failed",   // capital S/F
#   "results": [
#     {
#       "operation_id": "<echoed>",
#       "operation_type": "<echoed>",
#       "status": "succeeded" | "failed" | "invalid",   // lowercase
#       "work_order_id": "<echoed>",
#       "message": null | "<error reason>"
#     }
#   ]
# }
# Note: top-level status="Succeeded" only if ALL ops succeeded; if ANY op
# is invalid/failed, top-level is "Failed" but other ops still apply.

# ----------------------------------------------------------------
# Per-op patch schemas (verified by probing):
# ----------------------------------------------------------------
{
  "UpdateTitle":          {"patch": {"title": "<string>"}},
  "UpdateStatus":         {"patch": {"status": "<enum: backlog|ready|in_progress|in_review|blocked|completed>"}},
  "UpdatePriority":       {"patch": {"priority": "<enum: urgent|high|medium|low|no_priority>"}},
  "SetType":              {"patch": {"type": "<enum: build|fix|requirements|blueprint|artifact|other>"}},
  "ClearType":            {"patch": {}, "note": "REJECTED at runtime: 'Clearing work order type is not allowed. Use SetType to change the type.' Op exists in enum but server forbids it."},
  "SetPhase":             {"patch": {"phase_id": "<phase uuid>"}},
  "ClearPhase":           {"patch": {}},
  "SetAssignee":          {"patch": {"user_id": "<user uuid>"}},
  "ClearAssignee":        {"patch": {}},
  "SetParent":            {"patch": {"parent_id": "<wo uuid>"}},
  "ClearParent":          {"patch": {}},
  "AddBlockedBy":         {"patch": {"blocker_work_order_id": "<wo uuid>"}},
  "RemoveBlockedBy":      {"patch": {"blocker_work_order_id": "<wo uuid>"}, "note": "inferred — not directly probed"},
  "ReplaceBlockedBy":     {"patch": {"blocker_work_order_ids": ["<wo uuid>"]}, "note": "inferred from name"},
  "LinkArtifacts":        {"patch": {"artifact_ids": ["<uuid>", "..."]}},
  "UnlinkArtifact":       {"patch": {"artifact_id": "<uuid>"}, "note": "singular — pattern: Link<plural> with array, Unlink<singular> with single id"},
  "LinkBlueprints":       {"patch": {"blueprint_ids": ["<uuid>", "..."]}},
  "UnlinkBlueprint":      {"patch": {"blueprint_id": "<uuid>"}},
  "LinkRequirements":     {"patch": {"requirements_document_ids": ["<uuid>", "..."]}},
  "UnlinkRequirement":    {"patch": {"requirements_document_id": "<uuid>"}, "note": "inferred"},
  "LinkLabels":           {"patch": {"label_ids": ["<uuid>", "..."]}},
  "UnlinkLabel":          {"patch": {"label_id": "<uuid>"}},
  "UpdateSortOrder":      {"patch": {"after_id": "<wo uuid|null>", "before_id": "<wo uuid|null>"},
                           "note": "Relative positioning. NOT a fractional sort key. after_id and before_id are sibling work_order_ids; either can be null when at list edges."},
  "CreateWorkOrder":      {"patch": "TBD — not probed in this pass; use create_work_order_v2 method which already targets a different endpoint"}
}

# ----------------------------------------------------------------
# Asymmetry alert:
# - LinkLabels uses {label_ids: [..]} (plural array)
# - UnlinkLabel uses {label_id: <uuid>} (singular)
# - Same for Blueprints, Artifacts, Requirements
# This is a real server-side asymmetry, NOT a bug to mirror in the plugin.
# Implication: plugin helpers should accept lists for both link AND unlink
# but issue one Unlink<X> op per id when called with a list.
