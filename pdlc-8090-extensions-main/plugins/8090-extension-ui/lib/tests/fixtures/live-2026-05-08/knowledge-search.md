# POST https://api.factory.8090.dev/common/knowledge-search
# (multi-type, default — what the search modal sends with no chip selected)
REQUEST:
{"filters":{"project_id":"<pid>","search_text":"<query>","entity_configs":[{"entity_type":"requirements_document"},{"entity_type":"blueprint_document"},{"entity_type":"work_order"},{"entity_type":"feedback_item"},{"entity_type":"feedback_theme"},{"entity_type":"artifact"}],"limit":15}}

# (single-type, when a filter chip is active)
REQUEST:
{"filters":{"project_id":"<pid>","search_text":"<query>","entity_configs":[{"entity_type":"blueprint_document"}],"limit":15}}

# Entity types (chip → entity_type):
#   Artifacts    -> artifact
#   Requirements -> requirements_document
#   Blueprints   -> blueprint_document
#   Work Orders  -> work_order
#   Feedback     -> feedback_item AND feedback_theme

RESPONSE 200 (no results):
{"results":[],"total_count":0,"counts_by_type":{"requirements_document":0,"blueprint_document":0,"work_order":0,"feedback_item":0,"feedback_theme":0,"artifact":0}}

# Headers required: Authorization Bearer <jwt>; Content-Type application/json.
