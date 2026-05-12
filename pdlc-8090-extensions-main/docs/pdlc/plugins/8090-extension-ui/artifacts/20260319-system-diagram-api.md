# 8090 System Diagram API — Discovery & Integration

**Discovered**: 2026-03-19
**Method**: Playwright network capture on 8090 Foundry UI
**Status**: Verified — 3 diagrams created and populated successfully

---

## 1. What Are System Diagrams?

System Diagrams are a distinct **blueprint type** in the 8090 Foundry module. They appear in the Foundry sidebar under their own "System Diagrams" section, between Foundations and Feature Blueprints. They are NOT artifacts — artifacts live in the Overview > Artifacts module and are not visible in the Foundry sidebar.

### Blueprint Categories in Foundry

The `navigator-blueprints` response organizes blueprints into three arrays:

```json
{
  "foundations": [ ... ],
  "system_diagrams": [ ... ],
  "features_tree": [ ... ]
}
```

### Available Diagram Types

The UI offers 4 diagram types when creating a system diagram:

| Type | UI Label | Default Skeleton |
|------|----------|-----------------|
| `system_architecture` | System Architecture | Layered component graph (LR) |
| `erd` | Entity Relationship Diagram | erDiagram with entities |
| `sequence` | Sequence Diagram | sequenceDiagram with participants |
| `custom` | Custom | Generic mermaid graph |

Each type provides a different Mermaid skeleton template and agent instruction preset.

---

## 2. Create System Diagram

### Endpoint

```
POST /foundry/projects/{project_id}/blueprintsv2/diagrams
```

### Auth

| Header | Value |
|--------|-------|
| `Authorization` | `Bearer {cognito_jwt}` |
| `Content-Type` | `application/json` |
| `X-Sofa-Active-Org-Id` | `{organization_id}` |

The `X-Sofa-Active-Org-Id` header is **required**. Without it, the request may fail or create the diagram in the wrong org context. The org ID can be obtained from previous API responses (e.g., artifact creation responses include `organization_id`).

### Request Body

```json
{
  "title": "System Architecture",
  "diagram_skeleton": "```mermaid\ngraph LR\n    subgraph \"Layer 1\"\n        A[Component A]\n    end\n    A --> B\n```",
  "agent_instructions": "Instructions for the Foundry Agent when editing this diagram..."
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `title` | Yes | Display name in the sidebar |
| `diagram_skeleton` | Yes | Initial Mermaid diagram content wrapped in a fenced code block |
| `agent_instructions` | Yes | Prompt text guiding the Foundry Agent for future edits |

### Response

```
200 OK
```

```json
{
  "blueprint_id": "338f27da-4723-4464-8540-1928adb8d40f",
  "title": "System Architecture"
}
```

The `blueprint_id` is the same type of ID used for all blueprints. After creation, the diagram is immediately visible in the Foundry sidebar under "System Diagrams" and can be edited via the standard blueprint PATCH endpoint.

### Diagram Skeleton Format

The `diagram_skeleton` field must be a fenced Mermaid code block:

````
```mermaid
graph LR
    A[Component] --> B[Component]
```
````

Supported Mermaid diagram types:
- `graph LR` / `graph TD` — flowcharts
- `erDiagram` — entity-relationship diagrams
- `sequenceDiagram` — sequence diagrams
- `stateDiagram-v2` — state diagrams

### Agent Instructions Presets

The UI pre-fills agent instructions based on the selected type. These can be customized:

**System Architecture** (default):
> Create a high-level architecture diagram showing the main system components, their relationships, and key technologies. Synthesize system components and their relationships from foundation and feature blueprints. Focus on: Components, layers, services, databases, APIs, message queues, caches, and how they connect.

**Entity Relationship Diagram**:
> Create an entity-relationship diagram showing the main data models, their attributes, and relationships.

**Sequence Diagram**:
> Create a sequence diagram showing the flow of a key process or interaction.

---

## 3. Update System Diagram Content

After creation, system diagrams are regular blueprints. Use the existing blueprint PATCH endpoint:

```
PATCH /foundry/projects/{project_id}/blueprintsv2/{blueprint_id}?reason=blur
```

**Request Body**:
```json
{
  "markdown_text": "# Diagram Title\n\n```mermaid\ngraph LR\n    ...\n```\n\n## Section...",
  "doc_prosemirror": { "type": "doc", "content": [...] }
}
```

The markdown content can include multiple Mermaid diagrams, prose sections, tables, and any other content supported by the blueprint editor. The Foundry editor renders Mermaid blocks as interactive diagrams.

### Using the API Client

```python
import sys; sys.path.insert(0, "lib")
from api_client_8090 import SoftwareFactoryClient

client = SoftwareFactoryClient(token, project_id)

# patch_blueprint handles ProseMirror conversion automatically
resp = client.patch_blueprint(blueprint_id, markdown_content)
```

---

## 4. Read System Diagram

Same as reading any blueprint:

```
GET /foundry/projects/{project_id}/blueprintsv2/{blueprint_id}
```

Or via REST:
```python
import sys; sys.path.insert(0, "lib")
from api_client_8090 import SoftwareFactoryClient

client = SoftwareFactoryClient(token, project_id)
resp = client.get_blueprint("338f27da-...")
```

---

## 5. Delete System Diagram

**Not yet discovered.** The UI has a "Blueprint menu" button next to each diagram in the sidebar which likely contains a delete option. The API endpoint has not been captured.

---

## 6. List System Diagrams

Use the navigator endpoint:

```
GET /foundry/projects/{project_id}/blueprintsv2/navigator-blueprints
```

The `system_diagrams` array in the response contains:

```json
{
  "system_diagrams": [
    {
      "blueprint_id": "338f27da-4723-4464-8540-1928adb8d40f",
      "title": "System Architecture",
      "created": true,
      "is_new": true
    }
  ]
}
```

Or via REST `list_blueprints()` — but note the API response flattens all blueprint types. To distinguish system diagrams from foundations and features, use the navigator endpoint directly.

---

## 7. Implementation Notes

### Relationship to Artifacts

System diagrams and artifacts are **completely separate entities**:

| Aspect | System Diagrams | Artifacts |
|--------|----------------|-----------|
| Module | Foundry | Common (Overview) |
| Sidebar location | Foundry > System Diagrams | Overview > Artifacts |
| Content type | Rich text + Mermaid | File uploads (any type) |
| Editable in-app | Yes (TipTap editor) | No (download only) |
| Agent-aware | Yes (Foundry Agent context) | Yes (if `supported_by_agent`) |
| Creation API | `POST .../blueprintsv2/diagrams` | `POST /common/artifacts` |
| Update API | `PATCH .../blueprintsv2/{id}` | Re-upload only |

### Collaborative Editor (Yjs WebSocket)

System diagrams use the same Yjs collaborative editing layer as regular blueprints. After a REST PATCH, the `collab_sync.py` module should sync to the WebSocket layer using `foundry_document` as the document type segment:

```
wss://api.factory.8090.dev/ws/project/{project_id}/foundry_document/{blueprint_id}?organization_id={org_id}
```

### API Client Integration

The `api_client_8090.py` does **not** currently have a `create_system_diagram()` method. To create diagrams programmatically, use `urllib.request` directly or add a new method:

```python
def create_system_diagram(
    self,
    title: str,
    diagram_skeleton: str,
    agent_instructions: str = "",
) -> ApiResponse:
    """Create a system diagram in the Foundry module."""
    url = (
        f"{API_BASE}/foundry/projects/{self._project_id}"
        f"/blueprintsv2/diagrams"
    )
    body = {
        "title": title,
        "diagram_skeleton": diagram_skeleton,
        "agent_instructions": agent_instructions,
    }
    return self._request("POST", url, json_body=body)
```

---

## 8. Practical Workflow

### Creating and Populating a System Diagram

1. **Create** via `POST .../blueprintsv2/diagrams` with title, Mermaid skeleton, and agent instructions
2. **Extract `blueprint_id`** from the response
3. **Populate** via `PATCH .../blueprintsv2/{blueprint_id}?reason=blur` with full markdown (including Mermaid blocks, prose, tables)
4. **Sync** to collaborative editor via `collab_sync.py` (optional but recommended for immediate editor visibility)

### Example: Full Creation + Population

```python
import json, urllib.request

# Step 1: Create
create_body = json.dumps({
    "title": "System Architecture",
    "diagram_skeleton": "```mermaid\ngraph LR\n    A --> B\n```",
    "agent_instructions": "Architecture overview"
}).encode()

req = urllib.request.Request(
    f"{base}/foundry/projects/{project_id}/blueprintsv2/diagrams",
    data=create_body, method="POST",
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "X-Sofa-Active-Org-Id": org_id,
    }
)
resp = urllib.request.urlopen(req)
blueprint_id = json.loads(resp.read())["blueprint_id"]

# Step 2: Populate with full content
client.patch_blueprint(blueprint_id, full_markdown_content)
```

---

## 9. Discovery Evidence

**Captured via Playwright fetch interceptor** on 2026-03-19:

- **URL clicked**: "Add blueprint" button (`ref=e120`) next to "System Diagrams" section
- **Dialog observed**: "Create System Diagram" modal with Type dropdown, Name textbox, Agent Instructions textarea
- **Type options**: System Architecture, Entity Relationship Diagram, Sequence Diagram, Custom
- **Network request**: `POST /foundry/projects/2839feee-.../blueprintsv2/diagrams`
- **Response**: `200 OK` with `{"blueprint_id": "338f27da-...", "title": "System Architecture"}`
- **Post-create behavior**: UI navigated to the new blueprint, issued `GET` on the blueprint, `GET` on navigator tree, and connected to the Yjs WebSocket for collaborative editing

### Verified Operations

| Operation | Status | Notes |
|-----------|--------|-------|
| Create System Architecture | Verified | `338f27da-4723-4464-8540-1928adb8d40f` |
| Create Custom type | Verified | `ed5f7d97-4767-4e22-90a6-d3e397922463` (SAP Integration) |
| Create ERD type | Verified | `83add1ab-b091-468a-9614-69a525881e3b` (Data Model) |
| PATCH with Mermaid content | Verified | All 3 diagrams populated, render in editor |
| Read via REST | Verified | `list_blueprints()` returns `system_diagrams` array |
| Delete | Not tested | Endpoint unknown |
| Rename | Not tested | Likely via PATCH with title field |
