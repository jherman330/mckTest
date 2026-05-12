# Blueprint: Agent-Driven Plugin Installer Skill

## Overview

The pdlc-plugin-installer skill (`SKILL.md`) provides a concise reference for
coding agents to manage plugin lifecycle through conversation. It maps
natural-language intent to `plugins-install.sh` CLI flags, letting agents
construct the right command directly rather than following a multi-step
wizard protocol.

## Architecture

### Skill Structure

The skill is a YAML-frontmatter markdown document containing:

1. **Metadata** — Name, description, trigger phrases
2. **Defaults** — Droid user-level as the default target
3. **Flag reference** — Complete mapping of CLI flags to purpose
4. **Intent inference rules** — User phrases mapped to flag combinations
5. **Common commands** — Copy-pasteable invocation examples
6. **Confirmation rules** — When to ask before acting (uninstall, force, all)
7. **Error recovery table** — Output patterns mapped to corrective actions
8. **Scope boundaries** — Out-of-scope redirects

### Intent-Inference Model

Instead of choreographing multi-step wizard flows with explicit user
prompts at each stage, the skill teaches the agent to infer harness,
scope, and action from the user's natural language:

```mermaid
flowchart LR
    A[User request] --> B{Parse intent}
    B --> C[Map to CLI flags]
    C --> D{Ambiguous?}
    D -->|No| E[Execute directly]
    D -->|Yes| F[Ask one clarifying question]
    F --> E
    E --> G[Report result + guidance]
```

This replaces the previous 6-step wizard pattern (plugin selection →
prerequisite check → intent detection → target selection → dry run →
execution) with a single inference step.

### Script Delegation

The skill trusts the underlying scripts to handle:

- **Prerequisite validation** — `plugins-install.sh` checks `prereqs.json`
  and blocks on unmet dependencies with actionable error messages
- **Dependency ordering** — `--all` mode uses topological sort on
  `prereqs.json` `depends_on` fields
- **Conflict detection** — Project-level installs are rejected when the
  same plugin exists at user level
- **Hook merge/unmerge** — `lib/merge_hooks.py` handles per-harness
  config format differences

The agent does not duplicate these checks. If the script fails, the agent
reads the error output and uses the error recovery table to respond.

### Verification

Install health checking has been extracted to a dedicated script:
`plugins-verify.sh`. It validates symlinks for Droid/Copilot and
manifest-tracked file copies for Cursor. This reduces the flag surface
of the main install script and provides a focused diagnostic tool.

### Error Recovery

The skill maps error conditions to corrective responses:

```mermaid
flowchart LR
    A[Script output] --> B{Pattern match}
    B -->|"not found"| C[Show available, re-ask]
    B -->|"already installed at user level"| D[Offer to uninstall user-level first]
    B -->|"exists and is not a symlink"| E[Offer --force or --reinstall]
    B -->|"unmet dependencies"| F[Point to ./setup.sh]
    B -->|"depends on plugins"| G[Show install command or suggest --all]
    B -->|"--copilot requires --project"| H[Add --project .]
```

### Scope Boundaries

Out-of-scope requests are redirected:

| Request | Redirect |
|---------|----------|
| Marketplace install | "Not yet available — I can install locally" |
| Plugin creation | → plugin-builder skill |
| Install from arbitrary URL | Register via `plugins-3rd-party-add.sh` first |

## Design Decisions

- **Intent inference over wizard**: Reduces interaction rounds from 4-6
  to 0-1 for the common case. The agent only asks when genuinely ambiguous.
- **No subagent dispatch**: Running a shell command does not need a
  subagent. Direct execution keeps context in the main conversation.
- **Script-level prerequisite checks**: The SKILL.md no longer pre-reads
  `prereqs.json` — the install script already validates and blocks with
  clear error messages, eliminating duplicate checking.
- **Verify as separate script**: Keeps `plugins-install.sh` focused on
  install/uninstall operations. Health-checking is a distinct concern.

## Design Decisions (Addendum)

- **File copy for Cursor**: Cursor does not reliably follow symlinks.
  The installer defaults to file copies for `--cursor` installs, tracked
  by a `.plugin-manifest.json` manifest. The `--symlink` flag overrides
  this default for users who want symlink behavior.
- **`--symlink` as opt-in**: The toggle is an escape hatch, not a
  feature gate. Most users never need it. Agents should not suggest it
  unless the user specifically asks for symlink-based Cursor installs.

## Dependencies

- `plugins-install.sh`, `plugins-status.sh`, `plugins-verify.sh` at repo root
- `lib/merge_hooks.py` for hook config merge/unmerge
- `lib/plugin_manifest.py` for file-copy manifest management
