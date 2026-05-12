## AI Workflows (Olympus ACP)

This project uses AI-powered CI/CD workflows via the Olympus ACP platform.

### Active Workflows

| Workflow | Trigger | What It Does |
|----------|---------|-------------|
| AI PR Review | PR opened/updated | Automated code review with session continuity |
| AI Semantic Release | Push to main | Version bump, changelog, GitHub release |
| AI Security Sweep | Weekly + manual | Codebase security audit |
| AI Drift Detection | PR + weekly | Spec-implementation drift check (PDLC Cap 6) |
| AI Doc Freshness | Monthly + manual | Stale documentation detection |

### Prompt Overrides

Customize AI behavior by editing files in `.github/workflows/agents/`:

| Directory | Files | Controls |
|-----------|-------|----------|
| `ai-pr-review/` | `initial.md`, `incremental.md` | PR review behavior |
| `ai-security-sweep/` | `sweep.md` | Security audit behavior |
| `ai-drift-detection/` | `pr-drift.md`, `full-scan.md` | Drift detection behavior |
| `ai-doc-freshness/` | `freshness.md` | Doc freshness behavior |

Delete a prompt file to revert to the Olympus ACP platform default.

### Setup

See `docs/AI-WORKFLOWS.md` for `copilot` environment and PAT setup.
