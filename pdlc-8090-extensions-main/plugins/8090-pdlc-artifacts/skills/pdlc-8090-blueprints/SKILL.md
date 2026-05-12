---
name: pdlc-8090-blueprints
description: |
  Author and manage technical blueprints, handling drift between local
  mini-PDLC feature files and 8090 Software Factory Blueprints.
  Triggers: "write blueprint", "author blueprint", "design feature",
  "save blueprint", "update blueprint", "edit blueprint",
  "push to foundry", "push blueprints", "pull blueprints",
  "sync blueprints", "architect feature".
disable-model-invocation: false
---

# 8090 Blueprints Agent Skill

Author technical Blueprints and manage drift between local mini-PDLC files and
8090 Software Factory.

## Core Invariants

- Blueprints is the canonical 8090 name; Foundry is a legacy synonym.
- Blueprints describe HOW the system is structured and behaves to satisfy
  Requirements.
- Always read the corresponding requirement before authoring or updating a
  blueprint.
- Blueprints are code-grounded: components map to real runtime components,
  elements map to real schemas and types, and architecture fiction is a failure.
- For shared local file, sync, quality, and cascade rules, read only the needed
  sections of `plugins/8090-pdlc-artifacts/references/local-working-model.md`,
  `plugins/8090-pdlc-artifacts/references/sync-workflows.md`,
  `plugins/8090-pdlc-artifacts/references/artifact-quality-gates.md`, and
  `plugins/8090-pdlc-artifacts/references/drift-cascade-protocols.md`.

## Blueprint Types And Syntax

| Type | Category | Purpose |
|------|----------|---------|
| Container Blueprint | Foundation | C4 container or deployable unit |
| Component Blueprint | Foundation | Reusable capability spanning components |
| Feature Blueprint | Feature | Composes shared capabilities to satisfy an FRD |
| System Diagram | Foundation | Visual architecture using Mermaid |

Mention syntax: `#ComponentName` for runtime components, `` `ElementName` ``
for data shapes/contracts, and `@SystemEntity` for platform documents. Use
`component` blocks for runtime nodes and `model` blocks for domain models. See
`plugins/8090-pdlc-artifacts/references/syntax-guide.md` for full syntax.

Feature Blueprints are composition-first: identify Component Blueprints, explain
how the feature uses them, then add feature-specific components only for what is
left. Include Feature Summary, Component Blueprint Composition,
Feature-Specific Components, System Contracts, and ADRs.

## Challenge Prompts

| Trigger | Response |
|---------|----------|
| Requirements are too vague to blueprint | Ask what threats, error cases, or design scenarios must be addressed |
| Feature spans multiple bounded contexts | Ask whether to cover full scope or focus on one area |
| Blueprint duplicates an existing Component Blueprint | Warn and compose the existing capability instead |
| Proposed components do not exist in code | Flag architecture fiction and ask whether to create or remove them |

## Workflows

### Author New Blueprint

Triggers: "write blueprint for", "design", "architect feature".

1. Read upstream requirements from local docs, then from 8090 if sync is active.
2. Gather codebase context, existing local blueprints, and, if active,
   `client.list_blueprints()`, `client.get_blueprint()`, and
   `search.search_blueprints()`.
3. Determine scope: feature, foundation, system diagram, or plugin-scoped.
4. Draft in `.agents/work/YYYYMMDD_HHMM-foundry-<slug>.md`.
5. Run `plugins/8090-pdlc-artifacts/references/artifact-quality-gates.md`.
6. Present draft and wait for approval.
7. On approval, write `docs/pdlc/<scope>/blueprints/<slug>.md`.
8. Run the Blueprints -> Work Orders cascade in
   `plugins/8090-pdlc-artifacts/references/drift-cascade-protocols.md`.

### Reconcile Back Drift

Triggers: "reconcile blueprints", "back drift blueprints",
"implementation drift".

Inventory local blueprints, ask the user for scope, compare selected blueprints
to the current codebase, and write
`.agents/work/YYYYMMDD_HHMM-drift-foundry-<slug>.md` with Executive Summary,
New in Code, Changed in Code, Missing from Code, Contradictions, and Proposed
Updates. Update local files only after approval, then run the cascade check.

### Push Or Pull

Triggers: "push blueprints", "push to foundry", "pull blueprints",
"sync blueprints".

Use `plugins/8090-pdlc-artifacts/references/sync-workflows.md`. Blueprint-specific calls are:

- Read: `client.list_blueprints()`, `client.get_blueprint()`,
  `search.search_blueprints()`
- Write: `writer.save("blueprint", bp_id, merged_markdown)`

Treat "push to foundry" as "push Blueprints". If direction is ambiguous, ask
whether to push local changes to 8090 or pull 8090 content down.

## Anti-Patterns

| Anti-Pattern | Do Instead |
|--------------|------------|
| Writing without requirements | Ground every blueprint in upstream requirements |
| Architecture fiction | Document real components or explicit intended new components |
| Redefining Component Blueprint responsibilities | Reference and compose shared capabilities |
| Duplicating another blueprint | Reference by name |
| Pushing without approval | Present drafts and get per-artifact approval |

## Further Reading

- `plugins/8090-pdlc-artifacts/references/templates/feature-blueprint.md`
- `plugins/8090-pdlc-artifacts/references/templates/component-blueprint.md`
- `plugins/8090-pdlc-artifacts/references/templates/container-blueprint.md`
- `plugins/8090-pdlc-artifacts/references/templates/system-diagram.md`
- `plugins/8090-pdlc-artifacts/references/examples/e-commerce-feature-blueprint.md`
- `plugins/8090-pdlc-artifacts/references/syntax-guide.md`
- `plugins/8090-pdlc-artifacts/references/methodology.md`
- `plugins/8090-pdlc-artifacts/references/traceability/blueprint-traceability.md`
- `plugins/8090-pdlc-artifacts/references/interoperability-glossary.md`
- `plugins/8090-pdlc-artifacts/references/agent-roles/foundry-agent.md`
