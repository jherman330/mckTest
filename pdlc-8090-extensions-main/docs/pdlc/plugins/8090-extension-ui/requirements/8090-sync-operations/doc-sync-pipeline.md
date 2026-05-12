# Feature: Doc Sync Pipeline

## Summary

Manifest-driven synchronization of local PDLC documentation files to 8090
Software Factory, with full guardrail enforcement (changelog checks,
content validation, snapshots, receipts).

## Problem

Keeping local `docs/pdlc/` files and their 8090 counterparts in sync
requires manual copy-paste or ad-hoc agent instructions. A structured
pipeline ensures every write goes through the same safety gates as the
drift-based push protocol.

## Functional Requirements

### FR-1: Manifest-Driven Discovery

A `sync-manifest.json` at the plugin root declares the mapping between
local files and 8090 entities:

- **Features**: array of `{title, requirement, blueprint}` entries
  mapping local markdown paths to 8090 feature documents
- **Artifacts**: glob-based mapping of reference files to an 8090
  artifact folder
- **Exclude**: directories to skip (e.g. `inputs/`)

The CLI script (`scripts/sync_docs.py`) parses the manifest, resolves
file paths relative to the declared `docs_root`, and reads file content.

### FR-2: Reconciliation

For each manifest entry, the pipeline reconciles against existing 8090
entities:

- Requirements: matched by feature title via `list_requirements_tree()`
- Blueprints: matched by feature title via `list_blueprints()`
- Artifacts: matched by filename via `list_artifacts()`

Actions: `CREATE` (no match), `UPDATE` (match with content diff),
`SKIP_IDENTICAL` (match with identical content hash).

### FR-3: Guardrail Pipeline

`lib/sync_pipeline.py` enforces five guardrails in order:

1. **Changelog monitoring** — abort on breaking API changes
2. **Content validation** — template/format checks via `content_validator`
3. **Interactive prompt** — per-item approve/skip (unless `--yes`)
4. **Pre-push snapshots** — fetch current upstream content before mutation
5. **Push receipt tracking** — append to `8090-push-receipts.json`

### FR-4: Dry-Run Mode

`--dry-run` executes stages 1-2 (changelog + validation), produces a
reconciliation plan summary, but performs no writes.

### FR-5: Token Lifecycle

The script resolves Cognito tokens from `pass`, estimates wall-clock
duration based on item count, and warns if the token will expire
mid-operation. Tokens are re-checked between artifacts.

### FR-6: Workflow Orchestration

`lib/workflows.py` provides `push_artifacts()` as a reusable composition
layer wiring together validation, snapshots, state machine tracking, and
`ArtifactWriter` saves. The sync pipeline and skill-driven push both
use this layer.

## Acceptance Criteria

- [x] Manifest parsing resolves all file paths relative to `docs_root`
- [x] Reconciliation correctly identifies CREATE/UPDATE/SKIP actions
- [x] Breaking changelog entries abort the pipeline
- [x] Content validation warnings are surfaced before writes
- [x] Dry-run produces a plan without any API calls
- [x] Push receipts are appended for every successful write
- [x] When the receipts file exceeds 300 entries, the system trims to the most recent 200
- [ ] Token expiry is checked before and during operations
