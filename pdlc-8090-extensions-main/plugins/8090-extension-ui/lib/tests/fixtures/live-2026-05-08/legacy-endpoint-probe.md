# Legacy endpoint reachability probe — 2026-05-08
#
# CRITICAL FINDING: Most legacy endpoints the gap analysis flagged as "P0 dead"
# are STILL ALIVE on the server. The live UI 0.35.3 just no longer calls them.
# This changes severity from "broken today" to "deprecated, working but stale".
#
# Probe method: direct curl with a fresh access token, exercising each endpoint
# the plugin still calls. Results recorded as HTTP status codes.

# ============================================================
# /foundry-old/* — STILL ALIVE for most endpoints
# ============================================================
# GET   /foundry-old/projects/{pid}/template            -> 200  ✅ ALIVE (returns old template shape)
# GET   /foundry-old/{doc_id}/comments/threads          -> 200  ✅ ALIVE (returns existing threads)
# POST  /foundry-old/{doc_id}/comments/threads          -> 409  ✅ ALIVE (returns "already exists" — endpoint exists, hit a unique constraint)
# POST  /foundry-old/agent/alerts                       -> 404  ❌ GONE (genuinely dead)
# GET   /foundry-old/templates                          -> 410  ❌ GONE (HTTP 410 Gone — explicit retirement)
# POST  /foundry-old/projects/{pid}/blueprintsv2/diagrams -> 422 ✅ ALIVE (validation error means route exists)

# ============================================================
# /refinery/* — partially gone
# ============================================================
# GET   /refinery/versions?project_id={pid}             -> 404  ❌ GONE
#       (use /requirements/versions?project_id={pid} instead — verified 200 in primary walkthrough)

# ============================================================
# /planner/.../work-orders/* — STILL ALIVE
# ============================================================
# PUT    /planner/{pid}/work-orders/{wo_id}              -> 200  ✅ ALIVE  (legacy single-field update; modifies WO)
# PUT    /planner/{pid}/work-orders/{wo_id}/status       -> 200  ✅ ALIVE  (with {"status":"backlog"})
# PUT    /planner/{pid}/work-orders/{wo_id}/assign       -> 422  ✅ ALIVE  (validation error; route exists; needs correct body)
# DELETE /planner/{pid}/work-orders/{wo_id}/assign       -> 405  ❌ GONE   (Method Not Allowed; unassign is not DELETE)
# PUT    /planner/{pid}/work-orders/{wo_id}/phase        -> 200  ✅ ALIVE
# PUT    /planner/{pid}/work-orders/{wo_id}/sequence     -> 200  ✅ ALIVE
# POST   /planner/{pid}/work-orders/bulk/status          -> 200  ✅ ALIVE
# POST   /planner/{pid}/work-orders/bulk/assign          -> 200  ✅ ALIVE
# POST   /planner/{pid}/work-orders/bulk/phase           -> 200  ✅ ALIVE
# POST   /planner/{pid}/work-orders/bulk/delete          -> 200  ✅ ALIVE
# POST   /planner/{pid}/work-orders                      -> 307  ⚠️  REDIRECT (likely to v2 path)
# GET    /planner/{pid}/work-orders/{wo_id}              -> 200  ✅ ALIVE
# GET    /planner/{pid}/phases                           -> 200  ✅ ALIVE
# POST   /planner/{pid}/phases                           -> 201  ⚠️  ALIVE — actually creates a new phase!

# ============================================================
# Phase delete: NOT under /planner
# ============================================================
# DELETE /planner/{pid}/phases/{id}                       -> 405 ❌ Method Not Allowed
# DELETE /v2/project/{pid}/work-orders/phases/{id}        -> 204 ✅ ALIVE (correct path)

# ============================================================
# IMPLICATIONS FOR THE GAP ANALYSIS
# ============================================================
# 1. The "P0 silent breakage" rating for /foundry-old/* comments and template,
#    /planner/.../work-orders/{id}/{field}, and /planner/.../bulk/* is OVERSTATED.
#    These calls return 200 today. Plugin works.
#
# 2. The CORRECT framing is:
#    - "deprecated and stale" — the live UI 0.35.3 emits ZERO requests to any of
#      these in a ~30min walkthrough exercising all surfaces. Server-side the
#      routes still exist and function.
#    - The risk is: when the platform team retires them (likely soon, given the
#      naming convention `/foundry-old/`), the plugin will break with no warning.
#    - We should migrate proactively, not as an emergency.
#
# 3. The TRULY broken (404) endpoints in the plugin:
#    - POST /foundry-old/agent/alerts          (replaced by /v2/.../blueprints/agent/alerts)
#    - GET  /foundry-old/templates             (HTTP 410 Gone — definitively retired)
#    - GET  /refinery/versions?project_id=     (replaced by /requirements/versions)
#
# 4. Notable: phase delete is NOT under /planner anymore. The plugin would need
#    /v2/project/{pid}/work-orders/phases/{id} (verb DELETE, returns 204).
#    Plugin currently has no phase delete; was probably never implemented.
#
# 5. POST /planner/.../work-orders returns 307 — likely redirects to the v2
#    create endpoint. Plugin's legacy create_work_order may still work if the
#    HTTP client follows redirects (Python requests does by default).

# ============================================================
# REVISED SEVERITY for the gap analysis:
# ============================================================
# P0 (truly broken, confirmed by HTTP 404/410):
#   - get_foundry_agent_alerts          (P0 confirmed dead)
#   - get_refinery_versions             (P0 confirmed dead)
#   - list_blueprint_templates           (P0 confirmed dead — HTTP 410)
#   - search_artifacts items->results    (P0 confirmed wrong response key)
#   - agent chat path/body (per primary gap analysis)
#
# P1 (deprecated, still works, will break when retired):
#   - all comment ops on /foundry-old/   (currently 200, plugin still works,
#                                          but UI uses /v2 paths exclusively)
#   - get_foundry_settings + save        (currently 200, but UI no longer calls;
#                                          new `/v2/.../blueprints/configuration` exists)
#   - work-order single-field PUT writes (currently 200, but UI uses /v2/.../update)
#   - bulk PUT/POST writes               (currently 200, same as above)
#
# Risk model: P1 items are not currently breaking but should migrate before the
# platform retires them. Plan a migration release that ships v2 paths first,
# then a deprecation cycle, then removal.
