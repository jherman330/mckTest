# Setup Guide

This guide walks through everything needed to clone this repo, install
dependencies, bootstrap the built-in skills, and be ready to install any
plugin. It covers **macOS** and **WSL (Windows Subsystem for Linux)**.

> **Scope.** This guide covers environment setup only. For plugin-specific
> configuration (e.g. 8090 authentication), see the README inside each
> plugin under `plugins/<name>/`.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Clone the Repo](#2-clone-the-repo)
3. [Install Core Dependencies (Manual Reference)](#3-install-core-dependencies)
4. [Install Optional Dependencies (Manual Reference)](#4-install-optional-dependencies)
5. [Install a Harness](#5-install-a-harness)
6. [Run the Bootstrap Script](#6-run-the-bootstrap-script)
7. [Verify the Setup](#7-verify-the-setup)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Prerequisites

Before starting, make sure you have:

- A terminal (Terminal.app on Mac, or a WSL2 distro on Windows)
- Administrative / sudo privileges
- An internet connection

### macOS only

Install Xcode Command Line Tools if you haven't already:

```bash
xcode-select --install
```

Install [Homebrew](https://brew.sh) if you haven't already:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

After install, follow the on-screen instructions to add Homebrew to your
PATH (typically adding an `eval` line to `~/.zprofile`).

### WSL only

Make sure your WSL2 distro packages are up to date:

```bash
sudo apt update && sudo apt upgrade -y
```

---

## 2. Clone the Repo

```bash
git clone <repo-url> pdlc-8090-extensions
cd pdlc-8090-extensions
```

---

## 3. Install Core Dependencies

> **Shortcut:** You can skip sections 3 and 4 entirely and let `setup.sh`
> (section 6) handle all dependency installation interactively. These
> sections are provided as a manual reference if you prefer to install
> tools yourself or need to troubleshoot a specific dependency.

These are required for the repo's management scripts and for any plugin to
function. Install them in order.

### 3.1 Git

Git is required by the repo scripts and by plugins that do push/drift
detection.

**macOS:**

```bash
# Included with Xcode Command Line Tools. Verify:
git --version
```

**WSL:**

```bash
sudo apt install -y git
git --version
```

### 3.2 Python >= 3.12

Python 3.12 or later is required. You can install it directly or use
`pyenv` for version management.

**Option A — Direct install (recommended for simplicity)**

macOS:

```bash
brew install python@3.12
python3 --version   # should show 3.12.x or higher
```

WSL:

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3.12-dev
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.12 1
python3 --version
```

**Option B — pyenv (recommended for managing multiple versions)**

macOS:

```bash
brew install pyenv

# Add to your shell profile (~/.zshrc or ~/.bash_profile):
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc
source ~/.zshrc

pyenv install 3.12
pyenv global 3.12
python3 --version
```

WSL:

```bash
curl https://pyenv.run | bash

# Add to your shell profile (~/.bashrc):
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc
echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc
echo 'eval "$(pyenv init -)"' >> ~/.bashrc
source ~/.bashrc

# Install build dependencies first
sudo apt install -y build-essential libssl-dev zlib1g-dev \
  libbz2-dev libreadline-dev libsqlite3-dev libncursesw5-dev \
  xz-utils tk-dev libxml2-dev libxmlsec1-dev libffi-dev liblzma-dev

pyenv install 3.12
pyenv global 3.12
python3 --version
```

### 3.3 Node.js >= 18

Node.js 18+ is required by the `8090-extension-ui` plugin for Yjs
collaborative editor sync and by other plugins' hook scripts.

**Option A — Direct install (recommended for simplicity)**

macOS:

```bash
brew install node@22
node --version   # should show v22.x or higher
```

WSL:

```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt install -y nodejs
node --version
```

**Option B — nvm (recommended for managing multiple versions)**

macOS and WSL (same steps):

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
source ~/.bashrc  # or source ~/.zshrc on Mac

nvm install 22
nvm use 22
nvm alias default 22
node --version
```

### 3.4 `uv`

The Python package manager recommended for fast dependency resolution.

**macOS:**

```bash
brew install uv
```

**WSL:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# Follow the on-screen instructions to add uv to your PATH
```

### 3.5 `pass` and GnuPG

The `pass` Unix password manager (backed by GPG) is used by the
`8090-extension-ui` plugin for storing Cognito authentication tokens.

**macOS:**

```bash
brew install pass gnupg
```

**WSL:**

```bash
sudo apt install -y pass gnupg
```

After installing, initialize the password store:

```bash
# Generate a GPG key if you don't have one
gpg --gen-key

# List your keys to find the GPG ID
gpg --list-keys

# Initialize pass with your GPG key ID
pass init <your-gpg-id>
```

> **Note:** The `pass init` step and storing actual credentials is
> plugin-specific configuration. See
> `plugins/8090-extension-ui/README.md` for the full auth setup.

---

## 4. Install Optional Dependencies

These are only needed if you plan to use a specific 8090 integration level.
You can skip them now and install later when needed.

| Tool | Needed By |
|------|-----------|
| `pass` and `gpg` | `8090-extension-ui` Cognito token storage |
| `node` | `8090-extension-ui` collaborative editor sync |
| `uv` | Python dependency setup and generated clients |

---

## 5. Install a Harness

Plugins target CLI-based AI coding agents. Install at least one harness
before installing plugins:

| Harness | Install Link |
|---------|-------------|
| **Factory Droid** | [factory.ai](https://factory.ai/) |
| **Cursor CLI** | [cursor.com](https://cursor.com/) |
| **GitHub Copilot CLI** | [github.com/github/copilot-cli](https://github.com/github/copilot-cli) |

---

## 6. Run the Bootstrap Script

Once you have the repo cloned and (optionally) installed dependencies
manually using sections 3 and 4 above, run `setup.sh` to finish setup.

The script does two things:

1. **Checks and installs missing dependencies** — detects your OS and
   installs any core tools you haven't installed yet. For Python and Node
   it prompts you to choose between a direct install and a version manager
   (pyenv / nvm). Everything from sections 3 and 4 is covered, so you can
   skip the manual steps entirely and let the script handle it.
2. **Bootstraps built-in skills** — symlinks the built-in
   `pdlc-plugin-installer` skill into the project-level config directories for
   all three harnesses.

```bash
./setup.sh
```

If you already installed the dependencies manually and only want to
bootstrap the skills:

```bash
./setup.sh --skip-deps
```

### Flags

| Flag | Effect |
|------|--------|
| `--skip-deps` | Skip all dependency checks (only bootstrap skills) |
| `--help` | Show usage information |

### What it does

1. Detects macOS vs WSL
2. Checks for each core dependency (`git`, `python3`) and 8090 plugin-runtime
   tools (`node`, `uv`, `pass`, `gpg`)
3. Prompts to install anything missing (with platform-appropriate commands)
4. Symlinks `.agents/skills/*/SKILL.md` into `.cursor/skills/`,
   `.factory/skills/`, and `.github/copilot/skills/`
5. Adds symlinked directories to `.git/info/exclude`
6. Ensures plugin scripts are executable

After the script completes, you are ready to install plugins using the
`pdlc-plugin-installer` skill or `plugins-install.sh`.

---

## 7. Verify the Setup

Run the status script to confirm the environment is ready:

```bash
# Check which plugins are available
./plugins-status.sh

# Verify a specific plugin can be installed (dry run)
./plugins-install.sh 8090-extension-mcp --dry-run
```

---

## 8. Troubleshooting

### `python3` not found or wrong version

If `python3 --version` shows a version below 3.12, and you installed via
`pyenv`, make sure pyenv is initialized in your shell:

```bash
eval "$(pyenv init -)"
pyenv global 3.12
```

### `node` not found or wrong version

If you installed via `nvm`, make sure nvm is loaded:

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm use default
```

### `pass` store not initialized

```bash
gpg --list-keys              # find your GPG key ID
pass init <your-gpg-id>     # initialize the store
```

### Symlinks not visible on Windows (WSL)

When using WSL, symlinks created in the Linux filesystem are not visible
to Windows-native applications. If your harness runs on the Windows side,
set `FACTORY_HOME` or `CURSOR_HOME` to a `/mnt/c/...` path. Note that
symlinks on `/mnt/c/` may also have limitations — see the
`plugins-install.sh` WSL warnings for details.

### Plugin install blocked by missing dependencies

`plugins-install.sh` checks each plugin's `prereqs.json` before
installing. If a dependency is missing, it will tell you exactly what to
install and how. Run `./setup.sh` to install missing dependencies
automatically.
