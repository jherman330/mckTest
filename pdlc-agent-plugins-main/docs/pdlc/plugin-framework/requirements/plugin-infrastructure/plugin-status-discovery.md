# Feature: Plugin Status & Discovery

## Summary

Provide a unified view of installed and available plugins across all harness
layers (user-level and project-level for Droid, Cursor, and Copilot)
via `plugins-status.sh`, supporting both human-readable and machine-readable
output formats.

## Problem

Without a status tool, teams cannot answer "which plugins are active for
this project in this harness?" without manually inspecting symlinks across
multiple directories. Agents waste tokens scanning filesystem state that a
dedicated tool could report instantly.

## Personas

- **Agent Operator** — Needs to see which plugins are installed before
  starting work
- **Platform Administrator** — Audits installed state across all layers

## Functional Requirements

### FR-1: Multi-Layer Scanning

The status script shall scan all installation layers:

| Layer | Harness | Path |
|-------|---------|------|
| User-level | Droid | `~/.factory/` |
| User-level | Cursor | `~/.cursor/` |
| Project-level | Droid | `.factory/` (cwd) |
| Project-level | Cursor | `.cursor/` (cwd) |
| Project-level | Copilot | `.github/copilot/` (cwd); additionally scans `.github/hooks/` for Copilot hook detection |

### FR-2: Symlink Resolution

For each layer, the script shall iterate all entries in component
directories (`skills/`, `agents/`/`droids/`, `commands/`, `hooks/`),
resolve symlinks to their absolute targets, and match against the repo's
`plugins/` directory to identify which plugin each component belongs to.
For copy-installed plugins (Cursor default), the scanner also reads
`.plugin-manifest.json` in the target directory to identify installed
plugins and their source mappings.

### FR-3: Merged Hook Detection

If a `hooks.json` exists in the hooks directory and is not a symlink, the
script shall parse it and extract `__plugin` metadata to identify which
plugins contributed hook entries.

### FR-4: Available Plugin Discovery

The script shall enumerate all non-hidden directories under `plugins/`.
If a `README.md` exists, the first non-heading, non-empty paragraph is
extracted as the description; otherwise a default description ("No
description available") is used. Available plugins are those not found
in any installed layer.

### FR-5: Component Type Detection

When `--verbose` or `--json` is specified, the script shall detect which
component types each plugin provides by checking for:

- `skills/*/` directories
- `commands/*.md` files
- `droids/*.md` files
- `hooks/` directory (presence indicates hook support)

### FR-6: Output Modes

| Flag | Behavior |
|------|----------|
| *(default)* | Show both installed (by layer) and not-installed |
| `--installed` | Show only installed plugins |
| `--available` | Show only not-installed plugins |
| `--json` | Machine-readable JSON output |
| `--verbose` | Include component types per plugin |

### FR-7: JSON Output Structure

The JSON output shall contain:

- `installed`: Object keyed by layer label, each value a dict of
  `{plugin_name: [component_descriptions]}`
- `not_installed`: Array of `{name, description, components}`
- `all_available`: Array of `{name, description, components}`

## Non-Functional Requirements

- **Scan latency**: < 3 seconds for up to 50 installed plugins.
- **Dependencies**: `python3` and `bash` on PATH.
- **Zero side effects**: The script is read-only; it never modifies the
  filesystem.

## Acceptance Criteria

- [ ] All 5 installation layers are scanned
- [ ] Symlinks pointing outside `plugins/` are ignored
- [ ] Merged hook entries are attributed to their source plugin
- [ ] `--json` output is valid JSON parseable by downstream tools
- [ ] `--verbose` shows component types (skills, commands, droids, hooks)
- [ ] Not-installed list excludes hidden directories (includes dirs without `README.md`)
