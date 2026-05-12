# PDLC Artifacts

Standalone PDLC artifact authoring toolkit with two evidence modes:
greenfield intent-first authoring from stakeholder goals and approved product
decisions, and brownfield code-first recovery from existing codebases. It
provides slicing, reverse-engineering, traceability, templates, conventions,
and human guides using **local files only** (no external factory SaaS
required).

The plugin standardizes on a **generic taxonomy**: **Specification** for
technical design documents, **Product** for the requirements phase,
**Design** for structured technical specs, and **Work Items** for atomic
implementation units.

## What's Included

### Greenfield / Intent-First Skills

| Skill | Purpose |
|-------|---------|
| `pdlc-product-overview-greenfield` | Author product overview narratives from stakeholder intent and discovery context |
| `pdlc-product-greenfield` | Author FRDs from stakeholder intent, Product Overview docs, and discovery context |
| `pdlc-foundation-specifications-greenfield` | Author system diagrams, container specs, and component specs from stakeholder intent |
| `pdlc-feature-blueprint` | Author one implementation-ready feature blueprint from approved Product, FRD, and foundation intent |
| `pdlc-work-items` | Generate atomic work items from approved FRDs and feature blueprints |

### Brownfield / Reverse-Engineering Skills

| Skill | Purpose |
|-------|---------|
| `pdlc-docs-init` | Create docs folder tree and INDEX.md |
| `pdlc-slice-scope-brownfield` | Define vertical slice scope, code anchors, and ID prefix |
| `pdlc-product-overview-brownfield` | Reverse-engineer product overview narratives from code |
| `pdlc-foundation-specifications-brownfield` | Reverse-engineer system diagrams, container specs, and component specs (mode-parameterized) |
| `pdlc-product-brownfield` | Reverse-engineer FRDs — behavior as structured requirements |
| `pdlc-design-brownfield` | Reverse-engineer feature specifications — composition from code |
| `pdlc-traceability-brownfield` | Update and audit traceability matrices (update + audit modes) |
| `pdlc-skeptic-pass-brownfield` | Second review — falsify documentation claims against code |
| `pdlc-discipline-review` | Discipline review — syntax, IDs, conventions |
| `pdlc-index-refresh` | Rebuild INDEX.md ToC and FRD-to-specification cross-reference |

### Methodology Support Skills

| Skill | Purpose |
|-------|---------|
| `pdlc-product-authoring` | Requirements conventions and quality rules used by brownfield FRDs |
| `pdlc-design-authoring` | Specification conventions and quality rules used by brownfield design docs |
| `pdlc-feature-blueprint` | Author one implementation-ready feature blueprint combining domain, workflow, UI, API, service, contract, ADR, and traceability detail |
| `pdlc-implementation-authoring` | Work item conventions used by brownfield implementation planning |
| `pdlc-work-items` | Generate atomic work items from approved FRDs and specifications/blueprints, with optional code and slice context |

### Methodology References

| Path | Content |
|------|---------|
| `references/methodology.md` | Document taxonomy, conventions, writing principles |
| `references/artifact-authoring-conventions.md` | Shared artifact authoring rules across greenfield and brownfield |
| `references/syntax-guide.md` | General mention syntax, ID conventions, component/model blocks |
| `references/brownfield-syntax-guide.md` | Brownfield mention syntax, ID conventions, Specification section headers |
| `references/greenfield-conventions.md` | Greenfield operating rules and intent-first workflow |
| `references/brownfield-conventions.md` | Brownfield operating rules and workflow |
| `references/engineering-dimensions.md` | Dimensional scoring profiles |
| `references/beat-taxonomy.md` | Beat completeness checks |
| `references/templates/` | Document templates |
| `references/examples/` | Worked e-commerce examples |
| `references/traceability/` | Guides for tracing artifacts back to source code |

### Documentation

| Path | Content |
|------|---------|
| `docs/tutorial-brownfield.md` | Standalone tutorial: reverse-engineer docs from an existing codebase |
| `docs/tutorial-greenfield.md` | Standalone tutorial: author intent-first product, foundation, and feature docs |
| `docs/prompt-recipes.md` | Human pointer to the brownfield recipe router in `references/` |

## The Pipeline

```
Product ──→ Design ──→ Implementation ──→ Execution
(requirements)  (specifications)  (work items)    (code + tests)
```

| Stage | What It Produces |
|-------|-----------------|
| **Product** | Product Overview, Feature Requirements Documents (FRDs) |
| **Design** | Container, Component, and Feature Specifications; system diagrams |
| **Implementation** | Atomic Work Items scoped for agent execution |
| **Execution** | Code, tests, PR lifecycle events |

## Installation

Use the **plugin-installer** skill from the pdlc-agent-plugins repo:

> Install the pdlc-artifacts plugin

## Requires

No hard prerequisites. This plugin works standalone with local PDLC files.

**Recommended companions:**

- **`pdlc-focus-model`** — think/do separation and coherence pipeline.
  The brownfield workflow benefits from the Focus Model's structured
  context recovery when resuming multi-session documentation passes.
- **`pdlc-quality-gates`** — includes `pdlc-sync-check`, the companion
  skill for detecting and routing docs/code drift after refactors, before
  relying on recovered docs, or before planned implementation work.
