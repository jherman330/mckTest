# Component Specification Template

Component Specifications are **Foundation** category. They document a reusable
system capability — a logical grouping of components that together provide
a cross-feature service (auth, notifications, persistence, search, etc.).
They are **capability-focused**, **feature-agnostic**, and commonly **span
multiple containers**.

Think of a Component Specification as the prose equivalent of a C4 component
diagram: `component` blocks are nodes, paragraphs between them are
relationship edges. Feature Specifications compose these capabilities;
Component Specifications never reference specific features.

---

## Template

````markdown
# [Capability Name] — Component Specification

## Capability Summary
[2-3 sentences: What capability this provides, what key elements/data flow through it.]

## Core Components

### [Logical Group Name]

```component
name: ComponentName
container: Container Name
responsibilities:
	- Responsibility referencing `Element` and `#OtherComponent`
	- Another responsibility
```

[Relationship paragraph: Connect this component to the next. Name both components with #mentions. State direction, data flow, and WHY the interaction exists. 2-4 sentences. One relationship per paragraph.]

```component
name: AnotherComponent
container: Container Name
responsibilities:
	- Responsibility
```

### [Another Logical Group]

```component
name: ThirdComponent
container: Different Container
responsibilities:
	- Responsibility
```

[Relationship paragraph connecting ThirdComponent to earlier components.]

## System Contracts

### Key Contracts
[Invariants, correctness rules, reliability semantics — idempotency, ordering, consistency, retry behavior.]

### Integration Contracts
[Events published/consumed, API interfaces, webhook payloads, composition expectations for Feature Specifications consuming this capability.]

## Architecture Decision Records

### ADR-001: [Decision Title]
**Context:** [Why the decision was needed]
**Decision:** [What was chosen and how]
**Consequences:** [Trade-offs, benefits, implications]
````

---

## When to Create

- Shared capability that 2+ features depend on (or will)
- Abstracting a reusable technical system
- Enough internal structure (multiple components + relationships) to warrant its own document
- Establishing contracts that other Specifications will reference

## When NOT to Create

- Single utility/helper with no internal structure
- Feature-specific logic (belongs in Feature Specification)
- Infrastructure already documented elsewhere

## Grouping Guidance

Group components logically, e.g.:
- Ingestion / Orchestration / Persistence / Presentation
- Backend / Frontend
- Producer / Consumer
