# ATDD Test Architecture

Use with `pdlc-atdd` when drafting acceptance test structure.

## Locator Hierarchy

Use the most user-meaningful, stable locator first:

1. Accessible semantic locators: role plus accessible name
2. Visible business text labels
3. Stable test hooks
4. Structured selectors with explicit contract
5. Last-resort fragile selectors with justification and follow-up

Avoid styling/class coupling and deep DOM traversal unless no stable
alternative exists.

## Page/Object Pattern

Acceptance tests should use a thin Page/Object abstraction when it reduces
selector drift:

- Objects expose business actions such as `submitOrder`, not UI mechanics.
- Locators live in one place per object.
- Assertions stay in scenario tests unless reusable domain assertions are
  explicitly approved.
- Object methods are deterministic and side-effect explicit.

## Naming And Traceability

- Scenario IDs: `SC-<DOMAIN>-<FEATURE>-NNN`
- Acceptance tests: `AT-<DOMAIN>-<FEATURE>-NNN`
- Unit test descriptions: `GIVEN ... WHEN ... THEN ...`

Each scenario traces to acceptance test ID/name, work order IDs,
commit/PR reference, and unit-test coverage notes.

## Debugging Acceptance Failures

Classify before fixing:

1. Spec mismatch
2. Implementation defect
3. Test defect/flakiness
4. Environment defect

Debug sequence: rerun the single scenario, capture artifacts, confirm
selector stability, validate deterministic fixtures, fix the correct
layer, then rerun the impacted suite.

Do not mask flakiness with sleeps, weaken assertions to force green, or
edit a locked spec to match buggy implementation.

## Toolchain Configuration

Use the project’s configured acceptance, unit, integration, mutation, and
verification commands. Record the exact commands in the work order or PR.
