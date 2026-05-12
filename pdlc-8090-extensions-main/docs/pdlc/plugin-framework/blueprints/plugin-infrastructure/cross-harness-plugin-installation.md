# Blueprint: Cross-Harness Plugin Installation

## Overview

`plugins-install.sh` is a Bash script that installs plugin components
from `plugins/<name>/` into the correct harness config directory, performing
automatic component mapping, conflict detection, hook merging, and git
exclude management. Droid and Copilot use symlinks; Cursor defaults to
file copies (with a `--symlink` override) tracked by a
`.plugin-manifest.json` manifest. `setup.sh` bootstraps built-in skills
using the same idiom.

## Architecture

### Harness Capability Matrix

The script embeds a capability matrix that drives all harness-specific logic:

| Harness | Config Dir | Agent Dir | User Hooks | Project Hooks | Home Env Var | Install Method |
|---------|-----------|-----------|-----------|---------------|-------------|----------------|
| Droid | `.factory` | `droids` | YES | YES | `FACTORY_HOME` | Symlink |
| Cursor | `.cursor` | `agents` | YES | YES | `CURSOR_HOME` | File copy (default) or Symlink (`--symlink`) |
| Copilot | `.github/copilot` | `agents` | NO | Per-harness only | *(project-only)* | Symlink |

> Cursor user-level hooks are supported via path-rewriting during
> installation. *(Reconciled 2026-04-06 — aligned spec to implementation.)*

Target resolution follows a decision tree:

```mermaid
flowchart TD
    A[Parse flags] --> B{--copilot?}
    B -- yes --> C[TARGET = PROJECT_DIR/.github/copilot<br/>AGENT_DIR = agents]
    B -- no --> D{--cursor?}
    D -- yes --> E{--project?}
    E -- yes --> F[TARGET = PROJECT_DIR/.cursor]
    E -- no --> G[TARGET = CURSOR_HOME]
    D -- no --> L{--project?}
    L -- yes --> M[TARGET = PROJECT_DIR/.factory]
    L -- no --> N[TARGET = FACTORY_HOME]
```

### Install Strategy Selection

After target resolution, the script selects the install strategy:

```
USE_COPY = false
if CURSOR_MODE and not FORCE_SYMLINK:
    USE_COPY = true
    MANIFEST_FILE = TARGET_DIR/.plugin-manifest.json
```

The `--symlink` flag sets `FORCE_SYMLINK=true`, overriding the Cursor
default. For Droid and Copilot, `FORCE_SYMLINK` has no effect (they
always use symlinks).

### Dependency-Aware Batch Install and Prerequisites

The installer resolves plugin prerequisites from each plugin's
`prereqs.json` and uses that graph in two places:

1. **Single-plugin install validation** — reject install when declared
   dependencies are missing.
2. **`--all` mode** — perform dependency-ordered install via topological
   sort, with cycle detection and explicit failure on invalid dependency
   graphs.

### Reinstall, Stale Cleanup, and Machine-Readable Output

- **`--reinstall`** uninstalls then reinstalls in one operation, supporting
  safe refresh for both symlink and file-copy installs.
- **`cleanup_stale_entries()`** removes stale files from prior copy-based
  installs when plugin component contents change over time.
- **`--json`** emits a machine-readable summary suitable for automation and
  CI diagnostics.
- **`--with-deps`** scans for Python dependency manifests and installs them
  after plugin install.

### Component Installation Loop

For each component type (`skills`, `commands`, `droids`/`agents`, `hooks`),
the script:

1. Checks if the plugin has a source directory for that component type
2. Checks harness capability (skip commands for Copilot; apply hook support
   by harness rules)
3. Creates the target directory if needed
4. For Cursor user-level hooks, rewrites target paths from project-style
   (`.cursor/`) to user-level (`CURSOR_HOME`)
5. Iterates entries and calls `do_symlink()` for each

### Install Operation (`do_symlink`)

The core install function operates in two modes based on `USE_COPY`:

**Symlink mode** (Droid, Copilot, Cursor with `--symlink`):

| State | Behavior |
|-------|----------|
| Target is symlink pointing to same source | "Already linked", skip |
| Target is symlink pointing elsewhere | Warn, replace |
| Target is a regular file, `--force` | Warn, overwrite |
| Target is a regular file, no `--force` | Warn, skip |
| Target does not exist | Create symlink |

**File-copy mode** (Cursor default):

| State | Behavior |
|-------|----------|
| Target is a symlink | Replace with file copy (migration from legacy symlinks) |
| Target exists, manifest says same plugin owns it | "Already installed", skip |
| Target exists, `--force` | Warn, overwrite with copy |
| Target exists, no `--force` | Warn, skip |
| Target does not exist | Copy file/directory, record in manifest |

All operations respect `--dry-run` and `--uninstall`. Uninstall in
file-copy mode removes files/directories at expected paths (using
`rm -rf` for directories) and cleans the manifest.

### Plugin Manifest (`.plugin-manifest.json`)

In file-copy mode, a JSON manifest tracks installed components:

```json
{
  "version": 1,
  "plugins": {
    "<plugin-name>": {
      "source_dir": "/absolute/path/to/plugins/<plugin-name>",
      "components": [
        {"type": "skill", "name": "my-skill", "is_dir": true},
        {"type": "agent", "name": "agent.md", "is_dir": false}
      ]
    }
  }
}
```

The manifest is managed by `lib/plugin_manifest.py` and used by:

- **Uninstall** — clear the plugin's entries after removing files
- **Idempotency check** — determine if a component is already installed
  by the same plugin
- **Dependency check** — detect if a required plugin is installed
- **Conflict detection** — detect user-level installs before allowing
  project-level installs
- **Status scanner** (`lib/plugins_status.py`) — list copy-installed
  plugins alongside symlink-installed ones
- **Verify** (`plugins-verify.sh`) — validate that manifest entries
  correspond to existing files

### Hook Merging

Hooks use a different strategy than other components:

- Individual hook scripts (`*.sh`) are symlinked normally.
- `hooks.json` definitions are **merged** into the target's `hooks.json`
  via `lib/merge_hooks.py`. Each entry is tagged with `__plugin` for
  attribution and clean unmerge.
- Uninstall removes only entries tagged with the uninstalling plugin's name.

### Conflict Detection Guard

Before project-level install, the script checks for existing user-level
installs of the same plugin:

1. **Manifest check** — If a `.plugin-manifest.json` exists at the
   user-level directory and lists the plugin, a conflict is reported.
2. **Symlink check** — Scans the user-level directory, resolving all
   symlinks and checking if any point into the plugin's source directory.

If either check finds a conflict, installation is rejected with a
diagnostic listing conflicting components and the uninstall command.

### Git Exclude Management

For project-level installs:

1. `init_git_exclude()` resolves the repo root via `git rev-parse
   --show-toplevel` and computes the relative path from repo root to the
   target config directory.
2. `add_exclude_entry()` appends `<rel-config-dir>/<component>` to
   `.git/info/exclude` if not already present.
3. `remove_exclude_entry()` removes the entry on uninstall using
   `grep -vxF` into a temp file.

### Sibling Project Resolution

When `--project <name>` receives a bare name (not starting with `/`, `./`,
or `../`), it resolves to `$SCRIPT_DIR/../<name>`. If the directory doesn't
exist, the script lists available siblings from the parent directory.

### Bootstrap (`setup.sh`)

`setup.sh` iterates all built-in skills in `.agents/skills/` and three
target directories (`.cursor/skills`, `.factory/skills`,
`.github/copilot/skills`). For each combination, it creates a real
directory (replacing directory symlinks if found) and creates a relative
symlink to the canonical source in `.agents/skills/`.

## Error Handling

- `set -euo pipefail` for strict mode
- `cleanup_on_error` trap advises running `--uninstall` on partial failure
- Mutually exclusive harness flags are enforced
- Plugin name validation rejects non-alphanumeric characters
- Missing `python3` exits with a clear error
- Unsupported OS prompts for interactive confirmation

## Dependencies

- `bash` 3.2+; macOS system Bash 3.2.57 is supported
- `python3` (for `resolve_link()`, path resolution, hook merging, manifest management)
- `git` (for project-level `.git/info/exclude` management)
- `ln`, `rm`, `mkdir`, `grep`, `cp` (standard coreutils)
- `lib/plugin_manifest.py` (manifest CRUD for file-copy installs)
