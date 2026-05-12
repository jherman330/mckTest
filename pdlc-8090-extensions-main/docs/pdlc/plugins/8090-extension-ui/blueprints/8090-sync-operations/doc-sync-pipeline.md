# Blueprint: Doc Sync Pipeline

## Overview

Three modules compose the doc sync subsystem: `scripts/sync_docs.py`
(CLI entry point), `lib/sync_pipeline.py` (guardrail pipeline runner),
and `lib/workflows.py` (push orchestration layer). Together they provide
manifest-driven synchronization of local PDLC files to 8090.

## Architecture

### Component Interaction

```mermaid
flowchart TD
    CLI[scripts/sync_docs.py] --> MANIFEST[sync-manifest.json]
    CLI --> RECONCILE[Reconcile against 8090]
    RECONCILE --> CLIENT[SoftwareFactoryClient]
    RECONCILE --> PLAN[SyncPlan]
    PLAN --> PIPELINE[SyncPipeline.run]

    PIPELINE --> CL[1. Changelog check]
    PIPELINE --> CV[2. Content validation]
    PIPELINE --> PROMPT[3. Interactive prompt]
    PIPELINE --> SNAP[4. Snapshot targets]
    PIPELINE --> EXEC[5. Execute writes]
    PIPELINE --> RECEIPT[6. Record receipts]

    EXEC --> AW[ArtifactWriter.save]
    AW --> CLIENT
```

### Data Model

```mermaid
classDiagram
    class SyncItem {
        +title: str
        +entity_type: str
        +entity_id: str
        +action: str
        +content: str
        +source_path: Path
        +content_hash: str
    }

    class SyncPlan {
        +items: list~SyncItem~
        +creates: list~SyncItem~
        +updates: list~SyncItem~
        +skips: list~SyncItem~
        +summary(): str
    }

    class SyncResult {
        +success: bool
        +entity_type: str
        +entity_id: str
        +title: str
        +method: str
        +error: str
    }

    class PipelineResult {
        +plan: SyncPlan
        +results: list~SyncResult~
        +warnings: list
        +dry_run: bool
        +success_count: int
        +failure_count: int
    }

    SyncPlan --> SyncItem
    PipelineResult --> SyncPlan
    PipelineResult --> SyncResult
```

### Manifest Schema

```json
{
  "$schema": "sync-manifest-v2",
  "docs_root": "../../docs/pdlc/plugins/8090-extension-ui",
  "features": [
    { "title": "Session Bootstrap",
      "requirement": "requirements/session-bootstrap.md",
      "blueprint": "blueprints/session-bootstrap.md",
      "children": [
        {
          "title": "Session Bootstrap Validation",
          "requirement": "requirements/session-bootstrap/validation.md",
          "blueprint": "blueprints/session-bootstrap/validation.md"
        }
      ] }
  ],
  "artifacts": {
    "folder": "PDLC References",
    "source": "references/",
    "glob": "*.md"
  },
  "exclude": ["inputs/"]
}
```

### Workflows Layer (`lib/workflows.py`)

Composition layer wiring together island modules for reusable push
orchestration:

- `push_artifacts(config, artifacts)` — validate -> snapshot -> save ->
  track state machine
- `run_preflight_check()` — thin wrapper for discoverability
- `ArtifactPayload` / `PushConfig` / `PushResult` dataclasses

The state machine (`OperationStateMachine`) tracks push lifecycle for
resume and audit via `.agents/work/8090-operation-state.json`.

### Error Handling

| Error | Pipeline Behavior |
|-------|-------------------|
| Breaking changelog entries | `BreakingChangeError` — pipeline aborts |
| Content validation warnings | Collected in `warnings`; surfaced to user |
| Snapshot failure | Logged as warning; write proceeds |
| Write failure | `SyncResult.success=False`; other items continue |
| Token expiry mid-operation | Warned at start; re-check between items |

### Reconciliation Logic

1. Parse manifest features → `ManifestFeature` list.
2. For `sync-manifest-v2`, collate each parent feature's `children` entries
   into the parent requirement/blueprint content before reconciliation.
3. For each parent feature, resolve requirement/blueprint by title match.
4. Content-hash comparison: `SHA-256(local) == SHA-256(upstream)` →
   `SKIP_IDENTICAL`
5. Artifacts matched by filename in the target folder

## Dependencies

- `api_client_8090.py` — REST client for reads and writes
- `artifact_writer.py` — unified save routing
- `content_validator.py` — pre-write template validation
- `changelog_monitor.py` — breaking change detection
- `snapshot.py` — pre-push snapshots
- `state_machine.py` — operation lifecycle tracking
- `pass_secrets.py` — Cognito token resolution
