# Current State

## Shipped Capabilities

The repository ships the following implemented capabilities:

### Plugin Lifecycle Management

- **`setup.sh`** bootstraps the built-in skills (pdlc-plugin-installer,
  pdlc-template-installer) by symlinking from
  `.agents/skills/` into project-level config directories for Cursor,
  Droid, and Copilot.
- **`plugins-install.sh`** symlinks plugin components (skills,
  agents, commands, hooks) into harness config directories with automatic
  component mapping (`droids/` -> `agents/`), conflict detection,
  `.git/info/exclude` management, dry-run mode, and force overwrite.
  Supports user-level and project-level installs across three harnesses.
  Also supports 3rd-party plugins from external repos via `--3rd-party`.
- **`plugins-status.sh`** provides a unified view of installed and
  available plugins across all 5 installation layers with `--json`,
  `--verbose`, `--installed`, and `--available` flags.
- **`pdlc-plugin-installer` agent skill** wraps both shell scripts in guided,
  interactive flows with intent inference (mapping natural-language requests
  to CLI flags), ambiguity-only clarification, script-delegated prerequisite
  checking, Python dependency detection, and error recovery.

### Template Scaffolding

- **`template-install.sh`** scaffolds new projects with PDLC Focus Model
  configuration. Supports harness mapping (Droid, Cursor, Copilot),
  pattern overlays (web-app, agentic-ai, data-platform), brownfield
  merge, stack detection, dry-run, and force modes.
- **`pdlc-template-installer` agent skill** wraps the shell script with
  guided interactive flows.

### Additional Plugins

- **`pdlc-focus-model`** — Shared think/do and coherence methodology now
  separated from artifact authoring concerns.
- **`pdlc-agent-guardrails`** — Context-aware behavioral guardrails with
  8 reference documents, relevance-based lazy loading, and 5 feature
  pairs (action-intent governance, artifact quality, git discipline,
  session continuity, context-aware loading).
- **`pdlc-quality-gates`** — Execution-phase quality gates with
  14 skills, hook enforcement, 4 execution rules, and 3 droids for
  controlled implementation workflows.
- **`pdlc-skill-authoring`** — Generic skill-authoring protocol for
  creating high-quality `SKILL.md` definitions with structured sections,
  trigger phrases, and validation criteria.

## Known Gaps & Limitations

- **Hook merge implemented**: `lib/merge_hooks.py` implements the
  merge-with-attribution strategy documented in ADR-005. It supports both
  Cursor (`hooks.json`) and Droid (`settings.json`) formats, tagging
  entries with `__plugin` metadata for clean unmerge.
- **3rd-party plugin infrastructure partially built**: `plugins-install.sh`
  supports `--3rd-party` for cloning and installing external plugin repos,
  but the `plugins/3rd-party/index.md` index file and `plugins-3rd-party-add.sh`
  registration script are not yet present. The install script's `--3rd-party`
  flag works for manual repo paths but automated discovery is pending.
- **Plugin installer skill supports all three harnesses**: The skill's
  structured platform options offer Droid, Cursor, and GitHub Copilot.
  Copilot is flagged as project-level only.

## Constraints Inherited

- **Symlink-based installation**: All harnesses expect filesystem presence
  rather than registry-based resolution. Symlinks are the only zero-copy
  mechanism that works across macOS, Linux, and WSL.
- **Harness directory conventions are fixed**: Paths like `~/.cursor/skills/`
  are defined by each IDE and cannot be changed.
