# PATCH /v2/project/{pid}/work-orders/{wo_id}/description
#
# Description editing is NOT in the v2 op envelope; it's a dedicated PATCH endpoint.
# Captured from UI when right-panel description was edited.

REQUEST headers:
  Content-Type: application/json

REQUEST body:
{
  "content_markdown": "## Summary\n\nCreate REST endpoints...",
  "content_prosemirror": {
    "type": "doc",
    "content": [
      {"type":"heading","attrs":{"level":2},"content":[{"type":"text","text":"Summary"}]},
      ...
    ]
  },
  "save_source": "Repair",
  "agent_name": null
}

# Field semantics (verified 2026-05-08 against live v0.35.3 via direct probe;
# see .agents/work/20260508_1508-description-patch-probe.json):
# - content_markdown: REQUIRED. Markdown serialization (server stores both forms).
# - content_prosemirror: REQUIRED. ProseMirror JSON tree (canonical for the editor).
# - save_source: enum — server accepts EXACTLY these three literals:
#                  "UserEdit"   — human keystroke / interactive save
#                  "AgentEdit"  — agent-driven write (must set agent_name)
#                  "Repair"     — auto-save sync from prosemirror reconciliation
#                Older docs cited "User"/"Agent"; those are rejected with a
#                literal_error in v0.35.3. The plugin defaults to "UserEdit".
# - agent_name: string|null. When save_source="AgentEdit", set to the agent
#                identifier (e.g. "work-orders-agent"). Otherwise null.

RESPONSE 200: (likely returns updated WO detail; not captured exhaustively)

# Implication for plugin:
# - update_work_order_description() converts the caller's markdown to a
#   ProseMirror doc and sends BOTH content_markdown and content_prosemirror.
#   The "send only markdown" shortcut is NOT supported — server returns 422
#   missing-required-field for the absent prosemirror tree (verified
#   2026-05-08 probe).
# - Read/write key asymmetry: GET .../work-orders/{id} returns
#   description_markdown / description_json; PATCH .../description requires
#   content_markdown / content_prosemirror. Do not assume symmetry.
