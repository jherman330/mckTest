# Shared Sync Workflows

Use these rules for Requirements, Blueprints, and Work Orders when moving
content between local PDLC files and 8090 Software Factory.

## Push: Local To 8090

1. Discover local files for the artifact type.
2. Read 8090 state through the REST client.
3. Classify each artifact:
   - matched and identical: skip
   - matched and diverged: merge
   - unmatched local: create or propose create
   - unmatched 8090: inform the user
4. Compose a merged working file in `.agents/work/`. Additive merging is the
   default; contradictions must show both versions side by side.
5. Present BEFORE/AFTER sections or planned operations.
6. Get per-artifact approval.
7. Push through `ArtifactWriter` or the relevant Work Orders API calls.

## Pull: 8090 To Local

1. Read 8090 state.
2. Read local state.
3. Match by mapped ID when available, then by title/H1 and artifact grouping.
4. Decompose broad 8090 artifacts into local feature/component files when that
   preserves local conventions.
5. Merge additively into local files.
6. Present per-file changes.
7. Write only after approval.

## Ambiguous Sync Direction

If the user says "sync <artifact>" without direction, ask whether to push local
changes to 8090 or pull 8090 content down to local files.

## Back Drift

Back drift means implementation changed in ways not reflected in design docs.
Inventory local artifacts, compare them to code, write a gap analysis under
`.agents/work/`, then update persistent docs only after approval.

## 8090 Activation

If `pdlc-8090-sync` has not been activated, inform the user that remote sync is
not available in the current session and continue with local-only workflows.
