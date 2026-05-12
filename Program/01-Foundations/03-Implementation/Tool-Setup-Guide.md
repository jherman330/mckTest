# Tool Setup Guide

**TL;DR**: PDLC works with multiple toolchains. Pick your stack, run the universal setup, then follow the stack-specific steps.

**Reading Time**: 20-30 minutes (varies by stack)
**Audience**: Practitioners setting up PDLC for the first time

---

## Step 0: Pick Your Stack

| Stack | Best For | Effort |
|-------|----------|--------|
| **A: 8090 + Cursor** *(reference)* | Tightest PDLC integration, least configuration | Medium |
| **B: Factory.ai + Linear + MCP** | Autonomous PR generation, structured intent tooling | Medium-High |
| **C: Claude Code + Linear + GitHub** | Full transparency, MCP-native orchestration, no autonomous PRs | Medium |

Not sure? See [Toolchain-Options.md](../05-Reference/Toolchain-Options.md) for a full decision guide.

**Prerequisites (all stacks)**:
- [ ] Git installed
- [ ] GitHub/GitLab account
- [ ] Node.js/Python/your language runtime
- [ ] CI/CD pipeline running (if not, set this up first — see Universal Setup below)

---

## Universal Setup (All Stacks)

These steps apply regardless of which stack you choose. Do these first.

---

### U1: Set Up CI/CD Pipeline

**GitHub Actions** (recommended — works with all stacks):

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Install dependencies
        run: npm install

      - name: Run linter
        run: npm run lint

      - name: Run tests
        run: npm test

      - name: Check coverage
        run: npm run test:coverage
```

Push and verify: Check the GitHub Actions tab for a green checkmark.

**GitLab CI**: Use `.gitlab-ci.yml` with equivalent stages if your org runs GitLab.

---

### U2: Configure Pre-Commit Hooks

Pre-commit hooks block agents from committing code that fails quality gates.

**Install Husky**:

```bash
npm install --save-dev husky lint-staged
npx husky install
npx husky add .husky/pre-commit "npx lint-staged"
```

**Configure lint-staged** in `package.json`:

```json
{
  "lint-staged": {
    "*.{js,ts,tsx}": [
      "eslint --fix",
      "prettier --write",
      "npm test -- --bail --findRelatedTests"
    ]
  }
}
```

**Test**: Try to commit broken code. The hook should block it.

---

### U3: Configure Work Order Provenance

Provenance = the commit-level record of which work order, agent, and intent produced each code change.

**Git commit template**:

```bash
cat > ~/.gitmessage << 'EOF'
# Type: feat | fix | refactor | test | chore
# Title: <type>: <what changed> (50 chars max)

# Body: What and why (not what the diff shows)

# For agent-generated work orders, add:
# Work-Order: WO-XXX
# Intent: PRD-XX (Feature Name)
# Agent: [Model name] ([Tool])
# Co-Authored-By: [Model name] <noreply@anthropic.com>
EOF

git config --global commit.template ~/.gitmessage
```

**GitHub labels for queue tracking**:

```bash
gh label create "agent-generated" --color "7B2FBE" --description "Generated in a PDLC agent session"
gh label create "awaiting-review" --color "FBCA04" --description "Pending Agent Orchestrator review"
```

Check queue depth before starting a session:
```bash
gh pr list --label "agent-generated,awaiting-review" --json number,title,createdAt
```

**Rule**: If this returns 3 or more open PRs, review existing work before starting a new session.

---

## Stack A: 8090 Software Factory + Cursor (Reference)

The reference implementation. Tightest integration between all 7 capabilities.

---

### A1: Install Cursor

1. Download: https://cursor.sh
2. Install for your OS
3. Sign in with GitHub account

```bash
cursor --version  # Verify
```

---

### A2: Configure Cursor

**Set up MCP for 8090** — create `.cursor/config.json`:

```json
{
  "mcpServers": {
    "software-factory": {
      "type": "http",
      "url": "https://api.factory.8090.dev/mcp/",
      "headers": {
        "X-API-Key": "your-api-key-here"
      }
    }
  }
}
```

**Create `.cursorrules`** in project root — this is a starting point; update it for your project:

```markdown
# PDLC Project Rules — [Project Name]

## Before You Write Any Code

1. Read the work order completely. Understand what's in scope and what isn't.
2. Find and read the blueprint for this node.
   Location: [8090 Foundry / docs/blueprints/<node>.md — update this path]
   If no blueprint exists, stop and flag this before proceeding.
3. Plan first: produce a brief analysis of approach (files, functions, tests).
   Confirm it matches the blueprint before writing implementation code.

## Scope Rules

- Implement what the work order specifies. Nothing more.
- If you identify something outside scope: note it in the PR description
  as "Out of scope — suggest follow-up WO." Do not implement it.
- If the work order conflicts with the blueprint: stop and surface the
  conflict. Do not resolve it by guessing.

## Quality Requirements

- Every new behavior must have a test. Run tests before committing.
- Never use --no-verify or bypass pre-commit hooks.
- If a test is hard to write, redesign the code — don't skip the test.

## Commit Format

```
<type>: <description> (50 chars max)

<Why this change was made>

Work-Order: WO-[ID]
Intent: PRD-[ID] ([Feature Name])
Agent: Claude Sonnet 4.6 (Cursor)
Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```
Types: feat | fix | refactor | test | chore

## Your Role in the Pipeline

You are executing a Cap 5 (Execution) work order.
Implement what's specified. Surface conflicts. Don't make architectural decisions.
```

> **For PDLC-specific configuration principles, annotated examples, and Refinery PRD template guidance**: see [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md).

**Configure model** — Cursor Settings → Model:
- Default: Claude Sonnet 4.6 (balanced)
- Complex work orders: Claude Opus 4.6

---

### A3: Set Up 8090 Software Factory

1. Visit: https://factory.8090.dev and create an account
2. Create organization + project (choose your tech stack template)
3. Settings → API Keys → Generate new key → copy to `.cursor/config.json`
4. Install CLI:

```bash
npm install -g @8090/cli
8090 --version  # Verify
8090 login
```

> **Configure Refinery PRD templates** (project admin): See [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md) — Stack A section for recommended template fields, required vs. optional sections, and PDLC rationale for each.

---

### A4: Verify Stack A End-to-End

- [ ] Cursor installed and connected to 8090 via MCP
- [ ] `.cursorrules` created — blueprint path updated to actual location
- [ ] 8090 account + CLI configured
- [ ] Refinery PRD template configured with required sections (see Agent-Instructions-Guide.md)
- [ ] CI/CD pipeline passing
- [ ] Pre-commit hooks blocking bad code
- [ ] Git commit template configured

**Test**: Create a simple work order in 8090 → load in Cursor → agent generates code → tests pass → pre-commit hook runs → push → CI passes.

---

## Stack B: Factory.ai + Linear + MCP

Strongest for autonomous PR generation and codebase-level execution. Caps 1-3 require MCP augmentation (Factory.ai covers Caps 4-5 natively).

---

### B1: Install Claude Code

Claude Code serves as the orchestration layer and MCP host.

```bash
npm install -g @anthropic-ai/claude-code
claude --version  # Verify
```

Sign in when prompted.

---

### B2: Set Up Factory.ai

1. Visit: https://factory.ai and create an account
2. Connect your GitHub repository
3. Configure Droids for your repository (start with the Reviewer Droid + Feature Droid)
4. Set up codebase indexing (Factory scans your repo to give Droids context)

Factory.ai Droids used in PDLC:
- **Feature Droid** → Cap 5 execution (implements work orders)
- **Reviewer Droid** → Cap 0 + Cap 6 (PR review, drift detection)
- **Refactor Droid** → Maintenance and sync work

---

### B3: Set Up Linear

Linear manages intent (PRDs), decomposition hierarchy, and work order tracking.

1. Visit: https://linear.app and create a workspace
2. Create a project per product/feature area
3. Configure issue hierarchy: **Feature (parent) → Node (child) → Work Order (sub-issue)**
4. Add custom fields:
   - `Blueprint Link` (URL) — links issue to blueprint document
   - `PRD Reference` (text) — links to originating PRD
   - `Work Order Type` (select: implementation / spike / sync)

---

### B4: Install MCP Stack

Install these MCPs for Claude Code:

**GitHub MCP** (official):
```bash
claude mcp add github
```

**Linear MCP** (official):
```bash
claude mcp add linear
# Follow auth prompts
```

**Spec Workflow MCP** (community — PRD authoring with approval gates):
```bash
npm install -g spec-workflow-mcp
claude mcp add spec-workflow
```
Source: https://github.com/Pimzino/spec-workflow-mcp

**Sequential Thinking MCP** (official — already installed if using Claude Code):
```bash
claude mcp add sequential-thinking
```

---

### B5: Create CLAUDE.md

In your project root, create `CLAUDE.md` — this is a starting point; see [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md) for the full annotated version with Droid instruction examples:

```markdown
# PDLC Project Rules

## Stack
- Intent: Linear (PRDs as parent issues) + Spec Workflow MCP
- Decomposition: Linear hierarchy (Feature → Node → Work Order)
- Blueprints: .factory/docs/blueprints/
- Work Orders: Factory.ai native + Linear sub-issues
- Execution: Factory.ai Droids for autonomous PRs; Claude Code for orchestration
- CI/CD: GitHub Actions

## Rules
- Read the work order and blueprint before writing any code
- Implement what the work order specifies — nothing outside scope
- Note out-of-scope observations in PR description; do not build them
- All commits include Work-Order, Agent, and Co-Authored-By trailers
- Never bypass pre-commit hooks
- WIP limit: if 3+ PRs awaiting review, review before creating new work orders

## Blueprint Location
Blueprints are stored in .factory/docs/blueprints/<node-name>.md
Always read the blueprint before executing a work order.
```

> **For Factory.ai Droid instruction configuration** (Feature Droid, Reviewer Droid, Refactor Droid) and full annotated CLAUDE.md: see [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md) — Stack B section.

---

### B6: Verify Stack B End-to-End

- [ ] Claude Code installed and MCP stack active (GitHub, Linear, Spec Workflow, Sequential Thinking)
- [ ] Factory.ai connected to repo with Droids configured
- [ ] Linear workspace with issue hierarchy and custom fields
- [ ] `.factory/docs/blueprints/` directory exists
- [ ] `CLAUDE.md` created with stack configuration
- [ ] CI/CD pipeline passing
- [ ] Pre-commit hooks active

**Test**: Create a PRD in Linear via Spec Workflow MCP → decompose into nodes in Linear → write blueprint to `.factory/docs/blueprints/` → create Factory.ai work order → Droid generates PR → Reviewer Droid reviews → CI passes.

---

## Stack C: Claude Code + Linear + GitHub (No Factory)

Full transparency and control. Claude Code handles orchestration directly. No autonomous PR generation — Agent Orchestrator directs Claude Code manually per work order.

---

### C1: Install Claude Code

```bash
npm install -g @anthropic-ai/claude-code
claude --version  # Verify
```

---

### C2: Set Up Linear

Same as Stack B, Step B3. Linear manages intent and work order lifecycle.

---

### C3: Install MCP Stack

**GitHub MCP** (official):
```bash
claude mcp add github
```

**Linear MCP** (official):
```bash
claude mcp add linear
```

**Sequential Thinking MCP** (official):
```bash
claude mcp add sequential-thinking
```

Optional — add Spec Workflow MCP if you want structured PRD authoring:
```bash
npm install -g spec-workflow-mcp
claude mcp add spec-workflow
```

---

### C4: Create CLAUDE.md

In your project root — this is a starting point; see [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md) for the full annotated version:

```markdown
# PDLC Project Rules

## Stack
- Intent: Linear (PRDs as parent issues)
- Decomposition: Linear hierarchy (Feature → Node → Work Order)
- Blueprints: docs/blueprints/<node-name>.md (in-repo markdown)
- Work Orders: Linear sub-issues
- Execution: Claude Code (Agent Orchestrator directs manually)
- CI/CD: GitHub Actions

## Before Every Work Order Session
1. Read the work order from Linear (use Linear MCP)
2. Read the blueprint: docs/blueprints/<node>.md
   If none exists, stop and flag before proceeding.
3. Think/Do: produce analysis doc first (.planning/<wo-id>-analysis.md),
   then implement from it.

## Scope Rules
- Implement what the work order specifies. Nothing outside scope.
- Out-of-scope observations: comment on Linear issue, do not build.
- Conflicts with blueprint: stop, comment on issue, wait for resolution.

## Quality
- Tests for every new behavior. Run before committing.
- Never bypass pre-commit hooks.
- WIP limit: check `gh pr list --label "agent-generated,awaiting-review"`
  before starting. If 3+, review first.

## Commit Format
Work-Order: WO-[ID] | Agent: Claude Sonnet 4.6 (Claude Code)
Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```

> **For the full annotated CLAUDE.md with configuration principles**: see [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md) — Stack C section.

---

### C5: Verify Stack C End-to-End

- [ ] Claude Code installed and MCP stack active (GitHub, Linear, Sequential Thinking)
- [ ] Linear workspace with issue hierarchy
- [ ] `docs/blueprints/` directory in repo
- [ ] `CLAUDE.md` created with stack configuration
- [ ] CI/CD pipeline passing
- [ ] Pre-commit hooks active

**Test**: Create PRD in Linear → decompose into nodes → write blueprint in `docs/blueprints/` → assign work order in Linear → Claude Code reads work order + blueprint → implements → tests pass → CI passes → PR merged.

---

## Troubleshooting

**Claude Code / Cursor can't connect to tool**
- Check MCP configuration and API keys
- Run `claude mcp list` to see what's registered
- Restart Claude Code after adding new MCPs

**Pre-commit hook fails**
- Run tests manually: `npm test`
- Check linter: `npm run lint`
- Fix issues, retry commit

**CI pipeline fails**
- Check GitHub Actions tab for error logs
- Fix failing tests/linter
- Push again

**Agent ignores work order scope**
- Verify `CLAUDE.md` / `.cursorrules` is in the project root and explicitly states scope rules
- Use Think/Do separation: produce analysis doc first, then implement (see Cap-5-Execution.md)

**Work order too large (>45 min)**
- Break it down. If an agent can't complete a work order in one session, it's a decomposition problem, not an execution problem.
- See Cap-4-Work-Orders.md for atomic task sizing guidance.

---

## Related Documents

- [Agent-Instructions-Guide.md](./Agent-Instructions-Guide.md) — **Read after this guide**: principled configuration for PRD templates and agent instructions across all stacks
- [Toolchain-Options.md](../05-Reference/Toolchain-Options.md) — Full stack comparison and decision guide
- [Cap-0-Guardrails.md](../02-Framework/Cap-0-Guardrails.md) — What CI/CD gates must enforce
- [Cap-5-Execution.md](../02-Framework/Cap-5-Execution.md) — Think/Do separation, Fresh Session Doctrine

---

**Last Updated**: February 24, 2026
**Audience**: Practitioners setting up PDLC for the first time
**Reading Time**: 20-30 minutes
