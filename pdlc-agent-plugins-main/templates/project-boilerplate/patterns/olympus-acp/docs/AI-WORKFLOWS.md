# AI Workflows Setup Guide

This project uses AI-powered CI/CD workflows via the Olympus ACP platform.
All AI workflows use GitHub Copilot CLI as the provider — no Factory Droid
dependency.

## Architecture

All AI workflows run as GitHub Actions jobs. Two workflows use Olympus ACP
reusable workflows (PR Review, Semantic Release). Three use the
`core-ai-runner` composite action directly (Security Sweep, Drift Detection,
Doc Freshness).

```
Your Repository                    ey-org/.github@v1
.github/workflows/                 ┌──────────────────────────┐
├── ai-pr-review.yml ────uses────► │ ai-pr-review.yml         │
├── ai-semantic-release.yml ─────► │ ai-semantic-release.yml  │
│                                  │ actions/core-ai-runner/  │
├── ai-security-sweep.yml ──uses──►│                          │
├── ai-drift-detection.yml ─uses──►│ Provider: Copilot CLI    │
└── ai-doc-freshness.yml ───uses──►│                          │
                                   └──────────────────────────┘
```

## Prerequisites

- Repository in the `ey-org` GitHub organization
- GitHub Copilot Business or Enterprise subscription
- Admin access to the repository

## Setup

### Step 1: Create the `copilot` Environment

1. Go to **Settings > Environments > New environment**
2. Name it `copilot` and click **Configure environment**

### Step 2: Create the Org-Scoped PAT

1. Go to [github.com/settings/personal-access-tokens/new](https://github.com/settings/personal-access-tokens/new)
2. Configure:
   - **Token name:** `copilot-ai-toolchain`
   - **Resource owner:** `ey-org`
   - **Repository access:** All repositories

3. Set **Repository permissions:**

| Permission | Access |
|---|---|
| Actions | Read-only |
| Code scanning alerts | Read-only |
| Commit statuses | Read-only |
| Contents | Read-only |
| Custom properties | Read-only |
| Dependabot alerts | Read-only |
| Environments | Read-only |
| Issues | Read and write |
| Metadata | Read-only |
| Pull requests | Read and write |
| Secret scanning alerts | Read-only |

4. Click **Generate token** and copy it

> **Your tokens act as you.** Store only in environment secrets, rotate
> regularly, scope to minimum access.

### Step 3: Create the Copilot CLI PAT

1. Go to [github.com/settings/personal-access-tokens/new](https://github.com/settings/personal-access-tokens/new)
2. Configure:
   - **Token name:** `copilot-cli-auth`
   - **Resource owner:** your personal account (not ey-org)
   - **Repository access:** No repositories
   - **Account permissions:** Copilot Requests > Read-only
3. Generate and copy the token

> **Why two tokens?** The Copilot Requests permission is only available
> on personal-account PATs. The org-scoped PAT handles repo access. See
> the Olympus ACP documentation for details.

### Step 4: Add Secrets to the `copilot` Environment

In **Settings > Environments > copilot > Environment secrets**, add:

| Secret | Value |
|---|---|
| `COPILOT_MCP_GITHUB_PERSONAL_ACCESS_TOKEN` | Org-scoped PAT from Step 2 |
| `COPILOT_CLI_TOKEN` | Personal PAT from Step 3 |

### Optional: Elevated Token

For semantic releases that trigger downstream workflows, or to post
reviews as yourself:

1. Create an additional org-scoped PAT with Actions, Contents, Deployments,
   Issues, and Pull requests at **Read and write**
2. Scope to **only select repositories**
3. Add as `AI_ELEVATED_TOKEN` in the `copilot` environment
4. Uncomment `agent-token-scope: elevated` in the workflow YAML

## Secret Summary

| Secret | Required | Purpose |
|---|---|---|
| `COPILOT_MCP_GITHUB_PERSONAL_ACCESS_TOKEN` | Yes | Org-wide read, prompt fetch, MCP |
| `COPILOT_CLI_TOKEN` | Yes | Copilot CLI authentication |
| `AI_ELEVATED_TOKEN` | Optional | Write ops, downstream triggers |

## Prompt Customization

All AI workflows support convention-based prompt overrides. Edit the
markdown files in `.github/workflows/agents/` to customize behavior.

| Workflow | Override Path | Files |
|---|---|---|
| AI PR Review | `ai-pr-review/` | `initial.md`, `incremental.md` |
| AI Semantic Release | `ai-semantic-release/` | `release.md` |
| AI Security Sweep | `ai-security-sweep/` | `sweep.md` |
| AI Drift Detection | `ai-drift-detection/` | `pr-drift.md`, `full-scan.md` |
| AI Doc Freshness | `ai-doc-freshness/` | `freshness.md` |

Delete a file to revert to the Olympus ACP platform default (for PR Review
and Semantic Release) or to disable the prompt (for direct `core-ai-runner`
workflows).

## Conventional Commits (for Semantic Release)

The AI Semantic Release workflow requires conventional commit messages:

| Prefix | Version Bump | Example |
|---|---|---|
| `feat:` | Minor (0.x.0) | `feat: add user authentication` |
| `fix:` | Patch (0.0.x) | `fix: prevent null pointer in login` |
| `feat!:` | Major (x.0.0) | `feat!: redesign authentication API` |
| `docs:` | Patch | `docs: update API reference` |
| `test:` | No release | `test: add integration tests` |
| `chore:` | No release | `chore: update dependencies` |

## Migrating from Droid Review

If your project previously used `droid-review.yml`:

1. Delete `.github/workflows/droid-review.yml`
2. Remove `FACTORY_API_KEY` from repository secrets (if no other workflow needs it)
3. Set up the `copilot` environment as described above
4. The `ai-pr-review.yml` workflow activates automatically on next PR

The AI PR Review workflow adds session continuity (remembers context across
pushes) and prompt customization that the standalone Droid review did not have.
