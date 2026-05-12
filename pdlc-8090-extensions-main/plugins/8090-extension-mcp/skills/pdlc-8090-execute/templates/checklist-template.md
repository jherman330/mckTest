# Work Order Execution Checklist: WO-__WORK_ORDER_NUMBER__

**Work Order Number:** WO-__WORK_ORDER_NUMBER__
**Work Order Title:** __WORK_ORDER_TITLE__
**Initialized At (UTC):** __INITIALIZED_AT__

> Check items off as they complete. Mark inapplicable items `[SKIP]` with a
> one-line reason directly below.

## Linked Documents

- Requirements:
  - [ ] `read_requirement` completed for all WO `requirement_document_ids`
  - Notes:
- Blueprints:
  - [ ] `read_blueprint` completed for all WO `blueprint_ids`
  - [ ] All `@BlueprintName` mentions in feature blueprints followed and referenced Component Blueprints read
  - Notes:

## Phase 1: Start — Context Gathering (Pipeline Stages 1–5)

### Required Steps

- [ ] **Stage 1:** WO references parsed; `read_work_order` confirmed metadata
- [ ] **Stage 2:** Linked blueprint and requirement IDs collected per WO
- [ ] **Stage 3:** De-duplicated docs and dependency map built
- [ ] **Stage 4:** Requirements read; ACs, terms, constraints extracted
- [ ] **Stage 5:** Blueprints read; `@BlueprintName` mentions followed
- [ ] `context.md` filled in with WO metadata, 1–2 sentence user request summary, and requirement/blueprint document IDs + titles
- [ ] Open questions raised with the user before implementation

- [ ] **Certification: Phase 1 complete — Stages 1–5 done. Proceeding to Phase 2.**

## Phase 2: Plan & Implement (Pipeline Stages 6–8 doing-portion)

### Implementation Plan

- [ ] **Stage 6:** Per-WO code gap analysis written
- [ ] **Stage 7:** `implementation-plan.md` written with files, signatures, flow, tests, steps
- [ ] **Coherence Gate:** Action plan presented to user; explicit approval received before any code is written

### Implementation

- [ ] **Stage 8:** Implement only in-scope changes per approved plan
- [ ] WO status set to `in_progress` via `edit_work_orders` (if not already)
- [ ] One commit per WO, prefixed `WO-{number}: {description}`
- [ ] Files changed recorded below as work proceeds

### Notes

- Files changed:
- Implementation decisions:

- [ ] **Certification: Phase 2 complete — plan approved, implementation done. Proceeding to Phase 3.**

## Phase 3: Verification (Pipeline Stage 8 verify-portion)

### Quality Gates

- [ ] Lint clean (no NEW errors introduced; pre-existing errors documented but not required to fix unless in scope)
- [ ] Type-check clean (no NEW errors introduced)
- [ ] Acceptance criteria verified against implementation
- [ ] Architecture aligned with linked blueprints; any drift documented and surfaced to user

### Tests

Use the user-level testing skill for command order. Use
`pdlc-8090-content-verification` when subagents produce review output.

- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] E2E tests pass (or `[SKIP]` with reason)

### Review Log

- [ ] Review round written to `review-log.md` with verdict
- [ ] Final round verdict is `REVIEW AGENT APPROVED ✅`
- [ ] All blocking findings from prior rounds resolved

### Test Results Summary

- Unit:
- Integration:
- E2E:
- Other:

- [ ] **Certification: Phase 3 complete — all quality gates pass and review converged. Proceeding to Phase 4.**

## Phase 4: Delivery Readiness (Pipeline Stage 8 commit/PR-portion)

### Required Steps

- [ ] All intended changes are committed
- [ ] Pull request exists
- [ ] PR title and body reference the WO number and title
- [ ] PR includes concise summary plus verification notes
- [ ] `context.md` updated with the pull request URL

### PR Info

- PR URL:
- PR title:

- [ ] **Certification: Phase 4 complete — delivery state is verified. Proceeding to Final Completion.**

## Final Completion (Pipeline Stage 9 + `complete_work_order`)

- [ ] **Stage 9:** Lessons report written to `.agents/work/lessons/YYYYMMDD_HHMM-WO-__WORK_ORDER_NUMBER__-lessons.md`
- [ ] All four phase certifications above are checked
- [ ] `review-log.md` final round is `REVIEW AGENT APPROVED ✅`
- [ ] `implementation-plan.md` was followed (deltas documented if not)
- [ ] User approved the final WO status transition (do NOT auto-set `completed`)
- [ ] MCP `complete_work_order` called with summary referencing scope, review verdict, test results, and remaining risks

## Final Summary

- Outcome:
- Remaining risks:
- Follow-up tasks:
