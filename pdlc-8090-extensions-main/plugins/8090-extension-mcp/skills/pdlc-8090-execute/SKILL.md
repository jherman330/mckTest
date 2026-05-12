---
name: pdlc-8090-execute
description: |
  Execute work orders using 8090 MCP context with progressive disclosure.
  Gathers upstream requirements and blueprints, analyzes local code, builds
  an action plan, pauses for approval, implements, and produces a lessons
  learned report.
  Triggers: "implement WO-", "work on WO-", "execute WO-",
  "implement work order", "start work order", "build WO-",
  "do WO-", "let's work on", "implement these work orders",
  "execute these", "pick up WO-", "start on WO-".
disable-model-invocation: false
---

# Work Order Execution Pipeline

Execute one or more work orders end-to-end using the 8090 MCP server for
context gathering and the local progressive-disclosure protocol.

> **Plugin:** `8090-extension-mcp`
>
> **Relationship to other 8090 plugins:**
> - `8090-extension-mcp` owns MCP-backed work order execution.
> - `8090-software-factory-api` owns documented external API sync when that integration level is installed.
> - `8090-extension-ui` owns UI backend API sync when that deeper integration level is installed.
> - `8090-pdlc-artifacts` owns artifact methodology, shared Work Order
>   context assembly, durable state templates, and the
>   `pdlc-8090-content-verification` review gate.
>
> Treat the three transport/integration plugins as mutually exclusive primary
> transports in a consuming project unless the user explicitly accepts the
> coupling. If this MCP workflow hands off to `pdlc-8090-sync` for REST-backed
> post-implementation sync, ask for that acceptance before writing to 8090.

## When to Activate

- User references one or more work orders by number, UUID, or description
  and expresses intent to implement them
- User says "implement", "work on", "execute", "build", "start on",
  "pick up", "let's do" followed by work order references

**Skip this skill for:** Read-only queries ("show WO-42", "list work
orders"), status updates, sync operations, or single-line fixes where
the full pipeline adds no value.

## Boundary With Generic Quality Gates

This skill owns MCP-backed Work Order execution and status transitions. Shared
context gathering, upstream artifact ordering, quality rules, and per-WO state
templates are delegated to `pdlc-8090-context-assembly` from
`8090-pdlc-artifacts`; the MCP-specific adapter mapping is documented in
`plugins/8090-extension-mcp/references/context-assembly-mcp-adapter.md`.

After Stage 7 locks the implementation plan, Stage 8 should use the installed
generic PDCA / quality-gate protocol for implementation and verification
(`pdlc-work-order-execute`, `pdlc-testing`, `pdlc-sync-check`,
or the project's equivalents). Keep the 8090-specific
state files updated, but let the generic gates own test discipline, acceptance
evidence, drift checking, and git safety.

## Right-Sizing Gate

Before running the full pipeline, assess complexity:

| Signal | Recipe | Behavior |
|--------|--------|----------|
| Single WO, scope < 3 files, no ambiguity | **Inline** | Run all stages in the current agent. No subagents. |
| 2–5 WOs, independent of each other | **Parallel** | Keep Stage 2 inline unless there are more than 3 WOs; use subagents for Stage 6 code analysis. Sequential implementation. |
| 6+ WOs or cross-WO dependencies | **Batch** | Subagents for Stages 2 and 6. Topological sort for implementation order. Checkpoints between WOs. |
| Single WO but high ambiguity (spec gaps, unclear scope) | **Deep Think** | Run Stages 1–7 inline with extra coherence checks. Pause twice: after Stage 5 (comprehension) and after Stage 7 (plan). |

---

## Per-WO Execution Directory

This skill writes durable per-WO state to `.agents/work/wo-execution/WO-<n>/`
(git-ignored project-wide via `AGENTS.md`'s `.agents/` rule). Each WO gets
four files:

| File | Filled during | Purpose |
|---|---|---|
| `checklist.md` | Throughout | Phase-gated execution checklist (4 phases + final). Update incrementally. |
| `context.md` | Stages 1–5 | WO metadata, linked docs, requirements summary, blueprint summary, open questions, delivery info. |
| `implementation-plan.md` | Stage 7 | File/package structure, signatures, control flow, ordered steps, coherence-gate log. |
| `review-log.md` | Phase 3 (Verification) | Multi-round review findings written by `pdlc-8090-content-verification` and other review skills. Verdicts in a fixed format so completion gates can grep them. |

The four files use the shared template format from
`pdlc-8090-context-assembly`. `scripts/init-wo-execution.sh` is retained as a
compatibility wrapper and delegates to the shared initializer when the artifact
plugin is installed.

### Phase Mapping

The 9 pipeline stages roll up to 4 reviewer-facing **phases** with
checked certification lines in `checklist.md`:

| Phase | Pipeline stages |
|-------|-----------------|
| Phase 1 — Start (context gathering) | Stages 1–5 |
| Phase 2 — Plan & Implement | Stages 6–8 (doing portion) + Coherence Gate |
| Phase 3 — Verification | Stage 8 (lint/typecheck/tests + review rounds) |
| Phase 4 — Delivery Readiness | Stage 8 (commit, PR, context.md PR URL update) |
| Final Completion | Stage 9 + `complete_work_order` |

`complete_work_order` is an MCP completion tool, not a local file operation.
Only call it after all four checklist certifications are closed, the user has
approved the final Work Order status transition, and the completion summary
references scope, review verdict, test evidence, and remaining risks.

### `[SKIP]` Protocol

When a checklist item does not apply to this WO, mark it `[SKIP]` and
record the reason on the next line. `[SKIP]` counts as closed for phase
certification.

```
- [SKIP] E2E tests run/passing
  Skip reason: No UI changes — backend-only refactor.
```

`[SKIP]` without a `Skip reason:` line is treated as unchecked.

---

## Shared Context Assembly Delegation

Stages 0-5 use the shared `pdlc-8090-context-assembly` protocol:

- Read `plugins/8090-pdlc-artifacts/references/work-order-context-assembly.md`.
- Read `plugins/8090-pdlc-artifacts/references/work-order-context-adapter-contract.md`.
- Read `plugins/8090-pdlc-artifacts/references/work-order-context-quality-rules.md`.
- Use `plugins/8090-extension-mcp/references/context-assembly-mcp-adapter.md`
  for MCP tool mapping.

The shared protocol owns accepted Work Order reference forms, dependency order,
batch de-duplication, `@BlueprintName` follow behavior, artifact envelope
shape, scaffold detection, blocking gap rules, and durable state layout.

The MCP adapter owns:

- `read_work_order`, `list_work_orders`, and `search_work_orders`
- `read_requirement`, `list_requirements`, and `search_requirements`
- `read_blueprint`, `list_blueprints`, and `search_blueprints`
- extraction of `requirement_document_ids` and `blueprint_ids`
- MCP status transitions that remain approval-gated

## Pipeline Stages

### Stages 0-5: Shared Context Assembly

Run `pdlc-8090-context-assembly` with the MCP adapter mapping.

1. Initialize or resume `.agents/work/wo-execution/WO-<n>/`.
2. Resolve Work Orders by number, UUID, URL, or unambiguous description.
3. Extract linked Requirements from `requirement_document_ids`.
4. Extract linked Blueprints from `blueprint_ids`.
5. De-duplicate context across batches while preserving per-WO provenance.
6. Read Requirements before Blueprints.
7. Follow `@BlueprintName` mentions using MCP Blueprint search/read tools.
8. Record source quality, blocking gaps, and provenance in `context.md`.
9. Stop before implementation if shared quality rules report blocking gaps.

**Phase 1 Certification:** All context assembly items in `checklist.md` are
checked or `[SKIP]`-ed with reasons; `context.md` contains Work Order metadata,
linked documents, followed Blueprint mentions, quality verdicts, and blocking
gaps. Check the Phase 1 certification line before proceeding to Stage 6.

### Stage 6: Code Analysis

For each WO, analyze the local codebase against the WO scope.

**When WO count <= 2:** Do this inline.

**When WO count > 2:** Spawn one subagent per WO. Each subagent:

1. Reads the WO description (scope, in-scope items, out-of-scope items)
2. Identifies target files from the WO scope section
3. Searches the codebase for those files (Glob + Grep)
4. Reads existing code in target locations
5. Compares existing code against the WO requirements
6. Returns a structured gap analysis:

```
{
  wo_id: "...",
  wo_number: 109,
  existing_files: ["path/to/file.py"],
  files_to_create: ["path/to/new_file.py"],
  files_to_modify: ["path/to/existing.py"],
  gaps: ["Missing: recent commits retrieval", "Missing: work order scan"],
  conflicts: [],
  estimated_scope: "2 files, ~30 lines"
}
```

**Output:** Per-WO gap analysis with file-level specificity.

### Stage 7: Action Plan

Synthesize Stages 4–6 into a concrete implementation plan.

For each WO, produce:

1. **Files to create** — full paths, purpose, approximate size
2. **Files to modify** — full paths, specific changes needed
3. **Tests to write** — test file paths, what each test covers
4. **Dependencies** — what must exist before this WO can start
5. **Execution order** — if WOs have dependencies, specify the sequence
6. **Risks and assumptions** — anything not explicitly in the spec

Write the full plan into
`.agents/work/wo-execution/WO-<n>/implementation-plan.md` (one plan per
WO). The template includes sections for Summary, File and Package
Structure, Signatures, Control Flow, Tests, Steps, Dependencies, Risks
and Assumptions, and a Coherence Gate revision log.

**Format:**

```markdown
## Action Plan

### WO-109: Add Session Context Hook
Status: in_progress → will complete
Files to modify:
  - plugins/.../pdlc-session-context.py
    - Add recent commits retrieval (git log --oneline -10)
    - Add .agents/work/ scan for active work orders
Tests: (describe approach)
Estimated scope: 1 file, ~25 lines added
Depends on: nothing

### WO-110: Build Session End Checkpoint Hook
Status: backlog → will complete
Files to create:
  - plugins/.../pdlc-stop-checkpoint.py
Files to modify:
  - plugins/.../settings.json (add SessionEnd trigger)
Tests: (describe approach)
Estimated scope: 2 files, ~130 lines
Depends on: WO-109 (reuses context gathering patterns)
```

---

### COHERENCE GATE — STOP

Present the action plan to the user. **Do not proceed without explicit
approval.**

The user verifies:
- Is the scope correct? (no missing WOs, no extras)
- Are the file changes accurate? (right files, right locations)
- Are the assumptions acceptable?
- Is the execution order correct?
- Are there gaps the agent missed?

**If rejected:** Revise the plan based on feedback. Record the round in
the Coherence Gate revision log of `implementation-plan.md` and return
to Stage 7.
**If approved:** Check the Coherence Gate boxes in
`implementation-plan.md`, then proceed to Stage 8.

---

### Stage 8: Implement

Execute the approved plan in dependency order.

**For each WO:**

1. **Set status** to `in_progress` via MCP `edit_work_orders` (if not
   already in_progress)
2. **Re-read** `.agents/work/wo-execution/WO-<n>/implementation-plan.md`
   for this specific WO
3. **Run** the local PDCA cycle using the project's generic quality-gate
   protocol:
   - Pre-flight: verify codebase state
   - Plan: confirm scope (already done — use `implementation-plan.md`)
   - Do: write failing test → implement → refactor
   - Check: run quality gates (typecheck, lint, tests, drift/acceptance
     checks from installed PDLC quality skills)
   - Act: commit with `WO-{number}: {description}`
4. **Report** completion status to the user

**Parallelization rules:**
- Independent WOs (no shared files, no dependency) → can run in parallel
  subagents
- Dependent WOs → sequential, in topological order
- When in doubt → sequential (safer)

**Status updates:** Do NOT set status to `in_review` or `completed`
without asking the user first. Report what was done and let the user
decide the final status.

**Phase 2 Certification:** Action plan was approved at the Coherence
Gate, in-scope changes implemented, one commit per WO. Check the
Phase 2 certification line in `checklist.md` before moving to
verification.

**Phase 3 Certification (Verification):** Lint and type-check are clean
(or pre-existing errors documented), tests pass (or `[SKIP]` with
reason), and `review-log.md` final round verdict is
`REVIEW AGENT APPROVED ✅`. Use `pdlc-8090-content-verification` (in
`8090-pdlc-artifacts`) for sub-agent-generated review output. Check
the Phase 3 certification line before delivery.

**Phase 4 Certification (Delivery Readiness):** All intended changes
committed; PR exists and references the WO number and title;
`context.md` updated with the PR URL. Check the Phase 4 certification
line before final completion.

### Stage 9: Reflect

After all WOs are implemented, produce a lessons learned report.

**Analyze the session for:**

| Dimension | What to Capture |
|-----------|-----------------|
| Assumptions | What was assumed that wasn't in the spec? Were assumptions validated? |
| Errors | What went wrong during implementation? Root causes? |
| Lessons | Non-obvious patterns discovered. Things that cost more than one iteration. |
| Automation | Repetitive manual steps that could be scripted or tooled |
| Abstraction | Duplicate patterns across WOs suggesting shared utilities |
| Spec gaps | Acceptance criteria that were ambiguous, missing, or contradictory |
| Process | What worked well in the pipeline? What was unnecessary friction? |

**Output:** Write to `.agents/work/lessons/YYYYMMDD_HHMM-{wo-numbers}-lessons.md`

**Format:**

```markdown
# Lessons Learned: WO-109, WO-110
Date: YYYY-MM-DD HH:MM
Duration: ~X minutes

## Summary
One paragraph describing what was accomplished.

## Assumptions Made
- (list each assumption and whether it was validated)

## Errors Encountered
- (list each error, root cause, and resolution)

## Lessons
- (non-obvious insights worth carrying forward)

## Automation Opportunities
- (repetitive steps that could be scripted)

## Abstraction Opportunities
- (shared patterns that suggest a reusable utility)

## Spec Gaps
- (ambiguities or omissions in requirements/blueprints)

## Process Notes
- (what worked, what didn't, what to change next time)
```

---

## MCP Server Usage

This skill uses the 8090 MCP server for all read operations and status
updates. The MCP tools provide direct access without requiring session
bootstrap, credential resolution, or API staleness checks.

**Read operations (Stages 1–5):**
- `read_work_order` / `list_work_orders` / `search_work_orders`
- `read_blueprint` / `list_blueprints` / `search_blueprints`
- `read_requirement` / `list_requirements` / `search_requirements`

**Write operations:**
- `edit_work_orders` — Stage 8 status transitions only (`in_progress`,
  `in_review`)
- `complete_work_order` — Final Completion only, after all phase
  certifications, review verdicts, and user approval gates are satisfied

**Not used for:** Pushing content to 8090 (requirements, blueprints).
For that, use the `pdlc-8090-sync` skill after implementation.

> **ADR: MCP over REST for reads.** The MCP server is the preferred read
> interface for this skill because it avoids bootstrap ceremony (auth
> resolution, staleness checks, plugin path resolution) for operations
> that only need to read platform context. The REST client remains
> required for write operations beyond status updates. This is a
> deliberate trade-off: simpler reads at the cost of bypassing the
> staleness gate for read-only operations.

---

## Constraints

- Never implement without completing Stages 1–7 first
- Never skip the coherence gate (user approval)
- Never set WO status to `completed` without user approval
- Never add features not in the approved plan
- Never overwrite an existing `.agents/work/wo-execution/WO-<n>/`
  directory without user approval — the init script fails closed for a
  reason
- Never fabricate a `REVIEW AGENT APPROVED ✅` verdict in `review-log.md`
  to satisfy a phase certification — the verdict format is a
  machine-parseable contract used by completion gates
- If context window feels saturated → stop, ensure
  `.agents/work/wo-execution/WO-<n>/` is up to date (especially the
  checklist), recommend fresh session
- If a WO's blueprint is empty or missing → warn the user, do not
  fabricate requirements
- If a `@BlueprintName` mention cannot be resolved → treat as a blocking
  gap and surface to the user before Phase 1 certification
- If implementation reveals a spec gap → stop, document it, ask the user
  whether to proceed or defer

## Error Recovery

| Error | Action |
|-------|--------|
| MCP tool returns error | Report to user, retry once. If persistent, fall back to manual WO lookup. |
| WO has no linked blueprint | Warn user. Ask whether to proceed with WO description only or defer. |
| Code analysis finds conflicts | Report conflicts in Stage 7 plan. Let user decide resolution. |
| Test failures during implementation | Fix before proceeding. Do not commit red. |
| Context window approaching limit | Checkpoint progress, recommend fresh session for remaining WOs. |

## Anti-Patterns

| Anti-Pattern | Do Instead |
|---|---|
| Skip Stages 4–5 and jump to code | Always read requirements and blueprints first |
| Read a feature blueprint without following its `@`-mentions | `read_blueprint` every `@OtherBlueprint` referenced; record in `context.md` |
| Implement all WOs in one giant commit | One commit per WO: `WO-{number}: {description}` |
| Fabricate acceptance criteria from code | Read the actual requirement via MCP |
| Run all WOs through subagents regardless of count | Right-size: inline for 1–2, subagents for 3+ |
| Set WO to completed without asking | Always ask the user before final status transition |
| Skip lessons learned for "simple" WOs | Always run Stage 9 — simple WOs often reveal process gaps |
| Skip checklist items silently | Mark `[SKIP]` and write a `Skip reason:` line below |
| Treat phase certifications as decoration | Phases gate completion — `complete_work_order` enforces them |
