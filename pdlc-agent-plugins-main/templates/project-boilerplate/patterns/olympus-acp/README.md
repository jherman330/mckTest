# Olympus ACP pattern

Overlay for AI-powered CI/CD workflows using the Olympus ACP platform
(`core-ai-runner` + GitHub Copilot CLI). Replaces standalone Factory Droid
CI workflows with Olympus ACP reusable workflows and direct `core-ai-runner`
action calls backed by Copilot CLI.

Skills and rules for this pattern are not sourced from a companion plugin —
the pattern provides workflow YAML files, prompt override files, and
documentation directly.

## Contents

| Component | Path | Source |
|-----------|------|--------|
| AI workflows | `workflows/` | Template (5 workflow YAMLs) |
| Prompt overrides | `agents/` | Template (8 prompt/readme files) |
| AGENTS.md overlay | `AGENTS.md` | Template (appended to harness AGENTS.md) |
| Setup guide | `docs/AI-WORKFLOWS.md` | Template |

## Workflows

| Workflow | Replaces | Trigger |
|----------|----------|---------|
| `ai-pr-review.yml` | `droid-review.yml` | PR opened/updated |
| `ai-semantic-release.yml` | *(new)* | Push to main/master |
| `ai-security-sweep.yml` | Droid security sweep in `security-scan.yml` | Weekly + manual |
| `ai-drift-detection.yml` | `drift-detection.yml` | PR + weekly |
| `ai-doc-freshness.yml` | `doc-freshness.yml` | Monthly + manual |

## Prerequisites

- Repository in the `ey-org` GitHub organization
- GitHub Copilot Business or Enterprise subscription
- `copilot` GitHub environment with required PATs (see `docs/AI-WORKFLOWS.md`)

## How to apply

**Via template installer:**

```bash
template-install.sh --pattern olympus-acp
```

**Manual setup:**

1. Copy workflow files to `.github/workflows/`.
2. Copy `agents/` to `.github/workflows/agents/`.
3. Merge `AGENTS.md` into your project's agent instructions.
4. Copy `docs/AI-WORKFLOWS.md` into your project docs.
5. Set up the `copilot` environment (see `AI-WORKFLOWS.md`).

See the [patterns index](../README.md) for an overview of all patterns.
