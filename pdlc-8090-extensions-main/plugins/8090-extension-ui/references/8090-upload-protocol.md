# Upload Artifact Protocol

1. Preflight (Cognito JWT required).
2. Resolve target folder (create if needed).
3. Upload via `ArtifactWriter` or `SoftwareFactoryClient.upload_artifact()`:

```python
client = SoftwareFactoryClient(token, project_id, org_id=org_id)
writer = ArtifactWriter(client)
folder_id = None  # or UUID from list_artifacts / create_artifact_folder response
# File from disk: artifact_id and markdown are unused placeholders (see below).
result = writer.save(
    "artifact", "", "", file_path="/path/to/file.pdf",
    name="file.pdf", parent_folder_id=folder_id,
)
# In-memory text: markdown holds content; artifact_id still unused for new uploads.
result = writer.save(
    "artifact", "", "# Content", name="report.md", parent_folder_id=folder_id,
)
# New folder: resp = client.create_artifact_folder("PDLC", parent_folder_id=None); id in resp.json()
```

**`writer.save("artifact", "", "", ...)` empty strings**: For `artifact_type == "artifact"`, new uploads use `file_path=` or non-empty `markdown` for content; `artifact_id` is ignored (the API assigns the new id). When using `file_path`, `markdown` may be `""` because bytes come from disk.

**`parent_folder_id` for existing folders**: Call `client.list_artifacts(page=..., page_size=100)` and paginate until you cover the tree you need. The JSON body is either a top-level array or an object with an `items` array (see `lib/search.py`). Match `name` to your folder; use that row’s `id` as `parent_folder_id`. If the shape is ambiguous, call `get_artifact(id)` and confirm it is a folder before uploading. If `create_artifact_folder` fails because the folder already exists, list and reuse the existing folder’s `id`.

**File types**: `upload_artifact` sets `file_type` via `mimetypes.guess_type(name)` or `application/octet-stream`. This repo does not enforce an extension allowlist; the API may still reject oversize or invalid payloads — handle errors below.

**Common failures**:
- **413 Payload Too Large**: Reduce file size, compress, or split content; retry with a smaller artifact.
- **422 Unprocessable Entity**: Read `resp.body` for validation details; fix `name`, `parent_folder_id`, or metadata and retry.
- **Folder already exists**: Do not duplicate-create; `list_artifacts` (and optional name filter) to obtain the existing folder `id`, then upload with that `parent_folder_id`.

**API client methods**: `upload_artifact()` appears in `pdlc-8090-sync` SKILL.md API Surface Map. `create_artifact_folder()` is **not** listed there but exists on `SoftwareFactoryClient` — use it when you need a new folder before upload.

Stage mapping: `references/8090-pdlc-stage-mapping.md`

## Push Artifacts Protocol

Push pre-written `.agents/work/` files to 8090 without git diff analysis.

1. **Discover**: scan `.agents/work/` for `*-8090-*.md`
   (requirement-update, blueprint-update, work-orders)
2. **Resolve targets**: match by feature name via `list_requirements`/`list_blueprints`
3. **Present plan + approve**: per-artifact approval required
4. **Obtain Cognito token**
5. **Execute** via `api_client_8090.py`:
```python
client = SoftwareFactoryClient(token, project_id, org_id=org_id)
client.save_requirement(doc_id, version_id, markdown)
client.save_blueprint(blueprint_id, markdown)
resp = client.create_work_order(title, description)
wo_id = resp.json()["id"]
# Follow up with per-field setters or update_work_orders([ops]) to
# wire phase/assignee/blueprint links — the legacy composite
# update_work_order(...) was removed in v0.35.3.
client.set_phase(wo_id, phase_id)
client.link_blueprints(wo_id, [blueprint_id])
```
6. **Summary** → `.agents/work/{timestamp}-push-artifacts-summary.md`
