# Artifact Quality Gates

Run these gates before finalizing Requirements, Blueprints, Work Orders, or
verification summaries.

## Shared Checks

- Required sections for the artifact type are present.
- The artifact is grounded in upstream context.
- IDs, mentions, and coverage references follow `references/syntax-guide.md`.
- No cross-contamination from sibling features or outputs.
- No hallucinated paths, classes, endpoints, or artifact names.
- The artifact is small enough to maintain; split oversized documents.

## Beat Completeness

Use `references/beat-taxonomy.md` for the full beat definitions.

- Requirements need `problem_stated` and `behavior_specified`.
- Blueprints need `component_defined`; Feature Blueprints also need
  `capability_composed`.
- Work Orders need `scope_bounded`, `requirement_linked`,
  `blueprint_referenced`, and `test_specified`.

Missing required beats are Critical unless the skill explicitly says otherwise.

## Dimensional Scoring

Use `references/engineering-dimensions.md`.

- Requirements expect high Precision, Atomicity, Testability, and Abstraction
  Fidelity; high Implementability usually means implementation detail leaked in.
- Blueprints expect high Implementability, Traceability, Coherence, and
  Completeness.
- Work Orders expect maximum Atomicity, Traceability, and Implementability, and
  high Testability.

Flag any Expected High dimension scoring at or below 2. For Work Orders,
Atomicity below 5 means split the work order.

## Approval

If a gate fails, revise before finalizing or present the risk to the user.
Never silently approve generated artifacts with critical quality gaps.
