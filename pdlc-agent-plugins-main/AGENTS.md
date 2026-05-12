# pdlc-agent-plugins — Project Guardrails

Plugin management toolkit for PDLC agentic harnesses. This repo is the
canonical source for authoring, installing, and managing plugins across
multiple AI coding harnesses.

---

## Directory Structure

```
pdlc-agent-plugins/
├── AGENTS.md                        # this file — project-wide guardrails
├── README.md                        # user-facing documentation
├── setup.sh                         # check deps + bootstrap built-in skills
├── SETUP.md                         # setup instructions
├── plugin-scaffold.sh               # plugin scaffolding tool
├── plugins-install.sh               # plugin installer (copy for Cursor, symlink for others)
├── plugins-status.sh                # plugin status reporter
├── plugins-verify.sh                # plugin install health checker
├── plugins-update-check.sh          # check for upstream updates on main
├── pdlc-hook-mode.sh                # query/set hook enforcement mode
├── template-install.sh              # project template scaffolding
├── lib/                             # shared repo-level libraries
│   ├── check_blocked_sync.py        # blocked-command list sync verification
│   ├── check_hooks.py               # hook validation utilities
│   ├── common.sh                    # shared shell functions
│   ├── hook_helpers.py              # hook runtime helpers (blocking, parsing)
│   ├── merge_hooks.py               # hook JSON merge/unmerge
│   ├── plugin_manifest.py           # manifest CRUD for file-copy installs
│   ├── plugins_status.py            # plugin status scanning engine
│   ├── json_io.py                   # JSON read/write helpers
│   ├── merge_pre_commit.py          # pre-commit config merge/unmerge
│   ├── update_check.py              # upstream update checking
│   └── tests/                       # repo-level lib tests
├── .agents/
│   ├── skills/                      # built-in skills (symlinked into harness config dirs)
│   │   ├── pdlc-plugin-installer/
│   │   │   └── SKILL.md
│   │   └── pdlc-template-installer/
│   │       └── SKILL.md
│   └── work/                        # agent working files (git-ignored)
├── templates/                       # project scaffolding templates
│   └── project-boilerplate/          # PDLC-enabled project template
├── plugins/                         # plugin source directories
│   └── <plugin-name>/
│       ├── AGENTS.md                # plugin-specific guardrails (optional)
│       ├── sync-manifest.json       # PDLC feature ↔ docs mapping
│       ├── skills/                  # skill definitions
│       ├── agents/                  # harness-specific named agent definitions
│       ├── droids/                  # Factory Droid definitions; legacy fallback
│       ├── rules/                   # rule definitions (installed via template-install.sh or plugins-install.sh)
│       ├── commands/                # command definitions
│       ├── hooks/                   # hook scripts and config
│       └── references/              # methodology templates, examples, syntax guides
└── docs/
    ├── focus/                       # Focus Model documentation
    └── pdlc/                        # PDLC process documentation
        ├── plugin-framework/        # project-level feature artifacts
        │   ├── requirements/
        │   ├── foundry/
        │   └── artifacts/
        └── plugins/                 # per-plugin PDLC artifacts
            └── <plugin-name>/
                ├── requirements/    # plugin-specific requirements
                ├── foundry/         # plugin-specific blueprints
                └── artifacts/       # plugin-specific reference artifacts
```

## Plugins

Plugins live under `plugins/<plugin-name>/`. Each plugin is identified by
its directory name. A `README.md` in the plugin root provides the human-facing
description shown by `plugins-status.sh`.

### Current Plugins

| Plugin | Description |
|--------|-------------|
| `pdlc-artifacts` | Local-file brownfield slicing and reverse-engineering workflow for PDLC artifacts |
| `pdlc-quality-gates` | PDLC execution-phase quality gates — hooks, testing discipline skills, and droid role separation |
| `pdlc-agent-quality` | Agentic AI development pattern — prompt safety, RAG evaluation, guardrail testing, and agent evaluation |
| `pdlc-data-quality` | Data platform development pattern — data quality, contracts, PII classification, and schema evolution |
| `pdlc-agent-guardrails` | Context-aware behavioral guardrails and universal governance rules for AI coding agents |
| `pdlc-focus-model` | Shared Focus Model methodology — think/do separation, coherence pipeline, and context recovery |
| `pdlc-skill-authoring` | Generic skill-authoring protocol for creating high-quality `SKILL.md` definitions |

### Installing and Uninstalling Plugins

Use the **pdlc-plugin-installer** skill for install, uninstall, and list
operations. The skill is at `.agents/skills/pdlc-plugin-installer/SKILL.md`.
It provides a flag reference and intent-inference rules so agents can
construct the right `plugins-install.sh` invocation directly from a
natural-language request. The install script handles prerequisite checks,
dependency detection, and error reporting.

### Creating Plugins

Plugin scaffolding uses `plugin-scaffold.sh`. Run with `--help` for flag reference. The script generates README, sync-manifest, skills, Factory droids, lib, and tests directories. Optional flags: `--with-hooks`, `--with-rules`, `--with-commands`.

### Declaring Inter-Plugin Relationships

Plugin `prereqs.json` files declare relationships to other plugins via
two keys:

- `depends_on` — **hard dependency.** The installer blocks installation
  when any listed plugin is missing. Use only when the plugin will not
  function correctly without the dependency (shared code, rules
  referenced from other skills, hooks that merge config).
- `recommends` — **soft recommendation.** The installer prints a notice
  listing the missing recommendations and continues. Use when another
  plugin enhances the experience but is not required for correctness.

Prefer `recommends` when your plugin only shares vocabulary or
documentation with a sibling — forcing installation of methodology
companions via `depends_on` blocks users who want to pilot narrower
subsets of the toolkit.

## Harness Mapping

Skills and references are shared where the target harness supports the same
layout. Named agent definitions are harness-specific: author them under
`agents/<harness>/` when the frontmatter or body differs. Legacy `droids/`
definitions remain the Factory Droid source and fallback.

| Plugin Component | Droid | Cursor | Claude Code | GitHub Copilot | Install Mechanism |
|------------------|-------|--------|-------------|----------------|-------------------|
| `skills/` | `skills/` | `skills/` | `skills/` | `skills/` | `plugins-install.sh` |
| `references/` | `skills/_references/<plugin>/` | `skills/_references/<plugin>/` | `skills/_references/<plugin>/` | `skills/_references/<plugin>/` | `plugins-install.sh` |
| `agents/<harness>/` | `droids/` or `agents/` | `agents/` | `agents/` | `agents/` | `plugins-install.sh` |
| `droids/` | `droids/` | `agents/` fallback | `agents/` fallback | `agents/` fallback | `plugins-install.sh` |
| `rules/` | `rules/` | `rules/` | `rules/` | `rules/` | `template-install.sh` |
| `commands/` | `commands/` | `commands/` | `commands/` | *(not supported)* | `plugins-install.sh` |
| `hooks/` | `hooks/` | `hooks/` | `hooks/` | `hooks/` (`.github/hooks/`) | `plugins-install.sh` |

### Install Strategy by Harness

Droid, Claude Code, and Copilot use **symlinks**. Cursor defaults to **file copies**
because symlinks are unreliable in Cursor. The `--symlink` flag overrides
this default, forcing symlink mode for Cursor installs. The install
strategy is chosen automatically by `plugins-install.sh` based on the
harness flag and the presence or absence of `--symlink`.

For Cursor file-copy installs, a **`.plugin-manifest.json`** manifest in
the target directory tracks which files were installed by which plugin,
their source paths, and whether they are files or directories. This
manifest enables correct uninstall, dependency checking, conflict
detection, status reporting, and verification without symlink resolution.
When `--symlink` is used, no manifest is written.

To update Cursor-installed plugins, use `--reinstall` which deletes the
existing install (copies or symlinks) and re-installs from source.

Hooks support two plugin layouts. **Legacy flat**: a single `hooks/hooks.json`
plus script files, merged into the target's config. **Per-harness**: separate
subdirectories (`hooks/factory/`, `hooks/cursor/`, `hooks/claude/`,
`hooks/copilot/`) each mirroring the target directory structure. Per-harness
hooks allow each platform to have its own config format and script
implementation. Copilot hooks install to `.github/hooks/` (not
`.github/copilot/`), as that is where Copilot discovers hook config files.

| Harness | Config Dir | Hooks Dir | User-Level Install | Project-Level Install | Install Method |
|---------|------------|-----------|--------------------|-----------------------|----------------|
| Droid | `~/.factory/` | `~/.factory/` | Yes | Yes | Symlink |
| Cursor | `~/.cursor/` | `.cursor/` | Yes | Yes | File copy (default) or Symlink (`--symlink`) |
| Claude Code | `~/.claude/` | `~/.claude/` | Yes | Yes | Symlink |
| GitHub Copilot | `.github/copilot/` | `.github/hooks/` | No (project only) | Yes | Symlink |
| Claude Code | `~/.claude/` | *(not yet mapped)* | Yes | Yes | Symlink |

### Hook Enforcement Modes

Hooks support three enforcement modes: `strict`, `advisory` (default),
and `permissive`. Use `pdlc-hook-mode.sh` to query and set the mode.
Agents can be instructed to switch modes using the CLI command. See the
`pdlc-quality-gates` plugin README for details.

## PDLC Documentation Structure

The `docs/pdlc/` tree holds all process documentation
for this project, organized into project-level and plugin-level tiers.

### Project-Level (`docs/pdlc/plugin-framework/`)

Artifacts that apply to the entire repository, not a specific plugin.

- **`requirements/product-overview/`** — Business problem, personas, success
  metrics, technical requirements, product description, current state.
- **`requirements/`** — Project-level feature requirements documents.
- **`foundry/`** — Project-level feature blueprints and technical designs.
- **`artifacts/foundation/`** — Foundational architecture and design decisions.
- **`artifacts/system-diagrams/`** — System-level architecture diagrams.

### Plugin-Level (`docs/pdlc/plugins/<plugin-name>/`)

Artifacts scoped to a single plugin's development lifecycle.

- **`requirements/`** — Plugin-specific requirements artifacts.
- **`foundry/`** — Plugin-specific blueprint artifacts.
- **`artifacts/`** — Supporting research: investigation notes, API contracts,
  platform constraints, guardrails, and other reference material.

When creating new PDLC documentation, place it in the appropriate tier:
- If it concerns the overall product or spans multiple plugins → `docs/pdlc/plugin-framework/`
- If it concerns a single plugin's design or implementation → `docs/pdlc/plugins/<name>/`

## Vocabulary

PDLC documentation has two primary artifact types, each with a paired
synonym. The names trace to the 8090 Software Factory training
(*refinery*, *blueprints*); this repo standardizes on `requirements/`
and `foundry/` on disk for tooling consistency.

| Directory name (this repo) | Synonym | Artifact type |
|----------------------------|---------|---------------|
| `requirements/` | `refinery` | The "what & why": problem statement, acceptance criteria, constraints |
| `foundry/` | `blueprints` | The "how": technical design, component interactions, implementation approach |

**On-disk discipline.** This repo always uses `foundry/` and
`requirements/` as directory names. The synonyms appear in prose,
conversation, and other tools' filesystems — never as alternate
directory names here. Hooks and scanners walk `foundry/` and
`requirements/` only; a `blueprints/` or `refinery/` directory created
in this repo will be invisible to tooling.

### Cross-tool name mapping (`pdlc-foundation-starter`)

When working alongside `pdlc-foundation-starter`, the following names
map across the seam:

| This repo | `pdlc-foundation-starter` | Notes |
|-----------|---------------------------|-------|
| `docs/pdlc/.../foundry/<x>.md` | `software-factory/blueprints/<x>.md` | Same artifact type (technical design / blueprint). Different storage convention — this repo authors them as project docs; the starter generates them as project deliverables. |
| `docs/pdlc/.../requirements/<x>.md` | (no exact equivalent) | The starter doesn't author per-feature requirements; its `foundation.intake.yaml` plus capability flags serve a similar input role. |
| `docs/pdlc/plugin-framework/` | (no equivalent) | Project-tier docs root in this repo. Distinct from the starter's `software-factory/` output directory — different concepts. |
| `software-factory/` | `software-factory/` | Both tools may write into a project's `software-factory/` directory; namespace artifacts by filename (e.g., `agent-plugins-validation-report.md`) to avoid collisions. |

## Agent Working Files

Agents must store all working files (scratch notes, analysis, plans,
investigation logs) in `.agents/work/`.

**Filename format:** `YYYYMMDD_HHMM-<slug>.md`

Examples:
- `20260320_1430-gap-analysis.md`
- `20260320_0900-api-investigation.md`

This directory is git-ignored (`**/*`). Working files are ephemeral and
must not be committed. If a working file produces results worth preserving,
move the content into the appropriate `docs/pdlc/` location.

## Testing

- Use **pytest** for all tests. Do not use unittest.
- Use pytest fixtures for setup and teardown.
- Mock all external dependencies (network, `pass`, filesystem side
  effects) — never make real calls in tests.
- Test both success and failure paths for any validation logic.
- Code changes in a plugin's `lib/` directory must have corresponding tests
  in that plugin's `lib/tests/` directory.
