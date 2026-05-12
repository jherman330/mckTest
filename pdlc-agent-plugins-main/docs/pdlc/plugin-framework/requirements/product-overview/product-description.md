# Product Description

## What It Is

**pdlc-agent-plugins** is a plugin management toolkit for PDLC agentic harnesses.
It provides scripts and conventions for installing, inspecting, and managing
plugins across three supported coding-agent platforms: Droid, Cursor, and
GitHub Copilot.

Plugins are authored once using Droid conventions and automatically mapped to
each harness's directory structure at install time. The toolkit also ships
reusable PDLC plugins for execution quality, behavioral guardrails, Focus Model
methodology, and domain-specific quality reviews.

## Core Capabilities

**Plugin Lifecycle Management**
- `setup.sh` bootstraps the built-in skills (pdlc-plugin-installer,
  pdlc-template-installer) by symlinking from
  `.agents/skills/` into project-level config directories for Cursor,
  Droid, and Copilot.
- `plugins-install.sh` symlinks any plugin's components (skills, agents,
  commands, hooks) into the correct harness directory with automatic component
  mapping (`droids/` → `agents/`), conflict detection, and `.git/info/exclude`
  management for project-level installs. Supports `--dry-run` for previewing
  operations before execution, `--force` for overwriting non-symlink conflicts,
  and `--project <name>` for targeting sibling projects by bare name.
- `plugins-status.sh` provides a unified view of installed and available
  plugins across all harness layers (user-level and project-level) with JSON
  output for automation. Supports `--available`, `--installed`, `--verbose`,
  and `--json` flags for flexible querying.
- The `pdlc-plugin-installer` agent skill (`.agents/skills/pdlc-plugin-installer/`)
  wraps both shell scripts in guided, interactive flows. It uses intent
  inference to map natural-language requests directly to CLI flags, asks at
  most one clarifying question when inputs are ambiguous, and delegates
  validation to the install script. Error recovery is handled via a built-in
  error recovery table that maps exit codes and output patterns to actionable
  responses.

**Install-Time Intelligence**
- **Prerequisite checking**: Before installation, the skill reads the plugin's
  `README.md` for prerequisite sections (Prerequisites, Requirements, Setup,
  Getting Started) and surfaces them for user confirmation.
- **Python dependency detection**: After installation, the skill scans for
  `pyproject.toml` and `requirements.txt` in the plugin root and component
  subdirectories, then offers to install dependencies via `uv sync` (preferred)
  or `pip install` (fallback).
- **Sibling project resolution**: Project-level installs accept bare project
  names (e.g., `--project my-service`) that resolve to sibling directories
  relative to the repo root, with interactive listing of available siblings.

**Cross-Harness Compatibility**
- Automatic component mapping: plugins authored with `droids/` are installed as
  `agents/` in Cursor and Copilot.
- Harness capability awareness: hooks and commands are skipped for Copilot
  (unsupported) and hooks are restricted to project-level for Cursor, with
  informational messages.
- WSL detection and warnings for symlink compatibility.

## How Parts Fit Together

The toolkit operates at two levels:

1. **Shell scripts** (`setup.sh`, `plugins-install.sh`,
   `plugins-status.sh`) handle the mechanical work of discovering plugins under
   `plugins/`, mapping their components to harness conventions, and managing
   symlinks. These are harness-agnostic orchestrators that delegate
   harness-specific logic to a capability matrix embedded in the install script.

2. **Plugins** (under `plugins/`) contain the actual agent capabilities. Each
   plugin follows a standard structure (`README.md`, `skills/`,
   `droids/`, `commands/`, `hooks/`) and is consumed by the shell scripts.
   Plugins can provide skills, agents, rules, commands, hooks, references, and
   optional library code.

3. **Agent skills** (under `.agents/skills/`) provide guided, interactive
   interfaces that wrap the shell scripts for use inside coding agents. The
   built-in skills — `pdlc-plugin-installer` and `pdlc-template-installer` —
   use intent inference to map natural-language requests to CLI flags, ask at
   most one clarifying question, and rely on script-level validation and error
   recovery tables — transforming low-level shell operations into
   conversational agent capabilities.
