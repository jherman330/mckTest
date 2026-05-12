# Getting Started

This guide walks you through setting up pdlc-agent-plugins from scratch.
By the end, you'll have plugins installed and available to your AI coding
agent.

## What This Repo Is

pdlc-agent-plugins is a collection of plugins that give AI coding agents
structured capabilities — skills, guardrails, hooks, and automation.
Plugins are installed into your harness config directory using the safest
strategy for each harness: Droid and Copilot use symlinks, while Cursor
uses file copies by default because Cursor symlink behavior is unreliable.
For Cursor copy installs, rerun `plugins-install.sh --reinstall --cursor`
to pick up source changes.

The repo also provides the management toolkit: scripts to install,
inspect, and manage plugins across **Factory Droid**, **Cursor**, and
**GitHub Copilot**.

## Prerequisites

- **Git** — for cloning and project-level install management
- **Python 3.10+** — used by the install and status scripts
- **Bash** — the scripts require Bash 3.x (macOS Bash 3.2.57 compatible)
- **A supported harness** — at least one of:
  - [Factory Droid](https://factory.ai/)
  - [Cursor](https://cursor.com/)
  - [GitHub Copilot CLI](https://github.com/github/copilot-cli)

## Step 1: Clone the Repo

```bash
git clone https://github.com/your-org/pdlc-agent-plugins.git
cd pdlc-agent-plugins
```

## Step 2: Bootstrap Built-In Skills

Run the setup script to symlink the built-in `pdlc-plugin-installer` skill
into your project-level config directories:

```bash
./setup.sh
```

This creates symlinks in `.cursor/skills/`, `.factory/skills/`, and
`.github/copilot/skills/` so the pdlc-plugin-installer skill is available
in all harnesses from this project directory.

## Step 3: See What's Available

Run the status script to see all available and installed plugins:

```bash
./plugins-status.sh
```

You'll see a report showing installed plugins (if any) grouped by
harness layer, followed by available plugins with descriptions.

Use `--verbose` to see which component types each plugin provides
(skills, agents, commands, hooks):

```bash
./plugins-status.sh --verbose
```

## Step 4: Install Your First Plugin

The simplest plugin to start with is `pdlc-quality-gates` — it has no
external dependencies and provides 13 execution-phase skills for testing,
review, and work order execution.

**Option A: Via the pdlc-plugin-installer skill (recommended)**

Open a conversation with your agent in this project directory and say:

```
install plugin pdlc-quality-gates
```

The agent reads the pdlc-plugin-installer skill, walks you through platform
and scope selection, and runs the install.

**Option B: Via the shell script directly**

```bash
# Install to Cursor (user-level)
./plugins-install.sh pdlc-quality-gates --cursor

# Install to Factory Droid (user-level, default)
./plugins-install.sh pdlc-quality-gates

# Install to Copilot (project-level, always)
./plugins-install.sh pdlc-quality-gates --copilot --project .
```

## Step 5: Verify Installation

Run the verifier for your target harness:

```bash
# For Cursor
./plugins-verify.sh --cursor

# For Factory Droid
./plugins-verify.sh

# For Copilot (project-level)
./plugins-verify.sh --copilot --project .
```

You should see skill directories like `pdlc-acceptance-gate/`, `pdlc-testing/`,
`pdlc-bdd/`, etc. Cursor entries are tracked in
`.plugin-manifest.json`; Droid and Copilot entries are symlinks pointing
back to the plugin source in this repo.

Run the status script again to confirm:

```bash
./plugins-status.sh --installed
```

For a project-level install outside this repository, pass the project path:

```bash
./plugins-status.sh --installed --project my-service
```

## Step 6: Try a Skill

Open a conversation with your agent and try one of the installed skills:

```
think then do: add input validation to the user registration endpoint
```

The agent will read the `pdlc-think-then-do` skill and follow its structured
reasoning protocol before making changes.

## Next Steps

- **Install `pdlc-agent-guardrails`** for universal agent safety patterns
  (commit governance, blast-radius gates, output self-check).

- **Install `pdlc-focus-model`** for shared think/do methodology and
  context recovery.

- **Browse plugin documentation** — each plugin has a README in
  `plugins/<name>/README.md` and detailed PDLC docs in
  `docs/pdlc/plugins/<name>/`.

## Useful Commands

```bash
# Full status report
./plugins-status.sh

# Machine-readable JSON output
./plugins-status.sh --json

# Preview what an install would do (no changes)
./plugins-install.sh pdlc-quality-gates --cursor --dry-run

# Uninstall a plugin
./plugins-install.sh pdlc-quality-gates --cursor --uninstall

# Install into a sibling project
./plugins-install.sh pdlc-quality-gates --cursor --project my-service

# Inspect a sibling project's install state
./plugins-status.sh --project my-service
```

## Troubleshooting

**"plugin not found"** — Run `./plugins-status.sh --available` to see
valid plugin names. Plugin names must match directory names under
`plugins/`.

**"exists and is not a symlink"** — A file already exists at the target
path. Use `--force` to overwrite during install, or remove the file manually.
Uninstall in Cursor copy mode requires manifest ownership before deleting
files; unknown files are skipped for safety.

**"user-level install exists"** — You can't install a plugin at both
user and project level for the same harness. Uninstall the user-level
copy first.

**WSL warnings** — On WSL, symlinks in Linux-native paths are invisible
to Windows apps, and symlinks on `/mnt/c/` may not work. Install to
whichever side your harness runs on.

**Update checks** — Quality-gates update hooks may check once per day
whether this repo is behind `origin/main`. Set `PDLC_UPDATE_CHECK=off` to
disable network update checks.

**Session context** — The Factory session-context hook injects git status,
branch, recent `.factory/memories.md` entries, and likely verify commands
at session start. Set `PDLC_SESSION_CONTEXT=off` to disable it, or
`PDLC_SESSION_CONTEXT_MEMORY=off` to keep memory entries out of injected
context.
