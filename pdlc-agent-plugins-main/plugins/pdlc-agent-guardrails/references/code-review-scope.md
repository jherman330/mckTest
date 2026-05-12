# Code Review Scope

Rules for scoping agent-assisted code review.

## Core Principle

Review **only what changed**, not the surrounding code. The diff is the
scope. Pre-existing issues outside the diff are out of scope unless the
user explicitly requests a broader review.

## Finding Categories

### Must Fix

Issues in the **new or modified code** that must be addressed before the
review is complete:

- Bugs introduced by the change.
- Security vulnerabilities in the new code.
- Breaking changes to existing contracts or interfaces.

### Observation

Issues that are worth noting but do not block approval:

- Style or naming preferences.
- Opportunities for future improvement.
- Minor inconsistencies with project conventions.

## Rules

1. **Working code is not broken.** If existing code functions correctly,
   do not flag it as a problem during review of unrelated changes.
2. **Style preferences are observations.** Never block a review on naming
   or formatting unless it violates a project-enforced linter or style
   rule.
3. **Must Fix is always in scope.** If a change introduces or exposes a
   bug, security vulnerability, or breaking change — even in code
   adjacent to the diff — it is a Must Fix finding and therefore in
   scope by definition. Severity determines scope, not file boundaries.
4. **Observations stay in scope.** If surrounding code has pre-existing
   issues unrelated to the change, note them as separate follow-up
   Observation items — do not conflate them with the current review's
   Must Fix findings.
