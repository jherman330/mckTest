# docs/pdlc/ — PDLC Documentation Guardrails

This directory holds Product Development Lifecycle documentation for the
pdlc-agent-plugins project.

## Folder Structure

```
docs/pdlc/
├── features.json            # feature tree manifest
├── features.schema.json     # JSON Schema for features.json
├── plugin-framework/        # project-level feature artifacts
│   ├── requirements/
│   ├── foundry/
│   └── artifacts/
└── plugins/                 # per-plugin PDLC artifacts
    └── <plugin-name>/
        ├── requirements/
        ├── foundry/
        └── artifacts/
```

## Feature Decomposition Model

Features are declared in `features.json` as a recursive tree. Each node has
a `name`, an optional `description`, and optional child `features`.

Every feature gets a **requirement** and a **blueprint** when the feature is
large enough to need explicit design. The requirement defines what and why;
the blueprint defines how.

## Rules for Adding Documentation

1. Place project-wide artifacts under `<feature-name>/requirements/`
   or `<feature-name>/foundry/`.
2. Place plugin-scoped artifacts under `plugins/<plugin-name>/`.
3. If a feature has sub-features, create a directory named after the parent
   feature and place sub-feature files inside it.
4. Update `features.json` when adding, removing, or renaming features.

## Vocabulary

Two paired synonyms apply across PDLC documentation. The names trace
to the 8090 Software Factory training; this repo standardizes on
`requirements/` and `foundry/` on disk.

| Directory name (this repo) | Synonym | Artifact type |
|----------------------------|---------|---------------|
| `requirements/` | `refinery` | The "what & why": problem, acceptance criteria, constraints |
| `foundry/` | `blueprints` | The "how": technical design, component interactions, implementation approach |

**On-disk discipline.** Always use `foundry/` and `requirements/` as
directory names here. The synonyms are prose-only — tooling walks the
on-disk names, not the synonyms.

When `pdlc-foundation-starter` is used in the same project, its
`software-factory/blueprints/<x>.md` files are the same kind of
artifact as this repo's `docs/pdlc/.../foundry/<x>.md` files — they are
both **blueprints**, just authored vs. generated. See the root `AGENTS.md`
"Vocabulary" section for the full cross-tool name map.
