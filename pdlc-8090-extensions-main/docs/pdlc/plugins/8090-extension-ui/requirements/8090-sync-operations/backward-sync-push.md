# Feature: Backward Sync (Push)

## Summary

Detect implementation drift by diffing local changes against the root
branch, generate per-artifact gap analysis reports, and write approved
changes back to 8090 Software Factory via REST API. Includes
inspect-only, apply, and dry-run variants.

## Problem

When implementation diverges from PDLC artifacts, the divergence is only
caught during human code review or when the Foundry agent runs a separate
sync check. No tooling bridges the gap between local code changes and
upstream artifact updates.

## Functional Requirements

### FR-1: Changeset Detection

The skill shall compute a three-layer diff against the root branch:

```
git diff $(git merge-base HEAD origin/{root})...HEAD  # committed
git diff --cached                                      # staged
git diff                                               # unstaged
```

Empty changeset → "No changes detected. Nothing to push."

### FR-2: Root Branch Detection

The root branch shall be detected via `git remote show origin | grep 'HEAD
branch'`. Fallback order: `main` → `master`.

### FR-3: Gap Analysis Generation

For each PDLC artifact (requirement, blueprint, work order), the skill
shall generate a gap analysis report in `.agents/work/`:

- **Requirements**: goal alignment, user story validity, acceptance criteria
- **Blueprints**: component inventory, dependency graph, API contract accuracy
- **Work Orders**: file list accuracy, change descriptions, scope additions

Report sections: Executive Summary, Contradictions, Missing Reflections,
Obsolete Sections, Proposed Updates (with BEFORE/AFTER diffs).

### FR-4: Content Validation

Before push, validate content via `lib/content_validator.py`:

- Warning-level → soft-block (user must acknowledge per artifact)
- Info-level → shown in summary, no block

### FR-5: Per-Artifact Approval

Each artifact shall be presented for individual approve/reject. Content
preview gate: show first 3 + last 2 lines before each write, confirm.

### FR-6: Token Lifecycle Management

Cognito JWT tokens expire in ~1 hour. The push flow shall:

- Check token expiry before starting
- Re-check between artifacts for multi-artifact pushes
- Re-extract if remaining time < 5 minutes
- Estimate duration as `artifact_count * 3 + 30` seconds

### FR-7: Pre-Push Snapshots

Before each API write, snapshot the current upstream content to
`.agents/work/` for rollback reference.

### FR-8: Write Operations via ArtifactWriter

Approved changes shall be written via `lib/artifact_writer.py` which routes
to the correct API:

| Artifact | Method | Auth |
|----------|--------|------|
| Requirement | REST POST `save_requirement()` | Cognito JWT |
| Blueprint | REST PATCH `patch_blueprint()` | Cognito JWT |
| Work Order | REST PUT `update_work_order()` | Cognito JWT / X-API-Key |

The `_save_work_order` method uses `client.update_work_order`. If the REST
method is not available, it raises `ValueError`.

### FR-9: Push Receipt Tracking

After each successful write, append a receipt to
`.agents/work/8090-push-receipts.json` containing artifact type, ID, title,
timestamp, changeset hash, push method, and status.

### FR-10: Push Summary

Generate a push summary in `.agents/work/` with tables for Applied Changes,
Rejected Changes, and Failed Changes.

### FR-11: Inspect Variant

Equivalent to Push Steps 0–8 without API writes or approval gate. Generates
gap analysis reports only. Idempotent and safe to run repeatedly.

### FR-12: Apply Variant

Reads drift reports from prior Inspect, validates freshness (changeset hash
and upstream content hash), then pushes approved changes.

### FR-13: Dry-Run Variant

Constructs full push request bodies and validates without making HTTP calls.
Reports what would be sent and identifies potential issues (stale
`version_id`, format errors).

### FR-14: New Feature Handling

When changes don't match any existing upstream feature, the skill shall
create a new feature via `client.create_feature()`, which creates both a requirement document and a linked blueprint.

## Acceptance Criteria

- [ ] Three-layer diff captures committed, staged, and unstaged changes
- [ ] Gap analysis reports include BEFORE/AFTER diffs
- [x] Content validation warnings require explicit acknowledgement
- [ ] Pre-push snapshots are created before every write
- [ ] Push receipts are appended after every successful write
- [x] Inspect generates reports without any API writes
- [ ] Apply validates freshness before pushing
- [x] Dry-run constructs request bodies without HTTP calls
- [ ] Token expiry is checked between artifacts in multi-artifact pushes
