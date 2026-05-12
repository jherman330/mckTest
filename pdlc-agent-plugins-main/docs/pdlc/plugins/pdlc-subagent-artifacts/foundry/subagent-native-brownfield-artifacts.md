# Subagent-Native Brownfield Artifacts Blueprint

## Overview

Add a lightweight `pdlc-subagent-artifacts` plugin that experiments with a
coordinator-plus-workers execution model for brownfield PDLC artifact work.
The plugin keeps the core brownfield guarantees from `pdlc-artifacts` — code
is ground truth, claims carry evidence, and skeptic review is mandatory before
trust — while making worker fan-out explicit, bounded, auditable, and
resumable.

## Plugin Structure

```text
plugins/pdlc-subagent-artifacts/
  README.md
  AGENTS.md
  prereqs.json
  sync-manifest.json
  skills/
    pdlc-brownfield-orchestrator/SKILL.md
    pdlc-subagent-worker/SKILL.md
  droids/
    brownfield-code-inventory.md
    brownfield-behavior-extractor.md
    brownfield-architecture-extractor.md
    brownfield-traceability.md
    brownfield-skeptic.md
    brownfield-hygiene.md
    brownfield-work-item-planner.md
  references/
    subagent-contracts.md
```

## Execution Model

The coordinator skill is the only role that writes drafts or final artifacts.
Worker roles are read-only and return Worker Report v1. The coordinator
persists each worker report before merging so skeptic review and interrupted
sessions can recover the exact evidence trail.

Worker execution is phase-gated:

1. **Discovery tier** — `code-inventory`.
2. **Extraction tier** — `behavior-extraction` and `architecture-extraction`
   run in parallel when their scopes are independent.
3. **Validation tier** — `traceability` operates on merged claims or draft
   artifacts.
4. **Skeptic / hygiene tier** — `skeptic` challenges claims and `hygiene`
   checks report and artifact discipline.

The coordinator enforces a bounded fan-out budget and does not allow workers
to spawn other workers.

## Worker Report Contract

Worker Report v1 uses:

- A schema marker: `<!-- schema: worker-report/v1 -->`.
- Role-prefixed claim IDs (`CI-001`, `BE-001`, `AE-001`, etc.).
- Evidence statuses: `traced`, `partial`, `unverified`, and `refuted`.
- Structured suggested-next-worker rows with worker, scope, reason, and
  priority.

## Persistence

Each worker report is written to:

```text
<docs-root>/_workers/<YYYYMMDD_HHMM>-<slice>-<role>.md
```

Run state is checkpointed in:

```text
<docs-root>/_workers/RUN.md
```

The checkpoint records completed tiers, workers run, pending workers, human
decisions needed, and report paths.

## Harness Mapping

The plugin installs skills, references, and droids using the existing plugin
installer mapping:

- Cursor project install copies droids to `.cursor/agents/`.
- Droid project install symlinks droids to `.factory/droids/`.
- Harnesses without native subagent support use the coordinator's sequential
  role-isolated fallback.

## Validation Plan

Run metadata and installer checks:

```sh
python -m json.tool plugins/pdlc-subagent-artifacts/sync-manifest.json >/dev/null
python -m json.tool plugins/pdlc-subagent-artifacts/prereqs.json >/dev/null
tmp="$(mktemp -d)"
./plugins-install.sh pdlc-subagent-artifacts --cursor --project "$tmp"
./plugins-verify.sh --cursor --project "$tmp"
./plugins-install.sh pdlc-subagent-artifacts --cursor --project "$tmp" --uninstall
```

Run a behavioral smoke test in a target brownfield repo by asking the
coordinator to perform a side-by-side artifact pass into a separate docs root
without reading the old generated docs until comparison time.

## Risks

- If the coordinator ignores phase tiers, validation workers may run before
  claims exist. Mitigation: tier table and explicit no-cross-tier fan-out rule.
- If worker reports are not persisted immediately, auditability is lost.
  Mitigation: mandatory `_workers/` persistence before merge.
- If workers read broad generated or vendored files, the workflow loses its
  token-efficiency benefit. Mitigation: worker read discipline with offset and
  limit guidance.
