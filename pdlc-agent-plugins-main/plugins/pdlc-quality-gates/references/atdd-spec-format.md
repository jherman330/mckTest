# ATDD Specification Format

Use with `pdlc-atdd` when drafting acceptance specifications.

Required sections:

- Feature header and business outcome.
- Locked source requirement IDs.
- One scenario per behavior.
- Given/When/Then steps in domain language.
- Traceability from scenario IDs to acceptance tests.
- Explicit edge/error scenarios.

Acceptance specs are locked before implementation. If code reveals a spec
gap, pause and update the spec intentionally before continuing.
