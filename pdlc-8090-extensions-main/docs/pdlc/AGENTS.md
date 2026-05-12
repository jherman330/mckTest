# docs/pdlc/ — PDLC Documentation Guardrails

This directory holds Product Development Lifecycle documentation for the
pdlc-8090-extensions project. Documents are synced with 8090 Software
Factory via `.sync-mapping.json`.

## Folder Structure

```
docs/pdlc/
├── features.json            # feature tree manifest (source of truth)
├── features.schema.json     # JSON Schema for features.json
├── .sync-mapping.json       # 8090 ↔ local file mapping (auto-managed)
└── plugins/                  # per-plugin PDLC artifacts
    └── <plugin-name>/
        ├── requirements/     # plugin-specific requirements
        ├── blueprints/          # plugin-specific blueprints
        └── artifacts/        # plugin-specific reference material
```

## Feature Decomposition Model

Features are declared in `features.json` as a recursive tree. Each node
has a `name`, an optional `description`, and optional child `features`.

The tree drives how documentation is organized on disk:

| Tree Level | Disk Layout | Example |
|------------|-------------|---------|
| Plugin feature | `plugins/<plugin>/requirements/<feature>.md` | `plugins/8090-extension-ui/requirements/session-continuity.md` |
| Plugin sub-feature | `plugins/<plugin>/requirements/<feature>/<sub>.md` | `plugins/8090-extension-ui/requirements/8090-sync-operations/forward-sync-pull.md` |

Every feature gets a **requirement** in `requirements/` and a **blueprint**
in `blueprints/`. The requirement defines _what_ and _why_; the blueprint
defines _how_. Sub-features decompose a parent into independently
designable pieces — each sub-feature gets its own requirement and
blueprint file inside a directory named after the parent feature.

## Requirements vs Blueprints

- **Requirements** — problem statement, acceptance criteria,
  constraints, user stories. Answers "what does this feature do and why?"
- **Blueprints** — technical design, component interactions,
  data flow, API contracts. Answers "how will we build it?"

Both tiers mirror the same directory structure so a feature's requirement
and blueprint share the same relative path under their respective roots.

## Sync Mapping

`.sync-mapping.json` maps each local file to its 8090 Software Factory
document ID. This file is auto-managed by the `pdlc-8090-sync` skill.
Do not hand-edit it.

## Rules for Adding Documentation

1. Place plugin-scoped artifacts under
   `plugins/<plugin-name>/`.
2. If a feature has sub-features, create a directory named after the
   parent feature and place sub-feature files inside it. Keep the parent
   feature's top-level `.md` file alongside the directory.
3. Update `features.json` when adding a new feature or sub-feature.
4. After creating or moving files, sync to 8090 so `.sync-mapping.json`
   stays current.
