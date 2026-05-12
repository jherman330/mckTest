# Inspect Protocol

Analysis-only mode — no approval gate, no API writes.

## Steps

1. Run the shared changeset analysis: → `references/8090-changeset-analysis.md` (steps 0–7).
2. Generate gap analysis reports per artifact (include `version_id` + `content_hash`
   in YAML frontmatter for Apply freshness validation).
3. Present summary (read-only).

Idempotent. Overwrites previous reports for same WO. Safe to run repeatedly.

Output: `.agents/work/{timestamp}-drift-{artifact_type}-{artifact_id}.md`

## Error Handling

| Error | Action |
|-------|--------|
| HTTP 401/403 | Re-acquire credentials — see `8090-credential-resolution.md` |
| HTTP 404 | Artifact deleted upstream; note in report, continue with remaining |
| HTTP 5xx | Wait 3s, retry once. If still failing, note in report, continue |
| Upstream fetch fails entirely | Report the failure to the user with the HTTP status and response body. Do not produce a partial changeset without disclosing the failure |
| No upstream artifacts | Inform the user that the project has no upstream artifacts. Do not report an empty changeset as "no drift" |

Hash storage: `version_id` and `content_hash` are recorded in each gap
analysis report file's YAML frontmatter (see `8090-changeset-analysis.md`).
