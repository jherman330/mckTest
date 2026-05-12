# 8090 PDLC Artifacts

PDLC artifact authoring plugin for [8090 Software Factory](https://factory.8090.ai).
Ships Requirements, Blueprints, and Work Orders authoring workflows plus
methodology references for structured PDLC documentation.

8090 now uses **Requirements**, **Blueprints**, and **Work Orders** as the
canonical artifact names. **Refinery**, **Foundry**, and **Planner** remain
accepted synonyms for backward compatibility with older prompts, settings, and
UI language.

## What's Included

### Skills

| Skill | Purpose |
|-------|---------|
| `pdlc-8090-pdlc` | Pipeline overview — phases, quality gates, 8090 mapping |
| `pdlc-8090-requirements` | Author and sync requirements documents (local ↔ 8090) |
| `pdlc-8090-blueprints` | Author and sync technical blueprints (local ↔ 8090) |
| `pdlc-8090-work-orders` | Decompose blueprints into atomic work orders |
| `pdlc-8090-context-assembly` | Shared Work Order context assembly, quality rules, and execution-state templates |
| `pdlc-8090-content-verification` | Sampling-based verification for generated 8090 artifact content |

### Methodology References

| Path | Content |
|------|---------|
| `references/methodology.md` | Document taxonomy, conventions, writing principles |
| `references/interoperability-glossary.md` | Canonical 8090 names, legacy synonyms, and cross-plugin hand-off vocabulary |
| `references/work-order-context-assembly.md` | Transport-neutral Work Order context assembly protocol |
| `references/work-order-context-adapter-contract.md` | Semantic adapter contract for MCP and REST transport plugins |
| `references/work-order-context-quality-rules.md` | Shared scaffold, partial, missing, and blocking-gap rules |
| `references/syntax-guide.md` | Mention syntax, ID conventions, component/model blocks |
| `references/templates/` | 7 document templates (product overview, FRD, blueprints, work orders) |
| `references/examples/` | 4 worked e-commerce examples |
| `references/traceability/` | Guides for tracing requirements and blueprints back to source code |
| `references/agent-roles/` | Agent role instructions for 8090 settings configuration |
| `references/project-governance/` | Project governance templates (ADR template) |

### Documentation

| Path | Content |
|------|---------|
| `docs/getting-started.md` | End-to-end workflow for greenfield and brownfield projects |
| `docs/prompt-recipes.md` | Copy-paste prompts for each PDLC stage |

## The Pipeline

```
Requirements ──→ Blueprints ──→ Work Orders ──→ Implementation
```

Legacy synonyms: Refinery → Requirements, Foundry → Blueprints, Planner →
Work Orders.

| Stage | What It Produces |
|-------|-----------------|
| **Requirements** | Product Overview, Feature Requirements Documents (FRDs) |
| **Blueprints** | Container, Component, and Feature Blueprints |
| **Work Orders** | Atomic Work Orders scoped for agent execution |
| **Implementation** | Code, tests, PR lifecycle events |

## Installation

Use the **pdlc-plugin-installer** skill from this repository:

> Install the 8090-pdlc-artifacts plugin

## Optional

- The `8090-extension-ui` plugin for API client and sync capabilities
  (enables push/pull to 8090; without it, all workflows are local-only)
- A configured 8090 Software Factory project

## PDLC Documentation

Detailed requirements and technical blueprints for this plugin's features:

| Stage | Path |
|-------|------|
| Requirements | `docs/pdlc/plugins/8090-pdlc-artifacts/requirements/` |
| Blueprints | `docs/pdlc/plugins/8090-pdlc-artifacts/blueprints/` |
