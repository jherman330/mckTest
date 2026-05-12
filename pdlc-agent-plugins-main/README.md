# pdlc-agent-plugins

A curated, **opt-in** toolkit of plugins that give AI coding agents
structured PDLC behaviors. Pick the plugins that fit your project and
your role: nothing is required, nothing breaks, and everything is
additive.

> **Note:** Do not run concurrent install/uninstall operations against the
> same harness config directory. The scripts do not use file locking, so
> parallel invocations may corrupt hook configs or `.git/info/exclude`.

---

## Who Should Use This?

| If you are... | Start with | Why |
|---------------|------------|-----|
| **Any developer on a PDLC project** | `pdlc-agent-guardrails`, `pdlc-quality-gates`, `pdlc-focus-model` | Universal guardrails, execution gates, and shared think/do methodology. |
| **Building LLM-powered or data platform systems** | Add `pdlc-agent-quality` or `pdlc-data-quality` | Specialized quality skills for those technology domains. |
| **Authoring reusable skills** | Add `pdlc-skill-authoring` | A generic protocol for writing high-quality `SKILL.md` definitions. |
| **Setting up a new repo** | Project templates + quality plugins | Scaffolds PDLC-ready agent instructions, CI, hooks, and review conventions. |

---

## Available Plugins

### Core PDLC

| Plugin | What it gives your agent | Audience |
|--------|--------------------------|----------|
| **`pdlc-artifacts`** | Local-file brownfield slicing, reverse engineering, traceability, and skeptic review for existing codebases. | Teams documenting existing systems |
| **`pdlc-quality-gates`** | Execution-phase enforcement: hooks, testing discipline skills, and reviewer/worker role separation. | Everyone |
| **`pdlc-focus-model`** | Shared methodology for think/do separation, coherence pipeline orchestration, and context recovery. | Everyone |
| **`pdlc-skill-authoring`** | Generic protocol for authoring reusable `SKILL.md` files with trigger clarity and verification requirements. | Plugin authors |

### Quality Patterns

| Plugin | What it gives your agent | Audience |
|--------|--------------------------|----------|
| **`pdlc-agent-quality`** | Agent evaluation, prompt review, RAG quality assessment, and guardrail testing for teams building LLM-powered systems. | Teams building AI systems |
| **`pdlc-data-quality`** | Data quality review, contract validation, PII classification, and schema evolution for lakehouse and data platform projects. | Data platform teams |

### Agent Behavior

| Plugin | What it gives your agent | Audience |
|--------|--------------------------|----------|
| **`pdlc-agent-guardrails`** | Context-aware behavioral guardrails and universal governance rules. | Everyone |

> **Recommended adoption path:** Start with `pdlc-agent-guardrails`,
> `pdlc-focus-model`, and `pdlc-quality-gates`. Add `pdlc-artifacts`
> for local brownfield documentation. Layer in Quality Pattern plugins
> as you identify domain-specific gaps.

---

## Getting Started

For per-tool install instructions on macOS and WSL, see **[SETUP.md](SETUP.md)**.

```bash
./setup.sh                 # check deps + bootstrap skills
```

The script checks required tools, reports any missing ones with install
commands, and bootstraps the built-in skills. Pass `--skip-deps` to skip
dependency checks and only bootstrap skills.

To get the best results from this toolset, use a recent frontier model
(Opus 4.6+ or GPT 5.3+).

---

## Supported Harnesses

These plugins target CLI-based AI coding agents. Install the harness(es)
you plan to use before installing plugins.

| Harness | Config Dir | Agent Dir | User-Level Install | Project-Level Install | Hooks |
|---------|------------|-----------|--------------------|-----------------------|-------|
| [Factory Droid](https://factory.ai/) | `~/.factory` | `droids/` | YES | YES | YES |
| [Cursor CLI](https://cursor.com/cli)  | `~/.cursor` | `agents/` | YES | YES | YES |
| [GitHub Copilot CLI](https://github.com/github/copilot-cli) | `.github/copilot` | `agents/` | NO (project only) | YES | Project only (`.github/hooks/`) |
| Claude Code | `~/.claude` | `agents/` | YES | YES | NO |

Skills and references are shared where the harness supports the same layout.
Named agent definitions can be authored per harness under `agents/<harness>/`;
legacy `droids/` definitions remain the Factory Droid source and Cursor/Copilot
fallback.

---

## Scripts

### `setup.sh`

Check dependencies and bootstrap built-in skills by symlinking them into
project-level config directories for supported harnesses.

### `plugins-status.sh`

Show installed and available plugins across all harness layers.

### `plugins-verify.sh`

Health-check plugin symlinks, copied manifests, and hook configs.

### `plugins-install.sh`

Install or uninstall plugin components into a harness config directory.

```bash
# Droid (default, installs to ~/.factory/)
./plugins-install.sh pdlc-quality-gates

# Cursor (installs to ~/.cursor/)
./plugins-install.sh pdlc-quality-gates --cursor

# GitHub Copilot (project-level)
./plugins-install.sh pdlc-quality-gates --copilot --project .

# Claude Code (installs to ~/.claude/)
./plugins-install.sh pdlc-quality-gates --claude

# Uninstall
./plugins-install.sh pdlc-quality-gates --uninstall
```

### `template-install.sh`

Scaffold a new project with PDLC Focus Model configuration, agent
instructions, and harness-specific structure.

```bash
./template-install.sh --harness cursor /path/to/repo
```

---

## Authoring Plugins

Plugins live under `plugins/<plugin-name>/` and may contain any combination
of these component directories:

```
plugins/my-plugin/
├── README.md                # plugin description and documentation
├── skills/
│   └── my-skill/
│       └── SKILL.md         # skill definition
├── agents/                  # harness-specific named agents
│   ├── cursor/
│   │   └── my-agent.md
│   └── claude/
│       └── my-agent.md
├── droids/                  # Factory Droid definitions; legacy fallback
│   └── my-agent.md
├── commands/
│   └── my-command.md
└── hooks/
    ├── hooks.json           # legacy flat: merged into target config
    ├── my-hook.sh           # legacy flat: symlinked into hooks dir
    ├── factory/             # per-harness: Droid-specific hooks
    │   └── hooks/
    │       ├── settings.json
    │       └── my-hook.sh
    ├── cursor/              # per-harness: Cursor-specific hooks
    │   └── hooks/
    │       ├── hooks.json
    │       └── my-hook.sh
    └── copilot/             # per-harness: Copilot hooks (-> .github/hooks/)
        └── hooks/
            ├── hooks.json
            └── my-hook.sh
```

Hooks support two layouts. **Legacy flat**: a single `hooks/hooks.json` plus
script files at the top level, merged into the target's config. **Per-harness**:
separate subdirectories (`hooks/factory/`, `hooks/cursor/`,
`hooks/copilot/`) each containing harness-specific config and scripts. The
per-harness layout is required for Copilot hooks and recommended when
harnesses need different config formats or script implementations.

### Declaring Relationships to Other Plugins

Plugins may declare inter-plugin relationships in `prereqs.json`. The
installer reads two keys:

| Key | Meaning | Installer behavior |
|-----|---------|-------------------|
| `depends_on` | Hard dependency — the plugin will not function correctly without it (shared code, rules referenced from other skills, hooks that merge config). | Install is **blocked** until the listed plugins are installed. |
| `recommends` | Soft recommendation — a companion plugin that enhances the experience but is not required for correctness. | Install prints an **informational notice** listing the missing recommendations and continues. |

Use `depends_on` sparingly. If your plugin's runtime behavior does not
change when the sibling plugin is missing — for example, you only share
vocabulary or mention it in documentation — prefer `recommends` so users
can adopt your plugin without committing to the companion.

```json
{
  "depends_on": ["my-required-plugin"],
  "recommends": ["my-companion-plugin"],
  "dependencies": {}
}
```

The `--all` installer flag honors both relationship types when computing
install order, so recommended plugins install before their recommenders
during batch installs.

Use `plugin-scaffold.sh --help` to generate a new plugin skeleton.
