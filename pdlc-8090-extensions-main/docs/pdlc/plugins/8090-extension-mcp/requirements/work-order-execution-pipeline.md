# Work Order Execution Pipeline

## Overview

The Work Order Execution Pipeline provides end-to-end orchestration for
implementing one or more work orders using upstream PDLC context from
8090 Software Factory. Without this feature, engineers must manually
navigate between the platform UI and their IDE — reading requirements,
cross-referencing blueprints, identifying affected code, building a plan,
and tracking progress across separate tools. This manual context-switching
is error-prone, loses coherence as sessions progress, and produces
implementations that drift from the spec because the spec was only
partially loaded into the agent's context.

The execution pipeline automates the full knowledge-loading and
implementation sequence: it compiles work order references from the
engineer's prompt, gathers upstream requirements and blueprints via the
8090 MCP server, analyzes the local codebase against the work order scope,
produces an action plan, pauses for human approval, delegates
implementation to the existing PDCA work order execution protocol, and
closes with a structured lessons-learned report. The pipeline applies the
Focus Model's progressive disclosure principle — each stage adds
understanding that the previous stage lacked, and the coherence gate
prevents implementation from starting until comprehension is verified.

## Terminology

- **Execution Pipeline**: The nine-stage workflow that takes work order
  references as input and produces implemented code plus a lessons-learned
  report as output.
- **Progressive Disclosure**: The practice of loading context in
  dependency order (requirements before blueprints, blueprints before
  code analysis) so that each stage builds on verified understanding
  from the previous stage.
- **Coherence Gate**: A mandatory human approval checkpoint between the
  planning and implementation stages. Implementation cannot begin until
  the engineer confirms the plan is correct.
- **Context Gather**: The parallelizable stage where upstream blueprint
  and requirement references are collected from each work order's
  metadata.
- **Gap Analysis**: A per-work-order comparison of existing code against
  the work order's scope, identifying files to create, modify, and test.
- **Lessons Learned Report**: A structured post-implementation analysis
  capturing assumptions, errors, automation opportunities, abstraction
  candidates, and spec gaps discovered during execution.
- **Right-Sizing**: Matching the pipeline's process depth to the task's
  complexity — inline execution for trivial changes, subagent
  parallelization for multi-WO batches.

## Requirements

---

### REQ-WOEP-001: Automated Context Assembly

**User Story:** As an engineer, I want the agent to automatically gather
all upstream PDLC context for my target work orders, so that I don't have
to manually find and load requirements and blueprints before implementation
begins.

**Acceptance Criteria:**

- **AC-WOEP-001.1:** When the user references one or more work orders by
  number, UUID, or description, the system shall resolve each reference to
  a confirmed work order identity using the 8090 MCP server.
- **AC-WOEP-001.2:** When work order references are ambiguous (inferred
  from description rather than explicit ID), the system shall present the
  matched work orders and wait for user confirmation before proceeding.
- **AC-WOEP-001.3:** When work orders are confirmed, the system shall
  extract all linked blueprint IDs and requirement document IDs from each
  work order's metadata.
- **AC-WOEP-001.4:** When upstream references are collected, the system
  shall de-duplicate them across all target work orders and build a
  dependency map showing which requirements feed which blueprints feed
  which work orders.
- **AC-WOEP-001.5:** When reading upstream documents, the system shall
  read requirements before blueprints, respecting the PDLC knowledge
  chain ordering.

---

### REQ-WOEP-002: Progressive Comprehension

**User Story:** As an engineer, I want the agent to progressively build
understanding from requirements through blueprints through code analysis,
so that the implementation plan is grounded in the full spec rather than
just the work order description.

**Acceptance Criteria:**

- **AC-WOEP-002.1:** When requirements are read, the system shall extract
  and highlight acceptance criteria, terminology, and feature behavior
  rules relevant to the target work orders.
- **AC-WOEP-002.2:** When blueprints are read, the system shall extract
  solution design sections, data models, API contracts, system contracts,
  and ADRs relevant to the target work orders.
- **AC-WOEP-002.3:** When requirements and blueprints are comprehended,
  the system shall persist collated understanding to
  `.agents/work/wo-execution/WO-<n>/context.md`.
- **AC-WOEP-002.4:** When a work order has no linked blueprint, the system
  shall warn the user and ask whether to proceed with the work order
  description alone or defer until a blueprint is created.
- **AC-WOEP-002.5:** When a linked requirement or blueprint contains only
  template boilerplate, the system shall warn the user that upstream
  context is incomplete.

---

### REQ-WOEP-003: Code-Aware Action Planning

**User Story:** As an engineer, I want the agent to analyze my codebase
against the work order scope before building an action plan, so that the
plan reflects what already exists and only targets what's missing.

**Acceptance Criteria:**

- **AC-WOEP-003.1:** When the code analysis stage runs, the system shall
  identify existing files referenced in the work order scope and read
  their contents.
- **AC-WOEP-003.2:** When existing code is compared against the work
  order requirements, the system shall produce a gap analysis listing
  files to create, files to modify, and specific changes needed in each.
- **AC-WOEP-003.3:** When the action plan is produced, it shall include
  for each work order: files to create, files to modify, tests to write,
  dependencies on other work orders, execution order, and identified
  risks or assumptions.
- **AC-WOEP-003.4:** When the action plan is ready, the system shall
  present it to the user and wait for explicit approval before beginning
  implementation.
- **AC-WOEP-003.5:** When the user rejects the plan, the system shall
  accept feedback and revise the plan without restarting the entire
  pipeline.

---

### REQ-WOEP-004: Guarded Implementation

**User Story:** As an engineer, I want implementation to follow the
approved plan with proper status tracking and quality gates, so that
work orders are completed consistently and traceably.

**Acceptance Criteria:**

- **AC-WOEP-004.1:** When implementation begins for a work order, the
  system shall set the work order status to `in_progress` via the 8090
  MCP server.
- **AC-WOEP-004.2:** When implementing, the system shall follow the
  PDCA cycle from the `pdlc-work-order-execute` skill: pre-flight
  verification, test-first implementation, quality gate execution.
- **AC-WOEP-004.3:** When a work order is implemented, the system shall
  commit changes with the message format `WO-{number}: {description}`.
- **AC-WOEP-004.4:** When work orders have dependencies, the system
  shall implement them in topological order, not in parallel.
- **AC-WOEP-004.5:** When the system sets a work order's status to
  `in_review` or `completed`, it shall first ask the user for explicit
  approval of the status transition.
- **AC-WOEP-004.6:** When verification runs, the system shall write review
  rounds to `.agents/work/wo-execution/WO-<n>/review-log.md` and require
  a final `REVIEW AGENT APPROVED ✅` verdict before final completion.
- **AC-WOEP-004.7:** When final completion is requested, the system shall
  call `complete_work_order` only after all four phase certifications,
  review verdict, test evidence, and user approval gates are satisfied.

---

### REQ-WOEP-005: Post-Implementation Reflection

**User Story:** As an engineer, I want a structured lessons-learned
report after each execution session, so that assumptions, errors,
process gaps, and improvement opportunities are captured while context
is fresh.

**Acceptance Criteria:**

- **AC-WOEP-005.1:** When all target work orders are implemented, the
  system shall analyze the session and produce a lessons-learned report.
- **AC-WOEP-005.2:** When producing the report, the system shall cover
  at minimum: assumptions made, errors encountered, non-obvious lessons,
  automation opportunities, abstraction opportunities, spec gaps
  discovered, and process observations.
- **AC-WOEP-005.3:** When the report is ready, the system shall write it
  to `.agents/work/lessons/YYYYMMDD_HHMM-{wo-numbers}-lessons.md`.
- **AC-WOEP-005.4:** When a spec gap is discovered during implementation,
  the system shall stop and document the gap rather than fabricating
  requirements to fill it.

---

### REQ-WOEP-006: Complexity-Adaptive Execution

**User Story:** As an engineer, I want the pipeline to right-size its
process depth based on the number and complexity of work orders, so that
trivial changes don't incur unnecessary overhead and complex batches get
proper parallelization and checkpointing.

**Acceptance Criteria:**

- **AC-WOEP-006.1:** When a single work order with scope under 3 files
  and no ambiguity is targeted, the system shall execute all stages
  inline without spawning subagents.
- **AC-WOEP-006.2:** When 2–5 independent work orders are targeted, the
  system shall keep context gathering inline for up to 3 work orders,
  parallelize context gathering for larger batches, and parallelize code
  analysis across subagents while keeping implementation sequential.
- **AC-WOEP-006.3:** When 6 or more work orders are targeted, the system
  shall parallelize context gathering and code analysis, topologically
  sort for implementation order, and write checkpoints between work orders.
- **AC-WOEP-006.4:** When the agent's context window is approaching
  capacity, the system shall checkpoint progress and recommend a fresh
  session for remaining work orders rather than continuing with degraded
  context.

---

## Feature Behavior & Rules

**Requirements Before Blueprints.** The pipeline reads requirements
before blueprints because the PDLC knowledge chain flows from
requirements (what and why) to blueprints (how) to work orders (do it).
Loading context out of order produces plans that reference design
decisions without understanding the business intent behind them.

**Coherence Gate Is Mandatory.** The coherence gate between planning
(Stage 7) and implementation (Stage 8) is a hard stop, not an advisory
checkpoint. The agent must present the full plan and receive explicit
approval. Auto-proceeding defeats the purpose of progressive disclosure
— the human is the coherence verifier.

**One Commit Per Work Order.** Each work order produces exactly one
commit with the format `WO-{number}: {description}`. Combining multiple
work orders into a single commit breaks traceability and makes rollback
impossible at the work order level.

**Status Transitions Require Consent.** The pipeline may set a work
order to `in_progress` autonomously (it's starting work), but
`in_review` and `completed` transitions require explicit user approval.
The engineer decides when work is done, not the agent.

**Lessons Are Not Optional.** The reflection stage runs for every
execution session, including sessions with a single trivial work order.
Simple sessions often reveal the most actionable process improvements
because the overhead-to-value ratio is most visible.

**MCP for Reads, REST for Heavy Writes.** The pipeline uses the 8090 MCP
server for all read operations and lightweight status updates. Content
writes (pushing requirements, blueprints, or artifacts back to 8090) go
through the `pdlc-8090-sync` skill's REST client, which provides content
validation, staleness checking, and ProseMirror conversion.
