---
name: pdlc-8090-work-orders
description: |
  Decompose blueprints into atomic work orders and manage drift between
  local mini-PDLC plans and 8090 Software Factory Work Orders.
  Triggers: "plan work orders", "plan feature", "decompose blueprint",
  "generate work orders", "create work orders", "pull work orders",
  "sync work orders".
disable-model-invocation: false
---

# 8090 Work Orders Agent Skill

Decompose Blueprints into atomic Work Orders and manage drift between local
plans and 8090 Software Factory.

## Core Invariants

- Work Orders is the canonical 8090 name; Planner is a legacy synonym.
- Work Orders are downstream of Blueprints, which are downstream of
  Requirements. Read the corresponding blueprint and requirement before
  generating work orders.
- One work order = one independently executable implementation unit = one
  reviewable change. The system must remain runnable after every work order.
- Dependencies may reference only merged predecessor work, never uncommitted
  assumptions.
- For shared local file, sync, and quality rules, load only the needed sections
  of `plugins/8090-pdlc-artifacts/references/local-working-model.md`,
  `plugins/8090-pdlc-artifacts/references/sync-workflows.md`, and
  `plugins/8090-pdlc-artifacts/references/artifact-quality-gates.md`.

## Required Structure

Each work order must include Summary, In Scope, Out of Scope, Requirements,
Blueprints, and E2E Acceptance Tests. Copy requirement and acceptance-criteria
wording verbatim. Include `COV_{PREFIX}_{NNN}` coverage IDs in tests and
`@COV_{PREFIX}_{NNN}` references where useful.

## Scoping Rules

- Describe the work order in one sentence without "and" or "also".
- Implement only what the blueprint specifies. No YAGNI additions.
- Touch at most 5-7 files and target less than 45 minutes of agent execution.
- Use vertical slices where possible; split CRUD by operation and risky changes
  by safety step.
- If extra work is discovered, create a separate work order and note the
  discovery. Do not expand scope silently.

## Challenge Prompts

| Trigger | Response |
|---------|----------|
| Blueprint is too thin to decompose | Ask whether to proceed with assumptions or flesh out the blueprint |
| Feature would produce more than 15 work orders | Ask whether to split the feature |
| Work order touches more than 7 files | Warn and split further |
| Circular dependencies detected | Propose extracting the shared concern into a separate WO |

## Workflows

### Generate Work Orders From Blueprint

Triggers: "plan work orders for", "decompose blueprint", "generate work
orders".

1. Read the blueprint from local docs first, then 8090 if sync is active.
2. Read the requirement for acceptance criteria and scope.
3. Compare REQ-IDs in the blueprint against the current FRD. If stale, warn and
   ask whether to proceed or update the blueprint first.
4. Gather codebase context and, if active, existing work orders via
   `client.list_work_orders_grouped()`, `client.get_work_order()`, and
   `search.search_work_orders()`.
5. Decompose into atomic work orders using the scoping rules.
6. Draft `.agents/work/YYYYMMDD_HHMM-planner-<feature-slug>.md`.
7. Run `plugins/8090-pdlc-artifacts/references/artifact-quality-gates.md`.
8. Present the draft and wait for approval.
9. On approval, create remote WOs if sync is active and update
   `docs/pdlc/<scope>/planner/<feature-slug>-workorders.md`.

### Mapping Work Orders To API Calls

- Title: `## WO: <description>` without the `WO:` prefix.
- Description: everything below the title becomes `markdown`.
- Create: `client.create_work_order(title, markdown)`.
- Description updates: `client.update_work_order_description(wo_id, markdown)`.
- Phase: resolve UUID with `client.get_phase_options()` and call
  `client.set_phase(wo_id, phase_id)`.
- Blueprint link: resolve blueprint ID and call `client.link_blueprints()`.
- Dependencies: read dependency state from `client.get_work_order()`. Only write
  dependency changes through a documented `client.update_work_orders([ops])`
  operation type after confirming the current API contract; otherwise record the
  dependency intent in the work order description/comments for user follow-up.
- Parent and assignee: use `client.set_parent()`, `client.set_assignee()`, and
  `client.get_assignee_options()`.

### Reconcile, Push, Or Pull

Triggers: "reconcile work orders", "push work orders", "pull work orders",
"sync work orders".

Use `plugins/8090-pdlc-artifacts/references/sync-workflows.md`. Work-order-specific reads use
`client.list_work_orders_grouped()`, `client.get_work_order()`, and
`search.search_work_orders()`. Remote writes use create/update description plus
per-field setters or `client.update_work_orders([ops])`.

If direction is ambiguous, ask whether to push local changes to 8090 or pull
8090 content down to local files.

## Anti-Patterns

| Anti-Pattern | Do Instead |
|--------------|------------|
| Kitchen-sink work order | Split into focused WOs |
| Refactor bundled with feature work | Separate refactor and feature WOs |
| Future-proofing | Build only what the blueprint requires |
| Implicit dependency | Declare dependencies on merged work only |
| Scope creep language | Create a separate work order |
| Generating WOs without a blueprint | Ground work in the upstream blueprint |
| Pushing without approval | Get per-work-order approval |

## Further Reading

- `plugins/8090-pdlc-artifacts/references/templates/work-order.md`
- `plugins/8090-pdlc-artifacts/references/examples/e-commerce-work-order.md`
- `plugins/8090-pdlc-artifacts/references/methodology.md`
- `plugins/8090-pdlc-artifacts/references/syntax-guide.md`
- `plugins/8090-pdlc-artifacts/references/interoperability-glossary.md`
- `plugins/8090-pdlc-artifacts/references/agent-roles/planner-agent.md`
