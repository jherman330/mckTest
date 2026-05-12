# Work Order Context Assembly Checklist: WO-__WORK_ORDER_NUMBER__

**Work Order Number:** WO-__WORK_ORDER_NUMBER__
**Work Order Title:** __WORK_ORDER_TITLE__
**Initialized At (UTC):** __INITIALIZED_AT__

> Check items off as they complete. Mark inapplicable items `[SKIP]` with a
> one-line reason directly below.

## Linked Documents

- Requirements:
  - [ ] Requirement content loaded for all linked Requirement contexts
  - Notes:
- Blueprints:
  - [ ] Blueprint content loaded for all linked Blueprint contexts
  - [ ] All `@BlueprintName` mentions in feature blueprints followed and referenced Component Blueprints loaded
  - Notes:
- Artifacts:
  - [ ] Text-readable supporting artifacts loaded after core PDLC documents
  - Notes:

## Phase 1: Start - Context Gathering

### Required Steps

- [ ] **Stage 1:** WO references parsed; adapter confirmed canonical metadata
- [ ] **Stage 2:** Linked context metadata extracted per WO
- [ ] **Stage 3:** De-duplicated docs and dependency map built
- [ ] **Stage 4:** Requirements read; ACs, terms, constraints extracted
- [ ] **Stage 5:** Blueprints read; `@BlueprintName` mentions followed
- [ ] **Stage 6:** Text-readable artifacts loaded after Work Order detail and core PDLC documents
- [ ] `context.md` filled in with WO metadata, request summary, document IDs/titles, quality verdicts, and blocking gaps
- [ ] Open questions raised with the user before implementation

- [ ] **Certification: Phase 1 complete - context gathering done. Proceeding to Phase 2.**

## Phase 2: Plan & Implement

### Implementation Plan

- [ ] Per-WO code gap analysis written
- [ ] `implementation-plan.md` written with files, signatures, flow, tests, and ordered steps
- [ ] **Coherence Gate:** Action plan presented to user; explicit approval received before code changes

### Implementation

- [ ] Implement only in-scope changes per approved plan
- [ ] One commit per WO when implementation work is committed
- [ ] Files changed recorded below as work proceeds

### Notes

- Files changed:
- Implementation decisions:

- [ ] **Certification: Phase 2 complete - plan approved, implementation done. Proceeding to Phase 3.**

## Phase 3: Verification

### Quality Gates

- [ ] Lint clean (no new errors introduced; pre-existing errors documented)
- [ ] Type-check clean (no new errors introduced)
- [ ] Acceptance criteria verified against implementation
- [ ] Architecture aligned with linked blueprints; drift documented and surfaced to user

### Tests

- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] E2E tests pass (or `[SKIP]` with reason)

### Review Log

- [ ] Review round written to `review-log.md` with verdict
- [ ] Final round verdict line is exactly `**Verdict:** REVIEW AGENT APPROVED ✅`
- [ ] All blocking findings from prior rounds resolved

### Test Results Summary

- Unit:
- Integration:
- E2E:
- Other:

- [ ] **Certification: Phase 3 complete - quality gates pass and review converged. Proceeding to Phase 4.**

## Phase 4: Delivery Readiness

### Required Steps

- [ ] All intended changes are committed or explicitly left uncommitted by user request
- [ ] Pull request exists if requested
- [ ] PR title and body reference the WO number and title if a PR is created
- [ ] PR includes concise summary plus verification notes if a PR is created
- [ ] `context.md` updated with the pull request URL if a PR is created

### PR Info

- PR URL:
- PR title:

- [ ] **Certification: Phase 4 complete - delivery state is verified. Proceeding to Final Completion.**

## Final Completion

- [ ] Lessons report written to `.agents/work/lessons/YYYYMMDD_HHMM-WO-__WORK_ORDER_NUMBER__-lessons.md` when implementation completed
- [ ] All four phase certifications above are checked
- [ ] `review-log.md` final round is approved
- [ ] `implementation-plan.md` was followed (deltas documented if not)
- [ ] User approved any final remote Work Order status transition

## Final Summary

- Outcome:
- Remaining risks:
- Follow-up tasks:
