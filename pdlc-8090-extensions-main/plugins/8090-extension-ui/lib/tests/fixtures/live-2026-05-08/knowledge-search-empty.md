REQUEST POST https://api.factory.8090.dev/common/knowledge-search
{"filters":{"project_id":"10647487-1e3c-48c9-bb40-e52672205321","search_text":"memory","entity_configs":[{"entity_type":"requirements_document"},{"entity_type":"blueprint_document"},{"entity_type":"work_order"},{"entity_type":"feedback_item"},{"entity_type":"feedback_theme"},{"entity_type":"artifact"}],"limit":15}}

RESPONSE 200
{"results":[],"total_count":0,"counts_by_type":{"requirements_document":0,"blueprint_document":0,"work_order":0,"feedback_item":0,"feedback_theme":0,"artifact":0}}
