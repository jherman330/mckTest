# AI Semantic Release — Prompt Overrides

This directory can contain a `release.md` file to customize the behavior
of the Olympus ACP AI Semantic Release workflow.

## How It Works

The Olympus ACP `ai-semantic-release` reusable workflow looks for a prompt
file at `.github/workflows/agents/ai-semantic-release/release.md`. If found,
it overrides the central default.

## When to Customize

Most projects should use the central default, which follows Conventional
Commits to determine version bumps and generate changelogs.

Create a `release.md` override if you need:
- Custom changelog formatting
- Additional release notes sections (migration guide, breaking changes detail)
- Custom version bump logic beyond Conventional Commits

## Creating an Override

Create `release.md` in this directory following the Olympus ACP prompt
structure:

```
# Release Agent
## Objective
## Context
## Instructions
## Constraints
```

## Reference

See [docs/AI-WORKFLOWS.md](../../docs/AI-WORKFLOWS.md) for setup.
