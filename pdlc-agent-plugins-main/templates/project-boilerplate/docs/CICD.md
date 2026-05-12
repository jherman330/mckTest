# CI/CD Configuration Guide

This document covers the complete CI/CD setup for PDLC projects: GitHub Actions
workflows, branch protection rules, and operational procedures.

## Architecture

```
Developer (or AI Agent)
  │
  ├─ push to feature branch
  │
  └─ open Pull Request ───────────────┐
                                      │
                     ┌────────────────▼────────────────┐
                     │        GitHub Actions           │
                     │                                 │
                     │  ┌──────────┐ ┌──────────┐      │
                     │  │TypeCheck │ │  Lint    │      │
                     │  └────┬─────┘ └────┬─────┘      │
                     │       │            │            │
                     │  ┌────▼─────┐ ┌────▼─────┐      │
                     │  │  Tests   │ │ Secrets  │      │
                     │  └────┬─────┘ └────┬─────┘      │
                     │       │            │            │
                     │  ┌────▼────────────▼─────┐      │
                     │  │       Build           │      │
                     │  └───────────┬───────────┘      │
                     │              │                  │
                     │  ┌───────────▼───────────┐      │
                     │  │  Coverage Report      │      │
                     │  └───────────────────────┘      │
                     │                                 │
                     │  ┌────────────────────────┐     │
                     │  │ AI Workflows (optional)|     │
                     │  │ (olympus-acp pattern)  │     │
                     │  └────────────────────────┘     │
                     │                                 │
                     └────────────────┬────────────────┘
                                      │
                          All checks pass?
                          ─────┬─────────┬─────
                               │         │
                             Yes         No
                               │         │
                     Human reviews PR    ✗ Merge blocked
                               │
                     Human merges ──────► Build Artifact
                                          (immutable, tagged)
```

## Workflows Reference

### Tier 1 — MinimumCD Baseline (Required)

| Workflow | File | Trigger | What It Does |
|----------|------|---------|-------------|
| **Quality Gate** | `quality-gate.yml` | PR + push to trunk | Typecheck, lint, test, build, secret scan |
| **Build Artifact** | `build-artifact.yml` | Push to trunk | Reproducible build, immutable artifact, metadata |

### Tier 2 — PE Review Gates (Recommended)

| Workflow | File | Trigger | What It Does |
|----------|------|---------|-------------|
| **Security Scan** | `security-scan.yml` | Weekly + lockfile changes | Dependency audit |
| **Coverage** | `coverage.yml` | PR | Coverage threshold enforcement + PR comment |

### Tier 3 — AI Workflows (`olympus-acp` pattern)

These workflows are **not** part of the base template. Install them by
applying the `olympus-acp` pattern overlay during template installation
(`template-install.sh --pattern olympus-acp`). They require a `copilot`
GitHub Actions environment with AI provider credentials.

| Workflow | File | Trigger | What It Does |
|----------|------|---------|-------------|
| **AI PR Review** | `ai-pr-review.yml` | PR opened/updated | AI code review with inline comments |
| **AI Security Sweep** | `ai-security-sweep.yml` | Weekly + manual | AI-powered security audit |
| **AI Drift Detection** | `ai-drift-detection.yml` | PR + weekly | Spec vs code drift (Cap 6 Sync) |
| **AI Doc Freshness** | `ai-doc-freshness.yml` | Monthly | Stale documentation detection |
| **AI Semantic Release** | `ai-semantic-release.yml` | Push to trunk | AI version bump, changelog, GitHub release |

See [`docs/AI-WORKFLOWS.md`](../patterns/olympus-acp/docs/AI-WORKFLOWS.md) for setup and configuration.

## Setup Instructions

### 1. Repository Secrets

`GITHUB_TOKEN` is provided automatically by GitHub Actions. The base
template workflows do not require additional secrets.

If you install the `olympus-acp` pattern, AI workflows require a `copilot`
GitHub Actions environment with AI provider credentials. See
[`docs/AI-WORKFLOWS.md`](../patterns/olympus-acp/docs/AI-WORKFLOWS.md) for details.

### 2. Branch Protection Rules

Configure in GitHub: Settings → Branches → Add rule

**For `main` / `master` branch:**

| Setting | Value | Why |
|---------|-------|-----|
| Require a pull request before merging | Enabled | Maker-Checker (Rule 1) |
| Require approvals | 1 (minimum) | Human must review |
| Dismiss stale PR reviews | Enabled | New pushes invalidate old approvals |
| Require status checks to pass | Enabled | Pipeline decides releasability |
| **Required checks:** | | |
| — `Type Check` | Required | PE-03 |
| — `Lint` | Required | PE-03 |
| — `Tests` | Required | PE-41 |
| — `Build` | Required | PE-43 |
| — `Secret Scan` | Required | PE-25 |
| — `Test Coverage` | Recommended | PE-39 |
| Require branches to be up to date | Enabled | Prevents merge skew |
| Require linear history | Recommended | Clean bisect history |
| Do not allow bypassing | Enabled | No exceptions, not even admins |
| Allow force pushes | **Disabled** | Maker-Checker (Rule 1) |
| Allow deletions | **Disabled** | Protect trunk |

**For `develop` branch (if using GitFlow):**

Same as above but allow bypassing for maintainers (less strict).

### 3. Enable Workflows

After cloning the template:

```bash
# Workflows are already in .github/workflows/
# They activate automatically when pushed to GitHub

# Verify they appear in GitHub:
# Go to: Repository → Actions → You should see the base workflows
# If you applied the olympus-acp pattern, AI workflows will also appear
```

### 4. Customize Commands

Each workflow has `# CUSTOMIZE` comments. At minimum, update:

1. **quality-gate.yml** — replace `npm run typecheck`, `npm run lint`, `npm test`, `npm run build`
2. **build-artifact.yml** — replace `npm ci`, `npm run verify`, `npm run build`
3. **coverage.yml** — replace coverage commands and `COVERAGE_THRESHOLD`

## MinimumCD Compliance Matrix

| MinimumCD Requirement | Workflow | Status |
|----------------------|----------|--------|
| Continuous integration | `quality-gate.yml` | Automated |
| Pipeline is only way to deploy | `build-artifact.yml` + branch protection | Enforced |
| Pipeline decides releasability | Required status checks | Enforced |
| Immutable artifact | `build-artifact.yml` + build metadata | Automated |
| All work stops when red | Branch protection blocks merge | Enforced |
| Production-like test environment | — | Document when infrastructure is provisioned |
| Rollback on-demand | — | See Rollback Procedure section below |
| Config deploys with artifact | `build-artifact.yml` metadata | Automated |
| Reproducible build | `npm ci` from lockfile | Enforced |
| Automated tests in CI | `quality-gate.yml` test job | Automated |
| Lint/type/static analysis | `quality-gate.yml` typecheck + lint | Automated |
| Security scanning | `security-scan.yml` | Automated |
| Artifact versioning | Git SHA tagging in metadata | Automated |
| Dependency governance | `security-scan.yml` audit | Automated |

## PE Review Check Coverage

| PE Check | Covered By |
|----------|-----------|
| PE-03 Command ergonomics | `quality-gate.yml` (standard verify) |
| PE-07 Dependency hygiene | `security-scan.yml` (audit) |
| PE-12 Architecture overview | `ai-drift-detection.yml` (`olympus-acp` pattern) |
| PE-13 API/contract docs | `ai-drift-detection.yml` (`olympus-acp` pattern) |
| PE-18 Documentation freshness | `ai-doc-freshness.yml` (`olympus-acp` pattern) |
| PE-25 Secret management | `quality-gate.yml` (secret scan) + `security-scan.yml` |
| PE-31 Security hardening | `ai-pr-review.yml` + `ai-security-sweep.yml` (`olympus-acp` pattern) |
| PE-32 Maintainability | `ai-pr-review.yml` (`olympus-acp` pattern) |
| PE-34 Deterministic tests | `quality-gate.yml` (same tests in CI as local) |
| PE-35 Behavioral coverage | `coverage.yml` (threshold gate) |
| PE-39 Coverage governance | `coverage.yml` (80% floor enforced) |
| PE-40 Mutation/falsification | `pdlc-test-review` skill (phase gate, manual) |
| PE-41 CI test gating | `quality-gate.yml` + branch protection |
| PE-42 Test maintainability | `ai-pr-review.yml` (`olympus-acp` pattern) |
| PE-43 Build reproducibility | `build-artifact.yml` (lockfile build) |
| PE-44 Release process control | Branch protection + `build-artifact.yml` |
| PE-51 Supply-chain integrity | `security-scan.yml` (dependency audit) |

## Operational Procedures

### When Pipeline Is Red (Rule 2)

1. All feature work stops immediately.
2. Identify the failing job in the Actions tab.
3. Fix the failure on the current branch.
4. Push the fix. Wait for green.
5. Only then resume feature work.

**Do not:**
- Skip failing checks to merge
- Disable required status checks
- Mark checks as "expected to fail"

### When AI Review Flags Issues

Applies when the `olympus-acp` pattern is installed (`ai-pr-review.yml`).

1. Read the inline comments on the PR.
2. Fix critical/high issues before merging.
3. Medium issues: fix or create a follow-up ticket.
4. If the review is wrong, comment explaining why and merge.

### When Security Scan Creates Issues

1. Review the GitHub issue created by the scan.
2. Critical/high findings: fix within current sprint.
3. Medium findings: schedule for next sprint.
4. If a PR was created with dependency updates, review and merge it.

### When Drift Is Detected

Applies when the `olympus-acp` pattern is installed (`ai-drift-detection.yml`).

1. Review the drift report (PR comment or GitHub issue).
2. Decide: is the code right or the spec right?
3. Update the wrong one. Document the decision.
4. Never leave drift unresolved.

### Rollback Procedure

```bash
# Identify the last known good commit
git log --oneline -10

# Revert to the last good state
git revert HEAD --no-edit
git push

# The pipeline will build a new artifact from the reverted state
# Deploy that artifact through the normal promotion path
```
