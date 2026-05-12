---
name: plugin-installer
description: |
  Install, uninstall, and list plugins from the PDLC agent plugins marketplace.
  Use when the user wants to install a plugin, add a plugin, remove a plugin,
  uninstall a plugin, list installed plugins, show plugins, or see available
  plugins. Wraps plugins-install.sh for local installation (file copy for
  Cursor, symlinks for Droid/Claude/Copilot).

  Also supports 3rd-party plugins from external repos via the 3rd-party index,
  and registering new 3rd-party plugin repos (planned).

  Also use when the user asks about what plugins are available, what they do,
  why they should use them, which plugin to start with, or wants to browse the
  plugin catalog. Triggers: "what plugins are available", "tell me about the
  plugins", "which plugin should I start with", "what do these plugins do",
  "plugin catalog", "why should I use", "recommend a plugin", "what's available",
  "explain the plugins", "plugin overview".
---

# PDLC Plugin Installer

You help install, uninstall, and list plugins. All operations delegate to
shell scripts — construct the right command from the user's intent and run it.

## Scope Boundaries

**In scope**: Install, uninstall, list, verify plugins from this repository
and from 3rd-party repos via `plugins/3rd-party/index.md`.

> **Not yet available.** 3rd-party plugin infrastructure is under development.

**Out of scope**:
- **Plugin creation**: redirect to the `plugin-builder` skill.
- **Marketplace/registry install**: "Not yet available — I can install locally."
- **Install from arbitrary URL**: Register in the 3rd-party index first via
  `plugins-3rd-party-add.sh`, then install.

  > **Not yet available.** 3rd-party plugin infrastructure is under development.

## Vocabulary Note

PDLC uses paired synonyms for the two primary documentation artifact
types: `requirements` ≡ `refinery` and `foundry` ≡ `blueprints`. If a
user references "blueprints" or "refinery items," they mean the same
thing as the on-disk `foundry/` and `requirements/` directories in this
repo. When `pdlc-foundation-starter` is in play, its
`software-factory/blueprints/<x>.md` files are also blueprints. See the
root `AGENTS.md` "Vocabulary" section for the full cross-tool map.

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
| `--claude` | Target Claude Code (`~/.claude/`) |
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
| `--3rd-party [NAME]` | Install/list 3rd-party plugins |
| `--update` | (with `--3rd-party`) Pull latest and re-install |

> **Not yet available.** 3rd-party plugin infrastructure is under development.

## Intent Inference

Map the user's words directly to flags. When both harness and scope are
clear, skip confirmation and execute.

| User says | Flags |
|-----------|-------|
| "install X" | `X` |
| "install X for cursor" | `X --cursor` |
| "install X for cursor with symlinks" | `X --cursor --symlink` |
| "install X for claude" | `X --claude` |
| "install X for claude project" | `X --claude --project .` |
| "install X for copilot" | `X --copilot --project .` |
| "install X for this project" | `X --project .` |
| "install X cursor project" | `X --cursor --project .` |
| "install everything" / "install all" | `--all` |
| "uninstall X" / "remove X" | `X --uninstall` |
| "update X" / "refresh X" | `X --reinstall` |
| "list plugins" / "show plugins" | use `plugins-status.sh` (see below) |
| "3rd-party" / external repo name | `--3rd-party NAME` |

> **Not yet available.** 3rd-party plugin infrastructure is under development.

Copilot is always project-level — add `--project .` automatically when
`--copilot` is inferred and no `--project` was specified.

## Common Commands

```bash
# Install (Droid user-level, the default)
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates

# Install for Cursor (file copy, the default)
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --cursor

# Install for Cursor with symlinks instead of copies
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --cursor --symlink

# Install for Claude Code (symlinks, like Droid)
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --claude

# Install for Claude Code into a specific project
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --claude --project /path/to/repo

# Install into a specific project
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --cursor --project /path/to/repo

# Install all plugins
${REPO_ROOT}/plugins-install.sh --all --cursor --with-deps

# Uninstall
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --uninstall

# Refresh install
${REPO_ROOT}/plugins-install.sh pdlc-quality-gates --reinstall --cursor

# List available and installed plugins
${REPO_ROOT}/plugins-status.sh --verbose
```

> **Not yet available.** 3rd-party plugin infrastructure is under development.

```bash
# 3rd-party: list, install, update
${REPO_ROOT}/plugins-install.sh --3rd-party
${REPO_ROOT}/plugins-install.sh --3rd-party gstack --cursor
${REPO_ROOT}/plugins-install.sh --3rd-party gstack --update

# Register a new 3rd-party plugin
${REPO_ROOT}/plugins-3rd-party-add.sh <repo-url>
```

```bash
# Verify install health
${REPO_ROOT}/plugins-verify.sh
${REPO_ROOT}/plugins-verify.sh --cursor --project .
```

## When to Confirm with the User

- **Before `--uninstall`**: always confirm unless the user explicitly said "uninstall"
- **Before `--force`**: warn that it overwrites existing files
- **Before `--all`**: mention it installs everything, confirm once
- **Project path ambiguity**: if "this project" could mean the pdlc-agent-plugins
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
After install (Claude): "Claude Code picks up changes automatically."
If hooks were installed: "Hook scripts take effect immediately — only
hooks.json config changes require a window reload (not a full restart)."
If agents were installed for Cursor at user level: "Note: Cursor may not
discover user-level agents. Use `--project` for agent discoverability."

After uninstall (Cursor/Copilot): "Reload the window to pick up the changes."
After uninstall (Droid): "Restart Droid to pick up the changes."
After uninstall (Claude): "Claude Code picks up changes automatically."

## Plugin Catalog (Conversational)

When the user asks what plugins are available, what they do, why they
should use them, which to start with, or wants a plugin overview:

1. Read `${REPO_ROOT}/docs/plugin-catalog.md`
2. Present a **conversational summary** tailored to what the user asked:
   - *"What's available?"* → Show the "At a Glance" table and offer to
     go deeper on any plugin.
   - *"Which should I start with?"* → Ask about their current maturity
     (do they have structured skills already? what stack are they building?), then recommend
     from the "Find Your Starting Point" section.
   - *"What does X do?"* / *"Why should I use X?"* → Present that
     plugin's profile: the problem it solves, what you're probably doing
     today, and when it kicks in. Keep it conversational, not a wall of
     markdown.
   - *"Tell me about all of them"* → Walk through profiles in lifecycle
     order (requirements → implementation → verification → cross-cutting),
     pausing to ask if the user wants more detail on any.
3. After explaining, offer to install if the user seems interested:
   "Want me to install it? I'll need to know your harness (Cursor,
   Droid, Claude, Copilot) and whether it's user-level or project-level."
4. Do **not** dump the entire catalog as raw markdown. Summarize and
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
| --all + --3rd-party | "cannot be combined" | Install 3rd-party separately |

When responding about `--3rd-party` or combined-install errors:

> **Not yet available.** 3rd-party plugin infrastructure is under development.
