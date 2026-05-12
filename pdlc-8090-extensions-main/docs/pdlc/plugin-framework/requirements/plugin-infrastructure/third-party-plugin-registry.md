# Feature: 3rd-Party Plugin Registry

## Summary

Install, update, and manage plugins from external git repositories through a
Markdown-based registry index, extending the built-in plugin system to support
community and organization-specific plugins without forking the core repo.

## Implementation Status

The 3rd-party registry flow is implemented. `plugins-install.sh` supports
`--3rd-party` for cloning and installing external plugin repos, with
clone-path resolution, update (`--update`), uninstall, and listing.
The `plugins/3rd-party/index.md` Markdown-based registry index and
`plugins-3rd-party-add.sh` registration script are pending.

## Problem

The plugin system only supports plugins authored inside the `pdlc-agent-plugins`
repository. Teams and community members who want to share plugins must either
fork the repo or manually copy files. There is no mechanism to discover,
install, update, or uninstall plugins from external sources while using the
same install pipeline (symlink/file-copy, component mapping, hooks, manifests)
that built-in plugins use.

## Functional Requirements

### FR-1: Markdown-Based Plugin Index

A registry file at `plugins/3rd-party/index.md` shall serve as the plugin
catalog. Each plugin entry is a `## <name>` heading with metadata fields:

- `- **repo**: <git-url>` — the remote repository URL
- `- **clone-path**: <path>` — subdirectory within the repo to use as the
  plugin root (defaults to `/`)
- `- **description**: <text>` — human-readable description

The index is parsed by an inline Python regex parser (`parse_3p_index()`) that
extracts entries into a JSON array.

### FR-2: Clone-and-Install Flow

When `--3rd-party <name>` is specified:

1. Parse the index and look up the named plugin (case-insensitive)
2. Clone the external repo to `plugins/3rd-party/<name>/`
3. If `clone-path` is not `/`, resolve the subdirectory within the clone
4. Set `PLUGIN_DIR` to the resolved path, then fall through to the standard
   install pipeline — the cloned content is treated identically to a built-in
   plugin for skills, commands, droids, hooks, and all other component types

### FR-3: Update Flow

When `--3rd-party <name> --update` is specified:

1. Verify the clone directory exists
2. Run `git pull --ff-only` to fetch upstream changes
3. Re-install (fall through to standard pipeline)

If the pull fails, the system shall suggest deleting and re-cloning.

### FR-4: Uninstall Flow

When `--3rd-party <name> --uninstall` is specified:

1. Remove installed symlinks/copies via the standard uninstall pipeline
2. Leave the cloned repository on disk — manual deletion is required
3. Print a note informing the user the clone remains

### FR-5: Listing

When `--3rd-party` is specified with no plugin name:

1. Parse the index
2. Display a formatted table of all registered plugins with name (left-aligned,
   30 chars) and description (truncated to 80 chars)

### FR-6: Guard Rails

- `--all` and `--3rd-party` shall be mutually exclusive
- The `--all` scan shall skip the `3rd-party` directory when iterating plugins
- `--dry-run` shall be supported for all 3rd-party operations
- If the index file does not exist, the system shall print an error directing
  the user to the registration script

### FR-7: Integration with Standard Pipeline

After `run_3rd_party()` sets `PLUGIN_DIR`, all downstream install logic
(skills, commands, droids/agents, hooks, prerequisites, dependencies, manifests,
summary output) shall operate transparently on the cloned content. The display
name carries a `(3rd-party)` suffix for identification.

## Acceptance Criteria

- [ ] Markdown index parsed into JSON array of plugin entries
- [ ] External repo cloned to `plugins/3rd-party/<name>/`
- [ ] Clone-path subdirectory resolved correctly
- [ ] Standard install pipeline treats 3rd-party content identically to built-in
- [ ] `--update` pulls latest changes via `git pull --ff-only`
- [ ] `--uninstall` removes components but preserves cloned repo
- [ ] `--3rd-party` with no name lists all registered plugins
- [ ] `--all` and `--3rd-party` are mutually exclusive
- [ ] Missing index file produces actionable error message
- [ ] `--dry-run` previews 3rd-party operations without filesystem changes
