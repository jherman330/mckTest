---
name: template-installer
description: |
  Scaffold or augment a project with PDLC Focus Model configuration.
  Use when the user wants to init a project, bootstrap PDLC, scaffold
  project template, setup agent instructions, or run pdlc init.
  Wraps template-install.sh for file-based installation with harness
  mapping, pattern overlays, and brownfield merge support.
---

# PDLC Template Installer

You help scaffold new projects or augment existing projects with PDLC
Focus Model configuration. All installation is file-based (copy, not
symlink) via `template-install.sh`.

## Three-Tier Install Model

1. **Project boilerplate** (default, no `--harness`) — root AGENTS.md,
   GitHub templates, CI workflows, docs, editorconfig, pre-commit.
2. **+ Harness config** (`--harness X`) — per-harness AGENTS.md, settings,
   harness directory structure.
3. **+ Agent capabilities** (`--harness X --capabilities`) — skills, droids,
   hooks, rules from plugins.

## Scope Boundaries

**In scope**: Scaffold new projects, augment existing projects with PDLC
configuration, apply pattern overlays.

**Out of scope**:
- **Plugin install/uninstall**: "That's handled by the `pdlc-plugin-installer`
  skill. Would you like me to invoke it?"

## Vocabulary Note

PDLC uses paired synonyms for the two primary documentation artifact
types: `requirements` ≡ `refinery` and `foundry` ≡ `blueprints`. If a
user references "blueprints" or "refinery items," they mean the same
thing as the on-disk `foundry/` and `requirements/` directories. When a
project also uses `pdlc-foundation-starter`, its
`software-factory/blueprints/<x>.md` files are also blueprints. See the
target project's root `AGENTS.md` "Vocabulary" section for the full
cross-tool map.

---

## Shared Routines

### Repo Root Resolution

```
REPO_ROOT = Execute: git rev-parse --show-toplevel
SCRIPT    = ${REPO_ROOT}/template-install.sh
```

### Available Patterns

| Pattern | Adds |
|---------|------|
| `web-app` | Web application AGENTS.md sections, architecture doc |
| `agentic-ai` | Agent safety rules, prompt review skills, guardrail workflows |
| `data-platform` | Data contract rules, quality skills, schema evolution workflows |
| `olympus-acp` | AI-powered CI/CD workflows (Olympus ACP), prompt overrides, setup guide |

---

## Install Flow

Trigger: "init project", "bootstrap project", "scaffold PDLC",
"setup project template", "pdlc init", "setup agent instructions",
"create project from template"

### Step 1 — Target + Name

Use `AskUser` with 2 questions:

```
1. [question] What is the target project directory?
[topic] Target
[option] Current directory
[option] Let me specify a path

2. [question] What is the project name? (Used in AGENTS.md header)
[topic] Name
[option] Use directory name
[option] Let me specify
```

If the user specifies a custom path, validate it exists before proceeding.

### Step 2 — Harness Selection

Use `AskUser`:

```
1. [question] Which agent harnesses should be configured? (optional — without a harness you get project boilerplate only)
[topic] Harness
[option] None — project boilerplate only (default)
[option] Factory Droid (.factory/)
[option] Cursor (.cursor/)
[option] GitHub Copilot (.github/copilot/)
[option] Multiple (let me list them)
```

If "Multiple", ask the user to list harness names separated by commas
(e.g. `factory, cursor`). Valid values: `factory`, `cursor`, `copilot`.

If "None" is selected, skip the capabilities question in Step 3 — there
is no harness to install capabilities into.

### Step 3 — Capabilities & Pattern Selection

Use `AskUser`:

```
1. [question] Would you like to apply a stack-specific pattern overlay?
[topic] Patterns
[option] None (base template only)
[option] agentic-ai — agent safety rules, prompt review, guardrail CI
[option] data-platform — data contracts, quality gates, schema evolution
[option] web-app — web application architecture sections
[option] olympus-acp — AI-powered CI/CD via Olympus ACP (Copilot CLI)
[option] Multiple (let me list them)
```

If "Multiple", ask the user to list pattern names separated by commas.

**Only ask if at least one harness was selected:**

```
2. [question] Include agent capabilities (skills, agents, hooks, rules)?
[topic] Capabilities
[option] No — harness config only (AGENTS.md, settings) (default)
[option] Yes — also install skills, agents, hooks, and rules from plugins
```

### Step 4 — Stack & Mode Detection (via subagent)

Dispatch a **worker subagent** to detect the project state:

```
Goal: Detect project state at the target directory.
Context: Target directory is ${TARGET_DIR}.
Steps:
  1. Check for existing harness config dirs (.factory/, .cursor/, .github/copilot/)
  2. Check for stack markers (package.json, pyproject.toml, go.mod, etc.)
  3. Return: mode (greenfield/brownfield), detected stack, existing harness dirs
Expected output: Mode, stack, and existing config dirs.
```

Present the detection results:
- "This is a **greenfield** project (no existing harness config). A full
  scaffold will be created."
- "This is a **brownfield** project with existing `.cursor/` config. New
  content will be added without overwriting existing files."

### Step 5 — Dry Run

Always offer a dry run first:

```
1. [question] Preview what will be installed before proceeding?
[topic] Preview
[option] Yes, show me first (recommended)
[option] No, proceed directly
```

If dry run accepted:
1. Construct command: `${SCRIPT} ${TARGET_DIR} [--harness H ...] --name "${NAME}" [--capabilities] [--pattern ...] --dry-run`
2. Execute and show output
3. Ask: "Proceed with the actual install?" via AskUser: "Yes, install" / "No, cancel"

### Step 6 — Execution

Construct and execute the command:

```
${SCRIPT} ${TARGET_DIR} [--harness H ...] --name "${NAME}" [--capabilities] [--pattern ...]
```

Flag mapping:
| User choice | Flag |
|-------------|------|
| Factory Droid | `--harness factory` |
| Cursor | `--harness cursor` |
| Copilot | `--harness copilot` |
| Multiple harnesses | `--harness factory --harness cursor` (repeat) |
| Custom name | `--name "NAME"` |
| Include capabilities | `--capabilities` |
| Pattern | `--pattern NAME` (repeat for each) |

### Step 7 — Post-Install Guidance

After successful install:

1. **Customization reminder**:
   "Review and customize `AGENTS.md` at the project root — look for
   `<!-- CUSTOMIZE -->` markers. Update the test framework references
   in the Testing section."

2. **Harness-specific notes** (only if harnesses were installed):
   - Factory: "Review `.factory/settings.json` hook paths. The hooks reference
     `$FACTORY_PROJECT_DIR` which is set by Factory Droid automatically."
   - Cursor: "The `hooks.json` is configured for Cursor's hook format.
     Hook scripts are under `.cursor/hooks/`."
   - Copilot: "Rules and settings are not supported by Copilot. Hooks are
     under `.github/hooks/`."

3. **Plugin recommendation**:
   "For the full PDLC Focus Model experience, install the
   `pdlc-quality-gates` plugin which adds the 13 execution-phase skills
   and quality gate hooks."

---

## Component Reference

### Project-Level (always installed)

| Component | Count |
|-----------|-------|
| AGENTS.md (project root) | 1 |
| GitHub templates (PR, issues, dependabot) | 4 |
| CI workflows | 7 |
| Docs (CICD.md) | 1 |
| .editorconfig | 1 |
| .pre-commit-config.yaml | 1 |

### Per-Harness (with `--harness`)

| Component | Factory | Cursor | Copilot | Count |
|-----------|---------|--------|---------|-------|
| AGENTS.md (harness) | Yes | Yes | Yes | 1 |
| Settings (mcp.json) | Yes | No | No | 0-1 |

### With `--capabilities` (adds agent harness capabilities)

| Component | Factory | Cursor | Copilot | Count |
|-----------|---------|--------|---------|-------|
| Skills (14) | Yes | Yes | Yes | 14 |
| Droids/Agents (3) | Yes | Yes | Yes | 3 |
| Hook scripts | 5 | 3* | 3* | 3-5 |
| Hook config | settings.json | hooks.json | hooks.json | 1 |
| Rules (7) | Yes | Yes | Yes | 7 |

*Cursor/Copilot skip `pdlc-format-on-save.py` and `pdlc-session-context.py` (Factory-specific hooks).

### Pattern Overlays

Project-level content installs regardless of harness. Harness-level content
requires `--harness` and `--capabilities`.

| Pattern | Project: Workflows | Project: Docs | Harness: Skills | Harness: Rules |
|---------|-------------------|---------------|-----------------|----------------|
| agentic-ai | 3 | 1 | 4 | 3 |
| data-platform | 1 | 1 | 3 | 3 |
| web-app | 0 | 1 | 0 | 0 |
| olympus-acp | 5 | 1 | 0 | 0 |

---

## Error Recovery

| Error | Detection | Response |
|-------|-----------|----------|
| Target dir not found | Exit 1, "does not exist" | Ask for correct path |
| Self-install | Exit 1, "Cannot install templates into" | Explain: pick a different target directory |
| Unknown pattern | Exit 1, "Unknown pattern" | Show available patterns |
| Unknown harness | Exit 1, "must be factory, cursor, or copilot" | Show valid options |
| --capabilities without --harness | Exit 1, "requires at least one --harness" | Explain: capabilities need a harness target |
| Partial install (brownfield) | Summary shows skipped > 0 | Normal — explain that existing files were preserved. Offer `--force` if user wants to overwrite. |
