# Changeset Analysis

Shared computation steps used by both the **Inspect** and **Push** protocols.

## Steps

0. **Verify project context**: conversation must have an active `project_uuid`.
   If not established → run the [Project Initialization Protocol](8090-project-init.md).
   Follow the Out-of-Band Resolution Protocol (in SKILL.md) if no project UUID.

1. **Preflight**: REST client must be GREEN. Git must be available.
   Check Cognito availability for push; Cognito NOT required for inspect-only.

2. **Detect root branch**:
   ```bash
   git remote show origin | grep 'HEAD branch'
   ```
   Fallback: `main` → `master`.

3. **Compute changeset**: Three-layer diff against root branch:
   ```bash
   git diff $(git merge-base HEAD origin/{root})...HEAD  # committed
   git diff --cached                                      # staged
   git diff                                               # unstaged
   ```
   Empty changeset → "No changes detected. Nothing to push."

4. **Fetch upstream artifacts**: Reuse from prior pull or fetch fresh.
   `project_id` from conversation context (established during initialization).
   - `client.list_requirements_tree()` — requirements
   - `client.list_blueprints()` — blueprints
   - `client.list_work_orders_grouped()` — work orders
   Stage mapping: `references/8090-pdlc-stage-mapping.md`

5. **Fetch local PDLC files**: Scan `docs/pdlc/` for local requirements,
   blueprints, and work order plans.

6. **Compute changeset categories**:
   - **Matched + identical**: upstream artifact matches local content (no drift)
   - **Matched + diverged**: upstream artifact differs from local content (drift detected)
   - **Unmatched local**: local file with no upstream counterpart
   - **Unmatched upstream**: upstream artifact with no local counterpart

7. **Record freshness metadata**: For each matched artifact, record
   `version_id` and `content_hash` (SHA-256 of markdown content) for
   downstream freshness validation (Apply protocol uses these to detect
   stale reports).

## Error Handling

| Error | Action |
|-------|--------|
| HTTP 401/403 | Re-acquire credentials — see `8090-credential-resolution.md` |
| HTTP 404 | Artifact deleted upstream since last pull; log and exclude from changeset |
| HTTP 5xx | Wait 3s, retry once. If still failing, log error and continue with remaining artifacts |
| Git not available | Cannot compute changeset — abort with message |
| No upstream artifacts | Inform the user — do not report an empty changeset as "no drift" |

## Hash Storage

Content hashes are stored in the gap analysis report files
(`.agents/work/{timestamp}-drift-{type}-{id}.md`) as YAML frontmatter
fields: `version_id` and `content_hash`.
