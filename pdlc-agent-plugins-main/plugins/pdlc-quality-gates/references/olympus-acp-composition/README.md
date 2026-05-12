# Olympus ACP + PDLC Quality Gates — Composition Patterns

How to combine PDLC's development-time quality gates with Olympus ACP's
CI-time AI workflows for end-to-end quality assurance.

## Architecture Overview

```
Development Time                          CI/CD Time
┌──────────────────────┐    push   ┌──────────────────────────┐
│  PDLC Agent Plugins  │ ────────► │     Olympus ACP          │
│                      │           │                          │
│  Skills (on-demand)  │           │  AI PR Review            │
│  Rules (always-on)   │           │  AI Semantic Release     │
│  Hooks (pre-tool)    │           │  AI Security Sweep       │
│  Droids (roles)      │           │  AI Drift Detection      │
│                      │           │  AI Doc Freshness        │
│  Focus Model:        │           │                          │
│  Think → Do → Verify │           │  Provider: Copilot CLI   │
└──────────────────────┘           └──────────────────────────┘
```

PDLC operates at **development time** (inside the IDE). Olympus ACP operates
at **CI time** (inside GitHub Actions). They complement each other — PDLC
catches issues before commit, Olympus ACP catches issues before merge.

---

## Pattern 1: Gate AI Review on CI Success

### Problem

AI review is expensive (tokens, time). Running it on PRs that fail basic
quality checks (lint, type errors, test failures) wastes resources and
produces noisy findings.

### Solution

Use GitHub Actions `needs` to make the AI review job depend on CI quality
checks passing first.

### Workflow

```yaml
name: Quality Pipeline

on:
  pull_request:
    types: [opened, reopened, ready_for_review, synchronize]

jobs:
  quality-gate:
    name: Quality Gate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: npm ci
      - run: npm run typecheck
      - run: npm run lint
      - run: npm test

  ai-review:
    name: AI PR Review
    needs: [quality-gate]
    uses: ey-org/.github/.github/workflows/ai-pr-review.yml@v1
    with:
      pr-number: ${{ github.event.pull_request.number }}
      repository: ${{ github.repository }}
      provider: copilot
    secrets: inherit
```

### Why It Works

The `needs: [quality-gate]` dependency ensures AI review only runs after
linting, type checking, and tests pass. This:
- Reduces token spend by ~40% (no reviews on broken PRs)
- Eliminates noise from AI flagging issues that the linter already catches
- Lets the AI focus on higher-level concerns (architecture, security, drift)

### Caveats

- If `quality-gate` fails, the AI review is skipped entirely. This is
  intentional — fix the basics first.
- Consider adding `if: always()` to the AI review job if you want review
  feedback even on failing PRs (not recommended for most teams).

---

## Pattern 2: PDLC-Aligned Prompt Override

### Problem

Olympus ACP's default review prompts are generic. They don't know about
your project's PDLC quality standards (specific security rules, testing
conventions, drift awareness requirements).

### Solution

Use the convention-based prompt override to inject PDLC standards into
Olympus ACP's AI review. The `olympus-acp` pattern overlay auto-installs
these prompts.

### Setup

```bash
# Install the olympus-acp pattern (auto-installs prompts)
template-install.sh /path/to/project --pattern olympus-acp
```

This creates:

```
.github/workflows/agents/
├── ai-pr-review/
│   ├── initial.md       # PDLC-aligned first review prompt
│   ├── incremental.md   # PDLC-aligned follow-up prompt
│   └── README.md        # Override documentation
├── ai-security-sweep/
│   └── sweep.md         # PDLC security standards
├── ai-drift-detection/
│   ├── pr-drift.md      # Cap 6 PR drift check
│   └── full-scan.md     # Cap 6 full repo scan
└── ai-doc-freshness/
    └── freshness.md     # PE-18 freshness check
```

### Customization

Edit the prompt files to add project-specific context:

```markdown
## Context

This project follows PDLC standards. Additionally:
- Stack: Python 3.12 + FastAPI + PostgreSQL
- ORM: SQLAlchemy with Alembic migrations
- Auth: OAuth 2.0 via Auth0
- Special concern: PII handling requires encryption at rest
```

### Why It Works

Olympus ACP's `ai-pr-review` reusable workflow checks for prompt files
at the convention path before falling back to central defaults. By placing
PDLC-aligned prompts at this path, every AI review automatically applies
your quality standards without any workflow YAML changes.

### Caveats

- Prompt files are committed to the repo — anyone can edit them
- Keep prompts under 1500 words to avoid context window waste
- Delete a prompt file to revert to the Olympus ACP central default

---

## Pattern 3: Parallel Specialized Reviews

### Problem

A single AI review can't deeply analyze everything. Generic review catches
bugs but misses domain-specific concerns (drift, security, data contracts).

### Solution

Run the standard Olympus ACP review alongside specialized reviews using
`core-ai-runner` with custom prompts.

### Workflow

```yaml
name: PR Reviews

on:
  pull_request:
    types: [opened, reopened, ready_for_review, synchronize]

jobs:
  code-review:
    name: AI Code Review
    uses: ey-org/.github/.github/workflows/ai-pr-review.yml@v1
    with:
      pr-number: ${{ github.event.pull_request.number }}
      repository: ${{ github.repository }}
      provider: copilot
    secrets: inherit

  drift-review:
    name: Drift Check
    runs-on: ubuntu-latest
    if: github.event.pull_request.draft == false
    timeout-minutes: 15
    environment: copilot
    permissions:
      contents: read
      pull-requests: write

    steps:
      - uses: actions/checkout@v6
        with:
          fetch-depth: 0

      - name: List changed files
        run: |
          git diff --name-only origin/${{ github.event.pull_request.base.ref }}...HEAD > changed-files.txt

      - name: Run drift detection
        uses: ey-org/.github/.github/actions/core-ai-runner@v1
        with:
          prompt-file: .github/workflows/agents/ai-drift-detection/pr-drift.md
          session-key: drift-pr-${{ github.event.pull_request.number }}
          provider: copilot
          timeout-minutes: '10'
          github-token: ${{ secrets.COPILOT_MCP_GITHUB_PERSONAL_ACCESS_TOKEN }}
          copilot-cli-token: ${{ secrets.COPILOT_CLI_TOKEN }}
```

### Why It Works

Both jobs run in parallel. The code review focuses on bugs/security/quality.
The drift check focuses on spec alignment. Each AI agent has a focused
prompt and produces a separate report. This avoids the "jack of all trades"
problem where one prompt tries to cover everything.

### Caveats

- Doubles token spend — use selectively for high-stakes PRs
- Consider using `paths` filters to only run drift check when spec-adjacent
  files change
- The two reviews may occasionally flag the same issue from different angles

---

## Pattern 4: Release Pipeline with Quality Gate

### Problem

Automated releases need confidence that the code is production-ready.
Manual release processes introduce human error and delay.

### Solution

Chain CI quality gates → AI semantic release → deployment. The release
only triggers after all quality checks pass.

### Workflow

```yaml
name: Release Pipeline

on:
  push:
    branches: [main]

jobs:
  quality-gate:
    name: Quality Gate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: npm ci
      - run: npm run typecheck
      - run: npm run lint
      - run: npm test
      - run: npm run build

  release:
    name: AI Semantic Release
    needs: [quality-gate]
    uses: ey-org/.github/.github/workflows/ai-semantic-release.yml@v1
    with:
      provider: copilot
    secrets: inherit

  deploy:
    name: Deploy
    needs: [release]
    if: needs.release.outputs.released == 'true'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: echo "Deploy version ${{ needs.release.outputs.version }}"
      # Add your deployment steps here
```

### Why It Works

The `needs` chain ensures:
1. All tests, lint, type checks pass (quality gate)
2. AI analyzes commits and determines appropriate version bump
3. Changelog is generated, tag is created, GitHub release is published
4. Deployment only triggers if a release was actually created

The PDLC pre-commit hooks (from `pdlc-quality-gates`) enforce conventional
commit format at development time, ensuring the AI semantic release has
well-structured commit messages to analyze.

### Caveats

- Requires conventional commit discipline (enforced by PDLC hooks)
- The elevated PAT (`AI_ELEVATED_TOKEN`) may be needed if the release
  needs to trigger downstream workflows
- First run requires at least one conventional commit since the last tag

---

## Pattern 5: AI Review as Required Status Check

### Problem

AI review provides value but is easily ignored if it's just an optional
check. Teams need a way to make PDLC-aligned review mandatory for merge.

### Solution

Configure GitHub branch protection to require the AI review job as a
status check.

### Setup

1. **Ensure the AI review workflow runs on all PRs:**

```yaml
# ai-pr-review.yml
on:
  pull_request:
    types: [opened, reopened, ready_for_review, synchronize]
```

2. **Configure branch protection:**

   Settings → Branches → Branch protection rule for `main`:
   - ✅ Require status checks to pass before merging
   - Add required check: `ai-review` (the job name from the Olympus workflow)

3. **Optionally require the drift check too:**
   - Add required check: `PR Drift Check`

### Resulting Branch Protection Matrix

| Check | Source | Required | Purpose |
|-------|--------|----------|---------|
| Type Check | `quality-gate.yml` | Yes | PE-03 |
| Lint | `quality-gate.yml` | Yes | PE-03 |
| Tests | `quality-gate.yml` | Yes | PE-41 |
| Build | `quality-gate.yml` | Yes | PE-43 |
| Secret Scan | `quality-gate.yml` | Yes | PE-25 |
| AI Code Review | `ai-pr-review.yml` | Yes | PE-31, PE-32 |
| Test Coverage | `coverage.yml` | Recommended | PE-39 |
| Drift Detection | `ai-drift-detection.yml` | Recommended | PE-12, PE-13 |

### Why It Works

Making AI review a required check means every PR must be reviewed by the
PDLC-aligned AI before merge. Combined with the human approval requirement,
this creates a **dual-review gate**: AI catches technical issues, human
ensures business alignment.

### Caveats

- AI review failures block merge — ensure the AI provider is reliable
- If the `copilot` environment has issues, PRs will be blocked
- Consider using `required_status_checks.strict: false` to avoid requiring
  branches to be up-to-date for the AI check (it doesn't depend on base)
- Have a documented process for bypassing AI review in emergencies
  (admin override with post-incident review)
