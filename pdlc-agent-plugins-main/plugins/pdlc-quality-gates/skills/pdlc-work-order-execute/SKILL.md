---
name: pdlc-work-order-execute
description: Execute a single atomic work order following the full PDCA cycle anchored to PDLC Cap 4-5. Use when a work order ID or description is provided and implementation should begin.
---

# Work Order Execution (Cap 4 + Cap 5)

Execute one atomic work order. One work order = one commit, <7 files, <45 min.

## Inputs Required

- Work order description or ID
- Blueprint section (acceptance scenario)
- Acceptance criteria (testable)

## PDCA Cycle

### Pre-Flight (before Plan)
0. **Verify codebase state before implementing:**
   a. `git status` — if uncommitted changes exist outside the WO scope,
      stash or commit them first. Do not mix unrelated changes.
   b. `git diff --stat HEAD` — confirm working tree matches HEAD for
      files you intend to modify. Investigate any unexpected diffs.
   c. For each planned change, verify it doesn't already exist:
      `git show HEAD:<target-file> | grep "<key-identifier>"`
      If the feature already exists, report back immediately — do not
      re-implement existing code.
   d. Run the test suite for the target module — if tests are red, fix
      them first. Pre-existing failures count: all tests must be green
      before implementation begins, not just tests for the WO scope.
   e. When launching subagents, include in the prompt: "First check if
      this feature already exists by searching for [key identifier].
      If it does, report back without making changes."

### Plan
1. Confirm scope: which files, which acceptance scenario
2. Check pipeline status — if red, stop and restore green first (Rule 2)
3. Invoke `/pdlc-think-then-do` — analyze before coding
4. Wait for human approval of analysis

### Do
5. Write failing acceptance test (see `pdlc-atdd` skill for full ATDD protocol)
6. Implement minimum code to pass the test (see `pdlc-testing` skill, unit scope, for TDD inner loop)
7. Refactor while keeping tests green
8. Run tests after each change

### Check
9. Run full gate (the human may invoke the `pdlc-acceptance-gate` skill for formal sign-off):
   - Type-check
   - Lint
   - **All** tests (not just tests for changed code — pre-existing
     failures must also be fixed before the WO is complete)
   - Build (if applicable)
10. Review diff against blueprint — does code match spec exactly? (see `pdlc-sync-check` skill)
11. Check for scope creep — any files modified outside the plan?
12. Check for secrets — scan diff for credentials, API keys, tokens
13. Score quality dimensions (security, test coverage, conventions, API fidelity, error handling)
14. Optionally run `pdlc-mutation-testing` skill on changed paths to validate test strength

### Act
15. If all checks green: commit with `WO-{id}: {description}`
16. Write session handoff note (template in AGENTS.md)
17. If checks fail: fix and re-check. Do not commit red.

## The Anchor Principle

Every decision during execution must trace to:
1. The locked work order, OR
2. The locked blueprint

If it traces to neither → stop and ask the human.

## Constraints

- Agent does NOT merge or push to main
- Agent does NOT make design decisions
- Agent does NOT add features not in the spec
- Agent does NOT continue when pipeline is red
- If context window feels saturated → stop, write handoff note, recommend fresh session
