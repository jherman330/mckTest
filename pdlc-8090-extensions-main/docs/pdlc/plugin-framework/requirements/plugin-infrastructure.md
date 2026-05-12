# Plugin Infrastructure

## Overview

Plugin Infrastructure provides the foundational mechanisms for installing,
managing, and discovering plugins across multiple AI coding harnesses. The
plugin system supports three harnesses (Droid, Cursor, GitHub Copilot) with
automatic component mapping, install strategy selection (symlink vs. file
copy), and unified status reporting across user-level and project-level
installation layers.

Without this infrastructure, teams would need to manually copy files into
harness-specific directory structures, track which files belong to which
plugin, and audit installation state by inspecting symlinks and manifest
files across multiple directories. Plugin Infrastructure reduces this to
single-command operations with full prerequisite checking, dependency
detection, and error recovery.

## Terminology

- **Harness**: An AI coding assistant platform (Droid, Cursor, or GitHub
  Copilot) that consumes plugin components from its configuration directory.
- **Install Strategy**: The mechanism used to place plugin files — symlink
  (Droid, Copilot) or file copy (Cursor default). The strategy is selected
  automatically based on the target harness.
- **Plugin Manifest**: A `.plugin-manifest.json` file in the target directory
  that tracks which files were installed by which plugin, enabling correct
  uninstall, conflict detection, and status reporting for file-copy installs.
- **Component Mapping**: The automatic translation of plugin directory names
  to harness-specific conventions (e.g., `droids/` → `agents/` for Cursor
  and Copilot).
- **Installation Layer**: The scope of a plugin install — user-level
  (applies to all projects) or project-level (applies to a single project).

## Feature Composition

This feature area comprises three child features:

| Feature | Description |
|---------|-------------|
| [Agent-Driven Plugin Installer](plugin-infrastructure/agent-driven-plugin-installer.md) | Conversational skill that wraps shell scripts in guided install/uninstall/list flows with prerequisite surfacing and dependency detection |
| [Cross-Harness Plugin Installation](plugin-infrastructure/cross-harness-plugin-installation.md) | Core installer that maps plugin components to harness-specific directories with symlink and file-copy strategies |
| [Plugin Status & Discovery](plugin-infrastructure/plugin-status-discovery.md) | Unified status reporting across all harness layers with human-readable and machine-readable output formats |

## Requirements

---

### REQ-PINF-001: Consistent Install-Uninstall Lifecycle

**User Story:** As a developer, I want every plugin installation to be
fully reversible, so that I can add and remove plugins without leaving
orphaned files or broken configuration.

**Acceptance Criteria:**

- **AC-PINF-001.1:** When a plugin is installed via any strategy (symlink
  or file copy), all installed components shall be tracked so that uninstall
  can remove exactly the files that were added.
- **AC-PINF-001.2:** When a plugin is uninstalled, the system shall remove
  only the components belonging to that plugin, leaving components from other
  plugins intact.
- **AC-PINF-001.3:** When a plugin is reinstalled (uninstall + install), the
  system shall produce the same result as a fresh install into an empty
  target directory.
- **AC-PINF-001.4 [Planned]:** When uninstall encounters a component that
  has been modified since installation (file-copy mode), the system shall
  warn the user before removing it.

---

### REQ-PINF-002: Cross-Harness Portability

**User Story:** As a plugin author, I want to author plugin components once
and have them install correctly across all supported harnesses, so that I
do not maintain parallel directory structures per IDE.

**Acceptance Criteria:**

- **AC-PINF-002.1:** When a plugin contains a `droids/` directory, the
  installer shall map it to `agents/` for Cursor and Copilot installs.
- **AC-PINF-002.2:** When a plugin contains component types not supported
  by the target harness (e.g., commands for Copilot), the installer shall
  skip those components and report what was skipped.
- **AC-PINF-002.3:** When install completes, the status reporter shall
  confirm the plugin is active for the target harness and layer without
  the user inspecting the filesystem.

---

## Feature Behavior & Rules

**Strategy Selection Is Automatic.** The install strategy (symlink vs.
file copy) is determined by the target harness flag. Droid and Copilot
use symlinks. Cursor uses file copy unless `--symlink` is explicitly
passed. Users do not need to understand the difference — the installer
selects the correct strategy based on context.

**Manifest Tracks File-Copy Installs Only.** The `.plugin-manifest.json`
is written only for file-copy installs. Symlink installs do not need a
manifest because the symlink target identifies the source plugin. The
status reporter handles both cases transparently.

**Status Is the Ground Truth.** The status reporter (`plugins-status.sh`)
is the authoritative answer to "what is installed." It scans all layers
for all harnesses, resolves symlinks, reads manifests, and produces a
unified view. Agents should use status output rather than filesystem
inspection to determine plugin state.
