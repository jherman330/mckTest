# pdlc-subagent-artifacts

Subagent-native brownfield artifact workflow for local PDLC documentation.

## What This Plugin Does

This plugin experiments with a lighter version of `pdlc-artifacts`: a thin
coordinator delegates evidence gathering to narrow workers, then synthesizes
only the artifacts needed for the current slice or planned change.

The goal is to reduce context load, repeated methodology reading, and
single-agent sequential passes while preserving the useful discipline from
the brownfield workflow: scoped slices, code-grounded claims, traceability,
and a skeptic pass.

## What's Included

| Component | Purpose |
|---|---|
| `skills/pdlc-brownfield-orchestrator/SKILL.md` | Thin coordinator for slice setup, worker fan-out, synthesis, and review |
| `skills/pdlc-subagent-worker/SKILL.md` | Shared worker contract for narrow read-only investigations |
| `agents/cursor/` | Cursor-specific worker role definitions |
| `agents/claude/` | Claude Code-specific worker role definitions |
| `droids/` | Factory Droid worker role definitions and legacy fallback |
| `references/subagent-contracts.md` | Worker roster, output schema, and merge rules |

## Default Workflow

1. Define the slice and code anchors.
2. Launch only the workers needed for the user's goal.
3. Require every worker to return compact claims with source evidence.
4. Synthesize current-state docs or planned-change work items from those
   reports.
5. Run a skeptic worker before relying on the result.

## When To Use

Use this plugin when a brownfield documentation or planning task would
otherwise require a long sequential `pdlc-artifacts` pass. It is especially
suited to codebase understanding, change-level specs, and artifact refreshes
where independent evidence-gathering can run in parallel.

For full template detail or legacy single-threaded workflows, keep
`pdlc-artifacts` installed as a companion.

## Harness Notes

- Cursor project installs copy `agents/cursor/` definitions to `.cursor/agents/`.
- Droid project installs symlink `droids/` definitions to `.factory/droids/`.
- Claude Code installs symlink `agents/claude/` definitions to `.claude/agents/`.
- Harnesses without native subagent or named-agent support should use the
  coordinator's sequential role-isolated fallback.
- Codex is not mapped yet because it requires TOML agent definitions.
