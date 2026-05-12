# Work Order Execution Pipeline — Feature Blueprint

**Feature:** Work Order Execution Pipeline
**Plugin:** `8090-extension-mcp`
**Requirement:** `docs/pdlc/plugins/8090-extension-mcp/requirements/work-order-execution-pipeline.md`
**Status:** Draft
**Date:** 2026-04-27

---

## Feature Summary

The Work Order Execution Pipeline orchestrates end-to-end implementation
of one or more work orders by progressively loading upstream PDLC context
(requirements, blueprints) from the 8090 MCP server, analyzing the local
codebase, producing a human-approved action plan, delegating
implementation to the existing PDCA work order execution protocol, and
generating a structured lessons-learned report.

The pipeline is primarily skill-driven, with a small initialization script and
templates that seed durable per-work-order state under
`.agents/work/wo-execution/WO-<n>/`. The skill composes existing tools (MCP
server, subagents, Focus Model primitives, artifact verification) into a
coherent workflow; the script and templates make the phase gates resumable.

---

## Component Blueprint Composition

### @8090 PDLC Artifacts

The MCP execution workflow composes `8090-pdlc-artifacts` as its methodology
baseline. It uses Requirements, Blueprints, Work Orders, and
`pdlc-8090-content-verification` review conventions from that plugin while
keeping transport-specific reads and status updates in the MCP layer.

## Feature-Specific Components

### Pipeline Architecture

The pipeline is a nine-stage linear flow with one mandatory human
checkpoint (the coherence gate between planning and implementation).

```mermaid
flowchart TD
    S1[Stage 1: Intake] --> S2[Stage 2: Context Gather]
    S2 --> S3[Stage 3: Collate]
    S3 --> S4[Stage 4: Comprehend Requirements]
    S4 --> S5[Stage 5: Comprehend Blueprints]
    S5 --> S6[Stage 6: Code Analysis]
    S6 --> S7[Stage 7: Action Plan]
    S7 --> CG{Coherence Gate}
    CG -->|Approved| S8[Stage 8: Implement]
    CG -->|Rejected| S7
    S8 --> S9[Stage 9: Reflect]
```

Implements REQ-WOEP-001 through REQ-WOEP-006 through one skill, one init
script, and four per-WO state files.

### Per-WO Execution State

Each target work order owns a directory at
`.agents/work/wo-execution/WO-<n>/`. The directory is initialized by
`plugins/8090-extension-mcp/skills/pdlc-8090-execute/scripts/init-wo-execution.sh`
and contains:

| File | Purpose |
|---|---|
| `checklist.md` | Phase-gated checklist with four phase certifications and final completion |
| `context.md` | Intake metadata, linked requirement/blueprint IDs, comprehension summaries, open questions |
| `implementation-plan.md` | Stage 7 action plan, file/package structure, ordered steps, coherence-gate log |
| `review-log.md` | Verification review rounds and final `REVIEW AGENT APPROVED ✅` verdict |

### Stage Design

#### Stage 1: Intake (REQ-WOEP-001)

**Input:** User prompt containing WO references.

**Resolution strategy:**

| Input Format | Resolution Method | Confirmation Required |
|---|---|---|
| `WO-109` (number) | `read_work_order(work_order_number=109)` | No |
| UUID | `read_work_order(work_order_id=uuid)` | No |
| Description text | `search_work_orders(query=text)` | Yes (AC-WOEP-001.2) |

**Output schema:**

```python
@dataclass
class ResolvedWorkOrder:
    wo_id: str          # UUID
    wo_number: int
    title: str
    status: str
    blueprint_ids: list[str]
    requirement_ids: list[str]
```

**Validation rules:**
- If a resolved WO has status `completed`, warn and ask whether to
  re-implement or skip.
- If `search_work_orders` returns multiple matches for a description,
  present all matches ranked by title similarity and ask the user to
  select.

#### Stage 2: Context Gather (REQ-WOEP-001)

Extracts upstream document references from each WO's metadata. The
blueprint and requirement IDs are already available from Stage 1's
`read_work_order` response — no additional MCP calls are needed for
WO counts <= 3.

**Parallelization threshold (AC-WOEP-006.2):**

| WO Count | Strategy |
|---|---|
| 1–3 | Inline: extract IDs from Stage 1 results directly |
| 4+ | Subagent per WO: read WO, return `{blueprint_ids, requirement_ids}` |

Subagents are read-only. They call `read_work_order` and return
structured data. No codebase access needed.

#### Stage 3: Collate (REQ-WOEP-001)

**De-duplication:** Union all `blueprint_ids` and `requirement_ids`
across WOs. Two WOs linking to the same blueprint produce one read, not
two.

**Dependency map construction:**

```
requirement_ids (unique) → blueprint_ids (unique) → wo_ids (target list)
```

The map is informational — it appears in `context.md` and
in the Stage 7 action plan to show the engineer which specs drive which
work orders.

**Read ordering (AC-WOEP-001.5):** Requirements are read before
blueprints. Within each category, documents are read in the order they
appear in the dependency map (no specific ordering guarantee within
a category).

#### Stage 4: Comprehend Requirements (REQ-WOEP-002)

For each unique requirement ID, call `read_requirement` via MCP.

**Extraction targets:**

| Element | Why |
|---|---|
| Acceptance criteria referenced by target WOs | Defines "done" for implementation |
| Terminology section | Prevents naming drift in code |
| Feature behavior rules | Constraints the implementation must respect |
| Cross-requirement references | Reveals hidden dependencies |

**Empty content detection (AC-WOEP-002.5):** If the requirement body
is under 50 lines or contains only template headings (e.g.,
`## Overview`, `## Requirements` with no content below them), flag it
as boilerplate and warn the user.

**Checkpoint (AC-WOEP-002.3):** Write to
`.agents/work/wo-execution/WO-<n>/context.md` with structure:

```markdown
# Work Order Context: {WO number}
Date: YYYY-MM-DD HH:MM
Stage: 4 — Requirements Comprehension

## Target Work Orders
- WO-109: Add Session Context Hook
- WO-110: Build Session End Checkpoint Hook

## Requirements Summary
### {Requirement Title} (id: {uuid})
**Key acceptance criteria for target WOs:**
- AC-SHOK-004.1: ...
- AC-SHOK-005.1: ...

**Terminology:**
- Hook: ...

**Behavior rules:**
- Non-blocking advisory hooks...
```

#### Stage 5: Comprehend Blueprints (REQ-WOEP-002)

For each unique blueprint ID, call `read_blueprint` via MCP.

**Extraction targets:**

| Element | Why |
|---|---|
| Component composition sections for target WOs | Specifies which shared capabilities are composed |
| Feature-specific components and integration contracts | Defines interfaces the code must implement |
| System contracts | Invariants the implementation must not violate |
| ADRs | Constrains design choices (e.g., "use per-harness layout") |
| Requirement traceability matrix | Verifies full AC coverage |

**Checkpoint:** Append to `context.md` under a new
`## Blueprint Summary` section.

**Presentation (AC-WOEP-002.1, AC-WOEP-002.2):** After appending to
the checkpoint, present a structured summary to the user showing:
- Count of requirements and blueprints loaded
- Key acceptance criteria per WO
- Architectural constraints that will affect implementation
- Any gaps (missing blueprints, empty requirements)

#### Stage 6: Code Analysis (REQ-WOEP-003)

For each WO, analyze the local codebase.

**Procedure per WO:**

1. Parse the WO description for in-scope items (file paths, module
   names, function names)
2. Search the codebase using Glob (file patterns) and rg (symbol
   search)
3. Read existing files in the WO's scope
4. Compare existing code against the WO's acceptance criteria
5. Classify each file as: exists-and-complete, exists-but-incomplete,
   or does-not-exist

**Parallelization threshold (AC-WOEP-006.2):**

| WO Count | Strategy |
|---|---|
| 1–2 | Inline: analyze sequentially in current agent |
| 3+ | Subagent per WO: each searches codebase independently |

**Output schema:**

```python
@dataclass
class GapAnalysis:
    wo_id: str
    wo_number: int
    existing_files: list[str]       # files that exist and are relevant
    files_to_create: list[str]      # files that need to be created
    files_to_modify: list[str]      # files that need changes
    gaps: list[str]                 # specific missing items
    conflicts: list[str]            # items that contradict the spec
    estimated_scope: str            # e.g., "2 files, ~30 lines"
```

#### Stage 7: Action Plan (REQ-WOEP-003)

Synthesize Stages 4–6 into an implementation plan.

**Plan structure per WO:**

1. **Status transition:** Current status → target status
2. **Files to create:** Path, purpose, approximate LOC
3. **Files to modify:** Path, specific change description
4. **Tests to write:** Path, coverage target
5. **Dependencies:** Other WOs that must complete first
6. **Risks and assumptions:** Anything not explicit in the spec

**Execution order (AC-WOEP-004.4):** If WOs have dependencies (shared
files, sequential coupling), specify topological order. If independent,
note that they can be parallelized.

**Write the plan** to
`.agents/work/wo-execution/WO-<n>/implementation-plan.md`.

#### Coherence Gate (REQ-WOEP-003)

**Hard stop (AC-WOEP-003.4).** Present the full action plan. Do not
proceed until the user says "approved", "go", "looks good", "proceed",
or equivalent affirmative.

**Rejection handling (AC-WOEP-003.5):** If rejected, accept feedback,
revise the affected sections of the plan, and re-present. Do not restart
from Stage 1.

#### Stage 8: Implement (REQ-WOEP-004)

**Per-WO execution loop:**

```mermaid
flowchart TD
    A[Set WO status: in_progress] --> B[Re-read implementation-plan.md]
    B --> C[Delegate to pdlc-work-order-execute]
    C --> D{Quality gates pass?}
    D -->|Yes| E[Commit: WO-N: description]
    D -->|No| F[Fix and re-check]
    F --> D
    E --> G[Report to user]
    G --> H{More WOs?}
    H -->|Yes| A
    H -->|No| I[Stage 9: Reflect]
```

**Status management:**
- `in_progress` → set autonomously when starting a WO (AC-WOEP-004.1)
- `in_review` → requires user approval (AC-WOEP-004.5)
- `completed` → requires user approval (AC-WOEP-004.5)

**Parallelization (AC-WOEP-006.2):**
- Independent WOs (no shared files, no declared dependency) → may run
  in parallel subagents
- Dependent WOs → must run sequentially in topological order
- Default when dependency is unclear → sequential (conservative)

#### Stage 9: Reflect (REQ-WOEP-005)

**Analysis dimensions:**

| Dimension | Source | Output |
|---|---|---|
| Assumptions | Compare plan vs. actual implementation | List of assumptions, validated or not |
| Errors | Failures during Stages 6–8 | Root cause + resolution for each |
| Lessons | Non-obvious discoveries | Patterns worth carrying forward |
| Automation | Repetitive manual steps observed | Candidates for scripting or tooling |
| Abstraction | Duplicate patterns across WOs | Candidates for shared utilities |
| Spec gaps | Ambiguities encountered during implementation | Items to feed back to requirements |
| Process | Pipeline friction points | Suggestions for skill improvement |

**Output path (AC-WOEP-005.3):**
`.agents/work/lessons/YYYYMMDD_HHMM-{wo-numbers}-lessons.md`

Create the `.agents/work/lessons/` directory if it does not exist.

---

## System Contracts

### Contract: Progressive Disclosure Ordering

**Parties:** Pipeline orchestrator → MCP read operations
**Invariant:** Requirements shall be read before blueprints, and
blueprints before code analysis, for every execution of the pipeline.
**Violation behavior:** If a blueprint is read before its linked
requirement, `context.md` will lack requirement context
for that blueprint's design decisions. The agent re-reads the
requirement and appends it to `context.md` before proceeding.
**Requirements:** REQ-WOEP-001 (AC-001.5), REQ-WOEP-002

### Contract: Coherence Gate Absolutism

**Parties:** Pipeline orchestrator → User
**Invariant:** No implementation (Stage 8) shall begin without explicit
user approval of the action plan (Stage 7).
**Violation behavior:** If the agent begins writing code without
approval, the coherence contract is broken. The agent must stop, present
the plan, and wait for approval before any further implementation.
**Requirements:** REQ-WOEP-003 (AC-003.4)

### Contract: Status Transition Consent

**Parties:** Pipeline orchestrator → 8090 MCP server
**Invariant:** The pipeline may autonomously transition a work order to
`in_progress` but shall not transition to `in_review` or `completed`
without explicit user consent.
**Violation behavior:** If a terminal status is set without consent,
the agent must immediately inform the user and offer to revert.
**Requirements:** REQ-WOEP-004 (AC-004.5)

### Contract: Per-WO State Durability

**Parties:** Pipeline stages → `.agents/work/` filesystem
**Invariant:** Stages 0, 4, 5, 7, and verification shall persist their output to
the per-WO execution directory before proceeding to the next stage.
**Violation behavior:** If a stage completes without writing its
state file, context recovery after a session break will skip that stage's
understanding. The agent must re-run the stage to reconstruct the
missing `context.md`, `implementation-plan.md`, or `review-log.md` content.
**Requirements:** REQ-WOEP-002 (AC-002.3), REQ-WOEP-006 (AC-006.4)

---

## Architecture Decision Records

### ADR-WOEP-01: MCP Server for Reads Over REST Client

**Context:** The `8090-extension-ui` plugin has two interfaces to
8090: the REST client (`api_client_8090.py`) with full bootstrap ceremony
(auth resolution, staleness checks, plugin path resolution) and the 8090
MCP server which is available directly in the agent's tool context.

**Decision:** Use the MCP server for all read operations (work orders,
blueprints, requirements) and lightweight writes (status updates). Use
the REST client only for content writes that need validation and
ProseMirror conversion.

**Rationale:**
1. The MCP server eliminates bootstrap overhead for operations that only
   read platform context. The pipeline's primary bottleneck is
   comprehension, not transport.
2. The pipeline does not write content to 8090 (it writes code locally).
   Status updates via MCP's `edit_work_orders` are sufficient.
3. Content writes (pushing updated requirements/blueprints after
   implementation) are deferred to `pdlc-8090-sync`, which already
   handles REST bootstrap, validation, and ProseMirror conversion.

**Trade-off:** MCP reads bypass the API staleness gate. This is
acceptable because staleness primarily affects write operations (stale
API contract → corrupted writes). Read operations with a stale contract
may return slightly different response shapes but are unlikely to cause
data loss. If the API changes read response shapes significantly, MCP
tool errors will surface the incompatibility immediately.

**Grounding:** REQ-WOEP-001

### ADR-WOEP-02: Skill-Driven Implementation With Scripted Initialization

**Context:** The pipeline could be implemented as a Python orchestrator
script (like `pdlc-sync.py`) or as a skill-driven workflow with a small
initializer for durable state.

**Decision:** Implement as `SKILL.md` plus
`scripts/init-wo-execution.sh` and markdown templates. The skill composes
existing tools (MCP server, subagents, Focus Model primitives,
`pdlc-work-order-execute`, and `pdlc-8090-content-verification`); the script
only creates the per-WO execution directory and seed files.

**Rationale:**
1. The pipeline's value is in its sequencing and decision-making, not
   in computation. Every stage either calls an MCP tool or delegates to
   an existing skill.
2. A Python orchestrator would duplicate tool-calling logic that the
   agent already provides natively (MCP calls, file I/O, subagent
   dispatch).
3. The initializer makes resume behavior concrete without turning the workflow
   into a large custom runtime.
4. Iterating on the workflow remains mostly a markdown/template edit, with the
   shell script limited to idempotent file creation.

**Trade-off:** There is still no full runtime enforcing stage ordering. The
agent follows the instructions; the file templates and checklist make deviation
visible, and the init script fails closed if state already exists.

**Grounding:** REQ-WOEP-006

### ADR-WOEP-03: Parallelization via Subagents Over Batch Scripts

**Context:** Multi-WO operations could use batch Python scripts (single
bootstrap, loop) or subagent parallelization (one agent per WO).

**Decision:** Use subagents for stages that require codebase reasoning
(Stage 6: Code Analysis). Keep MCP-only context stages inline for small
batches, but allow Stage 2 context gathering to fan out for batches larger
than 3 work orders. Use batch scripts only for mechanical operations
(status updates on N work orders).

**Rationale:**
1. Code analysis requires reading and reasoning about code — this is
   inherently an LLM task, not scriptable.
2. MCP reads are fast and don't benefit from parallelization at low
   WO counts (< 4).
3. Status updates are mechanical and benefit from script-based batching
   (single MCP call with array of edits).

**Trade-off:** Subagent overhead (context setup, token cost) for
Stage 6. Mitigated by the right-sizing gate: subagents are only spawned
when WO count exceeds the inline threshold.

**Grounding:** REQ-WOEP-006 (AC-006.1, AC-006.2, AC-006.3)

### ADR-WOEP-04: Lessons Learned as Mandatory Stage

**Context:** The reflection stage (Stage 9) could be optional, triggered
only when errors occur or when the user requests it.

**Decision:** Stage 9 is mandatory for every pipeline execution,
regardless of WO count or complexity.

**Rationale:**
1. Simple sessions often reveal the highest-value process improvements
   because the overhead-to-value ratio is most visible.
2. Making reflection optional means it never happens — engineers skip
   it under time pressure, which is exactly when lessons matter most.
3. The report is low-cost (agent analyzes its own session, no external
   calls) and high-value (captures context while it's fresh).

**Trade-off:** Adds ~2 minutes to every session. Acceptable because the
report often identifies improvements worth hours of future savings.

**Grounding:** REQ-WOEP-005

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|---|---|---|
| REQ-WOEP-001 | Stages 1–3 (Intake, Context Gather, Collate) | Full — all ACs addressed |
| REQ-WOEP-002 | Stages 4–5 (Comprehend Requirements, Comprehend Blueprints) | Full — all ACs addressed |
| REQ-WOEP-003 | Stages 6–7 + Coherence Gate (Code Analysis, Action Plan) | Full — all ACs addressed |
| REQ-WOEP-004 | Stage 8 (Implement) | Full — all ACs addressed |
| REQ-WOEP-005 | Stage 9 (Reflect) | Full — all ACs addressed |
| REQ-WOEP-006 | Right-Sizing Gate, parallelization thresholds throughout | Full — all ACs addressed |
