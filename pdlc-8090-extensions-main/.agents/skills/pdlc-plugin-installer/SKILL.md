---
name: plugin-installer
description: |
  Install, uninstall, and list plugins from the 8090 extensions plugin catalog.
  Use when the user wants to install a plugin, add a plugin, remove a plugin,
  uninstall a plugin, list installed plugins, show plugins, or see available
  plugins. Wraps plugins-install.sh for local installation (file copy for
  Cursor, symlinks for Droid/Copilot).

  Also use when the user asks about what plugins are available, what they do,
  why they should use them, which plugin to start with, or wants to browse the
  plugin catalog. Triggers: "what plugins are available", "tell me about the
  plugins", "which plugin should I start with", "what do these plugins do",
  "plugin catalog", "why should I use", "recommend a plugin", "what's available",
  "explain the plugins", "plugin overview".
---

# 8090 Plugin Installer

You help install, uninstall, and list plugins. All operations delegate to
shell scripts — construct the right command from the user's intent and run it.

## Scope Boundaries

**In scope**: Install, uninstall, list, and verify 8090 plugins from this repository.

**Out of scope**:
- **Plugin creation**: not owned by this repo.
- **Marketplace/registry install**: "Not yet available — I can install locally."
- **Install from arbitrary URL**: not supported by this repo.

---

## Repo Root

Resolve once at the start of any flow:

```
REPO_ROOT = Execute: git rev-parse --show-toplevel
```

## Defaults

- **Harness**: Droid (Factory) — `~/.factory/`
- **Scope**: User-level
- **Dry run**: No (offer only when user seems uncertain or asks to preview)

Only ask the user for harness/scope when their request is ambiguous.

## Flag Reference

| Flag | Purpose |
|------|---------|
| `--cursor` | Target Cursor (`~/.cursor/`) |
| `--copilot` | Target GitHub Copilot (project-level only) |
| `--project DIR` | Project-level install (absolute path, relative path, or bare sibling name) |
| `--uninstall` | Remove installed components for the plugin |
| `--reinstall` | Uninstall then reinstall (refresh to current state) |
| `--dry-run` | Preview without changes |
| `--force` | Overwrite existing files at target paths |
| `--symlink` | Force symlink mode for Cursor (overrides default file-copy) |
| `--all` | Install every available plugin (dependency-order aware) |
| `--with-deps` | Auto-install Python dependencies after install |
| `--json` | Machine-readable JSON output |

## Intent Inference

Map the user's words directly to flags. When both harness and scope are
clear, skip confirmation and execute.

| User says | Flags |
|-----------|-------|
| "install X" | `X` |
| "install X for cursor" | `X --cursor` |
| "install X for cursor with symlinks" | `X --cursor --symlink` |
| "install X for copilot" | `X --copilot --project .` |
| "install X for this project" | `X --project .` |
| "install X cursor project" | `X --cursor --project .` |
| "install everything" / "install all" | `--all` |
| "uninstall X" / "remove X" | `X --uninstall` |
| "update X" / "refresh X" | `X --reinstall` |
| "list plugins" / "show plugins" | use `plugins-status.sh` (see below) |

Copilot is always project-level — add `--project .` automatically when
`--copilot` is inferred and no `--project` was specified.

## Common Commands

```bash
# Install (Droid user-level, the default)
${REPO_ROOT}/plugins-install.sh 8090-pdlc-artifacts

# Install for Cursor (file copy, the default)
${REPO_ROOT}/plugins-install.sh 8090-extension-mcp --cursor

# Install for Cursor with symlinks instead of copies
${REPO_ROOT}/plugins-install.sh 8090-software-factory-api --cursor --symlink

# Install into a specific project
${REPO_ROOT}/plugins-install.sh 8090-extension-ui --cursor --project /path/to/repo

# Install all plugins
${REPO_ROOT}/plugins-install.sh --all --cursor --with-deps

# Uninstall
${REPO_ROOT}/plugins-install.sh 8090-extension-mcp --uninstall

# Refresh install
${REPO_ROOT}/plugins-install.sh 8090-extension-ui --reinstall --cursor

# List available and installed plugins
${REPO_ROOT}/plugins-status.sh --verbose
```

# Verify install health
${REPO_ROOT}/plugins-verify.sh
${REPO_ROOT}/plugins-verify.sh --cursor --project .
```

## When to Confirm with the User

- **Before `--uninstall`**: always confirm unless the user explicitly said "uninstall"
- **Before `--force`**: warn that it overwrites existing files
- **Before `--all`**: mention it installs everything, confirm once
- **Project path ambiguity**: if "this project" could mean the pdlc-8090-extensions
  repo itself or a target project, ask which one

## Cursor Agent Limitation

Cursor only discovers agents from project-level `.cursor/agents/` (not
user-level `~/.cursor/agents/`). When installing plugins with subagents
for Cursor, always use `--project`. Symlinked agents are not discoverable
via `/`; the install script defaults to file copies for Cursor, which is
the correct behavior. The `model:` field in agent YAML frontmatter is
ignored by Cursor — it always uses the active session model.

## Post-Action Guidance

After install (Cursor/Copilot): "Reload the window (Cmd+Shift+P →
'Developer: Reload Window') to pick up the new components."
After install (Droid): "Restart Droid to pick up the new components."
If hooks were installed: "Hook scripts take effect immediately — only
hooks.json config changes require a window reload (not a full restart)."
If agents were installed for Cursor at user level: "Note: Cursor may not
discover user-level agents. Use `--project` for agent discoverability."

After uninstall (Cursor/Copilot): "Reload the window to pick up the changes."
After uninstall (Droid): "Restart Droid to pick up the changes."

## Plugin Catalog (Conversational)

When the user asks what plugins are available, what they do, why they
should use them, which to start with, or wants a plugin overview:

1. Present the 8090 catalog from `${REPO_ROOT}/README.md`.
2. Explain that `8090-extension-mcp`, `8090-software-factory-api`, and
   `8090-extension-ui` are mutually exclusive integration levels.
3. Recommend the simplest integration level that covers the user's workflow.
4. After explaining, offer to install if the user seems interested:
   "Want me to install it? I'll need to know your harness (Cursor,
   Droid, Copilot) and whether it's user-level or project-level."
5. Do **not** dump the entire catalog as raw markdown. Summarize and
   adapt to the conversation.

---

## Error Recovery

| Error | Detection | Response |
|-------|-----------|----------|
| Plugin not found | "not found" in output | Show available plugins, ask to choose |
| User-level blocks project install | "already installed at user level" | Offer to uninstall user-level first |
| Non-symlink conflicts | "is not a symlink, skipping" | Offer `--force` re-run |
| Missing deps | "unmet dependencies" | Show which tools to install, point to `./setup.sh` |
| Missing plugin dependency | "depends on plugins" | Show install command for the dependency, or suggest `--all` |
| Copilot without project | "--copilot requires --project" | Add `--project .` |
