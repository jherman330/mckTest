# pdlc-focus-model

Shared Focus Model methodology for right-sizing analysis and implementation
across plugins.

## What This Plugin Does

This plugin centralizes the Focus Model skill and references. It provides a reusable
think-vs-do methodology layer for any plugin that needs coherence pipelines,
context recovery, and effort right-sizing.

## What's Included

| Component | Purpose |
|-----------|---------|
| `skills/pdlc-focus-model/SKILL.md` | Focus Model workflow and activation rules |
| `skills/pdlc-think-then-do/SKILL.md` | Analysis-before-implementation enforcement |
| `references/focus-model-primer.md` | Conceptual quickstart and coherence primitives |
| `references/focus-model-templates.md` | Copy-paste templates for pipeline stages |

## Installation

Install via the plugin installer:

```bash
./plugins-install.sh pdlc-focus-model --cursor
```

## Relationship to Other Plugins

- `pdlc-quality-gates` recommends this plugin for think-vs-do methodology.
- `pdlc-think-then-do` now lives in this plugin (moved from `pdlc-quality-gates`).
