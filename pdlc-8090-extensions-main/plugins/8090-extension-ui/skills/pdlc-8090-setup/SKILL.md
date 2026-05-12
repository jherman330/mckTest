---
name: 8090-setup
description: |
  Read and write 8090 Software Factory project settings. Configures
  Requirements writing instructions, Blueprints configuration, and
  Work Orders extraction strategies via the REST API.
  Triggers: "setup 8090 project", "configure 8090", "push agent
  instructions to 8090", "initialize 8090 settings", "read 8090
  settings", "show settings", "update settings", "diff settings",
  "compare settings", "reset settings", "8090 setup",
  "configure refinery", "configure foundry", "configure planner",
  "push instructions", "sync settings".
disable-model-invocation: false
---

# 8090 Project Setup Skill

> **Prerequisite**: Complete the pdlc-8090-sync session bootstrap before
> any operation. This skill extends the sync skill — it requires the
> same credentials, project UUID, and API client initialization.

Configure 8090 Software Factory project settings via the REST API.
Reads current settings, compares against recommended configurations
from `agent-roles/` reference docs, and pushes updates with user
approval.

**Terminology:** Requirements, Blueprints, and Work Orders are canonical.
Refinery, Foundry, and Planner remain legacy setting/API names and accepted
user synonyms.

## Session Bootstrap (MANDATORY)

Follow the **Session Bootstrap** section from the `pdlc-8090-sync` SKILL.md.
All the same prerequisites apply: API staleness check, boot, auth,
preflight, and changelog monitoring.

After bootstrap, initialize the client as documented in `pdlc-8090-sync`:

```python
from api_client_8090 import SoftwareFactoryClient
client = SoftwareFactoryClient(token, project_id, org_id=org_id)
```

---

## Operations

### 1. Read Current Settings

Read the current settings from all three artifact surfaces. The API method
names still use legacy surface names:

```python
refinery = client.get_refinery_settings()
blueprints = client.get_blueprint_configuration()
planner = client.get_planner_settings()
```

**Requirements settings** (legacy/API: Refinery) include:
- `overview_document_writing_instructions` — agent instructions for overview docs
- `overview_document_initial_content` — markdown scaffold for new overview docs
- `feature_document_writing_instructions` — agent instructions for feature docs
- `feature_document_initial_content` — markdown scaffold for new feature docs

**Blueprints settings** (legacy/API: Foundry) include:
- `general_agent_instructions` — project-wide Blueprints agent guidance
- `categories[]` — per-category configuration objects
- `categories[].agent_instructions` — category-specific agent guidance
- `categories[].default_content` — markdown scaffold for new blueprints in that category
- `categories[].blueprint_class` — `CUSTOM` or `FEATURE`

**Work Orders settings** (legacy/API: Planner) include:
- `current_scoping_instructions` — how to scope/break down work orders
- `current_title_instructions` — how to format work order titles
- `current_description_instructions` — what to include in descriptions

### 2. Compare Against Recommended Settings

The recommended settings are in the `8090-pdlc-artifacts` plugin:

- `plugins/8090-pdlc-artifacts/references/agent-roles/refinery-agent.md`
- `plugins/8090-pdlc-artifacts/references/agent-roles/foundry-agent.md`
- `plugins/8090-pdlc-artifacts/references/agent-roles/planner-agent.md`

Read these files and compare their content against the current settings.
Show a diff to the user highlighting:
- Fields that differ from the recommended configuration
- Fields that are empty but have recommended content
- Fields that match (no action needed)

### 3. Push Settings to 8090

**CRITICAL**: Always show the diff to the user and get explicit approval
before writing to 8090. Never push without confirmation.

> **Response handling:** All save/reset methods return `ApiResponse`. Use
> `resp.ok` (bool) for success checks and `resp.json()` for the parsed
> body. `ApiResponse` does not expose `status_code` or `body` directly.

```python
# Requirements (legacy/API: Refinery) — partial update, send only changed fields
resp = client.save_refinery_settings(
    overview_writing_instructions="...",
    feature_writing_instructions="...",
    feature_initial_content="...",
)

# Blueprints (legacy/API: Foundry) — v0.35.3 per-category configuration
current = client.get_blueprint_configuration().json()
resp = client.update_blueprint_configuration(
    general_agent_instructions="...",
)

resp = client.update_blueprint_category(
    category_id="...",
    agent_instructions="...",
    default_content="...",
)

# Work Orders (legacy/API: Planner) — partial update
resp = client.save_planner_settings(
    scoping_instructions="...",
    title_instructions="...",
    description_instructions="...",
)
```

### 4. Reset to Platform Defaults

If the user wants to revert to factory defaults:

```python
client.reset_refinery_settings()
client.reset_planner_settings()
```

Blueprints configuration (legacy/API: Foundry) does not have a reset
endpoint. Revert by reading `get_blueprint_configuration()`, then
patching `general_agent_instructions`, `category_updates`, or
`category_order` back to the desired values.

### 5. Custom Skills Management

List, create, update, and delete custom skills per module:

```python
skills = client.get_custom_skills("foundry")
client.create_custom_skill({"name": "...", "module": "foundry", "prompt": "..."})
client.update_custom_skill(skill_id, {"name": "...", "prompt": "..."})
client.delete_custom_skill(skill_id)
```

### 6. Agent Hooks Management

List and toggle agent hooks:

```python
hooks = client.list_agent_hooks()
client.toggle_agent_hook("blueprint_code_analysis", enabled=True)
client.run_agent_hook("blueprint_code_analysis")
```

---

## Safety Guardrails

1. **Always read before write** — fetch current settings before proposing
   changes so the diff is accurate.
2. **Show diff, get approval** — never push settings without showing the
   user what will change and receiving explicit confirmation.
3. **Blueprints configuration is per-category** — do not use the retired
   legacy template PUT. Read `get_blueprint_configuration()` first, then
   patch only the intended `general_agent_instructions`, `category_updates`,
   or `category_order` fields.
4. **Work Orders field name asymmetry** — the GET response uses
   `current_scoping_instructions` but the PUT body uses
   `scoping_instructions` (no `current_` prefix).
5. **Foundation blueprints are read-only after init** — the API may
   accept changes to foundation blueprint definitions, but the UI warns
   that they cannot be edited after project initialization. Warn the user
   if they attempt to modify foundations.

---

## API Surface Map

| Operation | Method | Endpoint |
|-----------|--------|----------|
| Read Requirements (legacy/API: Refinery) | `get_refinery_settings()` | `GET /v2/project/{pid}/requirements/configuration` |
| Write Requirements (legacy/API: Refinery) | `save_refinery_settings(...)` | `PUT /v2/project/{pid}/requirements/configuration` |
| Reset Requirements (legacy/API: Refinery) | `reset_refinery_settings()` | `POST /v2/project/{pid}/requirements/configuration/reset` |
| Read Blueprints (legacy/API: Foundry) | `get_blueprint_configuration()` | `GET /v2/project/{pid}/blueprints/configuration` |
| Write Blueprints configuration | `update_blueprint_configuration(...)` | `PATCH /v2/project/{pid}/blueprints/configuration` |
| Write Blueprint category | `update_blueprint_category(id, ...)` | `PATCH /v2/project/{pid}/blueprints/configuration` |
| Read Work Orders (legacy/API: Planner) | `get_planner_settings()` | `GET /planner/{pid}/extraction-config` |
| Write Work Orders (legacy/API: Planner) | `save_planner_settings(...)` | `PUT /planner/{pid}/extraction-config` |
| Reset Work Orders (legacy/API: Planner) | `reset_planner_settings()` | `POST /planner/{pid}/extraction-config/reset` |
| List Templates | `list_extraction_templates()` | `GET /planner/extraction-templates` |
| List Skills | `get_custom_skills(module)` | `GET /v2/project/{pid}/custom-skills?module={m}` |
| Create Skill | `create_custom_skill(data)` | `POST /v2/project/{pid}/custom-skills` |
| Update Skill | `update_custom_skill(id, data)` | `PUT /v2/project/{pid}/custom-skills/{id}` |
| Delete Skill | `delete_custom_skill(id)` | `DELETE /v2/project/{pid}/custom-skills/{id}` |
| List Hooks | `list_agent_hooks()` | `GET /v2/project/{pid}/agent-hooks` |
| Toggle Hook | `toggle_agent_hook(id, enabled)` | `PATCH /v2/project/{pid}/agent-hooks/{id}/enabled` |
| Run Hook | `run_agent_hook(id)` | `POST /v2/project/{pid}/agent-hooks/{id}/run` |
