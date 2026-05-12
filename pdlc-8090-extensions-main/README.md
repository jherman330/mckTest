# pdlc-8090-extensions

8090-focused plugins for AI coding agents.

This repository contains the 8090 Software Factory integration plugins,
their PDLC documentation, and the installer tooling needed to install them
into supported agent harnesses.

> **Note:** Do not run concurrent install/uninstall operations against the
> same harness config directory. The scripts do not use file locking, so
> parallel invocations may corrupt hook configs or `.git/info/exclude`.

---

## Integration Choices

The three integration plugins are mutually exclusive in a consuming project.
Pick the simplest integration level that covers the workflow.

| Plugin | Integration Level | Use When |
|--------|-------------------|----------|
| `8090-extension-mcp` | 8090 MCP server | You want low-setup work order execution through the 8090 MCP server. |
| `8090-software-factory-api` | Official external API described by OpenAPI | You want API-key authenticated sync against the documented external API surface. |
| `8090-extension-ui` | UI backend API | You need the deepest read/write integration, including UI-backed operations, Cognito auth, and editor sync behavior. |

`8090-pdlc-artifacts` is shared methodology support for authoring 8090
requirements, blueprints, work orders, templates, traceability docs, and shared
Work Order context assembly. It can be installed alongside one integration
plugin.

---

## Available Plugins

| Plugin | What it gives your agent |
|--------|--------------------------|
| `8090-pdlc-artifacts` | Requirements, blueprint, work order, methodology, template, traceability, and shared context assembly guidance. |
| `8090-extension-mcp` | Work order execution pipeline powered by the 8090 MCP server. |
| `8090-software-factory-api` | OpenAPI-described external API integration with API-key auth. Runtime code is scaffolded separately from the UI backend API plugin. |
| `8090-extension-ui` | Full UI backend API integration for Software Factory read/write workflows. |

---

## Getting Started

For per-tool install instructions on macOS and WSL, see [SETUP.md](SETUP.md).

```bash
./setup.sh
```

Install a plugin:

```bash
./plugins-install.sh 8090-pdlc-artifacts --cursor
./plugins-install.sh 8090-extension-mcp --cursor
./plugins-install.sh 8090-software-factory-api --cursor
./plugins-install.sh 8090-extension-ui --cursor
```

Show plugin status:

```bash
./plugins-status.sh
```

Verify an installation:

```bash
./plugins-verify.sh --cursor
```

---

## Supported Harnesses

| Harness | Config Dir | Agent Dir | User-Level Install | Project-Level Install |
|---------|------------|-----------|--------------------|-----------------------|
| Factory Droid | `~/.factory` | `droids/` | Yes | Yes |
| Cursor CLI | `~/.cursor` | `agents/` | Yes | Yes |
| GitHub Copilot CLI | `.github/copilot` | `agents/` | No | Yes |

Plugins are authored once using Droid conventions, then mapped automatically
to each harness during installation.

---

## Component Mapping

| Plugin Dir | Droid | Cursor | Copilot |
|------------|-------|--------|---------|
| `skills/` | `skills/` | `skills/` | `skills/` |
| `droids/` | `droids/` | `agents/` | `agents/` |
| `commands/` | `commands/` | `commands/` | *(not supported)* |
| `hooks/` | `hooks/` | `hooks/` | `.github/hooks/` |

---

## Scripts

### `setup.sh`

Check required dependencies and bootstrap the built-in skills by
symlinking them into the project-level config directories for all three
harnesses.

```bash
./setup.sh                 # check deps + bootstrap skills
./setup.sh --skip-deps     # skills only, no dep checks
```

### `plugins-status.sh`

Show installed and available plugins across all harness layers without
burning agent tokens.

```bash
./plugins-status.sh              # full report
./plugins-status.sh --installed  # installed only
./plugins-status.sh --available  # available (not installed) only
```

### `plugins-verify.sh`

Health-check all plugin symlinks and hook configs.

```bash
./plugins-verify.sh                        # verify Droid user-level
./plugins-verify.sh --cursor               # verify Cursor user-level
./plugins-verify.sh --cursor --project .   # verify Cursor project-level
```

### `plugins-install.sh`

Install or uninstall plugin components into a harness config directory.

```bash
# Droid (default — installs to ~/.factory/)
./plugins-install.sh 8090-pdlc-artifacts

# Cursor (installs to ~/.cursor/)
./plugins-install.sh 8090-pdlc-artifacts --cursor

# GitHub Copilot (project-level — installs to .github/copilot/)
./plugins-install.sh 8090-pdlc-artifacts --copilot

# Uninstall
./plugins-install.sh 8090-pdlc-artifacts --uninstall
```

<details>
<summary><strong>Full flag reference</strong></summary>

```bash
# Project-level install (any harness)
./plugins-install.sh 8090-software-factory-api --cursor --project /path/to/repo

# Dry run
./plugins-install.sh 8090-extension-mcp --copilot --dry-run

# Force overwrite existing non-symlink files
./plugins-install.sh 8090-extension-ui --cursor --force
```

#### Key Behaviors

- **Conflict detection** — Project-level installs are rejected if the same
  plugin is already installed at the user level for that harness. Uninstall
  the user-level copy first.
- **Git exclude management** — Project-level installs automatically add
  entries to `.git/info/exclude` (local-only, never committed) to keep
  symlinked content out of version control. Uninstalls clean up those entries.
- **WSL awareness** — On WSL, the installer warns when installing to
  Linux-native paths (invisible to Windows apps) or to `/mnt/c/` paths
  (where symlinks may not work for Windows-side tools).
- **Error recovery** — If an install is interrupted, the installer advises
  running `--uninstall` to clean up partial state.

#### After Installation

- **Cursor / Copilot** — Reload the window (`Cmd+Shift+P` →
  "Developer: Reload Window") to pick up changes. A full IDE restart is
  not required.
- **Factory Droid** — Restart Droid to pick up changes.
- **Hook scripts** — Take effect immediately on the next trigger. Only
  `hooks.json` config changes (adding/removing hook entries) require a
  window reload.

#### Copilot Notes

- Copilot is **project-level only**. There is no `~/.copilot/` directory.
  When you pass `--copilot` without `--project`, the installer defaults to
  the current working directory.
- **Commands** are not supported by Copilot and are skipped with an
  informational message.
- **Hooks** are supported via the per-harness layout (`hooks/copilot/`).
  Hook configs and scripts install to `.github/hooks/` (not
  `.github/copilot/`), as that is where Copilot discovers hook config files.
- Skills and agents land in `.github/copilot/skills/` and
  `.github/copilot/agents/`.

</details>

## 8090 Project Integration

This project is documented and managed through Software Factory 8090 at
https://factory.8090.ai/project/10647487-1e3c-48c9-bb40-e52672205321/common
