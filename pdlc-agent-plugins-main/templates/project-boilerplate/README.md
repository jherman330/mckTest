# PDLC Agent Instructions Template

PDLC Focus Model project template for AI coding agents. Provides the
scaffold and boilerplate configuration that wires together plugins,
CI workflows, and harness settings across Factory Droid, Cursor, and
GitHub Copilot.

## Provenance

Ported from
[pdlc-project-template](https://github.com/20230011612_EYGS/pdlc-project-template)
(now deprecated). This is the canonical source going forward.

## Architecture

This template is a thin orchestrator. Skills, rules, droids, and hooks
are sourced from their canonical plugin directories at install time —
the template itself contains only scaffold and boilerplate files.

```
template-install.sh reads from:
  plugins/pdlc-quality-gates/     → skills, rules, droids, hooks
  plugins/pdlc-agent-quality/     → pattern skills + rules (--pattern agentic-ai)
  plugins/pdlc-data-quality/  → pattern skills + rules (--pattern data-platform)
  templates/project-boilerplate/  → scaffold, CI, settings, AGENTS templates
```

## Three-Tier Install Model

`template-install.sh` installs in three progressively deeper tiers:

1. **Project boilerplate** (default, no `--harness`) — root `AGENTS.md`,
   GitHub templates, CI workflows, docs, editorconfig, pre-commit.
2. **+ Harness config** (`--harness X`) — per-harness `AGENTS.md` in the
   harness config dir, settings (Factory only).
3. **+ Agent capabilities** (`--harness X --capabilities`) — skills, droids,
   hooks, rules from plugins into each harness dir.

### Two-Tier AGENTS.md

- **Root `AGENTS.md`** — project-level, harness-agnostic. Conventions,
  testing mandate, commands, phase gates, session handoff, commits.
  Always installed at the project root.
- **Per-harness `AGENTS.md`** (e.g. `.cursor/AGENTS.md`) — harness-scoped
  concerns only: installed skills, hook config, droid/agent definitions,
  rules reference. Installed when `--harness` is specified.

## What's Included

### Project-Level (always installed)

| File | Contents | Source |
|------|----------|--------|
| `AGENTS-root-template.md` | PDLC Focus Model root AGENTS.md with `{{PROJECT_NAME}}` placeholders | Template |
| `github/` | PR template, issue templates, dependabot, 7 CI workflows | Template |
| `docs/` | CI/CD guide | Template |
| `.editorconfig` | Editor configuration | Template |
| `.pre-commit-config.yaml` | Generic pre-commit baseline (whitespace, YAML/JSON, large files, gitleaks) | Template |
| `.gitignore-template` | Gitignore scaffold | Template |
| `patterns/` | 3 stack-specific overlays — project-level workflows, docs, AGENTS overlay | Template |

### Per-Harness (with `--harness`)

| File | Contents | Source |
|------|----------|--------|
| `AGENTS-harness-template.md` | Per-harness AGENTS.md with `{{PROJECT_NAME}}` and `{{HARNESS_LABEL}}` placeholders | Template |
| `settings/` | Project and personal settings, MCP configs, local override example | Template |

### Agent Capabilities (with `--harness` + `--capabilities`)

Sourced from plugins, not from this template tree:

| Component | Plugin Source |
|-----------|-------------|
| 14 execution-phase skills | `pdlc-quality-gates` |
| Rules (pdlc-conventions, pdlc-security, pdlc-testing, + more) | `pdlc-quality-gates` |
| 3 droids (pdlc-reviewer, pdlc-spec-reviewer, pdlc-worker) | `pdlc-quality-gates` |
| 3-5 hooks (pdlc-block-unsafe-git, pdlc-pre-commit-verify, pdlc-update-check, + Factory-only) | `pdlc-quality-gates` |
| 4 agentic-ai skills (pdlc-agent-eval, pdlc-prompt-review, pdlc-rag-quality, pdlc-guardrail-testing) | `pdlc-agent-quality` |
| 3 agentic-ai rules (pdlc-prompt-safety, pdlc-tool-authorization, pdlc-context-management) | `pdlc-agent-quality` |
| 3 data-platform skills (pdlc-data-quality-review, pdlc-data-contract-validation, pdlc-schema-evolution) | `pdlc-data-quality` |
| 3 data-platform rules (pdlc-data-contracts, pdlc-pii-classification, pdlc-retention-policy) | `pdlc-data-quality` |

## Usage

### Via Template Installer

```bash
# Project boilerplate only (no harness)
template-install.sh /path/to/project --name "My Project"

# Single harness
template-install.sh /path/to/project --harness cursor --name "My Project"

# Multiple harnesses with capabilities and patterns
template-install.sh /path/to/project \
  --harness factory --harness cursor --harness copilot \
  --capabilities \
  --pattern agentic-ai --pattern web-app \
  --name "My Project"

# Dry run
template-install.sh /path/to/project --harness cursor --capabilities --dry-run
```

### Manual Setup

1. Copy `AGENTS-root-template.md` to your project root as `AGENTS.md`
2. Replace `{{PROJECT_NAME}}` with your project name
3. Customize the `<!-- CUSTOMIZE -->` sections
4. Optionally copy `AGENTS-harness-template.md` into your harness config
   dir (e.g. `.cursor/AGENTS.md`) and replace `{{HARNESS_LABEL}}`
5. Install the `pdlc-quality-gates` plugin for skills, rules, and hooks

## Relationship to Plugins

- **`pdlc-quality-gates`** — canonical source for execution-phase skills,
  rules, droids, and hooks. The template installer copies from this plugin.
- **`pdlc-agent-quality`** — canonical source for agentic AI pattern skills
  and rules. Used when `--pattern agentic-ai` is specified.
- **`pdlc-data-quality`** — canonical source for data platform pattern
  skills and rules. Used when `--pattern data-platform` is specified.

## Pattern Overlays

Patterns add stack-specific configuration on top of the base template.
Project-level content (workflows, docs) installs regardless of harness.
Harness-level content (skills, rules, AGENTS.md fragments) requires
`--harness` and `--capabilities`.

| Pattern | Project: Workflows | Project: Docs | Harness: Skills | Harness: Rules |
|---------|-------------------|---------------|-----------------|----------------|
| `web-app` | 0 | 1 | 0 | 0 |
| `agentic-ai` | 3 | 1 | 4 | 3 |
| `data-platform` | 1 | 1 | 3 | 3 |

## Harness Compatibility

| Component | Factory Droid | Cursor | GitHub Copilot |
|-----------|--------------|--------|----------------|
| AGENTS.md (root) | `AGENTS.md` | `AGENTS.md` | `AGENTS.md` |
| AGENTS.md (harness) | `.factory/AGENTS.md` | `.cursor/AGENTS.md` | `.github/copilot/AGENTS.md` |
| Skills | `.factory/skills/` | `.cursor/skills/` | `.github/copilot/skills/` |
| Droids/Agents | `.factory/droids/` | `.cursor/agents/` | `.github/copilot/agents/` |
| Hooks | `.factory/hooks/` | `.cursor/hooks/` | `.github/hooks/` |
| Rules | `.factory/rules/` | `.cursor/rules/` | `.github/copilot/rules/` |
| Settings | `.factory/settings.json` | *(not applicable)* | *(not applicable)* |
