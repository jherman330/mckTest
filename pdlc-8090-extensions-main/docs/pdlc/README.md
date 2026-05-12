# PDLC Documentation

This directory contains the Product Development Lifecycle (PDLC)
documentation for **pdlc-8090-extensions**. It is the local source of
truth for requirements, technical designs, and reference artifacts for the
8090 plugin set. The canonical source of record is the Software Factory
8090 project at

- https://factory.8090.ai/project/10647487-1e3c-48c9-bb40-e52672205321/common

## Quick Orientation

| Path | What lives here |
|------|-----------------|
| `features.json` | The 8090 plugin feature tree |
| `plugins/<name>/requirements/` | Plugin requirements — what we're building and why |
| `plugins/<name>/blueprints/` | Plugin blueprints — how we're building it |
| `plugins/<name>/artifacts/` | Plugin reference material |

## How Features Are Organized

Every capability in the project is modeled as a **feature**. Features can
have sub-features, forming a tree. This tree is declared in
[`features.json`](features.json) and mirrored on disk as files and
directories.

A feature always produces two documents:

- A **requirement** in `requirements/` — defines the problem, acceptance
  criteria, and constraints.
- A **blueprint** in `blueprints/` — defines the technical design,
  component interactions, and implementation approach.

When a feature is large enough to warrant decomposition, its sub-features
become individual files inside a directory named after the parent:

```
plugins/8090-extension-ui/requirements/
├── 8090-sync-operations.md
└── 8090-sync-operations/
    ├── forward-sync-pull.md
    ├── backward-sync-push.md
    └── doc-sync-pipeline.md
```

The `blueprints/` tree mirrors this exact structure, so you can always find
a feature's requirement and blueprint at the same relative path.

## Plugin-Level Documentation

Documentation is now plugin-scoped. Each retained 8090 plugin gets its own
`requirements/`, `blueprints/`, and optional `artifacts/` subdirectories under
`plugins/<plugin-name>/`.

## 8090 Software Factory Sync

These documents are synced bidirectionally with
[8090 Software Factory](https://factory.8090.ai/project/10647487-1e3c-48c9-bb40-e52672205321/common).
The mapping between local files and 8090 document IDs is tracked in
`.sync-mapping.json` (auto-managed — don't edit by hand).

## Contributing

1. **Find the right plugin.** Docs should live under
   `plugins/<plugin-name>/`.
2. **Mirror the structure.** If you add a requirement, add the
   corresponding blueprint at the same relative path (and vice versa).
3. **Decompose when needed.** If a feature grows large, break it into
   sub-features using a parent directory alongside the parent `.md` file.
4. **Update `features.json`.** New features or sub-features need an entry
   in the feature tree.
5. **Sync after changes.** Push to 8090 so the platform stays current.
