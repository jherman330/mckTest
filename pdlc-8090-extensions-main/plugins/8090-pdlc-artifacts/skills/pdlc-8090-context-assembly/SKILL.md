---
name: pdlc-8090-context-assembly
description: |
  Shared Work Order context assembly protocol for 8090 transport plugins.
  Use when an agent needs to load a Work Order, linked Requirements,
  Blueprints, supporting artifacts, and execution state before implementation.
  Triggers: "assemble work order context", "load WO context",
  "execution-ready context", "shared context assembly", "implement WO-",
  "work on WO-", "pull WO-".
disable-model-invocation: false
---

# 8090 Work Order Context Assembly

This skill defines the shared context assembly methodology used by 8090
transport plugins. It is transport-neutral: MCP and REST plugins provide
adapters that satisfy the required semantic operations.

## Use This Skill When

- A transport plugin is implementing or documenting Work Order context loading.
- A Work Order implementation flow needs durable per-WO execution state.
- A read-only pull flow needs consistent artifact ordering and quality verdicts.
- MCP and REST behavior need to share one source of truth.

## References

Read these references before assembling context:

1. `plugins/8090-pdlc-artifacts/references/work-order-context-assembly.md`
2. `plugins/8090-pdlc-artifacts/references/work-order-context-adapter-contract.md`
3. `plugins/8090-pdlc-artifacts/references/work-order-context-quality-rules.md`

## Intent Boundary

| User intent | Required behavior |
|-------------|-------------------|
| `pull WO-<n>` / `load work order` | Load remote context and summarize it. Do not assume implementation approval. |
| `implement WO-<n>` / `work on WO-<n>` | Load remote context, write `.agents/work/wo-execution/WO-<n>/` state files, analyze code, and stop at the coherence gate before implementation. |

## Execution State

Use the templates in `templates/` and the initializer in `scripts/` to seed:

```text
.agents/work/wo-execution/WO-<n>/
  checklist.md
  context.md
  implementation-plan.md
  review-log.md
```

Resume existing state instead of overwriting it. Existing user-filled files are
authoritative.

## Transport Responsibilities

The caller must provide a transport adapter. The adapter owns:

- resolving Work Order references
- reading Work Order detail
- extracting linked contexts
- reading Requirements, Blueprints, and text artifacts
- searching Requirements and Blueprints when required
- preserving source provenance
- enforcing plugin-specific auth, liveness, staleness, and safety gates

The shared protocol owns:

- dependency ordering
- batch de-duplication
- `@BlueprintName` follow behavior
- quality verdicts
- blocking gap rules
- durable state layout
- coherence gate requirements

## Non-Negotiable Gates

- Requirements are read before Blueprints.
- Blueprint `@BlueprintName` mentions are followed or recorded as blocking gaps.
- Missing or scaffolded linked Requirements/Blueprints block implementation.
- Implementation does not start until the user approves the action plan.
- Read-only pull summaries do not mutate local execution state unless the user
  requested execution-ready context.
