# System Diagram Template

System Diagrams are **Foundation** category. They provide focused visual representations of architecture and data flow using standardized Mermaid diagrams. Each System Diagram is a single-diagram specification illustrating how major components, containers, or services interact.

---

## Template

````markdown
# [Diagram Name] — System Diagram

## Diagram Purpose
[2-3 sentences: What this diagram illustrates, which architectural perspective it captures, and who the intended audience is.]

## Diagram

```mermaid
[Mermaid diagram source]
```

## Legend
[Define any non-obvious shapes, colors, line styles, or groupings used in the diagram. Omit if the diagram is self-explanatory.]

## Key Relationships
[Prose paragraphs describing the most important interactions visible in the diagram. Use `#Component` mentions for runtime components, backtick element mentions (e.g., `` `OrderStatus` ``) for data/contracts, and `@SystemEntity` mentions for referenced documents. Focus on relationships that are not obvious from the diagram alone — direction, protocol, data flow, and why the interaction exists.]

## Notes
[Constraints, assumptions, or scope boundaries relevant to this view. Optional.]
````

---

## Diagram Types

| Type | Use When | Example |
|---|---|---|
| System Architecture | Showing C4 containers and their interactions | Service topology, deployment view |
| Entity Relationship Diagram | Showing data model relationships | Domain model, schema relationships |
| Flow Diagram | Showing sequence or process flow | Request lifecycle, event pipeline |
| Component Interaction | Showing C4 components within/across containers | Capability wiring, integration map |

## Mermaid Conventions

- Use `graph TD` (top-down) or `graph LR` (left-right) for architecture and flow diagrams.
- Use `erDiagram` for entity relationship diagrams.
- Use `sequenceDiagram` for request/response flows.
- Label edges with protocol, data shape, or action (e.g., `-->|REST /api/orders|`, `-->|publishes NotificationEvent|`).
- Group related nodes with `subgraph` blocks matching C4 container names from Container Specifications.
- Keep diagrams focused — one perspective per diagram. Create separate System Diagrams for different views.

## When to Create

- Establishing or communicating the overall system topology
- Documenting data model relationships across services
- Illustrating a complex flow that spans multiple containers or components
- Onboarding engineers who need a visual mental model

## When NOT to Create

- The relationship is already clear from a single Component Specification's prose
- The diagram would duplicate a Container Specification's Entry Points and Boundaries section without adding visual clarity
