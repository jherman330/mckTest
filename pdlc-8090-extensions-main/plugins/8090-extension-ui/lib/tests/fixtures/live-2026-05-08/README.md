# Live API capture — 2026-05-08

Captured from 8090 Software Factory UI version **0.35.3** against
`https://api.factory.8090.dev`. These files are the canonical evidence
for closing the gap between the plugin's REST surface and the live API
as part of the 0.32.0 migration.

## Source

Round 1 (read surface): `.agents/work/20260508_0808-8090-extension-ui-gap-analysis.md`
Round 2 (write surface) + foundry settings: captured 2026-05-08 via
Playwright + direct API probes.

## File index

| File | Surface | Captured how |
|---|---|---|
| `agent-hooks-and-skills.json` | Agent hooks list/run + custom skills CRUD | UI walkthrough |
| `artifacts.json` | Artifacts upload/download/folder | UI walkthrough + S3 redirect trace |
| `codebase-and-prs.json` | Repository + PR linkage (read-only) | UI walkthrough |
| `comments-crud.md` | Comment threads CRUD + message immutability | UI walkthrough + 404 probe |
| `common-tasks-status.md` | `/common/tasks/status` since-timestamp semantic | UI walkthrough |
| `document-save-and-versions.json` | Document save + version operations + restore | UI walkthrough |
| `feature-and-blueprint-nodes.json` | Feature/Blueprint node CRUD (sidebar) | UI walkthrough |
| `foundry-blueprints-configuration.json` | Blueprints configuration read+write (P0-09) | Direct API probe (UI was read-only for the probing user) |
| `knowledge-search.md` | `POST /common/knowledge-search` body shapes | UI search modal |
| `knowledge-search-empty.md` | Knowledge search 200 with no results | UI search modal |
| `legacy-endpoint-probe.md` | Legacy `/foundry-old/*`, `/refinery/*`, `/planner/*` reachability | curl probes with valid token |
| `notifications-feedback.json` | Notifications + internal feedback | UI walkthrough |
| `phases.json` | Phases CRUD with bare-array response gotcha | UI walkthrough |
| `validator-endpoints.json` | Validator base path correction (`/validator/{pid}/*`) | UI walkthrough |
| `wo-description-patch.md` | WO description PATCH (separate endpoint, accepts agent attribution) | UI walkthrough |
| `wo-labels-crud.md` | WO labels CRUD + color enum | Direct API probe |
| `wo-update-ops-catalog.md` | WO v2 update envelope catalog (all op types) | UI walkthrough |
| `wo-update-status-and-sort.md` | WO status update + sort by neighbor (after_id/before_id) | UI walkthrough |

> **File extension policy:** Files in this directory whose first
> non-whitespace character is `{` are valid JSON and use the `.json`
> extension; files that lead with `#` comments or prose narrative
> documenting a probe (and which no test loads via `json.load()`)
> use `.md`. The split keeps `json.load()`-able fixtures separate
> from human-readable probe notes. Renamed in v0.35.3 alignment
> (2026-05-08) — see plan
> `.agents/work/20260508_1425-api-coherence-fix-plan.md` Step 12.

## How to use in tests

These fixtures encode the **canonical body shapes** the server expects
(or returns). Use them in:

- **Unit tests** to assert request body construction matches the live shape.
- **Integration tests** as recorded responses for happy-path roundtrips.
- **Regression sentinels** so future API drift is detected by diffing these
  against a fresh capture.

When the API drifts and these fixtures need updating, **DO NOT rewrite
them in place** — capture a new dated directory (e.g., `live-2026-08-01/`)
and update the import paths. The dated directory naming preserves the
audit trail.
