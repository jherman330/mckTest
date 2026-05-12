# Blueprint: Work Order Decomposition

## Feature Summary

Work order decomposition is a skill-driven feature of the `8090-pdlc-artifacts`
plugin that transforms technical blueprints into atomic, independently executable
units of implementation work. The feature is implemented entirely as an agent
skill (`pdlc-8090-work-orders/SKILL.md`) — there is no runtime code, no services, and no
persistent state beyond markdown files on disk. The agent's LLM is the
decomposition engine; the skill constrains its behavior through scoping rules,
validation checklists, splitting strategies, and structured templates.

The skill supports four workflows: generate work orders from a blueprint,
reconcile implementation drift back into the plan, push local plans to 8090
Software Factory, and pull remote plans to local files. All workflows operate
local-first; 8090 integration is optional and gated on whether `pdlc-8090-sync` has
been activated in the current session.

**Requirement coverage:**

| Requirement | Theme |
|---|---|
| REQ-WDEC-001 | Blueprint decomposition trigger and input gathering |
| REQ-WDEC-002 | Consistent work order structure |
| REQ-WDEC-003 | Single responsibility enforcement |
| REQ-WDEC-004 | Atomicity and size constraints |
| REQ-WDEC-005 | Dependency sequencing and phasing |
| REQ-WDEC-006 | Scope boundary enforcement |
| REQ-WDEC-007 | Requirement traceability via coverage IDs |
| REQ-WDEC-008 | Splitting strategies for oversized work orders |
| REQ-WDEC-009 | Implementation drift detection and reconciliation |
| REQ-WDEC-010 | Push synchronization (local → 8090) |
| REQ-WDEC-011 | Pull synchronization (8090 → local) |
| REQ-WDEC-012 | Validation and quality gates |
| REQ-WDEC-013 | User approval workflow |

---

## Component Blueprint Composition

This feature is composed from the agent skill itself and the reference materials
that parameterize it. There are no runtime components in the traditional sense —
the "components" are sections of the skill document that the agent internalizes
at conversation load time.

### Skill Document as Architecture

The `pdlc-8090-work-orders/SKILL.md` skill document is the sole implementation artifact.
It is a YAML-frontmatter markdown file containing structured instructions that
an LLM-based coding agent follows at inference time. The skill is loaded into
the agent's context window when a trigger phrase is detected, and all
decomposition logic executes as constrained LLM reasoning — not as procedural
code.

This means the "architecture" is the structure of the skill document itself:

| Skill Section | Architectural Role | Requirements Served |
|---|---|---|
| Work Order Structure | Output schema — defines the shape of every generated work order | REQ-WDEC-002 |
| Scoping Rules | Constraint engine — four rules the agent must verify against every work order | REQ-WDEC-003, REQ-WDEC-004, REQ-WDEC-006 |
| Splitting Strategies | Decision catalog — patterns for decomposing oversized work orders | REQ-WDEC-008 |
| Scope Boundary Enforcement | Include/exclude lists that prevent scope creep | REQ-WDEC-006 |
| Validation Checklist | Quality gate — nine checks run before finalizing any work order | REQ-WDEC-012 |
| Conventions (Coverage IDs) | Traceability mechanism — links work orders to requirements | REQ-WDEC-007 |
| Workflows | Orchestration protocols — step-by-step flows for generate, drift, push, pull | REQ-WDEC-001, REQ-WDEC-009–013 |
| Anti-Patterns | Negative examples that train the agent to recognize violations | REQ-WDEC-003, REQ-WDEC-006 |
| When to Challenge | Push-back triggers — conditions where the agent must pause and ask the user | REQ-WDEC-001, REQ-WDEC-004, REQ-WDEC-005 |

### Reference Material Composition

The skill references four supporting documents that supply templates, examples,
and platform-specific configuration:

| Reference | Role | How the Skill Uses It |
|---|---|---|
| `references/templates/work-order.md` | Canonical work order template with writing rules | Defines the output schema for generated work orders (REQ-WDEC-002) |
| `references/examples/e-commerce-work-order.md` | Complete worked example (Checkout Payment Flow) | Few-shot exemplar the agent uses to calibrate structure and tone |
| `references/agent-roles/planner-agent.md` | 8090 Planner module configuration content | Provides the instructions and description guidelines pasted into 8090 Settings |
| `references/methodology.md` | Document taxonomy and section structure conventions | Ensures work orders conform to the broader PDLC document system |
| `references/syntax-guide.md` | Coverage ID, mention syntax, and ADR format conventions | Enforces correct `COV_`, `#Component`, `` `Element` ``, `@Entity` syntax |

### Relationship: Skill ↔ 8090-Sync

The planner skill delegates all 8090 API operations to the `pdlc-8090-sync` skill's
client infrastructure. It does not instantiate API clients directly. When
`pdlc-8090-sync` has been activated in the session, the planner skill gains access to
`client.list_blueprints()`, `client.create_work_order()`,
`client.update_work_order()`, and related methods. When `pdlc-8090-sync` is not
active, all workflows operate on local files only, and push/pull workflows
inform the user that 8090 is unavailable. This dependency is optional — the
skill is fully functional without it (REQ-WDEC-010, AC-WDEC-010.4;
REQ-WDEC-011, AC-WDEC-011.3).

### Relationship: Skill ↔ Local File System

Work order plans exist in two locations on disk, reflecting draft vs. persistent
lifecycle stages (REQ-WDEC-001, AC-WDEC-001.4):

```
8090 Planner  ←→  Local Persistent Plans         ←→  Implementation
  (optional)      docs/pdlc/<scope>/planner/          (codebase)
                          ↑
                  .agents/work/ (drafts, git-ignored)
```

- **Drafts**: `.agents/work/YYYYMMDD_HHMM-planner-<feature-slug>.md` —
  ephemeral, git-ignored, written before user approval.
- **Persistent**: `docs/pdlc/<scope>/planner/<feature-slug>-workorders.md` —
  version-controlled, written only after user approval.

---

## Feature-Specific Components

### Architecture

The decomposition system is a **skill-constrained LLM pipeline**. There is no
procedural code; the agent's reasoning is shaped by the skill document's rules,
templates, and examples loaded into its context window.

```mermaid
flowchart TD
    subgraph Inputs
        BP[Blueprint Document]
        REQ[Requirement Document]
        CB[Codebase Analysis]
        REMOTE["8090 Planner State (optional)"]
    end

    subgraph Skill["pdlc-8090-work-orders Skill (LLM Context)"]
        RULES[Scoping Rules]
        SPLIT[Splitting Strategies]
        TMPL[Work Order Template]
        VALID[Validation Checklist]
        ANTI[Anti-Pattern Catalog]
    end

    subgraph Outputs
        DRAFT[Draft Plan — .agents/work/]
        PERSIST[Persistent Plan — docs/pdlc/]
        API["8090 Work Orders (optional)"]
    end

    BP --> Skill
    REQ --> Skill
    CB --> Skill
    REMOTE -.-> Skill

    Skill --> DRAFT
    DRAFT -->|User Approval| PERSIST
    DRAFT -->|User Approval + pdlc-8090-sync| API
```

The architecture is deliberately stateless between sessions. Each invocation
re-reads input documents and re-applies the skill's rules from scratch. There is
no incremental state machine — the LLM produces a complete plan each time, and
drift detection compares that plan against the codebase rather than maintaining a
running log.

### Decomposition Algorithm

The decomposition algorithm is the "Generate Work Orders from Blueprint" workflow
(SKILL.md lines 344–368). It is a seven-step process that transforms a blueprint
into a set of validated, phased work orders.

```mermaid
flowchart TD
    S1["1. Read Blueprint"] --> S2["2. Read Requirement"]
    S2 --> S3["3. Gather Additional Context"]
    S3 --> GATE1{Blueprint has sufficient detail?}
    GATE1 -->|No| CHALLENGE["Challenge: ask user to flesh out blueprint"]
    CHALLENGE --> S1
    GATE1 -->|Yes| S4["4. Decompose into Atomic Work Orders"]
    S4 --> GATE2{"> 15 work orders?"}
    GATE2 -->|Yes| SPLIT_CHALLENGE["Challenge: suggest splitting the feature"]
    SPLIT_CHALLENGE --> S4
    GATE2 -->|No| S5["5. Validate Each Work Order"]
    S5 --> GATE3{All checks pass?}
    GATE3 -->|No| REVISE["Revise or split failing work orders"]
    REVISE --> S5
    GATE3 -->|Yes| S6["6. Write Draft"]
    S6 --> S7["7. Present to User"]
    S7 -->|Approved| S8["8. Persist + Push"]
    S7 -->|Rejected| S4
```

#### Step 1–3: Input Gathering (REQ-WDEC-001, AC-WDEC-001.1)

The agent reads the blueprint as the primary input, then the associated
requirement for acceptance criteria and scope context. Additional context is
gathered from codebase analysis and, if `pdlc-8090-sync` is active, from existing
8090 work orders to avoid duplicating planned work.

Input sources are read in priority order:
1. Local mini-PDLC files (always available)
2. 8090 API via `client.list_blueprints()`, `client.get_blueprint()`,
   `search.search_blueprints()` (when `pdlc-8090-sync` active)

#### Step 4: Decomposition (REQ-WDEC-003, REQ-WDEC-004, REQ-WDEC-006, REQ-WDEC-008)

The agent decomposes the blueprint by applying four mandatory scoping rules
in sequence:

| Rule | Test | Failure Action | Requirement |
|---|---|---|---|
| Single Responsibility | "Can I describe this in one sentence without 'and' or 'also'?" | Split the work order | REQ-WDEC-003, AC-WDEC-003.1 |
| YAGNI | "Is everything in this WO specified in the blueprint?" | Remove non-blueprint work; create backlog WO if needed | REQ-WDEC-006, AC-WDEC-006.2 |
| Atomicity | "Can one agent complete and commit this without depending on uncommitted work?" | Extract shared concerns into prerequisite WOs | REQ-WDEC-004, AC-WDEC-004.3 |
| Size Constraints | "≤ 7 files? < 45 min agent time?" | Apply splitting strategy | REQ-WDEC-004, AC-WDEC-004.1–2 |

When a work order fails the size constraint, the agent selects a splitting
strategy based on the nature of the work (REQ-WDEC-008):

| Strategy | When to Apply | Requirement |
|---|---|---|
| Vertical Slice | Default; feature can be sliced end-to-end across layers | REQ-WDEC-008, AC-WDEC-008.1 |
| Operation-Based | CRUD features where each operation is independent | REQ-WDEC-008, AC-WDEC-008.2 |
| Safety-Based | Risky changes requiring staged rollout (flag on → enable → remove old) | REQ-WDEC-008, AC-WDEC-008.3 |

Vertical slicing is the preferred default (AC-WDEC-008.1). The agent only
selects an alternative when vertical slicing does not produce coherent units
(AC-WDEC-008.4).

#### Step 5: Validation (REQ-WDEC-012)

Every generated work order is checked against a nine-point validation
checklist before it can proceed to draft (AC-WDEC-012.1):

1. Describable in one sentence without "and"?
2. Modifies ≤ 7 files?
3. Completable in < 45 minutes of agent time?
4. System runnable after completion?
5. No dependencies on uncommitted work?
6. Acceptance criteria specific and testable?
7. No scope creep (only blueprint-specified work)?
8. YAGNI respected?
9. Coverage IDs present (`COV_{PREFIX}_{NNN}`)?

If any check fails, the agent flags the failing criterion and recommends
revision or splitting (AC-WDEC-012.2). The agent does not silently pass
a failing work order.

#### Step 6–8: Draft, Approval, Persist (REQ-WDEC-013, REQ-WDEC-001)

Drafts are written to `.agents/work/` (git-ignored, ephemeral) and presented to
the user (AC-WDEC-001.4, AC-WDEC-013.1). The agent waits for explicit approval
before writing to the persistent plan location or pushing to 8090
(AC-WDEC-013.2).

### Dependency Resolution

Dependency resolution produces a directed acyclic graph (DAG) of work orders
and assigns each to a phase based on its topological depth (REQ-WDEC-005,
AC-WDEC-005.4).

```mermaid
flowchart LR
    subgraph Phase 1
        WO1["WO: Database migration"]
        WO2["WO: Config schema"]
    end

    subgraph Phase 2
        WO3["WO: API endpoint"]
        WO4["WO: Service layer"]
    end

    subgraph Phase 3
        WO5["WO: UI component"]
    end

    WO1 --> WO3
    WO2 --> WO4
    WO3 --> WO5
    WO4 --> WO5
```

#### Dependency Declaration Protocol (AC-WDEC-005.1)

Every work order explicitly declares two dependency fields:

- **Requires**: Work orders that must be merged before this one starts.
- **Blocks**: Work orders that cannot start until this one is merged.

These are title-based references (not numeric IDs) within the local plan.
When pushing to 8090, the agent resolves titles to 8090 work order IDs via
`client.list_work_orders_grouped()` and wires dependencies using
`client.update_work_order()`.

#### Phase Assignment Algorithm (AC-WDEC-005.4)

Phase assignment follows topological depth in the dependency DAG:

1. Work orders with no `Requires` dependencies → Phase 1.
2. For each remaining work order, its phase = max(phase of all required WOs) + 1.
3. If a circular dependency is detected, the agent warns the user and proposes
   extracting the shared concern into a separate work order (AC-WDEC-005.3).

#### System Runnability Invariant (AC-WDEC-005.2)

The sequencing rule enforces that the system remains runnable after every work
order is merged. The canonical ordering is:

1. Database migrations → system runs (table exists, unused)
2. API endpoints → system runs (endpoint works, no UI calls it)
3. UI components → system runs (feature complete)

This invariant prevents implicit dependencies on uncommitted work — each work
order builds only on merged predecessors.

### Template System

The template system ensures structural consistency across all generated work
orders (REQ-WDEC-002). It consists of two layers:

#### Layer 1: Work Order Template (`references/templates/work-order.md`)

Defines the canonical section structure every work order must follow
(AC-WDEC-002.1):

| Section | Content | Constraint |
|---|---|---|
| `## WO: <description>` | Single-sentence title | No "and" or "also" (AC-WDEC-002.2) |
| `### Summary` | What is being built, 2–3 sentences | Value and system impact only |
| `### In Scope` | Responsibilities owned by this WO | Functional boundaries, not implementation steps |
| `### Out of Scope` | Excluded/deferred items | Must reference adjacent WO when known (AC-WDEC-002.4) |
| `### Requirements` | Verbatim from FRD | Identical formatting and IDs (AC-WDEC-002.3) |
| `### Blueprints` | Source blueprint references | Minimal — implementer reads full blueprints directly |
| `### E2E Acceptance Tests` | Structured specs with `COV_` IDs | Maps to REQ/AC IDs (AC-WDEC-007.1–2) |

#### Layer 2: Writing Rules (AC-WDEC-002.3)

The template includes six writing rules enforced by the skill:

1. Summary: value and system impact only — no background.
2. In Scope: functional boundaries — do not restate ACs.
3. Out of Scope: make exclusions explicit to prevent scope creep.
4. Requirements: VERBATIM from the FRD — no modifications.
5. Blueprints: minimal — the implementer reads full blueprints directly.
6. E2E Tests: structured specs with `COV_` IDs mapping to REQ/AC.

#### Coverage ID System (REQ-WDEC-007)

Coverage IDs create an explicit traceability chain from requirements through
work orders to tests:

```
REQ-CHK-001          →  COV_CHK_001           →  @COV_CHK_001.1
(Requirement)            (Work Order coverage)     (Test case tag)
```

Format: `COV_{PREFIX}_{NNN}` maps directly from `REQ-{PREFIX}-{NNN}`, replacing
hyphens with underscores. Individual acceptance criteria map as
`@COV_{PREFIX}_{NNN}.{N}` corresponding to `AC-{PREFIX}-{NNN}.{N}`.

---

## System Contracts

### Key Contracts

**Local-first invariant.** Local work order plan files are always the active
working copy. The 8090 Software Factory Planner is an optional collaboration
surface. All workflows must operate on local files when 8090 is unavailable
(REQ-WDEC-010, AC-WDEC-010.4; REQ-WDEC-011, AC-WDEC-011.3).

**Draft-before-persist invariant.** Generated work orders are always written to
`.agents/work/` first and presented to the user. No work order is written to
`docs/pdlc/` or pushed to 8090 without explicit user approval
(REQ-WDEC-001, AC-WDEC-001.4; REQ-WDEC-013, AC-WDEC-013.1–2).

**System runnability invariant.** After every work order is merged, the system
must remain in a runnable state. This constrains dependency ordering and
prevents any work order from depending on uncommitted work (REQ-WDEC-005,
AC-WDEC-005.2).

**Single-responsibility invariant.** Every work order must be describable in one
sentence without "and" or "also." Violations trigger mandatory splitting
(REQ-WDEC-003, AC-WDEC-003.1).

**Verbatim requirement contract.** Requirements and acceptance criteria included
in work orders must be copied verbatim from the source requirements document
with identical formatting and identifiers. No paraphrasing, no commentary
(REQ-WDEC-002, AC-WDEC-002.3).

### Integration Contracts

**pdlc-8090-sync dependency.** The planner skill delegates all 8090 API operations
to the `pdlc-8090-sync` skill's client infrastructure. Push and pull workflows
check whether `pdlc-8090-sync` is active before attempting API calls. API methods
used:

| Operation | API Method | Workflow |
|---|---|---|
| List blueprints | `client.list_blueprints()` | Generate (step 1) |
| Get blueprint | `client.get_blueprint()` | Generate (step 1) |
| Search blueprints | `search.search_blueprints()` | Generate (step 1) |
| List requirements | `client.list_requirements_tree()` | Generate (step 2) |
| Get requirement | `client.get_requirement()` | Generate (step 2) |
| List work orders | `client.list_work_orders_grouped()` | Generate (step 3), Push, Pull |
| Get work order | `client.get_work_order()` | Push, Pull |
| Search work orders | `search.search_work_orders()` | Generate (step 3) |
| Create work order | `client.create_work_order(title, markdown)` | Push |
| Update work order | `client.update_work_order(wo_id, ...)` | Push |
| Get assignees | `client.get_assignee_options()` | Push (optional) |

**Push classification contract (REQ-WDEC-010, AC-WDEC-010.1).** When pushing
local plans to 8090, each work order is classified into one of four states:

| Classification | Condition | Action |
|---|---|---|
| Identical | Local matches 8090 by title and content | Skip |
| Diverged | Local matches 8090 by title but content differs | Update (with approval) |
| New (local only) | Local WO has no title match in 8090 | Create (with approval) |
| Unmatched (8090 only) | 8090 WO has no local counterpart | Inform user |

**Pull grouping contract (REQ-WDEC-011, AC-WDEC-011.1).** When pulling from
8090, work orders are grouped by their linked blueprint and written as
feature-scoped plan files. Existing local files trigger a diff-based approval
flow before overwriting (AC-WDEC-011.2).

**Drift detection contract (REQ-WDEC-009).** The reconciliation workflow
compares the current codebase against selected work order plans using LLM
inference to identify completed work, scope changes, and newly discovered work.
The output is a structured gap analysis written to `.agents/work/`. No plan
files are updated until the user reviews and approves changes
(AC-WDEC-009.3).

---

## Architecture Decision Records

### ADR-001: Skill-as-Architecture (No Runtime Code)
**Context:** Work order decomposition could be implemented as procedural code
(a Python script that parses blueprints and emits work orders) or as an agent
skill (structured instructions that constrain LLM reasoning). The decomposition
task requires understanding natural-language blueprints, making judgment calls
about scope boundaries, and producing nuanced technical writing — tasks where
LLM reasoning excels and rule-based code would be brittle.
**Decision:** Implement decomposition entirely as an agent skill document. The
skill defines scoping rules, splitting strategies, templates, and validation
checklists that the LLM applies during inference. No procedural code is written.
**Consequences:** The system gains flexibility in handling diverse blueprint
styles without code changes. Testing is qualitative (reviewing generated work
orders against the validation checklist) rather than unit-testable. Behavior
consistency depends on skill document clarity and the LLM's adherence to
instructions. The skill can be iterated by editing markdown rather than
deploying code.

### ADR-002: Vertical Slice as Default Splitting Strategy
**Context:** Blueprints can be decomposed horizontally (by layer: all models,
then all APIs, then all UI) or vertically (by feature slice: each WO delivers
end-to-end value across layers). Horizontal splitting creates integration risk
because no single work order delivers user-visible value, and merged-but-unused
infrastructure accumulates (REQ-WDEC-008, AC-WDEC-008.1).
**Decision:** Vertical slicing is the preferred default. The agent selects
operation-based or safety-based splitting only when vertical slicing does not
produce coherent units (AC-WDEC-008.4).
**Consequences:** Each work order delivers a thin but complete feature slice,
enabling earlier user feedback and reducing integration risk. Some work orders
may touch more layers than a horizontal split, but the 7-file constraint
(REQ-WDEC-004, AC-WDEC-004.1) prevents them from becoming too broad.

### ADR-003: Draft-Before-Persist with User Approval Gate
**Context:** Generated work orders could be written directly to the persistent
plan location, or they could pass through a draft stage with explicit user
approval. Direct persistence is faster but removes the user's ability to review
and revise before the plan becomes canonical (REQ-WDEC-013).
**Decision:** All generated work orders are first written to `.agents/work/`
(git-ignored, ephemeral) and presented to the user. Only after explicit approval
are they promoted to `docs/pdlc/<scope>/planner/` or pushed to 8090
(AC-WDEC-001.4, AC-WDEC-013.1).
**Consequences:** The user retains full control over the plan. The draft
location is git-ignored, so incomplete or rejected plans never enter version
control. The extra step adds a conversational round-trip but prevents premature
commitment to a plan.

### ADR-004: Local-First with Optional 8090 Synchronization
**Context:** Work order plans could live exclusively in 8090 Software Factory
(cloud-first) or exclusively on disk (local-only). Either extreme creates
friction: cloud-first requires connectivity and breaks offline workflows;
local-only prevents non-engineering stakeholders from viewing or contributing
to plans (REQ-WDEC-010, REQ-WDEC-011).
**Decision:** Local files are always the active working copy. 8090 is an
optional collaboration surface accessed through push/pull workflows that require
explicit user approval. All workflows degrade gracefully to local-only when 8090
is unavailable (AC-WDEC-010.4, AC-WDEC-011.3).
**Consequences:** Developers can plan without network access. Non-engineers can
participate via 8090 when it is available. Drift between local and remote
representations is possible and must be managed through the push/pull workflows.

### ADR-005: Title-Based Dependency Resolution
**Context:** Dependencies between work orders could be expressed using numeric
IDs (WO-101 depends on WO-100) or human-readable titles ("Requires: Implement
cart review page"). Numeric IDs are compact but meaningless without a lookup
table; titles are verbose but self-documenting (REQ-WDEC-005, AC-WDEC-005.1).
**Decision:** Local dependency declarations use human-readable work order titles
in the Requires/Blocks fields. When pushing to 8090, the agent resolves titles
to 8090 work order IDs via `client.list_work_orders_grouped()` and wires
dependencies using `client.update_work_order()`.
**Consequences:** Local plan files are self-contained and readable without
external lookups. Title matching during push is fuzzy and may require agent
judgment to resolve ambiguities. Renaming a work order title requires updating
all dependency references that name it.
