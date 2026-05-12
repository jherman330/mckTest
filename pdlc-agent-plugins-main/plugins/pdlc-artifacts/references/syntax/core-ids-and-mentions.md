# Core IDs And Mentions

Compact runtime syntax for brownfield PDLC artifacts. Load the full
`brownfield-syntax-guide.md` only for detailed examples, structured block
formats, or checklist review.

## Mentions

- `#ComponentName` references runtime components that do work: services,
  controllers, hooks, strategies, providers, jobs, renderers, or orchestrators.
  In brownfield docs, every component mention must map to source evidence.
- `` `ElementName` `` references data shapes and contracts: schemas, types,
  models, enums, configs, request/response objects, permission matrices, and
  feature flags.
- `@DocumentTitle` references PDLC artifacts: FRDs, specifications, work items,
  diagrams, and product overview docs.

Decision rule: if it does work, use `#Component`; if it describes shape, use
`` `Element` ``; if it is a document, use `@Document`.

## Requirement And Coverage IDs

- Derive a stable 2-5 character feature prefix from the slice or feature name.
- Requirements use `REQ-<PREFIX>-###`.
- Acceptance criteria use `AC-<PREFIX>-###.#` and inherit the parent
  requirement number.
- Coverage IDs use `COV_<PREFIX>_###` and are referenced inline as
  `@COV_<PREFIX>_###.#`.
- Examples: `AC-CHK-001.1`, `COV_CHK_001`, `@COV_CHK_001.1`.

## Brownfield Evidence Markers

- Use `[TRACED]` only when a claim has direct code evidence.
- Use `[PARTIAL]` when evidence exists but does not cover the whole claim.
- Use `[UNTRACED]` when a required claim is currently unsupported by code.
- Label future or desired behavior as **Planned / not in code**.
