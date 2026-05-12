# Plugin Infrastructure — Feature Blueprint

## Feature Summary

Plugin Infrastructure provides the install, uninstall, status, and discovery lifecycle for plugins across multiple AI coding harnesses (Droid, Cursor, GitHub Copilot). This feature group delivers the mechanical layer that makes the plugin ecosystem work — from agent-driven conversational installation through cross-harness symlink management to multi-layer status reporting. It serves plugin authors and consumers who need reliable, conflict-free plugin management without manual file manipulation.

## Component Blueprint Composition

- **@Agent-Driven Plugin Installer** — A skill (`pdlc-plugin-installer/SKILL.md`) that wraps the installation and status shell scripts using intent inference to map natural-language requests to CLI flags, with ambiguity-only clarification, script-delegated prerequisite checking and dependency detection, error recovery (8 mapped conditions), and scope boundary enforcement.
- **@Cross-Harness Plugin Installation** — The `plugins-install.sh` script and `setup.sh` bootstrap that perform symlink-based plugin component installation, handling automatic harness-specific component mapping (`droids` → `agents` for Cursor/Copilot), conflict detection between user-level and project-level installs, hook JSON merging/unmerging via `lib/merge_hooks.py`, and `.git/info/exclude` management for project-level installs.
- **@Plugin Status Discovery** — The `plugins-status.sh` Bash/Python hybrid that scans 5 installation layers across 3 harnesses, resolves symlinks to identify installed plugins, detects merged hook attributions via `__plugin` fields, discovers available plugins from `plugins/*/README.md`, and outputs results in human-readable or structured JSON format.

## Cross-Cutting Concerns

**Install → status → discovery lifecycle.** The three children form a cohesive lifecycle. The installer skill invokes both the install script and the status script during its flows — status is called to present available/installed plugins before install, and again post-install for verification. Status discovery's JSON output feeds the installer skill's decision logic for prerequisite and dependency checking.

**Shared symlink strategy.** All three children operate on the same symlink model: plugin components are symlinked from `plugins/<name>/` into harness config directories. The installer creates symlinks, the status scanner resolves them back to source to identify which plugin owns each component, and the skill orchestrates both. The `do_symlink()` function handles 5 conflict states (same-source, different-source, regular file with/without force, new) that all children must understand.

**Harness capability matrix.** A shared understanding of harness capabilities governs all three children: Droid supports all component types at user and project level; Cursor supports skills, agents, commands, and hooks at project level only (no user-level hooks); Copilot supports skills and agents at project level only with hooks in `.github/hooks/`. The installer script embeds this matrix, the status scanner builds layers from it, and the skill presents harness-appropriate options to users.

**Hook merge/unmerge.** Hooks follow a different installation strategy than other components. Individual hook scripts are symlinked, but `hooks.json` configurations are merged into the target's existing `hooks.json` using `lib/merge_hooks.py`, with `__plugin` attribution tags for clean unmerge. The status scanner detects these merged entries by parsing non-symlink `hooks.json` files and extracting `__plugin` fields. This merge strategy spans all three children.

## System Contracts

### Key Contracts

- **Symlink integrity.** Installed components are always symlinks pointing into `plugins/<name>/`. Regular files in harness config directories are never silently overwritten without `--force`. The status scanner only recognizes symlinks resolving to the `plugins/` prefix as installed plugins.
- **Conflict-free installation.** The installer rejects project-level installs when the same plugin is already installed at user level for the same harness, preventing shadowing conflicts.
- **Hook attribution.** Every merged hook entry carries a `__plugin` tag. Uninstall removes only entries attributed to the uninstalling plugin, preserving hooks from other plugins.

### Integration Contracts

- **With PDLC Authoring and Engineering Standards.** Plugin Infrastructure installs the skills, rules, hooks, and droids that compose the PDLC Authoring and Engineering Standards feature groups. Those groups define what gets installed; this group defines how.
- **With harness config directories.** Each harness has a defined config directory (`.factory/`, `.cursor/`, `.github/copilot/`) and hooks directory. The installer writes symlinks into these directories; the status scanner reads from them. Git exclude entries are managed for project-level installs to prevent committing symlinks.

## Architecture Decision Records

### ADR-001: Skill-Wrapped Scripts Over Direct Script Invocation

**Context:** Users could invoke `plugins-install.sh` and `plugins-status.sh` directly, or interact through an agent skill that wraps the scripts in a guided conversational flow.

**Decision:** The `pdlc-plugin-installer` skill is the canonical interface. Direct script invocation is discouraged by the project's `AGENTS.md`. The skill adds prerequisite checking, dependency detection, structured user prompts, error recovery, and post-install guidance that raw scripts cannot provide.

**Consequences:** Installation becomes a guided, error-resilient conversation rather than a raw shell command. Trade-off: the skill requires a hosting agent that supports intent inference from natural-language requests, which limits it to supported harnesses.

### ADR-002: Symlinks Over File Copies for Plugin Installation

**Context:** Plugin components could be installed by copying files into harness config directories or by creating symlinks back to the plugin source.

**Decision:** Use symlinks for all component types except hook JSON configurations (which are merged). Symlinks ensure that plugin updates in the source directory are immediately reflected in all installations without reinstallation.

**Consequences:** Single source of truth for plugin content. The status scanner can identify plugin ownership by resolving symlinks. Trade-off: symlinks require the plugin source repository to remain accessible at the resolved path, and some tools may not follow symlinks correctly.

**Note:** This decision is superseded by ADR-006 (Dual Install Strategy). Cursor defaults to file copies; see `artifacts/foundation/adr-006-dual-install-strategy.md`.
