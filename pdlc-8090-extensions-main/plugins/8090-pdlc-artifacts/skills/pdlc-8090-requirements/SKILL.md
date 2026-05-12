---
name: pdlc-8090-requirements
description: |
  Author and manage requirements documents, handling drift between local
  mini-PDLC feature files and 8090 Software Factory Requirements.
  Triggers: "write requirement", "author requirement", "refine feature",
  "save requirement", "update requirement", "edit requirement",
  "push to refinery", "push requirements", "pull requirements",
  "sync requirements".
disable-model-invocation: false
---

# 8090 Requirements Agent Skill

Author Requirements documents and manage drift between local mini-PDLC files
and 8090 Software Factory.

## Core Invariants

- Requirements is the canonical 8090 name; Refinery is a legacy synonym.
- Requirements define WHAT and WHY, never HOW. Implementation details belong in
  Blueprints.
- If writing class names, API endpoints, schemas, or implementation steps, stop
  and restate as observable behavior.
- For client, writer, and search setup, use
  `plugins/8090-extension-ui/skills/pdlc-8090-sync/SKILL.md`.
- Use `plugins/8090-pdlc-artifacts/references/local-working-model.md`,
  `plugins/8090-pdlc-artifacts/references/sync-workflows.md`,
  `plugins/8090-pdlc-artifacts/references/artifact-quality-gates.md`, and
  `plugins/8090-pdlc-artifacts/references/drift-cascade-protocols.md` only when needed.

## Document Types

- Product Overview Documents: business problem, personas, success metrics,
  product description, current state, and technical requirements. Narrative
  prose, not structured requirements.
- Feature Requirements Documents: one feature, structured requirements, and
  acceptance criteria.

FRDs have exactly `Overview`, `Terminology`, and `Requirements` sections. IDs
follow `REQ-{PREFIX}-{NNN}` and `AC-{PREFIX}-{NNN}.{N}`. Derive a stable
2-5 character prefix from the feature name, never reuse removed IDs, and use
shall/should/may precisely. See `plugins/8090-pdlc-artifacts/references/syntax-guide.md` for full syntax.

## Challenge Prompts

| Trigger | Response |
|---------|----------|
| Requirement is vague or unmeasurable | Ask for the concrete metric or observable behavior |
| AC contains implementation detail | Ask to restate as WHAT, not HOW |
| User story lacks outcome | Ask what the user gains |
| One AC covers multiple behaviors | Warn and split into atomic criteria |

## Workflows

### Author New Requirements

Triggers: "write requirement for", "refine", "author requirement".

1. Gather user intent, codebase context, existing local docs, and, if active,
   8090 state via `client.list_requirements_tree()`, `client.get_requirement()`,
   and `search.search_requirements()`.
2. Determine scope under `docs/pdlc/plugins/<name>/requirements/` when
   plugin-scoped.
3. Draft the FRD or overview in `.agents/work/YYYYMMDD_HHMM-refinery-<slug>.md`.
4. Run `plugins/8090-pdlc-artifacts/references/artifact-quality-gates.md`.
5. Present the draft and wait for approval.
6. On approval, write `docs/pdlc/<scope>/requirements/<slug>.md`.
7. Run the Requirements -> Blueprints cascade in
   `plugins/8090-pdlc-artifacts/references/drift-cascade-protocols.md`.

### Reconcile Back Drift

Triggers: "reconcile requirements", "back drift requirements".

Inventory local requirements, ask the user for scope, compare selected docs to
the implementation, and write
`.agents/work/YYYYMMDD_HHMM-drift-refinery-<slug>.md` with Executive Summary,
New in Code, Changed in Code, Missing from Code, Contradictions, and Proposed
Updates. Update local files only after approval, then run the cascade check.

### Push Or Pull

Triggers: "push requirements", "push to refinery", "pull requirements",
"sync requirements".

Use `plugins/8090-pdlc-artifacts/references/sync-workflows.md`. Requirement-specific calls are:

- Read: `client.list_requirements_tree()`, `client.get_requirement()`,
  `search.search_requirements()`
- Write: `writer.save("requirement", doc_id, merged_markdown)`

Treat "push to refinery" as "push Requirements". If the direction is
ambiguous, ask whether to push local changes to 8090 or pull 8090 content down.

## Anti-Patterns

| Anti-Pattern | Do Instead |
|--------------|------------|
| Implementation details in requirements | Keep WHAT/WHY in Requirements; HOW goes to Blueprints |
| Mechanical copy to 8090 | Read, diff, merge, and preserve upstream content |
| Pushing without approval | Present drafts and get per-artifact approval |
| Compound ACs | Split to one behavior per AC |
| Changing requirements without checking blueprints | Run the downstream cascade |

## Further Reading

- `plugins/8090-pdlc-artifacts/references/templates/feature-requirements.md`
- `plugins/8090-pdlc-artifacts/references/templates/product-overview.md`
- `plugins/8090-pdlc-artifacts/references/examples/e-commerce-frd.md`
- `plugins/8090-pdlc-artifacts/references/methodology.md`
- `plugins/8090-pdlc-artifacts/references/traceability/requirements-traceability.md`
- `plugins/8090-pdlc-artifacts/references/interoperability-glossary.md`
- `plugins/8090-pdlc-artifacts/references/agent-roles/refinery-agent.md`
