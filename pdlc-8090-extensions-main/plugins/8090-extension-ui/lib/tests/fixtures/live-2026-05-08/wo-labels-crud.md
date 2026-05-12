# Work-order labels CRUD on /v2/project/{pid}/work-orders/labels
# Verified by direct API probes (UI button click was unreliable).

# CREATE
POST /v2/project/{pid}/work-orders/labels
Body: {"title": "<string>", "color": "<enum>"}
  color enum: gray | brown | orange | yellow | green | blue | purple | pink | red
  (NOT hex codes — plugin must NOT pass "#5B6CFF" or similar)
Response 200:
  {"id":"<uuid>", "title":"...", "color":"...", "archived_at": null,
   "created_at":"<iso8601>", "usage_count": 0}

# RENAME / RECOLOR
PATCH /v2/project/{pid}/work-orders/labels/{label_id}
Body: {"title": "<string>?", "color": "<enum>?"}   # both optional
Response 200: full label object

# DELETE
DELETE /v2/project/{pid}/work-orders/labels/{label_id}
Response: 204 No Content

# LIST
GET /v2/project/{pid}/work-orders/labels?archived=<bool>&offset=<int>&limit=<int>&search=<text>?
  - archived: defaults false; UI sends it explicitly
  - offset, limit: paginated (UI default 25 in detail panel, 10 in some others)
  - search: substring match on title (lowercase). When typing in the label
    combobox, UI fires this with each keystroke (debounced).
Response 200:
  {"labels":[{...}], "total_count": int, "page": int, "page_size": int}

# Plugin gap (P0): _mixin_work_orders.list_labels does not expose archived/search.
# Plugin gap (P1): no rename_label or update_label_color helper.
# Plugin gap: Color must validate against the 9-value enum BEFORE sending — passing
#             a hex like "#5B6CFF" returns 422. Add a Literal type.
