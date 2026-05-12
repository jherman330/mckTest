# Feature Blueprint Template

Feature Blueprints are **Feature** category. They describe how capabilities from Component Blueprints compose — plus any feature-specific components — to satisfy product Requirements.

Feature Blueprints are **composition-first**: shared capabilities do the heavy lifting; the Feature Blueprint wires and configures them and documents feature-only glue.

---

## Template

````markdown
# [Feature Name] — Feature Blueprint

## Feature Summary
[2-3 sentence user-centered summary referencing the corresponding Requirements Document. What the feature enables and for whom.]

## Component Blueprint Composition

### @[Component Blueprint Name]
[Composition paragraph: How this shared capability wires into the feature. Which #Components are used, how they're configured/scoped for this feature, what data flows through them. Use @document mentions for Blueprints, #component mentions for runtime components, and `Element` mentions for data shapes.]

### @[Another Component Blueprint Name]
[Composition paragraph for second capability.]

## Feature-Specific Components

```component
name: FeatureSpecificComponent
container: Container Name
responsibilities:
	- Responsibility referencing `Element` and `#SharedComponent`
	- Another feature-specific responsibility
```

[Relationship paragraph: Connect feature-specific components to composed shared capabilities. Name both components with #mentions, state direction, identify data/contracts crossing boundaries, and explain why the interaction exists.]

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

1. **Do NOT redefine components from Component Blueprints.** Describe HOW the feature USES them (scoping, configuration, response transformation).
2. **Feature-specific components get full `component` blocks** in this section.
3. **Any component defined in any Blueprint** can be `#`-referenced from here.
4. **Assume the reader has read the FRD.** No formal cross-referencing required, but ensure each major requirement theme has a clear technical path.
5. **Composition paragraphs** must name concrete components, state direction, identify data/contracts crossing boundaries, and explain WHY.
