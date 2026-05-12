# Rename Protocol

Rename features in 8090 Software Factory. Artifact rename is not supported by
the current server contract.

## Rename Artifact

The v0.35.3 server exposes artifact upload/download/list/read operations, but
no artifact rename endpoint. `rename_artifact()` raises `NotImplementedError`
and the CLI should report the unsupported capability. Upload a new artifact
with the desired name, then use the web UI if the old artifact must be removed.

## Rename Feature

**WARNING**: Renaming a feature cascades server-side — it also renames
the linked requirement document title AND the linked blueprint title.
Always warn the user about this before executing.

1. Preflight (Cognito JWT required)
2. Resolve feature node ID — this is NOT the `requirements_document_id`.
   Use `client.list_requirements_tree()` to get the tree, then find the
   node by title. Each node has an `id` (the node_id), `title`, and
   linked document/blueprint IDs.
3. Present cascade warning to user:
   > "Renaming this feature will also rename the linked requirement
   > document and blueprint. Continue?"
4. Rename via ArtifactWriter or API client:
```python
result = writer.rename("feature", node_id="<node-uuid>", title="New Feature Name")
```

## Rename CLI

```
plugins/8090-extension-ui/scripts/rename.py feature <project-uuid> <node-id> "New Feature Title"
```

## Error Handling

| Error | Response |
|-------|----------|
| Artifact not found | "No artifact matching '{name}' found. Verify the name in 8090." |
| Multiple matches | "Found {N} artifacts matching '{name}'. Provide a more specific name or artifact ID." |
| Artifact rename requested | "Artifact rename is not supported by the current 8090 server. Upload a new artifact with the desired name." |
| 409 Conflict | "Artifact was modified since last read. Re-fetch and retry." |
| 422 Validation | "New name '{name}' is invalid. Check for special characters or length limits." |
