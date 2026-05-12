# Blueprint: Rename Operations — Artifacts & Features

## Overview

Rename operations for artifacts and features in 8090 Software Factory.
Both REST endpoints are fully implemented across all layers: API client,
ArtifactWriter, pdlc-8090-sync skill, CLI tooling, and tests.

Delete operations are **intentionally excluded** — deletions are destructive,
irreversible, and must be performed by a human via the 8090 website.

### History

Reverse-engineered via Playwright network interception against the live
8090 Software Factory UI (2026-03-21). Implemented across all phases.

---

## Scope

| Implemented | Out of Scope |
|-------------|--------------|
| `rename_artifact()` in API client | Any delete operations |
| `rename_feature()` in API client | Content editing (covered elsewhere) |
| CAPABILITIES dict entries | API key update (by-design limitation) |
| `ArtifactWriter.rename()` method | Feedback update (by-design limitation) |
| pdlc-8090-sync skill triggers + guardrails | |
| `scripts/rename.py` CLI wrapper | |
| `lib/tests/test_api_client_rename.py` | |

---

## Phase 1: API Client Methods

### 1.1 Add `rename_artifact` to `SoftwareFactoryClient`

**File:** `plugins/8090-extension-ui/lib/api_client_8090.py`

**Endpoint (confirmed):**
```
PATCH /common/artifacts/{artifact_id}/name
Body: {"name": "new-filename.md"}
```

**Method:**
```python
def rename_artifact(self, artifact_id: str, name: str) -> ApiResponse:
    """Rename an artifact (file or folder)."""
    url = f"{API_BASE}/common/artifacts/{artifact_id}/name"
    return self._request("PATCH", url, {"name": name})
```

**Behavior notes:**
- Works for both `file` and `folder` artifact types (shared endpoint)
- `updated_at` timestamp advances on rename
- No `project_id` query param needed (artifact ID is globally unique)
- Returns the full artifact object on 200

### 1.2 Add `rename_feature` to `SoftwareFactoryClient`

**File:** `plugins/8090-extension-ui/lib/api_client_8090.py`

**Endpoint (confirmed via Playwright, rename + revert executed):**
```
PATCH /v2/project/{project_id}/requirements/feature-node/{node_id}/rename
Body: {"title": "New Feature Name"}
```

**Method:**
```python
def rename_feature(self, node_id: str, title: str) -> ApiResponse:
    """Rename a feature node.

    Cascades to the linked requirement document title and blueprint title.
    The node_id is the feature node UUID from the requirements tree
    (NOT the requirements_document_id).
    """
    url = (
        f"{API_BASE}/v2/project/{self._project_id}"
        f"/requirements/feature-node/{node_id}/rename"
    )
    return self._request("PATCH", url, {"title": title})
```

**Behavior notes:**
- `node_id` is the feature node UUID from `GET /v2/project/{pid}/requirements/document/tree`, NOT the `requirements_document_id`
- Renaming cascades: updates the linked requirement document title AND the linked blueprint title
- This cascade is server-side; the client only sends one request

### 1.3 Update CAPABILITIES dict

Add two new entries to `SoftwareFactoryClient.CAPABILITIES`:

```python
("write", "artifact_rename"): "rename_artifact",
("write", "feature_rename"): "rename_feature",
```

These use the `"write"` verb (not `"update"`) to stay consistent with the
existing convention where `"write"` covers both create and modify operations.

---

## Phase 2: ArtifactWriter Integration

### 2.1 Add rename routing to `ArtifactWriter`

**File:** `plugins/8090-extension-ui/lib/artifact_writer.py`

Extend the `save()` method's match statement to handle rename operations.
Two approaches to consider:

**Option A — New `artifact_type` values:**

Add `"artifact_rename"` and `"feature_rename"` as new `artifact_type` values
in the `save()` match statement:

```python
case "artifact_rename":
    result = self._client.rename_artifact(
        artifact_id=kwargs["artifact_id"],
        name=kwargs["name"],
    )
case "feature_rename":
    result = self._client.rename_feature(
        node_id=kwargs["node_id"],
        title=kwargs["title"],
    )
```

**Option B — Dedicated `rename()` method:**

Add a separate `ArtifactWriter.rename()` method that doesn't go through
`save()`, since renaming is semantically different from content saves:

```python
def rename(self, entity_type: str, **kwargs: Any) -> dict[str, Any]:
    match entity_type:
        case "artifact":
            return self._client.rename_artifact(
                artifact_id=kwargs["artifact_id"],
                name=kwargs["name"],
            )
        case "feature":
            return self._client.rename_feature(
                node_id=kwargs["node_id"],
                title=kwargs["title"],
            )
        case _:
            raise ValueError(f"Unsupported rename entity: {entity_type}")
```

**Recommendation:** Option B. Renaming has no ProseMirror conversion, no
collab sync, and no content validation — it shares none of `save()`'s
pipeline. A separate method keeps concerns clean and avoids overloading
`artifact_type` with operation semantics.

---

## Phase 3: Sync Skill Exposure

### 3.1 Update the pdlc-8090-sync SKILL.md

**File:** `plugins/8090-extension-ui/skills/pdlc-8090-sync/SKILL.md`

Add a new section documenting rename operations. The skill should:

1. Accept natural-language triggers like "rename artifact", "rename feature"
2. Resolve the target entity (artifact ID or feature node ID)
3. Call `ArtifactWriter.rename()` or the API client directly
4. Report the result including cascade effects for feature renames

**Trigger phrases to add:**
- "rename artifact", "rename file", "rename folder"
- "rename feature"
- "change artifact name", "change feature name"

**Guardrails:**
- Feature rename cascades to requirement doc and blueprint titles — the skill
  must warn the user about this before executing
- Artifact rename: no cascade, straightforward operation

### 3.2 Feature node ID resolution

The existing skill reads requirement document IDs and blueprint IDs via the
REST API. Feature node IDs are a different identifier — they come from the
requirements tree endpoint:

```
GET /v2/project/{pid}/requirements/document/tree
```

The `list_requirements_tree()` method already exists in the API client
(lines 446–452). The skill should use this to resolve a feature name to its
`node_id` before calling `rename_feature()`.

**Implementation note:** The tree response structure needs to be documented.
Each node in the tree has an `id` (the node_id), a `title`, and linked
`requirements_document_id` / `blueprint_id` fields. The skill should present
the tree to the user for disambiguation if multiple features match a partial
name.

---

## Phase 4: CLI Wrapper

### 4.1 Add a rename script

**File:** `plugins/8090-extension-ui/scripts/rename.py`

A standalone CLI script following the pattern of `manage_api_key.py`:

```
python rename.py artifact <artifact-id> "new-name.md"
python rename.py feature <node-id> "New Feature Title"
```

**Requirements:**
- Resolve credentials via the same auth path as other scripts (`auth.py`)
- Pretty-print the response (renamed entity details)
- For feature rename, print a note about the cascade effect
- Exit 0 on success, 1 on failure with error message to stderr

---

## Phase 5: Tests

### 5.1 Test file

**File:** `plugins/8090-extension-ui/lib/tests/test_api_client_rename.py`

### 5.2 Test cases for `rename_artifact`

| Test | Assertion |
|------|-----------|
| `test_rename_artifact_request_shape` | Calls `_request("PATCH", ".../common/artifacts/{id}/name", {"name": "new.md"})` |
| `test_rename_artifact_response_parsing` | Returns `ApiResponse` with status 200 and parsed JSON body |
| `test_rename_artifact_error_propagation` | 404/403 responses produce `ApiResponse` with `.ok == False` |

### 5.3 Test cases for `rename_feature`

| Test | Assertion |
|------|-----------|
| `test_rename_feature_request_shape` | Calls `_request("PATCH", ".../v2/project/{pid}/requirements/feature-node/{nid}/rename", {"title": "..."})` |
| `test_rename_feature_url_includes_project_id` | URL contains the client's `_project_id` |
| `test_rename_feature_response_parsing` | Returns `ApiResponse` with status 200 and parsed JSON body |
| `test_rename_feature_error_propagation` | 404/403 responses produce `ApiResponse` with `.ok == False` |

### 5.4 Test cases for `ArtifactWriter.rename`

| Test | Assertion |
|------|-----------|
| `test_rename_routes_artifact` | `rename("artifact", ...)` delegates to `client.rename_artifact()` |
| `test_rename_routes_feature` | `rename("feature", ...)` delegates to `client.rename_feature()` |
| `test_rename_rejects_unknown_entity` | `rename("unknown", ...)` raises `ValueError` |

### 5.5 Mocking approach

Follow the established pattern:
- Patch `_request` on the client instance via `patch.object(client, "_request")`
- Assert URL path, HTTP method, and body shape
- Return canned `ApiResponse` objects from the mock
- No real HTTP calls

### 5.6 CAPABILITIES dict test

| Test | Assertion |
|------|-----------|
| `test_capabilities_includes_artifact_rename` | `("write", "artifact_rename")` maps to `"rename_artifact"` |
| `test_capabilities_includes_feature_rename` | `("write", "feature_rename")` maps to `"rename_feature"` |

---

## Phase 6: Verification (Feature Rename Endpoint)

The feature rename endpoint was confirmed via Playwright (renamed and
reverted), but the full response body was not captured in the original
investigation. Before implementing, run a targeted verification:

### 6.1 Verification steps

1. **Capture the full response body** from a feature rename PATCH request
   using Playwright network interception or `curl`
2. **Document the response schema** — confirm whether it returns the updated
   feature node object, the tree, or a simple success message
3. **Test cascade behavior** — after renaming, GET the linked requirement
   document and blueprint to confirm their titles updated server-side
4. **Test idempotency** — rename to the same title and confirm no error

### 6.2 Verification script

```bash
curl -s -X PATCH \
  "https://api.factory.8090.dev/v2/project/${PROJECT_ID}/requirements/feature-node/${NODE_ID}/rename" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Rename"}' | jq .
```

### 6.3 Acceptance criteria

- Response status 200
- Response body schema documented
- Cascade to requirement doc title confirmed
- Cascade to blueprint title confirmed
- Revert rename succeeds (proves bidirectional)

---

## Implementation Order

```
Phase 6 (Verification) ─── must complete before Phase 1.2
         │
Phase 1 (API Client) ──── no dependencies
         │
Phase 2 (ArtifactWriter) ─ depends on Phase 1
         │
    ┌────┴────┐
Phase 3    Phase 4 ─────── depend on Phase 1, independent of each other
(Skill)    (CLI)
         │
Phase 5 (Tests) ────────── can run in parallel with Phases 2–4,
                           but should cover all of them
```

**Suggested execution order:**
1. Phase 6 — Verify feature rename response schema
2. Phase 1 — API client methods + CAPABILITIES
3. Phase 5 (partial) — Tests for Phase 1
4. Phase 2 — ArtifactWriter.rename()
5. Phase 5 (partial) — Tests for Phase 2
6. Phases 3 & 4 — Skill + CLI (parallel)
7. Phase 5 (final) — Full test suite pass

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Feature rename response schema differs from expectations | Low | Medium | Phase 6 verification before implementation |
| Feature node ID confusion with requirement document ID | Medium | High | Docstring + validation: node_id format check or tree lookup helper |
| Cascade rename breaks downstream references | Low | Medium | Skill warns user before executing; no automated rename chains |
| Rate limiting on rename endpoints | Low | Low | Existing `_request` retry logic handles 5xx; no batch rename planned |

---

## Files Modified

| File | Change |
|------|--------|
| `plugins/.../lib/api_client_8090.py` | Add `rename_artifact()`, `rename_feature()`, update CAPABILITIES |
| `plugins/.../lib/artifact_writer.py` | Add `rename()` method |
| `plugins/.../skills/pdlc-8090-sync/SKILL.md` | Add rename operation docs + triggers |
| `plugins/.../scripts/rename.py` | New CLI wrapper (new file) |
| `plugins/.../lib/tests/test_api_client_rename.py` | New test file |
| `docs/.../blueprints/rename-operations.md` | This document |
