# Requirements Authoring — Feature Blueprint

## Feature Summary

Requirements Authoring enables product teams to create, validate, and
maintain requirements documents — both Feature Requirements Documents (FRDs)
and Product Overview documents — through a skill-based agent workflow. The
feature enforces quality standards continuously, manages bidirectional
synchronization with 8090 Software Factory, and detects downstream impact on
blueprints whenever requirements change. It satisfies the requirements defined
in @Requirements Authoring (REQ-RAUTH-001 through REQ-RAUTH-009).

## Component Blueprint Composition

### @8090-extension-ui Plugin

The `8090-extension-ui` plugin provides the REST API client
(`api_client_8090.py`), `ArtifactWriter`, and search helpers used by the
refinery skill's push and pull workflows. Push operations call
`client.list_requirements_tree()` and `client.get_requirement()` for state
discovery, then `writer.save("requirement", doc_id, merged_markdown)` for
writes (REQ-RAUTH-005). Pull operations use the same read methods plus
`search.search_requirements()` for matching (REQ-RAUTH-006). The
`pdlc-8090-sync` skill from this plugin must be activated in the current session
before any remote operation — its session bootstrap resolves credentials and
establishes project context. When `pdlc-8090-sync` is not active, all workflows
operate on local files only (REQ-RAUTH-005, AC-RAUTH-005.5;
REQ-RAUTH-006, AC-RAUTH-006.5).

### @8090-pdlc-artifacts Plugin (Self)

The refinery skill is one sub-skill within the `8090-pdlc-artifacts` plugin.
The orchestrator skill (`pdlc-8090-pdlc/SKILL.md`) delegates Phase 1
(Requirements) to the refinery skill by name. The refinery skill in turn
invokes the downstream cascade protocol, which reads blueprints managed by
the sibling `pdlc-8090-blueprints` skill to check for impact (REQ-RAUTH-007).

## Feature-Specific Components

### Architecture

The feature is implemented entirely as a skill document
(`skills/pdlc-8090-requirements/SKILL.md`) with supporting reference material. There
is no compiled code — the "architecture" is a set of structured instructions
that an AI agent loads into context and follows as behavioral rules.

```
8090-pdlc-artifacts/
├── skills/
│   └── pdlc-8090-requirements/SKILL.md     # This feature's skill definition
├── references/
│   ├── templates/
│   │   ├── feature-requirements.md    # FRD template + ID conventions
│   │   └── product-overview.md        # Six overview document templates
│   ├── examples/
│   │   └── e-commerce-frd.md          # Worked FRD example (Checkout)
│   ├── methodology.md                 # Document taxonomy + writing principles
│   ├── traceability/
│   │   └── requirements-traceability.md  # Brownfield extraction support
│   └── agent-roles/
│       └── refinery-agent.md          # 8090 Settings configuration content
└── AGENTS.md                          # Plugin guardrails (draft-before-commit, etc.)
```

The skill document is self-contained: it defines document types, structural
templates, conventions, quality checklists, four primary workflows, and the
downstream cascade protocol. Reference files provide deep-dive material the
agent can pull into context when needed — templates for generation,
examples for calibration, and methodology for edge-case guidance.

#### Skill Loading Model

The refinery skill is loaded into agent context via one of two paths:

1. **Direct trigger** — the user says "write requirement", "refine feature",
   "push requirements", etc. The agent runtime matches the skill's trigger
   list and loads `SKILL.md` directly.
2. **Orchestrator delegation** — the user is working through the PDLC
   pipeline and the orchestrator skill (`pdlc-8090-pdlc/SKILL.md`) instructs the
   agent: "Use the **pdlc-8090-requirements** skill to author and push requirements."
   The agent loads the refinery skill alongside the orchestrator.

In both cases, the skill operates identically. The orchestrator provides
phase sequencing context but does not alter the refinery skill's behavior.

### Decision Flow

#### Document Type Selection (REQ-RAUTH-001)

When the user requests a new requirements document, the skill guides the
agent through a two-level classification:

```mermaid
flowchart TD
    Start["User: 'write requirement for...'"] --> TypeQ{"What type<br/>of document?"}
    TypeQ -->|"Feature-specific"| FRD["Generate FRD<br/>(3 sections: Overview,<br/>Terminology, Requirements)"]
    TypeQ -->|"Product-level"| OVR["Generate Product Overview<br/>(narrative prose, one of 6 types)"]
    FRD --> ScopeQ{"Which plugin<br/>owns it?"}
    OVR --> ScopeQ
    ScopeQ -->|"Plugin-specific"| PlugPath["docs/pdlc/plugins/<name>/requirements/"]
    PlugPath --> Draft["Write draft to<br/>.agents/work/YYYYMMDD_HHMM-requirements-slug.md"]
    Draft --> Present["Present to user"]
    Present --> Approved{"User<br/>approves?"}
    Approved -->|"Yes"| Save["Write to final location"]
    Approved -->|"No"| Revise["Revise per feedback"]
    Revise --> Present
    Save --> Cascade["Run Downstream<br/>Blueprint Consistency"]
```

**Step 1 — Type determination** (AC-RAUTH-001.1): The agent determines
whether the document is an FRD or a product overview based on the user's
request and available context. An FRD captures structured requirements for
a single feature; a product overview captures strategic narrative.

**Step 2 — Scope determination** (AC-RAUTH-001.1, AC-RAUTH-009.1,
AC-RAUTH-009.2): documents go to the owning plugin under
`docs/pdlc/plugins/<name>/requirements/`.

**Step 3 — Generation** (AC-RAUTH-001.2, AC-RAUTH-001.3): FRDs are
generated with exactly three sections (Overview, Terminology, Requirements).
Product overviews are generated as narrative prose matching one of six types
(Business Problem, Current State, Personas, Product Description, Success
Metrics, Technical Requirements).

**Step 4 — Draft and review** (AC-RAUTH-001.4, AC-RAUTH-001.5): The draft
is written to `.agents/work/` and presented for user approval. Only on
approval is it written to the final `docs/pdlc/` location.

#### Quality Enforcement Flow (REQ-RAUTH-002)

Quality enforcement is not a separate step — it runs continuously during
all authoring and modification workflows. The skill defines four challenge
triggers:

```mermaid
flowchart TD
    Input["Requirement content<br/>(new, modified, or merged)"] --> V1{"Vague or<br/>unmeasurable?"}
    V1 -->|"Yes"| C1["Challenge: 'What specific<br/>metric defines this?'"]
    V1 -->|"No"| V2{"Implementation<br/>details present?"}
    V2 -->|"Yes"| C2["Challenge: 'This describes HOW,<br/>not WHAT. Restate as observable behavior.'"]
    V2 -->|"No"| V3{"Compound AC?<br/>(multiple behaviors)"}
    V3 -->|"Yes"| C3["Warn: 'This AC covers<br/>multiple behaviors. Split it.'"]
    V3 -->|"No"| V4{"Missing user<br/>story outcome?"}
    V4 -->|"Yes"| C4["Ask: 'What does the user<br/>gain? Complete: so that I can [outcome]'"]
    V4 -->|"No"| Pass["Content passes<br/>quality check"]
    C1 --> Revise["User revises"]
    C2 --> Revise
    C3 --> Revise
    C4 --> Revise
    Revise --> Input
```

The quality checklist (AC-RAUTH-002.1 through AC-RAUTH-002.5) is realized
as a set of heuristic checks the agent applies inline:

| Check | Requirement | Agent Behavior |
|-------|-------------|----------------|
| Single observable behavior per AC | AC-RAUTH-002.1 | Split compound ACs ("and also") |
| Testable specificity | AC-RAUTH-002.2 | Challenge vague language ("user-friendly", "fast") |
| No implementation details | AC-RAUTH-002.3 | Flag class names, schemas, endpoints; restate |
| Correct modal verbs | AC-RAUTH-002.4 | Enforce shall/should/may semantics |
| Measurable criteria | AC-RAUTH-002.5 | Demand specific, testable thresholds |

#### Requirement ID Management (REQ-RAUTH-003)

The ID scheme is convention-based, enforced by skill instructions rather
than programmatic validation:

- **Prefix derivation**: Short 2-5 character abbreviation from the feature
  name (e.g., CHK=Checkout, AUTH=Authentication). The skill provides a table
  of examples. (AC-RAUTH-003.1)
- **Sequential numbering**: Zero-padded three digits (001, 002, 003...).
  The agent scans existing requirements to determine the next available
  number. (AC-RAUTH-003.1)
- **Retirement**: Removed requirement IDs are never reassigned. The skill
  states: "When removing requirements, note the removal but do not reuse
  the ID." (AC-RAUTH-003.2)
- **Child features**: Append a child suffix to the parent prefix
  (e.g., `REQ-AUTH-PR-001` for Password Reset under Auth).
  (AC-RAUTH-003.3)
- **AC numbering**: Parent requirement number + dot + sequential sub-number
  (e.g., `AC-CHK-001.1`, `AC-CHK-001.2`). (AC-RAUTH-003.4)

### Template System

The feature relies on two template families stored in
`references/templates/`:

#### FRD Template (`feature-requirements.md`)

Defines the four-section structure every FRD must follow (REQ-RAUTH-001,
AC-RAUTH-001.2). Also codifies:

- ID convention rules with prefix derivation examples
- The quality checklist (atomic, testable, unambiguous, correct modals,
  implementation-agnostic, consistent IDs, downstream checked)
- Sub-feature rules: when to split, when to merge, when to nest as child

The FRD template includes parent and child FRD examples showing how the
prefix inheritance works (e.g., `REQ-UM-001` for User Management,
`REQ-UM-RL-001` for User Roles as a child).

#### Product Overview Templates (`product-overview.md`)

Defines six overview document types (REQ-RAUTH-001, AC-RAUTH-001.3):

| Overview Type | Key Sections |
|---------------|-------------|
| Business Problem | Problem Statement, Impact, Root Causes |
| Current State | Existing Solutions, Limitations, Migration Considerations |
| Personas | Per-persona: Goals, Pain Points, Success Criteria, Usage Context |
| Product Description | Overview, Key Capabilities, User Journey, Differentiators |
| Success Metrics | North Star Metric, KPIs, Leading Indicators, Anti-Metrics |
| Technical Requirements | Auth, Security, Performance, Scalability, Integrations, Reliability, Observability, Accessibility |

Each template provides structural guidance plus writing rules. The agent
selects the appropriate template based on the user's request.

#### Example Calibration (`e-commerce-frd.md`)

A complete worked example (Checkout feature) that the agent uses to
calibrate output quality. The example demonstrates correct ID usage
(`REQ-CHK-001` through `REQ-CHK-003`), appropriate acceptance criteria
specificity (e.g., "update the line total and order total within 500ms"),
and proper Requirements prose.

### Workflow Architecture

The skill defines four primary workflows plus one cross-cutting protocol:

#### W1: Author New Requirements (REQ-RAUTH-001, REQ-RAUTH-002, REQ-RAUTH-003, REQ-RAUTH-009)

```
1. Gather context   →  codebase analysis, user conversation, existing local
                        docs, and (if pdlc-8090-sync active) remote artifacts via
                        client.list_requirements_tree(), client.get_requirement(),
                        search.search_requirements()
2. Determine scope  →  project-level or plugin-scoped
3. Generate         →  following document structure, conventions, and quality rules
4. Write draft      →  .agents/work/YYYYMMDD_HHMM-refinery-<slug>.md
5. Present draft    →  user reviews; do not proceed without approval
6. On approval      →  write to docs/pdlc/<scope>/requirements/<slug>.md
```

Quality enforcement (REQ-RAUTH-002) is active throughout step 3. Scope
determination (REQ-RAUTH-009) happens at step 2. ID management
(REQ-RAUTH-003) is applied during step 3.

#### W2: Reconcile Back Drift (REQ-RAUTH-004)

```
1. Inventory        →  scan docs/pdlc/*/requirements/ for local requirement files
2. User selects     →  which features to analyze
3. Analyze          →  compare local requirements against current codebase;
                        identify new capabilities, changed behavior, removed features
4. Generate gap     →  .agents/work/YYYYMMDD_HHMM-drift-refinery-<slug>.md
   analysis             with sections: Executive Summary, New in Code,
                        Changed in Code, Missing from Code, Contradictions,
                        Proposed Updates
5. On approval      →  update local requirement files in docs/pdlc/
```

The gap analysis (AC-RAUTH-004.2) uses inference-based comparison: the
agent reads both the requirement text and the relevant codebase, then
identifies divergences through semantic analysis rather than line-level
diffing. Proposed updates require per-item user approval
(AC-RAUTH-004.3, AC-RAUTH-004.4).

#### W3: Push Local → 8090 (REQ-RAUTH-005, REQ-RAUTH-008)

```mermaid
flowchart TD
    Start["User: 'push requirements'"] --> Check{"pdlc-8090-sync<br/>active?"}
    Check -->|"No"| Inform["Inform user:<br/>push requires pdlc-8090-sync"]
    Check -->|"Yes"| Discover["Scan docs/pdlc/*/requirements/<br/>for .md files"]
    Discover --> Read8090["Read 8090 state via<br/>list_requirements_tree()<br/>get_requirement()"]
    Read8090 --> Classify["Classify each file"]
    Classify --> Skip["Matched + identical → skip"]
    Classify --> Merge["Matched + diverged → merge"]
    Classify --> New["Unmatched local → new"]
    Classify --> Orphan["Unmatched 8090 → inform user"]
    Merge --> InferenceMerge["Inference-based merge:<br/>read both versions fully,<br/>compose unified version,<br/>additive by default"]
    InferenceMerge --> Conflict{"Contradictions?"}
    Conflict -->|"Yes"| Present["Present both versions<br/>to user for resolution"]
    Conflict -->|"No"| Draft["Write BEFORE/AFTER draft"]
    Present --> Draft
    New --> Draft
    Draft --> Approve{"Per-artifact<br/>user approval?"}
    Approve -->|"Yes"| Push["writer.save('requirement',<br/>doc_id, merged_markdown)"]
    Approve -->|"No"| Skip2["Skip this artifact"]
```

The push workflow reads before writing (plugin guardrail: Read Before Write).
Classification (AC-RAUTH-005.1) categorizes each local file against its
remote counterpart. Merge is inference-based and additive (AC-RAUTH-005.2)
— contradictions surface to the user (AC-RAUTH-005.3). Approval is
per-artifact (AC-RAUTH-005.4).

#### W4: Pull 8090 → Local (REQ-RAUTH-006, REQ-RAUTH-008)

```mermaid
flowchart TD
    Start["User: 'pull requirements'"] --> Check{"pdlc-8090-sync<br/>active?"}
    Check -->|"No"| Inform["Inform user:<br/>pull requires active connection"]
    Check -->|"Yes"| Read8090["Read 8090 state via<br/>list_requirements_tree()<br/>get_requirement()"]
    Read8090 --> ReadLocal["Read local state:<br/>scan docs/pdlc/*/requirements/"]
    ReadLocal --> Decompose["Split multi-feature 8090 docs<br/>into separate local files<br/>(one per logical feature)"]
    Decompose --> MergeExisting["For existing local files:<br/>inference-based merge,<br/>additive — 8090 enriches local"]
    Decompose --> WriteNew["For new documents:<br/>write as new local files"]
    MergeExisting --> Present["Present to user —<br/>per-file approval required"]
    WriteNew --> Present
    Present --> Approve{"User<br/>approves?"}
    Approve -->|"Yes"| Write["Write to<br/>docs/pdlc/<scope>/requirements/<slug>.md"]
    Approve -->|"No"| Skip["Skip this file"]
```

The pull workflow includes a decomposition step (AC-RAUTH-006.2): when an
8090 document covers multiple features, the agent splits it into separate
local files — one per logical feature — maintaining the one-feature-per-FRD
invariant. Merge is additive (AC-RAUTH-006.3), and approval is per-file
(AC-RAUTH-006.4).

#### Sync Direction Disambiguation (REQ-RAUTH-008)

When the user says "sync requirements" without specifying direction, the
skill instructs the agent to ask: "Do you want to push local changes to
8090, or pull 8090 content down to local files?" (AC-RAUTH-008.1). Once
the user specifies, the agent proceeds with W3 or W4 (AC-RAUTH-008.2).

#### Downstream Blueprint Consistency Protocol (REQ-RAUTH-007)

This cross-cutting protocol runs after every workflow that changes
requirements (W1 step 6, W2 step 5, W3 step 7, W4 step 6):

```mermaid
flowchart TD
    Trigger["Requirement changed<br/>(author, reconcile, push, pull)"] --> Cosmetic{"Cosmetic-only<br/>change?"}
    Cosmetic -->|"Yes"| SkipCascade["Skip cascade"]
    Cosmetic -->|"No"| FindBP["Find linked blueprints:<br/>8090: feature node links<br/>Local: match by feature name<br/>across docs/pdlc/*/blueprints/"]
    FindBP --> NoBP{"Any blueprints<br/>found?"}
    NoBP -->|"No"| NoteGap["Note gap in report;<br/>do not create blueprint"]
    NoBP -->|"Yes"| ReadBP["Read full blueprint content<br/>(local and/or 8090 via<br/>client.get_blueprint())"]
    ReadBP --> Analyze["Analyze impact:<br/>• New reqs with no BP section<br/>• Changed reqs contradicting BP<br/>• Removed reqs with orphaned BP sections<br/>• AC changes affecting API contracts"]
    Analyze --> Report["Write impact report to<br/>.agents/work/YYYYMMDD_HHMM-<br/>downstream-blueprint-slug.md"]
    Report --> Present["Present per-blueprint<br/>for approval"]
    Present --> Approve{"User approves<br/>updates?"}
    Approve -->|"Yes"| Update["Update blueprint locally<br/>and/or push to 8090"]
    Approve -->|"No"| Defer["Defer — no changes made"]
```

**Skip condition** (AC-RAUTH-007.4): Cosmetic changes (typos, formatting)
bypass the cascade entirely.

**No-blueprint case** (AC-RAUTH-007.5): New requirements with no
corresponding blueprint are noted in the gap analysis but do not trigger
blueprint creation — that belongs to the Foundry agent.

**Scope limitation**: The cascade covers blueprints only. Work order impact
is noted informally but not acted upon, as work order management belongs to
the planner skill.

### Agent Configuration Content

The `references/agent-roles/refinery-agent.md` file provides ready-to-paste
content for configuring 8090 Software Factory's Refinery module settings.
It contains three sections:

1. **Overview Document Template** — instructions for the 8090 AI agent when
   generating product overview documents (narrative style, writing approach,
   common document types).
2. **Feature Document Template** — instructions for the 8090 AI agent when
   generating FRDs (writing rules, section guidelines including ID format
   and modal verb semantics).
3. **Initial Content** — starter skeleton pasted into the editor when a user
   creates a new feature document in 8090.

This content ensures that documents authored natively in 8090 follow the
same conventions as documents authored locally through the skill, reducing
drift between the two authoring surfaces.

## System Contracts

### Key Contracts

**K1: Three-Section FRD Invariant (REQ-RAUTH-001, AC-RAUTH-001.2)**
Every Feature Requirements Document has exactly three sections: Overview,
Terminology, and Requirements. No sections may be added, removed, or
reordered. The skill template, FRD reference template, and worked example
all enforce this structure.

**K2: Continuous Quality Enforcement (REQ-RAUTH-002)**
Quality rules are active during all authoring and modification workflows —
not as a separate validation step. The agent does not silently accept
content that fails quality checks; it challenges and asks for revision. This
applies equally to new authoring, drift reconciliation, and merge during
push/pull.

**K3: ID Immutability (REQ-RAUTH-003, AC-RAUTH-003.2)**
Once a requirement ID is assigned, it is never reassigned to a different
requirement. Removed requirements have their IDs retired. New requirements
always receive the next available sequential number. This guarantees that
references to a requirement ID in blueprints, conversations, and external
documents remain valid indefinitely.

**K4: Draft-Before-Commit (AGENTS.md)**
No requirement document is written to `docs/pdlc/` or pushed to 8090
without user approval. All authoring produces a draft in `.agents/work/`
first. This contract is inherited from the plugin's `AGENTS.md` guardrails.

**K5: Read-Before-Write (AGENTS.md)**
All push workflows read 8090 state before writing. All pull workflows read
local state before writing. This prevents blind overwrites and ensures
merge is always informed.

**K6: Additive Merge Default (REQ-RAUTH-005, REQ-RAUTH-006)**
Push and pull merges are additive by default. Content from both sides is
preserved. Neither side overwrites the other without explicit user approval.
This protects contributions from non-technical stakeholders who author
requirements exclusively through 8090.

**K7: Local-First Operation (REQ-RAUTH-005, AC-RAUTH-005.5;
REQ-RAUTH-006, AC-RAUTH-006.5)**
All authoring, quality enforcement, drift detection, and local file
management work without a remote platform. Push and pull become available
only when `pdlc-8090-sync` is active. The system never fails or degrades when
the remote platform is unavailable.

### Integration Contracts

**I1: pdlc-8090-sync Session Prerequisite**
All remote operations (push, pull, remote artifact discovery) require the
`pdlc-8090-sync` skill from the `8090-extension-ui` plugin to be activated
in the current session. The refinery skill checks this independently: "If
`pdlc-8090-sync` has been activated this session, push/pull operations are
available. If not, all workflows operate on local PDLC files only."

**I2: API Client Surface**
The refinery skill references these specific API client methods from
`8090-extension-ui`:

| Operation | Methods |
|-----------|---------|
| Read requirements | `client.list_requirements_tree()`, `client.get_requirement()` |
| Search requirements | `search.search_requirements()` |
| Write requirements | `writer.save("requirement", doc_id, merged_markdown)` |

**I3: Downstream Cascade → Foundry**
After any requirement change, the refinery skill's cascade protocol reads
blueprints via local file scan (`docs/pdlc/*/blueprints/`) and optionally via
`client.get_blueprint()` if `pdlc-8090-sync` is active. The cascade may update
blueprints on approval, crossing into the foundry skill's domain. This is
the only cross-skill write operation in the plugin — it is explicitly
scoped to impact-driven updates rather than new authoring.

**I4: Orchestrator Delegation**
The pipeline orchestrator (`pdlc-8090-pdlc/SKILL.md`) delegates Phase 1
(Requirements) to the requirements skill by name: "Use the **pdlc-8090-requirements**
skill." The agent runtime resolves this by loading the refinery skill's
`SKILL.md` into context. No programmatic binding exists.

**I5: File Naming Convention**
Local requirement files use kebab-case slugs (e.g.,
`requirements-authoring.md`). The file header (`# <Feature Name>`) serves
as the primary key for matching against 8090 artifacts during push/pull.

## Architecture Decision Records

### ADR-001: Inference-Based Quality Enforcement Over Programmatic Validation
**Context:** Requirements quality (REQ-RAUTH-002) could be enforced via
programmatic linting (regex for vague language, AST-like parsing for
compound ACs) or via inference-based heuristic checks applied by the agent
during authoring.
**Decision:** Quality enforcement is implemented as skill instructions
(challenge triggers in a table) that the agent applies using inference.
There is no compiled linter or validation script.
**Consequences:** The agent can catch semantic quality issues that
programmatic tools cannot (e.g., "is this AC truly testable?" requires
understanding intent). Trade-off: enforcement consistency depends on the
agent's instruction-following quality. The quality checklist serves as a
final verification gate to catch anything the inline checks missed.

### ADR-002: Single-Feature-Per-FRD With Child Decomposition
**Context:** Features vary widely in scope. A single monolithic FRD for a
large feature becomes unwieldy; splitting too aggressively creates
fragmentation. (REQ-RAUTH-009, AC-RAUTH-009.3)
**Decision:** Each FRD covers exactly one feature. When a feature is too
broad, the skill recommends splitting into a parent FRD and child FRDs.
Child features inherit the parent prefix with an appended suffix
(e.g., `REQ-AUTH-PR-001`). The pull workflow enforces this by decomposing
multi-feature 8090 documents into separate local files (AC-RAUTH-006.2).
**Consequences:** Clean separation of concerns at the file level. The ID
inheritance scheme maintains traceability across parent-child hierarchies.
Trade-off: the decomposition step during pull requires inference to
determine feature boundaries in a multi-feature document, which may
occasionally require user guidance.

### ADR-003: Additive Merge as Default Sync Strategy
**Context:** Push and pull operations must reconcile local and remote
versions of requirement documents. Three strategies were considered:
last-write-wins, local-always-wins, or additive merge. (REQ-RAUTH-005,
REQ-RAUTH-006)
**Decision:** All sync merges are additive by default — content from both
sides is preserved. Local content enriches 8090; 8090 content enriches
local. Contradictions are surfaced to the user with both versions.
**Consequences:** Protects contributions from non-technical stakeholders
who author exclusively through 8090. No silent data loss. Trade-off:
documents may grow through accumulation if users do not actively prune.
Every merge requires user review, preventing fully automated sync.

### ADR-004: Downstream Cascade Scoped to Blueprints Only
**Context:** A requirement change could potentially affect blueprints, work
orders, and implementation. Full cascade across all downstream artifacts
would be expensive and noisy. (REQ-RAUTH-007)
**Decision:** The downstream cascade covers blueprints only. Work order
impact is noted informally but not acted upon — work order management
belongs to the planner skill. Implementation impact is handled separately
via back drift detection.
**Consequences:** Focused impact analysis that catches the highest-value
drift (requirements → architecture misalignment). Trade-off: work order
drift from requirement changes requires manual attention or a separate
reconciliation step through the planner skill.

### ADR-005: Convention-Based ID Management Over Centralized Registry
**Context:** Requirement IDs (REQ-RAUTH-003) must be stable and unique.
This could be enforced via a centralized ID registry (a file or database
tracking all assigned IDs) or via convention-based rules enforced by the
agent during authoring. (REQ-RAUTH-003)
**Decision:** IDs are managed by convention: the agent scans existing
requirements to determine the next available number and follows the prefix
derivation rules. There is no centralized registry file.
**Consequences:** No additional infrastructure or synchronization
complexity. The agent's context window serves as the "registry" during
a session. Trade-off: in large projects with many FRDs, the agent must
scan multiple files to determine the next available ID, and concurrent
authoring sessions could theoretically produce duplicate IDs. The
immutability rule (never reassign retired IDs) mitigates the impact of
any such collision.

### ADR-006: Agent Role Configuration as Reference Material
**Context:** Documents authored natively in 8090 Software Factory should
follow the same conventions as documents authored locally, but 8090 has
its own AI agent with separate configuration. Drift between the two
authoring surfaces would undermine the sync workflows.
**Decision:** The `refinery-agent.md` reference file provides ready-to-paste
configuration content (Overview Document Template, Feature Document
Template, Initial Content) for 8090's Refinery settings. This aligns the
remote agent's behavior with the local skill's conventions without
requiring any programmatic integration.
**Consequences:** A single source of truth for authoring conventions that
can be applied to both surfaces. Trade-off: the configuration must be
manually pasted into 8090 settings, and changes to the local skill's
conventions require a corresponding manual update to the agent role file.
