---
name: pdlc
description: |
  Product Development Lifecycle aligned with 8090 Software Factory artifacts:
  Requirements, Blueprints, Work Orders, Execution, Verification, and Validator.
  Refinery, Foundry, and Planner are legacy synonyms. Works with 8090 Software
  Factory. Use when working on any structured software project.
  Triggers: "pdlc", "pipeline", "lifecycle", "phases", "quality gate",
  "review workflow", "multi-model review", "post-implementation review",
  "what phase", "which phase", "development process".
disable-model-invocation: false
---

# Product Development Lifecycle (PDLC)

Use this skill to orient work in the 8090-aligned lifecycle and route to the
right artifact skill. For detailed artifact conventions, load only the relevant
specialized skill or reference.

## Pipeline

1. Requirements: define what to build and why.
2. Blueprints: define how to build it.
3. Work Orders: decompose blueprints into atomic implementation units.
4. Execution: build according to approved blueprints and work orders.
5. Verification: verify against acceptance criteria and real infrastructure.
6. Validator: collect production feedback and feed it back into Requirements.

Legacy names are accepted as synonyms: Refinery = Requirements, Foundry =
Blueprints, Planner = Work Orders. Prefer canonical artifact names in new
output. See `plugins/8090-pdlc-artifacts/references/interoperability-glossary.md`.

## Phase Routing

| Phase | Use | Produces |
|-------|-----|----------|
| Requirements | `pdlc-8090-requirements` | Product overview docs and FRDs |
| Blueprints | `pdlc-8090-blueprints` | Container, component, feature blueprints, system diagrams |
| Work Orders | `pdlc-8090-work-orders` | Atomic work orders with scope, dependencies, and coverage IDs |
| Content Verification | `pdlc-8090-content-verification` | Sampled verification before push or execution input |

## Execution And Verification Practices

- Read the work item and referenced blueprints before implementing.
- Keep implementation slices small enough for a single reviewable change.
- Use subagents for independent implementation tasks; batch tightly coupled
  work in one context.
- Run code, spec, and requirements reviews when artifacts exist.
- Smoke-test significant work against real services when possible; unit tests
  alone miss infrastructure and runtime failure modes.

## Local Working Model

Local PDLC files in `docs/pdlc/` are working memory between code and optional
8090 collaboration. Use `plugins/8090-pdlc-artifacts/references/local-working-model.md` for details.

Back drift is implementation that is no longer reflected in design docs. When
detected, present a drift summary, draft updates under `.agents/work/`, and
write local files only after approval. 8090 sync is user-initiated.

## Workflows

### Assess Project Status

Triggers: "what phase", "which phase", "where are we", "project status".

1. Inventory local `docs/pdlc/` requirements, blueprints, and work-order plans.
2. If `pdlc-8090-sync` is active, inventory 8090 state via
   `client.list_requirements_tree()`, `client.list_blueprints()`, and
   `client.list_work_orders_grouped()`.
3. Check architecture and planning alerts if the API client exposes them.
4. Compare local and 8090 artifacts for unpushed local work and unpulled remote
   work.
5. Report phase, artifact inventory, drift indicators, and recommended next
   action.

### Explain The Pipeline

Triggers: "pdlc", "pipeline", "lifecycle", "development process".

Explain the six phases and route artifact-specific questions to the relevant
skill. If the user asks about one phase, answer at that level and mention the
next gate.

## 8090 Mapping

| Canonical Artifact | Legacy Module | Purpose |
|--------------------|---------------|---------|
| Requirements | Refinery | Product overview, feature tree, FRDs |
| Blueprints | Foundry | Foundation and feature-level technical design |
| Work Orders | Planner | Work orders organized by phase and dependency |
| Feedback | Validator | Structured production feedback |

## Further Reading

- `plugins/8090-pdlc-artifacts/references/methodology.md`
- `plugins/8090-pdlc-artifacts/references/syntax-guide.md`
- `plugins/8090-pdlc-artifacts/references/templates/`
- `plugins/8090-pdlc-artifacts/references/examples/`
- `plugins/8090-pdlc-artifacts/references/traceability/`
- `plugins/8090-pdlc-artifacts/references/agent-roles/`
