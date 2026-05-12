# Feature: Cross-Harness Plugin Installation

## Summary

Install, uninstall, and manage plugin components across three supported AI
coding harnesses (Droid, Cursor, GitHub Copilot) from a single
canonical plugin source with automatic component mapping. Droid and Copilot
use symlink-based installation; Cursor defaults to file-copy installation
(with a `--symlink` override) because Cursor does not reliably follow
symlinks in all cases.

## Problem

Plugin authors must maintain parallel directory structures per harness because
each IDE uses different conventions: Droid expects `droids/` while Cursor
and Copilot expect `agents/`. Harnesses also differ in which component
types they support (Copilot has no hooks or commands). Additionally,
Cursor does not reliably resolve symlinks,
requiring file-copy semantics for that harness. Without a unified installer,
teams duplicate effort or create bespoke scripts per project.

## Personas

- **Plugin Author** — Authors once, distributes across harnesses
- **Agent Operator** — Installs plugins without remembering flag combinations
- **Platform Administrator** — Manages cross-project installs and audits state

## Functional Requirements

### FR-1: Installation Strategy

The installer (`plugins-install.sh`) shall support two installation
strategies:

- **Symlink** (Droid, Copilot): Create symlinks from plugin source
  directories (`plugins/<name>/`) into the target harness config directory.
  No files are copied; all references resolve back to the canonical source.
- **File copy** (Cursor default): Copy plugin files and directories into
  the target harness config directory. A `.plugin-manifest.json` manifest
  in the target directory tracks which files were installed by which plugin,
  enabling correct uninstall, verification, and status detection.

The strategy is chosen automatically based on the harness. Cursor defaults
to file copy because Cursor does not reliably follow symlinks. The
`--symlink` flag overrides this default, forcing symlink mode for Cursor.

### FR-2: Automatic Component Mapping

Plugin components authored using Droid conventions shall be automatically
mapped to each harness's expected directory structure:

| Plugin Dir   | Droid      | Cursor     | Copilot    |
|-------------|-----------|-----------|-----------|
| `skills/`   | `skills/` | `skills/` | `skills/` |
| `droids/`   | `droids/` | `agents/` | `agents/` |
| `commands/` | `commands/` | `commands/` | *(skipped)* |
| `hooks/`    | `hooks/`  | `hooks/`  | Per-harness layout only (`.github/hooks/`) |

### FR-3: Harness Target Selection

The installer shall support three mutually exclusive harness targets via flags:

| Flag | Target Directory | Agent Dir |
|------|-----------------|-----------|
| *(default)* | `~/.factory/` | `droids/` |
| `--cursor` | `~/.cursor/` | `agents/` |
| `--copilot` | `.github/copilot/` | `agents/` |

### FR-4: User-Level and Project-Level Scoping

- **User-level** (default): Symlinks into `~/<config-dir>/`.
- **Project-level** (`--project`): Symlinks into `<project>/<config-dir>/`.
  Copilot is always project-level (no user-level directory exists).
- The `--project` flag shall accept:
  - No argument (defaults to current working directory)
  - An absolute or relative path
  - A bare project name resolving to a sibling directory of the repo root

### FR-5: Conflict Detection

- Project-level installs shall be rejected if the same plugin is already
  installed at user level for the same harness. The error message shall list
  conflicting components and show the uninstall command.
- Non-symlink files at target paths shall be skipped with a warning unless
  `--force` is provided.

### FR-6: Idempotent Operation

Running the installer multiple times for the same plugin and target shall
produce identical results. In symlink mode, existing symlinks pointing to
the correct source shall emit "Already linked" and count as skipped. In
file-copy mode, components already registered in the manifest for the same
plugin shall emit "Already installed" and count as skipped.

### FR-7: Dry Run Preview

The `--dry-run` flag shall show all operations (symlink creation, directory
creation, hook merging, git exclude entries) without modifying the filesystem.

### FR-8: Uninstall

The `--uninstall` flag shall remove installed components:

- **Symlink mode**: Only symlinks are removed; non-symlink files are never
  deleted.
- **File-copy mode**: Files and directories at expected target paths are
  removed. The plugin's entries are cleared from the
  `.plugin-manifest.json` manifest. If the manifest becomes empty, the
  manifest file itself is deleted.

In both modes, hook entries are unmerged from `hooks.json` and git exclude
entries are cleaned up.

### FR-9: Hook Merging

Plugins with `hooks/hooks.json` (legacy flat layout) shall have their hook
definitions merged into the target's `hooks.json` (not symlinked). Merged
entries are tagged with `__plugin` metadata for attribution and clean
unmerge. Hook scripts are symlinked individually. Cursor hooks are
restricted to project-level installs. Legacy flat hooks are skipped for
Copilot; however, plugins using the per-harness layout (`hooks/copilot/`)
can install hooks to `.github/hooks/` via direct symlink.

### FR-10: Git Exclude Management

Project-level installs shall add entries to `.git/info/exclude` (local-only,
never committed) for all symlinked components. Uninstalls shall remove the
corresponding entries.

### FR-11: WSL Detection

On WSL, the installer shall emit warnings about symlink visibility across
the Linux/Windows boundary before installation proceeds.

### FR-12: Plugin Name Validation

Plugin names shall be validated against the pattern `[a-zA-Z0-9._-]+`.
Invalid names are rejected with an error.

### FR-13: Bootstrap Script

`setup.sh` shall bootstrap all built-in skills in `.agents/skills/`
(pdlc-plugin-installer, pdlc-template-installer) by
symlinking into the project-level config directories for all three
harnesses, using relative symlinks and idempotent create-or-update
semantics.

### FR-14: Install Strategy Toggle

The `--symlink` flag shall override the default file-copy behavior for
`--cursor` installs, forcing symlink-based installation instead. The flag
is ignored for Droid and Copilot (which always use symlinks). When
`--symlink` is active for Cursor, no `.plugin-manifest.json` manifest is
written, and all operations behave identically to Droid symlink-mode
installs. The toggle defaults to OFF (i.e., file copy is ON for Cursor).

### FR-15: Machine-Readable Output

The `--json` flag shall emit a structured JSON summary of install/uninstall
operations including plugin name, harness, scope, components installed,
components skipped, and errors.

### FR-16: Python Dependency Auto-Install

The `--with-deps` flag shall detect `pyproject.toml` or `requirements.txt`
in the plugin root and component subdirectories and install Python
dependencies via `uv sync` (preferred) or `pip install` (fallback).

### FR-17: Reinstall

The `--reinstall` flag shall perform a full uninstall-then-install cycle,
removing all existing components (copies or symlinks) for the target plugin
before re-installing from source. This correctly transitions between
symlink and copy modes.

### FR-18: Stale Cleanup

During installation, the installer shall detect and remove stale components
from prior installs that are no longer present in the current plugin source
(e.g., renamed or deleted skills, droids, or commands).

### FR-19: Prerequisite Validation

Before installation, the installer shall read the plugin's `prereqs.json`
(if present) and block installation when unmet requirements are detected,
listing the specific missing prerequisites and how to resolve them.

### FR-20: Inter-Plugin Dependency Validation

Before installation, the installer shall read the plugin's `depends_on`
array (in `prereqs.json` or plugin metadata) and verify that all
dependency plugins are already installed for the target harness, blocking
installation with an actionable error if dependencies are missing.

### FR-21: Dependency-Ordered Batch Install

The `--all` flag shall use topological sort to determine installation order
based on inter-plugin `depends_on` declarations. Circular dependencies
shall be detected and reported as errors before any installation begins.

### FR-22: Upstream Update Check

`plugins-update-check.sh` shall check the local repository against
`origin/main` to determine whether upstream plugin updates are available.

- **`--quiet`**: Exit with code 0 (up to date) or 1 (updates available)
  without printing human-readable output. Suitable for scripting.
- **`--pull`**: Automatically pull updates using fast-forward-only merge
  after confirming with the user (or unconditionally in `--quiet` mode).
- **Interactive prompt**: When run without `--quiet` or `--pull`, the
  script shall display the update summary and prompt the user to pull.
- **Branch switching**: If the current branch is not `main`, the script
  shall stash uncommitted changes, switch to `main`, pull, switch back,
  and pop the stash.

### FR-23: Hook Enforcement Mode Management

`pdlc-hook-mode.sh` shall query and set the hook enforcement mode used
by PDLC safety hooks across all harnesses.

- **Modes**: `strict` (block on violation), `advisory` (warn but allow,
  default), `permissive` (no enforcement).
- **Commands**: `get` (print current mode), `set <mode>` (persist mode),
  `reset` (restore to `advisory`).
- **Configuration layers**: Project-level (`.pdlc/config.json`) and
  user-level (`~/.pdlc/config.json`). Project-level takes precedence.
- **Environment override**: The `PDLC_HOOK_MODE` environment variable,
  when set, overrides all file-based configuration.

### FR-24: Install Health Verification

`plugins-verify.sh` shall validate that installed plugin components match
their expected state and report health status.

- **Manifest-tracked copies** (Cursor): Verify that every entry in
  `.plugin-manifest.json` has a corresponding file at the expected path
  with matching content.
- **Symlinks** (Droid/Copilot): Verify that every expected symlink exists
  and points to the correct source path in the plugin directory.
- **Hook config validation**: Verify that `hooks.json` is valid JSON and
  that all `__plugin`-tagged entries reference installed plugins.
- **Report format**: Print per-component status (OK / WARN / ERROR) and
  a summary with counts of each status level.

### FR-25: Plugin Scaffolding

`plugin-scaffold.sh` shall generate a new plugin directory structure
under `plugins/<name>/` from a standard template.

- **Default structure**: `README.md`, `sync-manifest.json`, `skills/`,
  `droids/`, `lib/`, `lib/tests/`.
- **`--with-hooks`**: Add per-harness hook layout (`hooks/factory/`,
  `hooks/cursor/`, `hooks/copilot/`) with skeleton `hooks.json` files.
- **`--with-rules`**: Add `rules/` directory with a skeleton rule file.
- **`--with-commands`**: Add `commands/` directory with a skeleton
  command file.

## Non-Functional Requirements

- **Install latency**: < 5 seconds for local symlink-based installs.
- **Platform support**: macOS (Darwin) and Linux. Other OSes prompt for
  confirmation. WSL is detected and warned.
- **Dependencies**: `python3` and `bash` must be on PATH.

## Acceptance Criteria

- [ ] A plugin authored with `droids/` installs as `agents/` in Cursor and Copilot
- [ ] Copilot installs skip commands and hooks with informational messages
- [ ] Cursor user-level installs support hooks via path-rewriting
- [ ] Project-level install is blocked when user-level install exists for same plugin
- [ ] `--dry-run` shows all operations without filesystem changes
- [ ] `--uninstall` removes symlinks (symlink mode) or copied files (copy mode) and hook merge entries
- [ ] Running install twice produces "Already linked" (symlink) or "Already installed" (copy) messages, not errors
- [ ] `--project my-service` resolves to sibling directory
- [ ] `.git/info/exclude` entries are added on install and removed on uninstall
- [ ] Cursor installs default to file copy with `.plugin-manifest.json` tracking
- [ ] `--symlink` flag forces symlink mode for Cursor installs
- [ ] `--symlink` flag is ignored for Droid and Copilot (no warning, no error)
- [ ] `--reinstall` correctly transitions between symlink and copy modes
