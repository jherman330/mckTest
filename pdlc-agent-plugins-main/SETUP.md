# Setup Guide

This guide covers the tools needed to clone this repo, bootstrap the built-in
skills, and install plugins. It covers macOS and WSL.

## 1. Prerequisites

Before starting, make sure you have a terminal, internet access, and a
supported harness installed or planned: Factory Droid, Cursor CLI, or GitHub
Copilot CLI.

## 2. Clone the Repo

```bash
git clone <repo-url> pdlc-agent-plugins
cd pdlc-agent-plugins
```

## 3. Core Dependencies

These tools are required by the repo scripts or commonly used by plugin hooks.

| Tool | Purpose |
|------|---------|
| Git | Source control and project-level install management |
| Python 3.12+ | Install/status scripts and repo utilities |
| GitHub CLI (`gh`) | Repository operations used by scripts and workflows |
| `jq` | JSON processing for hook scripts |
| `uv` | Fast Python dependency resolution for plugins with Python deps |

macOS quick install:

```bash
brew install git python@3.12 gh jq uv
```

WSL quick install:

```bash
sudo apt update
sudo apt install -y git jq
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install Python 3.12 through your distro packages, `pyenv`, or your team's
standard Python runtime manager.

## 4. Optional Dependencies

Some hooks and project templates use Node-based tools such as `prettier`.
Install them only when a plugin or project asks for them.

```bash
brew install node@22 prettier
# or per project:
npm install --save-dev prettier
```

## 5. Run the Bootstrap Script

```bash
./setup.sh
```

The script checks infrastructure dependencies and symlinks built-in skills
into `.cursor/skills/`, `.factory/skills/`, and `.github/copilot/skills/`.

To only bootstrap skills:

```bash
./setup.sh --skip-deps
```

## 6. Verify the Setup

```bash
./plugins-status.sh
./plugins-install.sh pdlc-agent-guardrails --dry-run
```

## Troubleshooting

**`python3` not found or too old**: Install Python 3.12+ and ensure it is on
`PATH`.

**Symlinks not visible on Windows**: When using WSL, install to the same side
of the filesystem that your harness uses. Symlinks in Linux-native paths are
not visible to Windows-native apps.

**Plugin install blocked by missing dependencies**: `plugins-install.sh`
checks each plugin's `prereqs.json` and reports exactly which tool is missing.
