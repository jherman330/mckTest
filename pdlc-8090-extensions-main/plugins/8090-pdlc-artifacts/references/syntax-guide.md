# 8090 Software Factory — Syntax & Conventions Reference

## Mention Syntax

Three mention types create navigable links across Blueprint documents.

### Component Mentions: `#ComponentName`
- References **runtime components** — services, controllers, hooks,
  strategies, providers
- Components are things that DO WORK (process, orchestrate, render, fetch)
- Defined via `component` blocks in any Blueprint
- Cross-Blueprint: `#MyComponent` defined in Blueprint A can be referenced
  from Blueprint B
- Always PascalCase matching the code identity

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
- Do NOT create blueprint-to-blueprint dependency
- Models defined in `model` blocks are also mentioned this way

**Examples:**
- `CustomerOrder`
- `OrderStatus`
- `CheckoutRequest`
- `CheckoutResponse`
- `NotificationTemplate`
- `NotificationPreference`

### System Entity Mentions: `@SystemEntity`
- References **platform documents and entities** — Requirements, Blueprints,
  Work Orders, Artifacts
- Links to actual documents in Software Factory

**Examples:**
- `@Checkout Requirements`
- `@Order Tracking Feature Blueprint`
- `@WO-123`
- `@Customer Call Artifact`

### Decision Tree
```
Does it DO WORK? (processes, orchestrates, renders, fetches)
  → YES → #Component mention
  → NO  → Does it DESCRIBE SHAPE? (schema, type, config, enum, model)
            → YES → `Element` mention
            → NO  → Is it a DOCUMENT or ARTIFACT in Software Factory?
                      → YES → @SystemEntity mention
```

---

## Requirement ID Conventions

### Feature Prefix Derivation
Derive a short (2-5 char) prefix from the feature name:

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

### Coverage IDs (Work Orders)
```
COV_{PREFIX}_{NNN}
@COV_{PREFIX}_{NNN}.{N}
```
- Map directly from REQ/AC IDs, using underscores instead of hyphens
- Example: COV_CHK_001, @COV_CHK_001.1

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
- **container**: C4 container name(s) as in Container Blueprint,
  comma-separated if multi-container
- **responsibilities**: Tab-indented `-` bullets describing what the
  component does
- Use element mentions for data/contracts referenced
- Use component mentions for collaborators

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

## Blueprint Section Headers

### Container Blueprint
```
## Container Summary
## Infrastructure
## Entry Points and Boundaries
## System Contracts
## Architecture Decision Records
```

### Component Blueprint
```
## Capability Summary
## Core Components
## System Contracts
## Architecture Decision Records
```

### Feature Blueprint
```
## Feature Summary
## Component Blueprint Composition
## Feature-Specific Components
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
- Number sequentially within each Blueprint (ADR-001, ADR-002...)
- Only for NON-OBVIOUS design choices and trade-offs

---

## Modal Verbs in Requirements

| Verb | Meaning | Usage |
|---|---|---|
| **shall** | Mandatory | Required behavior; must be implemented |
| **should** | Recommended | Expected but may be omitted with justification |
| **may** | Optional | Permitted but not required |

---

## Relationship Paragraph Rules (Blueprints)

1. Name BOTH components early with `#` mentions — make the edge explicit
2. State direction (who depends on whom, who calls whom)
3. Use `#Component` and `` `Element` `` mentions for implementation detail
   and data-flow
4. Explain WHY the interaction exists, not just WHAT
5. One relationship per paragraph, 2-4 sentences
6. Do NOT restate component block responsibilities

---

## Mermaid Diagram Conventions

Use Mermaid for all visual architecture in System Diagram blueprints.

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
  from Container Blueprints
- One perspective per diagram — create separate System Diagrams for
  different views
- Use `Element` mentions in Key Relationships prose to reference data
  shapes shown in the diagram

---

## Authoring Checklist

Before finalizing any Blueprint, verify:

- [ ] **Type and category chosen** — Container *(Foundation)* for deployable
  units; Component *(Foundation)* for reusable capabilities; Feature
  *(Feature)* for composition of capabilities; System Diagram *(Foundation)*
  for visual architecture
- [ ] **Baseline sections present** — All standard sections for the chosen
  Blueprint type are included (see Blueprint Section Headers above)
- [ ] **Components and models declared** — `component` blocks for runtime
  nodes; `model` blocks only for canonical domain models
- [ ] **Mention syntax correct** — `#...` for components, `` `...` `` for
  elements, `@...` for system entities/documents
- [ ] **Composition/relationship paragraphs written** — Concrete components
  named with `#` mentions, direction stated, data/contracts identified,
  WHY explained
- [ ] **System Contracts complete** — Key Contracts (invariants, reliability
  semantics) and Integration Contracts (events, APIs, composition
  expectations) documented
- [ ] **ADRs documented** — Non-obvious design choices recorded with Context,
  Decision, Consequences
- [ ] **Requirement alignment confirmed** *(Feature Blueprints)* — Each major
  requirement theme has a clear technical path through the Blueprint
