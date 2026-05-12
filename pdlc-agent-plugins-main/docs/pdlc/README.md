# PDLC Documentation

This directory contains the Product Development Lifecycle (PDLC)
documentation for **pdlc-agent-plugins**. It is the local source of truth
for requirements, technical designs, and architectural decisions across
the project and its plugins.

## Quick Orientation

| Path | What lives here |
|------|-----------------|
| `features.json` | The feature tree for the project |
| `plugin-framework/requirements/` | **Requirements** (synonym: *refinery*): what we're building and why |
| `plugin-framework/foundry/` | **Blueprints** (synonym: *foundry*): how we're building it |
| `plugin-framework/artifacts/` | ADRs, system diagrams, and other reference material |
| `plugins/<name>/` | Per-plugin requirements, blueprints, and artifacts |

> **Vocabulary note.** PDLC uses two paired synonyms: `requirements` ≡
> `refinery` and `foundry` ≡ `blueprints` (names from the 8090 Software
> Factory training). This repo always uses `requirements/` and `foundry/`
> as on-disk directory names — tooling walks those, not the synonyms.
> Sister tools may write the same artifacts to `blueprints/` (e.g.,
> `pdlc-foundation-starter` generates `software-factory/blueprints/<x>.md`);
> the artifact types are the same. See the root `AGENTS.md` "Vocabulary"
> section for the full cross-tool name map.

## How Features Are Organized

Every capability in the project is modeled as a feature. Features can have
sub-features, forming a tree. This tree is declared in `features.json` and
mirrored on disk as files and directories.

A feature usually produces two documents:

- A **requirement** in `requirements/`: defines the problem, acceptance criteria,
  and constraints.
- A **blueprint** in `foundry/`: defines the technical design, component
  interactions, and implementation approach.

## Project-Level vs Plugin-Level

- **Project-level** (`plugin-framework/requirements/`, `foundry/`, `artifacts/`)
  concerns span the whole repository.
- **Plugin-level** (`plugins/<plugin-name>/`) docs are
  scoped to a single plugin's design and implementation.

## Contributing

1. Find the right tier: project-wide docs go under `plugin-framework/`'s
   `requirements/` or `foundry/`; plugin-scoped docs go under `plugins/<plugin-name>/`.
2. Mirror the structure between `requirements/` and `foundry/`.
3. Decompose large features into child files under a directory named after
   the parent feature.
4. Update `features.json` when adding or removing feature docs.
