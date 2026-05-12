The implementation has drifted from the PDLC spec. This is a good thing — it
represents hardened, battle-tested code. We need to reflect these changes and
lessons back into the PDLC documentation so the spec matches reality.

## Scope

- **Implementation (source of truth for "what exists")**: Everything outside
  `docs/pdlc/` — scripts, `lib/`, `plugins/`, `templates/`, config files, CI
  workflows, `AGENTS.md`, and any other non-doc artifacts.
- **Spec (target for updates)**: `docs/pdlc/` — all tiers.
  Documents are sub-divided by feature. Each feature's requirements docs,
  blueprints (foundry), and reference artifacts should be checked independently.
- **Direction**: Implementation → docs. Do NOT propose code changes. The code
  is correct; the docs need to catch up.

## Process

1. **Parallel analysis** — Spawn one subagent per feature area (or logical
   grouping of related docs). Each subagent reads the relevant implementation
   files and their corresponding PDLC docs, then produces a drift report.
2. **Drift report output** — Each subagent writes its report to
   `.agents/work/YYYYMMDD_HHMM-drift-<feature-slug>.md` with:
   - Feature/doc area covered
   - What the spec says vs. what the implementation does
   - Specific additions, removals, and behavioral changes
   - Recommended doc edits (quoted passages with suggested replacements)
3. **Review gate** — Present the drift reports for review before making any
   doc edits. No docs are modified until explicitly approved.
