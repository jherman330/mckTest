# Blueprint Authoring — Feature Blueprint

## Feature Summary

Blueprint Authoring enables architects and engineers to create, manage, and evolve technical blueprint documents that describe how a system is structured and behaves. The feature is implemented as an agent skill (`pdlc-8090-blueprints/SKILL.md`) that guides AI coding agents through a structured authoring workflow — reading upstream requirements, selecting the correct blueprint type, applying a template, enforcing composition-first design, and managing the draft-approve-finalize lifecycle. It composes reference materials (templates, syntax guide, methodology, examples) as the skill's knowledge base and optionally connects to 8090 Software Factory's Foundry module for collaborative push/pull synchronization, satisfying the requirements defined in @Blueprint Authoring Requirements.

## Component Blueprint Composition

Blueprint Authoring is a skill-based feature — its runtime "components" are markdown files interpreted by AI agents rather than compiled services. The skill composes three categories of shared reference material and one sibling skill.

### Reference Material: Templates

The skill delegates structural enforcement to four blueprint templates stored in `references/templates/`. Each template defines the required sections, heading patterns, and writing rules for its blueprint type (REQ-BPAUTH-002). The skill does not embed template content inline; it references templates by path and instructs the agent to apply the matching template during authoring (REQ-BPAUTH-001, AC-BPAUTH-001.4).

| Template File | Blueprint Type |
|---|---|
| `feature-blueprint.md` | Feature Blueprint |
| `component-blueprint.md` | Component Blueprint |
| `container-blueprint.md` | Container Blueprint |
| `system-diagram.md` | System Diagram |

### Reference Material: Syntax & Methodology

The skill inherits cross-cutting conventions from two shared reference documents:

- **`references/syntax-guide.md`** — Defines mention syntax (`#Component`, `` `Element` ``, `@SystemEntity`), component block and model block syntax, requirement ID format, relationship paragraph rules, and the authoring checklist. The skill's Mention Syntax section and Authoring Checklist are summaries of this canonical source (REQ-BPAUTH-005, REQ-BPAUTH-006, REQ-BPAUTH-014).
- **`references/methodology.md`** — Defines the document taxonomy, the four-module pipeline (Refinery → Foundry → Planner → Validator), writing principles, and document creation workflow. The skill's "What Is a Blueprint?" section and composition hierarchy derive from this document (REQ-BPAUTH-004).

### Reference Material: Examples

The skill references worked examples in `references/examples/` as few-shot demonstrations of correctly authored blueprints. These examples ground the agent's output in concrete patterns rather than abstract rules:

- `e-commerce-feature-blueprint.md` — Demonstrates composition-first design, component block usage, relationship paragraphs, system contracts, and ADRs in a Feature Blueprint.
- `e-commerce-component-blueprint.md` — Demonstrates capability-focused grouping, component blocks with relationship edges, and integration contracts in a Component Blueprint.

### Sibling Skill: pdlc-8090-sync

Push and pull synchronization workflows (REQ-BPAUTH-011, REQ-BPAUTH-012) depend on the `pdlc-pdlc-8090-sync` skill from the `8090-extension-ui` plugin. The foundry skill does not duplicate API client initialization or credential resolution — it checks whether `pdlc-pdlc-8090-sync` has been activated in the current session and delegates all platform communication through the shared `client` and `ArtifactWriter` interfaces. When `pdlc-8090-sync` has not been activated, all workflows operate on local files only (REQ-BPAUTH-011.7, REQ-BPAUTH-012.4).

## Feature-Specific Components

### Architecture

The skill is a single markdown file (`skills/pdlc-8090-blueprints/SKILL.md`) that functions as an instruction set for AI coding agents. It contains no executable code — the agent's language model is the runtime. The skill's architecture is organized into declarative sections that the agent consults during execution:

```mermaid
graph TD
    subgraph "Skill File (SKILL.md)"
        DEF["Definition & Triggers"]
        TAX["Blueprint Taxonomy"]
        SYN["Mention Syntax"]
        BLK["Block Syntax"]
        STR["Blueprint Structures"]
        CONV["Conventions"]
        CHK["Authoring Checklist"]
        WF["Workflows"]
        AP["Anti-Patterns"]
    end

    subgraph "Reference Material"
        TMPL["Templates (4 files)"]
        SGUIDE["Syntax Guide"]
        METH["Methodology"]
        EX["Examples (2 files)"]
        AR["Agent Roles"]
    end

    subgraph "External Dependencies"
        SYNC["pdlc-8090-sync Skill"]
        API["REST API Client"]
        WRITER["ArtifactWriter"]
    end

    WF -->|"applies"| TMPL
    WF -->|"enforces"| SGUIDE
    WF -->|"classifies via"| METH
    WF -->|"grounds with"| EX
    WF -->|"push/pull via"| SYNC
    SYNC --> API
    SYNC --> WRITER
    CHK -->|"validates against"| SGUIDE
    AR -->|"configures"| SYNC
```

The skill file is loaded into the agent's context when a trigger phrase is detected. The agent then follows the workflow instructions, consulting reference material as needed. This architecture means:

- **No deployment boundary** — The skill runs wherever the hosting agent runs (Cursor, Droid, Copilot).
- **No state persistence** — Each invocation reads fresh from the filesystem. Session state (e.g., whether `pdlc-8090-sync` is active) is tracked by the agent's conversation context, not by the skill.
- **Deterministic structure, non-deterministic content** — Templates and checklists enforce structural consistency; the agent generates content based on requirements and codebase analysis.

### Blueprint Type Taxonomy

The skill supports exactly four blueprint types organized into two categories (REQ-BPAUTH-001). The taxonomy maps to a composition hierarchy where higher-level types depend on lower-level types:

```mermaid
graph BT
    FB["Feature Blueprint<br/><i>Feature category</i>"]
    CB["Component Blueprint<br/><i>Foundation category</i>"]
    CTB["Container Blueprint<br/><i>Foundation category</i>"]
    SD["System Diagram<br/><i>Foundation category</i>"]

    FB -->|"composes capabilities from"| CB
    CB -->|"runs within"| CTB
    SD -.->|"visualizes"| CTB
    SD -.->|"visualizes"| CB
    FB -.->|"visualized by"| SD
```

| Type | Category | Abstraction Level | Purpose | When to Create |
|---|---|---|---|---|
| Container Blueprint | Foundation | Infrastructure | Documents a C4 container — a separately deployable or runnable unit | Establishing deployable units; when cross-cutting concerns affect all hosted components |
| Component Blueprint | Foundation | Capability | Documents a reusable system capability spanning components across features | Shared capability used by 2+ features; enough internal structure for its own document |
| Feature Blueprint | Feature | Composition | Composes Component Blueprint capabilities plus feature-specific components to satisfy an FRD | Designing how a feature satisfies its requirements |
| System Diagram | Foundation | Visualization | Provides visual architecture using Mermaid diagrams | Communicating topology, data flow, or complex interactions visually |

**Dependency direction is strict** (REQ-BPAUTH-004): Feature Blueprints depend on Component Blueprints, which reference Container Blueprints. Component Blueprints are feature-agnostic and never reference specific features. This one-way dependency prevents circular documentation and ensures Component Blueprints remain reusable.

### Decision Flow

The skill defines three decision points that shape every authoring session.

#### Blueprint Type Selection

When a user requests a new blueprint, the agent determines the type based on what is being documented (REQ-BPAUTH-001):

```mermaid
flowchart TD
    START["User requests blueprint"] --> Q1{"What is being documented?"}
    Q1 -->|"A deployable unit<br/>(API server, DB, worker)"| CTB["Container Blueprint<br/>Foundation category"]
    Q1 -->|"A reusable capability<br/>shared across features"| CB["Component Blueprint<br/>Foundation category"]
    Q1 -->|"How a feature satisfies<br/>its requirements"| FB["Feature Blueprint<br/>Feature category"]
    Q1 -->|"Visual architecture<br/>or data flow"| SD["System Diagram<br/>Foundation category"]
```

#### Scope Classification

When a blueprint is finalized, the agent determines its storage location (REQ-BPAUTH-008):

```mermaid
flowchart TD
    FINAL["Blueprint approved"] --> SCOPE{"Scope?"}
    SCOPE -->|"Plugin-level"| PLUG["docs/pdlc/plugins/<name>/"]

    PLUG --> TYPE2{"Type?"}
    TYPE2 -->|"Feature"| PLF["blueprints/features/<slug>.md"]
    TYPE2 -->|"Component / Container"| PLC["blueprints/foundation/<slug>.md"]
    TYPE2 -->|"System Diagram"| PLS["blueprints/system-diagrams/<slug>.md"]
```

File naming uses a kebab-case slug derived from the blueprint title with a `.md` extension (REQ-BPAUTH-009, AC-BPAUTH-008.5, AC-BPAUTH-009.1).

#### Challenge Triggers

Before proceeding with authoring, the agent evaluates whether the input is sufficient (REQ-BPAUTH-003, REQ-BPAUTH-015):

| Condition | Agent Response |
|---|---|
| No upstream requirements exist | Proceed silently — trust the user's intent (AC-BPAUTH-003.4) |
| Requirements are too vague to blueprint | Prompt for clarification before proceeding (AC-BPAUTH-003.3) |
| Scope spans multiple bounded contexts | Ask whether to blueprint the full scope or focus on a specific area |
| Blueprint would duplicate a Component Blueprint's responsibilities | Warn and suggest composing the existing capability (AC-BPAUTH-015.2) |
| Components don't correspond to real runtime components | Warn about architecture fiction (AC-BPAUTH-015.1) |

### Template System

Each blueprint type has a corresponding template file in `references/templates/` that defines its required sections (REQ-BPAUTH-002). Templates are markdown documents with two parts:

1. **Template body** — A fenced markdown block containing the section structure with placeholder guidance in brackets. The agent replaces placeholders with authored content.
2. **Writing rules** — Prose instructions below the template body that constrain how the agent fills each section.

#### Required Sections by Type

| Blueprint Type | Required Sections | Requirement |
|---|---|---|
| Feature Blueprint | Feature Summary, Component Blueprint Composition, Feature-Specific Components, System Contracts (Key Contracts, Integration Contracts), Architecture Decision Records | AC-BPAUTH-002.1 |
| Component Blueprint | Capability Summary, Core Components (component blocks + relationship paragraphs), System Contracts, Architecture Decision Records | AC-BPAUTH-002.2 |
| Container Blueprint | Container Summary, Infrastructure (Technology Stack, Runtime Environment, Configuration), Entry Points and Boundaries (Inbound, Outbound, Cross-Cutting Concerns), System Contracts, Architecture Decision Records | AC-BPAUTH-002.3 |
| System Diagram | Diagram Purpose, Diagram (Mermaid), Legend, Key Relationships, Notes | AC-BPAUTH-002.4 |

#### Title Convention

All blueprint H1 headings follow the pattern `[Name] — [Type] Blueprint` (AC-BPAUTH-002.5, AC-BPAUTH-009.2). The name before the em dash matches the corresponding title in 8090 Software Factory's Foundry sidebar, enabling human and agent reconciliation between local files and `list_blueprints()` entries.

### Workflow Architecture

The skill defines four workflows, each triggered by specific user phrases. All workflows follow the guardrail: **read before write, draft before commit** (per `AGENTS.md`).

#### Author New Blueprint

Trigger: "write blueprint", "design feature", "architect feature"

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent
    participant FS as Filesystem
    participant P as 8090 Platform

    U->>A: "Write blueprint for X"
    A->>FS: Read upstream requirements (local docs)
    opt pdlc-8090-sync active
        A->>P: list_requirements_tree(), get_requirement()
    end
    A->>FS: Read existing local blueprints
    opt pdlc-8090-sync active
        A->>P: list_blueprints(), get_blueprint()
    end
    A->>A: Determine type, scope, category
    A->>A: Apply template, enforce conventions
    A->>FS: Write draft to .agents/work/
    A->>U: Present draft for review
    alt Approved
        A->>FS: Write to docs/pdlc/<scope>/blueprints/
    else Rejected / Changes requested
        A->>A: Revise draft
        A->>U: Re-present for approval
    end
```

This workflow enforces REQ-BPAUTH-003 (requirements grounding), REQ-BPAUTH-007 (draft-and-approve), REQ-BPAUTH-008 (scope classification), and REQ-BPAUTH-014 (quality validation via the authoring checklist).

#### Reconcile Back Drift

Trigger: "reconcile blueprints", "back drift", "implementation drift"

1. Inventory all blueprint files in `docs/pdlc/*/blueprints/` and present a summary (AC-BPAUTH-010.1).
2. User selects which blueprints to analyze (AC-BPAUTH-010.2).
3. Agent compares selected blueprints against the current codebase, identifying new components, changed components, missing components, and contradictions (AC-BPAUTH-010.3).
4. Gap analysis written to `.agents/work/` and presented for approval (AC-BPAUTH-010.4).
5. On approval, blueprint files updated in `docs/pdlc/`.

#### Push (Local → Platform)

Trigger: "push blueprints", "push to foundry"

Requires `pdlc-8090-sync` activation (REQ-BPAUTH-011.7). The workflow discovers local files, reads 8090 state, classifies each file (identical → skip, diverged → merge, unmatched → new), performs additive inference-based merge, presents before/after diffs, and requires per-artifact approval before pushing via `ArtifactWriter` (REQ-BPAUTH-011, REQ-BPAUTH-015.4).

#### Pull (Platform → Local)

Trigger: "pull blueprints", "sync blueprints down"

Requires `pdlc-8090-sync` activation (REQ-BPAUTH-012.4). Reads platform blueprints, decomposes multi-component documents into separate local files classified by type (AC-BPAUTH-012.2), diffs against existing local files, and requires per-file approval (REQ-BPAUTH-012).

For ambiguous "sync blueprints" triggers without direction, the agent asks the user to clarify push vs. pull (REQ-BPAUTH-013).

### Structured Block System

The skill defines two structured block types that make runtime components and domain models machine-parseable within blueprint prose (REQ-BPAUTH-006):

**Component blocks** declare runtime components with a name (PascalCase), container assignment, and responsibilities list. They appear in both Component Blueprints (grouped with relationship paragraphs between them per AC-BPAUTH-006.3) and Feature Blueprints (for feature-specific components per AC-BPAUTH-004.4).

**Model blocks** declare canonical domain models with a name, storage system, description, fields with types and constraints, and invariant rules (AC-BPAUTH-006.2). They are reserved for models central to implementation — not every data shape warrants a model block.

**Relationship paragraphs** connect component blocks as edges in a graph. Each paragraph names both components with `#` mentions, states the direction of dependency, identifies data or contracts crossing the boundary, and explains why the interaction exists (AC-BPAUTH-006.4).

### Mention System

The skill enforces three mention types for cross-blueprint referencing (REQ-BPAUTH-005), selected via a decision tree:

```
Does it DO WORK? (processes, orchestrates, renders, fetches)
  → YES → #ComponentName mention  (AC-BPAUTH-005.1)
  → NO  → Does it DESCRIBE SHAPE? (schema, type, config, enum, model)
            → YES → `ElementName` mention  (AC-BPAUTH-005.2)
            → NO  → Is it a DOCUMENT in Software Factory?
                      → YES → @SystemEntity mention  (AC-BPAUTH-005.3)
```

All component and element names use PascalCase matching the codebase identity (AC-BPAUTH-005.4).

### Quality Validation

Before finalization, the skill instructs the agent to run through an authoring checklist (REQ-BPAUTH-014). The checklist verifies:

1. Correct blueprint type and category selected (AC-BPAUTH-014.1)
2. All required sections for the chosen type are present (AC-BPAUTH-014.2)
3. Runtime components in component blocks, domain models in model blocks (AC-BPAUTH-014.3)
4. Mention syntax used correctly (AC-BPAUTH-014.4)
5. Relationship paragraphs between component blocks (AC-BPAUTH-014.5)
6. System contracts documented (AC-BPAUTH-014.6)
7. Each major requirement theme has a technical path through the blueprint (AC-BPAUTH-014.7)

### Anti-Pattern Detection

The skill documents six anti-patterns with corrective guidance (REQ-BPAUTH-015):

| Anti-Pattern | Corrective Action |
|---|---|
| Writing a blueprint without reading requirements | Always ground in upstream requirements (REQ-BPAUTH-003) |
| Architecture fiction — components that don't exist in code | Only document real components with real code identities (AC-BPAUTH-015.1) |
| Redefining components from Component Blueprints | Reference with `#` mention; describe how the feature uses them (AC-BPAUTH-015.2) |
| Duplicating content from other blueprints | Reference by name using mention syntax (AC-BPAUTH-015.3) |
| Overwriting 8090 without reading first | Always read, diff, compose before pushing (AC-BPAUTH-015.4) |
| Pushing without user approval | Present drafts, require per-artifact approval (REQ-BPAUTH-007) |

### Downstream Work Order Consistency

Implements REQ-BPAUTH-018.

When a blueprint is updated, the authoring workflow checks for downstream

work order plans that reference the changed blueprint. If affected plans

exist, the system performs an impact analysis:

1. **Identify affected plans** — Scan local work order plan files for
   references to the modified blueprint (AC-BPAUTH-018.1).
2. **Analyze impact** — Compare the blueprint diff against each affected
   work order's scope, identifying new sections without corresponding
   work orders, changed sections that contradict existing scope, and
   removed sections with orphaned work orders (AC-BPAUTH-018.2).
3. **Generate gap analysis** — Produce a structured report written to
   `.agents/work/` listing each affected work order, the nature of the
   impact, and proposed updates (AC-BPAUTH-018.3).
4. **Apply on approval** — Present the gap analysis to the user. Only
   approved changes are applied to the local work order plan files
   (AC-BPAUTH-018.4).

This workflow mirrors the downstream impact analysis in Requirements

Authoring (REQ-RAUTH-007) but operates one level deeper in the PDLC

pipeline — from Foundry (blueprints) to Planner (work orders).

## System Contracts

### Key Contracts

- **Draft-before-commit invariant:** Every authoring and update workflow writes to `.agents/work/` before any permanent location. No blueprint is written to `docs/pdlc/` or pushed to 8090 without explicit user approval (REQ-BPAUTH-007).
- **Read-before-write invariant:** The agent reads upstream requirements before authoring (REQ-BPAUTH-003), reads existing blueprints before updating (REQ-BPAUTH-017), and reads platform state before pushing (REQ-BPAUTH-015.4).
- **Composition-first invariant:** Feature Blueprints check for existing Component Blueprints before defining new components. Duplication of Component Blueprint responsibilities triggers a warning (REQ-BPAUTH-004, REQ-BPAUTH-015.2).
- **Local-first authority:** Local blueprint files are always the active working copy. 8090 Software Factory is a collaboration surface, not a requirement. All workflows function fully without platform connectivity (REQ-BPAUTH-009.3).
- **Additive merge semantics:** Push and pull synchronization default to additive merging. Contradictions are never auto-resolved — both versions are presented to the user (REQ-BPAUTH-011.3, REQ-BPAUTH-011.5).

### Integration Contracts

- **Upstream dependency — Requirements:** The skill expects requirements documents in `docs/pdlc/*/requirements/` or available via `pdlc-8090-sync`'s `client.list_requirements_tree()` and `client.get_requirement()` API. Absence of requirements is not a blocker (AC-BPAUTH-003.4).
- **Sibling dependency — pdlc-8090-sync:** Push/pull workflows require `pdlc-8090-sync` session activation. The skill checks for activation and informs the user if unavailable rather than failing silently (REQ-BPAUTH-011.7, REQ-BPAUTH-012.4). Platform communication uses `client.list_blueprints()`, `client.get_blueprint()`, and `writer.save("blueprint", bp_id, merged_markdown)`.
- **Downstream consumer — 8090 Work Orders:** Blueprint files produced by this skill are consumed by the `pdlc-8090-work-orders` skill for work order decomposition. The work-orders skill expects blueprints to follow the template structures and mention syntax defined here.
- **File system contract:** Finalized blueprints are written to `docs/pdlc/<scope>/blueprints/<subdirectory>/<slug>.md` where scope is `project` or `plugins/<name>`, subdirectory is `features`, `foundation`, or `system-diagrams`, and slug is kebab-case (REQ-BPAUTH-008, REQ-BPAUTH-009).
- **8090 Foundry settings:** The `references/agent-roles/foundry-agent.md` file provides paste-ready content for configuring 8090's Foundry module to generate blueprints consistent with local conventions. This ensures platform-authored content follows the same template structures.

## Architecture Decision Records

### ADR-001: Skill-as-Instruction-Set Over Executable Code
**Context:** Blueprint authoring requires sophisticated reasoning — understanding requirements, analyzing codebases, detecting anti-patterns, composing prose. The feature could be implemented as executable tooling (CLI, linter, code generator) or as structured instructions for an AI agent.
**Decision:** Blueprint Authoring is implemented entirely as a markdown skill file with reference materials. The agent's language model is the runtime. No executable code, no compiled components, no deployment infrastructure.
**Consequences:** The skill runs on any harness that supports skill files (Cursor, Droid, Copilot) with zero deployment overhead. Trade-off: output quality depends on the hosting agent's language model capabilities and context window size. The skill cannot enforce constraints programmatically — it relies on the agent following instructions, which is probabilistic rather than deterministic. The authoring checklist (REQ-BPAUTH-014) mitigates this by providing a verification step before finalization.

### ADR-002: Composition-First as Structural Constraint
**Context:** Without explicit guidance, agents tend to define all components inline within Feature Blueprints, duplicating content from Component Blueprints and creating maintenance burden (REQ-BPAUTH-004, REQ-BPAUTH-015.2).
**Decision:** The skill mandates a Component Blueprint Composition section as the second section in every Feature Blueprint, before Feature-Specific Components. The agent must identify and document shared capabilities before writing feature-specific components. Anti-pattern detection warns when duplication is attempted.
**Consequences:** Feature Blueprints are shorter and more focused. Component Blueprints become the canonical source for shared capabilities. Trade-off: authoring a Feature Blueprint requires awareness of existing Component Blueprints, which means the agent must scan the documentation tree before generating content — adding latency to the authoring workflow.

### ADR-003: Local-First with Optional Platform Synchronization
**Context:** Blueprint authoring must work for engineers who use 8090 Software Factory and those who do not. The system could require platform connectivity, make it optional, or ignore it entirely (REQ-BPAUTH-009.3, REQ-BPAUTH-011.7).
**Decision:** Local blueprint files in `docs/pdlc/` are always the authoritative working copy. 8090 Software Factory is an optional collaboration surface. The skill's core workflows (author, update, back-drift) operate entirely on local files. Push and pull workflows are gated on `pdlc-8090-sync` session activation and degrade gracefully to informing the user when unavailable.
**Consequences:** Engineers can author blueprints without any platform dependency. Non-engineers can contribute via 8090's collaborative interface. Trade-off: two-surface authoring introduces forward-drift risk, which the push/pull workflows with additive merge address but cannot fully eliminate. The per-artifact approval requirement (REQ-BPAUTH-011.6, REQ-BPAUTH-012.3) ensures humans remain in the loop for conflict resolution.

### ADR-004: Templates as Separate Reference Files
**Context:** The skill could embed template content inline within `SKILL.md` or reference external template files. Inline embedding keeps everything in one file but increases skill file size and creates duplication when templates are shared across skills or documentation.
**Decision:** Templates are stored as separate files in `references/templates/` and referenced by path from the skill. The skill contains abbreviated structural summaries but defers to template files for full section guidance and writing rules.
**Consequences:** Templates can be updated independently of the skill. The same templates serve both the skill and the `references/agent-roles/foundry-agent.md` (which configures 8090's Foundry module). Trade-off: the agent must read additional files during authoring, consuming context window budget. The skill mitigates this by including enough inline structure to handle common cases without reading templates, reserving template reads for unfamiliar or complex blueprint types.

### ADR-005: Inference-Based Merge Over Diff-Patch
**Context:** Push and pull synchronization must reconcile local and platform versions of blueprints. Options: (a) structural diff-patch using markdown AST comparison, (b) inference-based merge where the agent reads both versions and composes a unified document (REQ-BPAUTH-011.3).
**Decision:** Merge is performed by agent inference — the agent reads both versions fully, identifies additions, removals, and contradictions, and composes a merged version. Additive by default: local content enriches platform, platform enriches local. Contradictions are surfaced to the user.
**Consequences:** Inference-based merge handles semantic changes (rephrased content, restructured sections) that structural diff would miss. Trade-off: merge quality depends on the agent's reasoning capabilities and the combined document size fitting within the context window. For large blueprints, this may require chunked processing. The per-artifact approval step (REQ-BPAUTH-011.6) provides a safety net against merge errors.
