# Feature Specification Template

Feature Specifications are **Feature** category. They describe how capabilities from Component Specifications compose — plus any feature-specific components — to satisfy product Requirements.

Feature Specifications are **composition-first**: shared capabilities do the heavy lifting; the Feature Specification wires and configures them and documents feature-only glue.

---

## Template

````markdown
# [Feature Name] — Feature Specification

## Feature Summary
[2-3 sentence user-centered summary referencing the corresponding Requirements Document. What the feature enables and for whom.]

## Component Specification Composition

### @ComponentSpecificationName
[Composition paragraph: How this shared capability wires into the feature. Which #Components are used, how they're configured/scoped for this feature, what data flows through them. Use @document mentions for Specifications, #component mentions for runtime components, and `Element` mentions for data shapes.]

### @AnotherComponentSpecification
[Composition paragraph for second capability.]

## Solution Design

### Data Model
[Define entity data models and relationships specific to this feature. Reference models defined in other specifications rather than duplicating them. Use `model` blocks for canonical domain models.]

```model
name: FeatureSpecificModel
store: Postgres
description: Short purpose statement.
fields:
	- field_name: type (required)
	- related_id: uuid (required; foreign key -> `ExistingModel.id`)
constraints:
	- invariant rule
```

### API Implementation
[Name and summarize required API endpoints. Use HTTP method and path as subheadings. Describe core functionality, business logic, and request/response data models.]

### UI Implementation
[Name and summarize key UI components, their behaviors, user interactions, and state management. Provide component interfaces and prop types where useful.]

## System Contracts

### Key Contracts
[Invariants, correctness rules, reliability semantics specific to this feature.]

### Integration Contracts
[Events, APIs, composition expectations specific to this feature.]

## Architecture Decision Records

### ADR-001: [Decision Title]
**Context:** [Why the decision was needed]
**Decision:** [What was chosen and how]
**Consequences:** [Trade-offs, benefits, implications]
````

---

## Writing Rules

1. **Do NOT redefine components from Component Specifications.** Describe HOW the feature USES them (scoping, configuration, response transformation).
2. **Feature-specific components get full `component` blocks** in this document.
3. **Any component defined in any Specification** can be `#`-referenced from here.
4. **Assume the reader has read the FRD.** No formal cross-referencing required, but ensure each major requirement theme has a clear technical path.
5. **Composition paragraphs** must name concrete components, state direction, identify data/contracts crossing boundaries, and explain WHY.
