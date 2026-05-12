---
name: pdlc-brownfield-orchestrator
description: |
  Coordinate subagent-native brownfield PDLC documentation and planning. Use
  when the user asks for a brownfield pass, slice analysis, requirements or
  specs from code, traceability, skeptic review, or work item planning and the
  task can be split across narrow subagents.
---

# Brownfield Orchestrator

Thin coordinator for local brownfield artifact work. The coordinator owns
scope, worker selection, synthesis, and user-facing decisions. Workers own
evidence gathering.

## Operating Rules

- **Code is ground truth.** Current-state claims need source evidence.
- **Use subagents first.** If the harness supports subagents or named agents,
  launch independent workers concurrently.
  - **Fallback for harnesses without subagent support (e.g., Copilot).** Run
    roles sequentially with role-isolated prompts. Do not load multiple role
    definitions into a single context.
- **Keep workers read-only.** Workers return reports; the coordinator persists
  reports and writes drafts or artifacts only after evidence is merged.
- **Bounded fan-out.** At most 5 workers per round; at most 2 follow-up rounds
  per slice. Workers never spawn workers. If gaps remain after the budget is
  exhausted, surface them to the human.
- **Match model to role.** For high-volume / low-judgment workers
  (`code-inventory`, `hygiene`), prefer a cheaper model when the harness
  supports it. For `skeptic`, use the parent model or higher.
- **Prefer change-level scope.** Do not run the full pipeline for a small
  bugfix or narrow planned change.
- **Skeptic before trust.** Run a skeptic worker before relying on synthesized
  docs.

## Inputs

Collect only what is needed:

- Docs root, if artifacts already exist or should be created.
- Source roots and any known code anchors.
- Slice name or change intent.
- Existing artifact paths, if relevant.
- Desired output: scope file, FRD, specification, traceability, skeptic
  findings, work items, or summary only.

If the slice is unclear, start with `code-inventory` only and ask the human to
confirm the boundary before synthesizing artifacts.

## Worker Selection

Use `../_references/pdlc-subagent-artifacts/subagent-contracts.md` for worker
roles, report schema, ID prefixes, persistence, and merge rules.

| Goal | Tier 1 (parallel) | Tier 2 (after merge) | Tier 3 (after Tier 2) |
|---|---|---|---|
| Define or refresh a slice | `code-inventory` | — | optional `skeptic` |
| Requirements from code | `behavior-extraction` | `traceability` | `skeptic` |
| Specs from code | `architecture-extraction` | `traceability` | `skeptic` |
| Full lightweight slice pass | `code-inventory`, `behavior-extraction`, `architecture-extraction` | `traceability` | `skeptic` |
| Artifact hygiene | `hygiene` | `traceability` (if claims changed) | — |
| Planned change work items | `code-inventory`, `behavior-extraction` (if stale) | `work-item-planning` | `skeptic` |

Do not fan out across tiers. `traceability` needs merged claims or draft
artifacts; `skeptic` needs merged claims, draft artifacts, and persisted
worker reports.

## Coordinator Process

1. **Frame the task.** State the slice/change, source roots, docs root, and
   intended output.
2. **Fan out tier workers.** Give each worker one role, explicit anchors, the
   role ID prefix, and the Worker Report v1 schema.
3. **Persist reports immediately.** After each worker returns, write its raw
   report to `<docs-root>/_workers/<YYYYMMDD_HHMM>-<slice>-<role>.md` before
   merging. Do not rely on conversation history as the audit trail.
4. **Checkpoint after each tier.** Update `<docs-root>/_workers/RUN.md` with
   `tier_completed`, `workers_run`, `pending_workers`,
   `human_decisions_needed`, and `report_paths`.
5. **Merge reports.** Deduplicate claims, preserve evidence, and flag
   conflicts or partial claims.
6. **Synthesize.** Produce the smallest useful artifact or draft:
   - Slice scope: boundary, anchors, ID prefix, user journeys if evident.
   - Requirements: observable behavior only; no implementation detail.
   - Specifications: real containers, components, contracts, and data shapes.
   - Work items: atomic tasks from current-state docs plus approved delta.
7. **Review.** Send merged claims or draft plus persisted reports to `skeptic`
   unless already done.
8. **Finalize.** Present the result and list remaining `partial`,
   `unverified`, or `refuted` claims. Write final docs only when the user
   asked for edits or approved a draft.

## Output

Return:

- Workers run and why.
- Synthesized result or draft path.
- Evidence status summary: traced, partial, unverified, refuted.
- Open questions and recommended next worker, if any.
- **Run metrics:**
  - Workers spawned: N
  - Worker reports persisted: N
  - Total worker-report length: X lines
  - Final artifact length: Y lines
  - Compaction ratio: Y / X (target: < 1.0)

Keep the final answer shorter than the combined worker reports.
