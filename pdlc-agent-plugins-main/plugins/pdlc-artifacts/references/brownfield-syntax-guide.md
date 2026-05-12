# Brownfield Syntax & Conventions Reference

Syntax and naming conventions for brownfield (code-first) documentation.
This is a deep reference. Runtime skills should load
`references/syntax/core-ids-and-mentions.md` first and consult this file only
for detailed examples, structured block formats, or the full authoring
checklist.

For general authoring syntax, see `syntax-guide.md`. The two files are
intentionally separate — this file focuses on brownfield, code-grounded
Specification terminology.

---

## Mention Syntax

Three mention types create navigable links across Specification documents.

### Component Mentions: `#ComponentName`
- References **runtime components** — services, controllers, hooks,
  strategies, providers
- Components are things that DO WORK (process, orchestrate, render, fetch)
- Defined via `component` blocks in any Specification
- Cross-Specification: `#MyComponent` defined in Specification A can be
  referenced from Specification B
- Always PascalCase matching the code identity
- In brownfield, every `#Component` mention must correspond to a real
  component in the codebase

**Examples:**
- `#NotificationDeliveryService`
- `#OrderLifecycleService`
- `#CheckoutApiController`
- `#AuthenticationService`

### Element Mentions: `` `ElementName` ``
- References **data shapes and contracts** — schemas, types, models, enums,
  configs, request/response models, exceptions, feature flags, permission
  matrices
- Elements DESCRIBE SHAPE; they define contracts that components read,
  produce, or share
- Use casing of the source language (typically PascalCase)
- Do NOT create specification-to-specification dependency
- Models defined in `model` blocks are also mentioned this way

**Examples:**
- `CustomerOrder`
- `OrderStatus`
- `CheckoutRequest`
- `CheckoutResponse`
- `NotificationTemplate`
- `NotificationPreference`

### Document Mentions: `@DocumentTitle`
- References **other PDLC artifacts** — FRDs, Specifications, work items,
  diagrams
- Links to actual documents in the docs tree (local PDLC files)

**Examples:**
- `@Checkout FRD`
- `@Notification Delivery Component Specification`
- `@Checkout Feature Specification`
- `@Authentication FRD`

### Decision Tree
```
Does it DO WORK? (processes, orchestrates, renders, fetches)
  → YES → #Component mention
  → NO  → Does it DESCRIBE SHAPE? (schema, type, config, enum, model)
            → YES → `Element` mention
            → NO  → Is it a DOCUMENT or ARTIFACT?
                      → YES → @Document mention
```

---

## Requirement ID Conventions

### Feature Prefix Derivation
Derive a short (2-5 char) prefix from the feature name. The prefix is
established in the slice file (`<docs-root>/slices/slice-<slug>.md`) and is
stable for the life of the slice.

| Feature Name | Prefix |
|---|---|
| Checkout | CHK |
| Authentication | AUTH |
| User Management | UM |
| Search | SRCH |
| Notifications | NOTIF |
| Dashboard | DASH |
| Payments | PAY |
| Reporting | RPT |
| Onboarding | ONB |
| Settings | SET |

### Requirement IDs
```
REQ-{PREFIX}-{NNN}
```
- NNN: zero-padded, sequential within the feature (001, 002, 003...)
- Example: REQ-CHK-001, REQ-CHK-002

### Child Feature IDs
Append child suffix to parent prefix:
```
REQ-{PARENT_PREFIX}-{CHILD_SUFFIX}-{NNN}
```
- Example: REQ-AUTH-PR-001 (Password Reset under Auth)
- Example: REQ-UM-RL-001 (User Roles under User Management)

### Acceptance Criteria IDs
```
AC-{PREFIX}-{NNN}.{N}
```
- Inherit the parent REQ number, add dot + sub-number
- Example: AC-CHK-001.1, AC-CHK-001.2, AC-CHK-001.3

### Acceptance Criteria Table Format
Acceptance criteria must use this Markdown table structure:

| AC ID | Given | When | Then |
|---|---|---|---|
| AC-{PREFIX}-{NNN}.{N} | [code-grounded context / precondition] | [trigger / action] | The system shall/should/may [expected outcome] |

Rules:
- Keep each acceptance criterion cell on a single line.
- Escape literal pipe characters inside cells as `\|` so Markdown table
  rendering remains valid.
- Use modal verbs in the `Then` column: shall, should, or may.

### Coverage IDs (Work Items)
```
COV_{PREFIX}_{NNN}
@COV_{PREFIX}_{NNN}.{N}
```
- Map directly from REQ/AC IDs, using underscores instead of hyphens
- Example: COV_CHK_001, @COV_CHK_001.1

---

## Status Markers

Brownfield documentation uses status markers to indicate the strength of
evidence linking a claim to source code.

| Marker | Meaning |
|--------|---------|
| [TRACED] | Claim fully traced — file/line evidence available |
| [PARTIAL] | Claim partial or uncertain — evidence thin or inferred |
| [UNTRACED] | Claim contradicted by code or no evidence found |

Use these markers in FRDs, Specifications, and traceability matrices.
Prefer marking a claim [PARTIAL] or [UNTRACED] over inventing evidence.

### Traceability Status Prefixes

Traceability matrices use text prefixes alongside the markers:

| Prefix | Meaning |
|---|---|
| `[TRACED]` | Complete derivation chain from source code to claim |
| `[PARTIAL]` | Some source code identified, but derivation incomplete |
| `[UNTRACED]` | No source code identified — claim cannot be traced |

---

## Component Block Syntax

````markdown
```component
name: PascalCase
container: Container Name [, Additional Container]
responsibilities:
	- Tab-indented bullet using `Element` and `#Component` mentions
	- Another responsibility
```
````

### Rules
- **name**: PascalCase, matches code identity
- **container**: C4 container name(s) as in Container Specification,
  comma-separated if multi-container
- **responsibilities**: Tab-indented `-` bullets describing what the
  component does
- Use element mentions for data/contracts referenced
- Use component mentions for collaborators
- In brownfield, every component block must correspond to a real
  component in the codebase

---

## Model Block Syntax

````markdown
```model
name: PascalCase
store: Postgres | S3 | DynamoDb | CacheMemory | Redis | Elasticsearch
description: Short purpose statement.
fields:
	- field_name: type (required|nullable)
	- another_field: type (required; foreign key -> `RelatedModel.id`)
constraints:
	- unique `field_name`
	- `amount` is non-negative
```
````

### Rules
- Use `model` blocks only for canonical domain models central to
  implementation
- **store**: Where the model is persisted
- **fields**: Tab-indented, include type and nullability
- **constraints**: Invariant rules enforced by domain logic
- Models are mentioned with backtick element syntax: `ModelName`

---

## Specification Section Headers

### Container Specification
```
## Container Summary
## Infrastructure
## Entry Points and Boundaries
## System Contracts
## Architecture Decision Records
```

### Component Specification
```
## Capability Summary
## Core Components
## System Contracts
## Architecture Decision Records
```

### Feature Specification
```
## Feature Summary
## Component Specification Composition
## Solution Design
## System Contracts
## Architecture Decision Records
```

### System Diagram
```
## Diagram Purpose
## Diagram
## Legend
## Key Relationships
## Notes
```

---

## ADR Format

```markdown
### ADR-NNN: [Title]
**Context:** [Why the decision was needed — problem, constraints, triggers]
**Decision:** [What was chosen, how it works]
**Consequences:** [Trade-offs, benefits, risks, implications]
```
- Number sequentially within each Specification (ADR-001, ADR-002...)
- Only for NON-OBVIOUS design choices and trade-offs

---

## Modal Verbs in Requirements

| Verb | Meaning | Usage |
|---|---|---|
| **shall** | Mandatory | Required behavior; must be implemented |
| **should** | Recommended | Expected but may be omitted with justification |
| **may** | Optional | Permitted but not required |

---

## Relationship Paragraph Rules (Specifications)

1. Name BOTH components early with `#` mentions — make the edge explicit
2. State direction (who depends on whom, who calls whom)
3. Use `#Component` and `` `Element` `` mentions for implementation detail
   and data-flow
4. Explain WHY the interaction exists, not just WHAT
5. One relationship per paragraph, 2-4 sentences
6. Do NOT restate component block responsibilities

---

## Mermaid Diagram Conventions

Use Mermaid for all visual architecture in System Diagram documents.

### Diagram Types

| Mermaid Type | Use For |
|---|---|
| `graph TD` / `graph LR` | System architecture, container topology, flow diagrams |
| `erDiagram` | Entity relationship diagrams, data model relationships |
| `sequenceDiagram` | Request/response flows, multi-step interactions |

### Rules

- Label edges with protocol, data shape, or action
  (e.g., `-->|REST /api/orders|`, `-->|publishes NotificationEvent|`)
- Group related nodes with `subgraph` blocks matching C4 container names
  from Container Specifications
- One perspective per diagram — create separate System Diagrams for
  different views
- Use `Element` mentions in Key Relationships prose to reference data
  shapes shown in the diagram

---

## Authoring Checklist

Before finalizing any brownfield Specification, verify:

- [ ] **Type and category chosen** — Container *(Foundation)* for deployable
  units; Component *(Foundation)* for reusable capabilities; Feature
  *(Feature)* for composition of capabilities; System Diagram *(Foundation)*
  for visual architecture
- [ ] **Baseline sections present** — All standard sections for the chosen
  Specification type are included (see Specification Section Headers above)
- [ ] **Components and models declared** — `component` blocks for runtime
  nodes; `model` blocks only for canonical domain models
- [ ] **Mention syntax correct** — `#...` for components, `` `...` `` for
  elements, `@...` for documents
- [ ] **Code-grounded** — Every `#Component` mention corresponds to a real
  component in the codebase; every `` `Element` `` mention corresponds to a
  real type, schema, or model
- [ ] **Composition/relationship paragraphs written** — Concrete components
  named with `#` mentions, direction stated, data/contracts identified,
  WHY explained
- [ ] **System Contracts complete** — Key Contracts (invariants, reliability
  semantics) and Integration Contracts (events, APIs, composition
  expectations) documented
- [ ] **ADRs documented** — Non-obvious design choices recorded with Context,
  Decision, Consequences
- [ ] **Status markers applied** — [TRACED]/[PARTIAL]/[UNTRACED] on claims where evidence
  strength varies; no unmarked uncertain claims
- [ ] **Requirement alignment confirmed** *(Feature Specifications)* — Each
  major requirement theme has a clear technical path through the
  Specification

---

## File Naming Conventions

All artifact paths are relative to `<docs-root>/`.

| Artifact Type | Path Pattern |
|---|---|
| Slice file | `slices/slice-<slug>.md` |
| FRD | `product/features/<slug>.md` |
| Feature Specification | `design/features/<slug>.md` |
| Container Specification | `design/building-blocks/<name>-container.md` |
| Component Specification | `design/building-blocks/<name>-component.md` |
| System Diagram | `design/system-diagrams/<name>.md` |
| Work Item file | `implementation/work-items/<feature-slug>-wi-<N>-<short-slug>.md` |
| Traceability (reqs) | `traceability/requirements-traceability.md` |
| Traceability (specs) | `traceability/specification-traceability.md` |
| INDEX | `INDEX.md` |

---

## Relationship to Other Reference Files

| File | Scope |
|------|-------|
| `references/syntax-guide.md` | General authoring syntax — Specification terminology aligned with this guide. |
| `references/brownfield-syntax-guide.md` | This file — brownfield syntax with Specification terminology. |
| `references/brownfield-conventions.md` | Brownfield operating rules, workflow sequence, decision gate pattern. |
| `references/methodology.md` | General document taxonomy, conventions, writing principles. |
| Installed from a skill: `../_references/pdlc-artifacts/prompt-recipes.md`; source: `plugins/pdlc-artifacts/references/prompt-recipes.md`; installed from this reference directory: `prompt-recipes.md` | Recipe router that points skills to focused files under `recipes/`. |
| `references/traceability/` | Traceability guides loaded by `pdlc-traceability-brownfield`. |

All paths are relative to the plugin root.
