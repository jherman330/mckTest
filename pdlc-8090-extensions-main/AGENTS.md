# pdlc-8090-extensions — Project Guardrails

## 8090 Project Id

This project is identified by `10647487-1e3c-48c9-bb40-e52672205321` in 8090 Software Factory.
- https://factory.8090.ai/project/10647487-1e3c-48c9-bb40-e52672205321/common


8090-focused plugin toolkit for PDLC agentic harnesses. This repo is the
canonical source for installing and managing 8090 Software Factory
extensions across multiple AI coding harnesses.

---

## Directory Structure

```
pdlc-8090-extensions/
├── AGENTS.md                        # this file — project-wide guardrails
├── README.md                        # user-facing documentation
├── setup.sh                         # check deps + bootstrap built-in skills
├── SETUP.md                         # setup instructions
├── plugins-install.sh               # plugin installer (copy for Cursor, symlink for others)
├── plugins-status.sh                # plugin status reporter
├── plugins-verify.sh                # plugin install health checker
├── lib/                             # shared repo-level libraries
│   ├── common.sh                    # shared shell functions
│   ├── merge_hooks.py               # hook JSON merge/unmerge
│   ├── plugin_manifest.py           # manifest CRUD for file-copy installs
│   ├── plugins_status.py            # plugin status scanning engine
│   ├── json_io.py                   # JSON read/write helpers
│   └── tests/                       # repo-level lib tests
├── .agents/
│   ├── skills/                      # built-in skills (symlinked into harness config dirs)
│   │   ├── pdlc-plugin-installer/
│   │   │   └── SKILL.md
│   └── work/                        # agent working files (git-ignored)
├── templates/                       # 8090 setup templates
│   └── 8090-agent-guidelines/        # 8090 agent instruction templates
├── plugins/                         # plugin source directories
│   └── <plugin-name>/
│       ├── AGENTS.md                # plugin-specific guardrails (optional)
│       ├── sync-manifest.json       # PDLC feature ↔ docs mapping
│       ├── skills/                  # skill definitions
│       ├── droids/                  # agent definitions (mapped per harness)
│       ├── rules/                   # rule definitions (installed via plugins-install.sh)
│       ├── commands/                # command definitions
│       ├── hooks/                   # hook scripts and config
│       └── references/              # in-repo reference material (not installed)
└── docs/
    └── pdlc/                        # PDLC process documentation
        └── pdlc-8090-extensions/      # plugin PDLC artifacts (rename planned)
            └── plugins/
                └── <plugin-name>/
                    ├── requirements/    # plugin-specific requirements
                    ├── blueprints/     # plugin-specific blueprints
                    └── artifacts/   # plugin-specific reference artifacts
```

## Plugins

Plugins live under `plugins/<plugin-name>/`. Each plugin is identified by
its directory name. A `README.md` in the plugin root provides the human-facing
description shown by `plugins-status.sh`.

### Current Plugins

| Plugin | Description |
|--------|-------------|
| `8090-extension-mcp` | Work order execution pipeline powered by the 8090 MCP server |
| `8090-software-factory-api` | OpenAPI-described 8090 external API integration |
| `8090-extension-ui` | UI backend API integration for full 8090 Software Factory synchronization |
| `8090-pdlc-artifacts` | PDLC artifact authoring — requirements, blueprints, work orders, and artifact documentation conventions |

### Installing and Uninstalling Plugins

Use the **pdlc-plugin-installer** skill for install, uninstall, and list
operations. The skill is at `.agents/skills/pdlc-plugin-installer/SKILL.md`.
It provides a flag reference and intent-inference rules so agents can
construct the right `plugins-install.sh` invocation directly from a
natural-language request. The install script handles prerequisite checks,
dependency detection, and error reporting.

## 8090 Operations

This repo supports three mutually exclusive 8090 integration levels. A
consuming project should install the simplest plugin that covers its workflow:

| Plugin | Integration Level | Use When |
|--------|-------------------|----------|
| `8090-extension-mcp` | 8090 MCP server | Implementing work orders through MCP-provided context and actions. |
| `8090-software-factory-api` | Official external API described by OpenAPI | Using API-key authenticated sync against the documented external API surface. |
| `8090-extension-ui` | UI backend API | Needing the deepest read/write integration, including UI-backed operations, Cognito auth, and editor sync behavior. |

Do not install more than one integration plugin in the same consuming project
unless the user explicitly accepts the coupling. Each plugin has different
auth, state, and drift semantics.

For `8090-extension-ui`, all operations must go through the REST API
client (`plugins/8090-extension-ui/lib/api_client_8090.py`) via the
`pdlc-8090-sync` skill. Its session bootstrap, API staleness checking,
credential resolution, and content validation are required safety layers.

## Harness Mapping

Plugins are authored once and mapped to each harness automatically during
installation:

| Plugin Component | Droid | Cursor | GitHub Copilot | Install Mechanism |
|------------------|-------|--------|----------------|-------------------|
| `skills/` | `skills/` | `skills/` | `skills/` | `plugins-install.sh` |
| `droids/` | `droids/` | `agents/` | `agents/` | `plugins-install.sh` |
| `rules/` | `rules/` | `rules/` | `rules/` | `plugins-install.sh` |
| `commands/` | `commands/` | `commands/` | *(not supported)* | `plugins-install.sh` |
| `hooks/` | `hooks/` | `hooks/` | `hooks/` (`.github/hooks/`) | `plugins-install.sh` |

### Install Strategy by Harness

Droid and Copilot use **symlinks**. Cursor defaults to **file copies**
because symlinks are unreliable in Cursor. The `--symlink` flag overrides
this default, forcing symlink mode for Cursor installs. The install
strategy is chosen automatically by `plugins-install.sh` based on the
`--cursor` flag and the presence or absence of `--symlink`.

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
subdirectories (`hooks/factory/`, `hooks/cursor/`,
`hooks/copilot/`) each mirroring the target directory structure. Per-harness
hooks allow each platform to have its own config format and script
implementation. Copilot hooks install to `.github/hooks/` (not
`.github/copilot/`), as that is where Copilot discovers hook config files.

| Harness | Config Dir | Hooks Dir | User-Level Install | Project-Level Install | Install Method |
|---------|------------|-----------|--------------------|-----------------------|----------------|
| Droid | `~/.factory/` | `~/.factory/` | Yes | Yes | Symlink |
| Cursor | `~/.cursor/` | `.cursor/` | Yes | Yes | File copy (default) or Symlink (`--symlink`) |
| GitHub Copilot | `.github/copilot/` | `.github/hooks/` | No (project only) | Yes | Symlink |

## PDLC Documentation Structure

The `docs/pdlc/plugins/<plugin-name>/` tree holds
plugin-scoped process documentation. The root name is retained temporarily
for sync-manifest compatibility; rename to `pdlc-8090-extensions` is a
separate cleanup step.

Artifacts scoped to a single plugin's development lifecycle.

- **`requirements/`** — Plugin-specific requirements artifacts.
- **`blueprints/`** — Plugin-specific blueprint artifacts.
- **`artifacts/`** — Supporting research: investigation notes, API contracts,
  platform constraints, guardrails, and other reference material.

When creating new PDLC documentation, place it under the owning plugin:
`docs/pdlc/plugins/<name>/`.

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
