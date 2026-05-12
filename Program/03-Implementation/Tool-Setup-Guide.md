# Tool Setup Guide (8090 Software Factory + Cursor + CI/CD)

**TL;DR**: Set up your environment for PDLC. Install tools, configure CI/CD, test that everything works.

**Reading Time**: 20 minutes

---

## Prerequisites

Before starting:
- [ ] Git installed
- [ ] Node.js/Python/Your language runtime
- [ ] Text editor or IDE
- [ ] GitHub/GitLab account

---

## Step 1: Install Cursor (5 minutes)

**Cursor** = AI-powered code editor (fork of VS Code).

### **Installation**

1. Download: https://cursor.sh
2. Install for your OS (Mac/Windows/Linux)
3. Sign in with GitHub account

### **Verify Installation**

```bash
cursor --version
```

---

## Step 2: Configure Cursor (10 minutes)

### **A. Set Up MCP (Model Context Protocol)**

Create `.cursor/config.json`:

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

### **B. Create `.cursorrules` File**

Project root → `.cursorrules`:

```markdown
# Project Rules for AI Agents

## General
- Follow blueprints and work orders exactly
- Do not add features not in the spec
- Include tests for all acceptance criteria

## Code Style
- Use TypeScript strict mode
- Prefer functional components (React)
- Use descriptive variable names

## Testing
- Jest for unit tests
- All new code must have tests
- Tests must pass before committing

## Security
- Never commit API keys or secrets
- Validate all user inputs
```

### **C. Configure Model**

Cursor Settings → Model:
- Default: Claude Sonnet 4.5 (balanced)
- For complex work orders: Claude Opus 4.6

---

## Step 3: Set Up 8090 Software Factory (15 minutes)

**8090 Software Factory** = Platform for managing PRDs, blueprints, work orders.

### **A. Create Account**

1. Visit: https://factory.8090.dev
2. Sign up with email
3. Create organization

### **B. Create Project**

1. Click "New Project"
2. Name: Your project name
3. Template: Choose tech stack (React/Node, Python/Django, etc.)

### **C. Get API Key**

1. Settings → API Keys
2. Generate new key
3. Copy to Cursor config (Step 2A)

### **D. Install CLI**

```bash
npm install -g @8090/cli
```

**Verify**:
```bash
8090 --version
```

**Login**:
```bash
8090 login
```

---

## Step 4: Set Up CI/CD Pipeline (20 minutes)

### **GitHub Actions** (Recommended)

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

**Commit and push**:
```bash
git add .github/workflows/ci.yml
git commit -m "Add CI pipeline"
git push
```

**Verify**: Check GitHub Actions tab for green checkmark.

---

## Step 5: Configure Pre-Commit Hooks (10 minutes)

### **Install Husky**

```bash
npm install --save-dev husky lint-staged
npx husky install
```

### **Add Pre-Commit Hook**

```bash
npx husky add .husky/pre-commit "npx lint-staged"
```

### **Configure lint-staged**

Add to `package.json`:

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

### **Test Hook**

Try to commit broken code:
```bash
# Edit a file, break a test
git add .
git commit -m "Test"
```

**Expected**: Hook blocks commit, shows error.

---

## Step 6: Configure Work Order Provenance (10 minutes)

Work order provenance is the commit-level record of which work order, agent, and intent produced each code change. Set this up before your first agent session.

### **A. Git Commit Template**

Create a commit message template so provenance fields are never forgotten:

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

### **B. GitHub Labels for Queue Tracking**

Create labels to track agent-generated work orders awaiting review:

```bash
gh label create "agent-generated" --color "7B2FBE" --description "Generated in a PDLC agent session"
gh label create "awaiting-review" --color "FBCA04" --description "Pending Agent Orchestrator review"
```

Check queue depth before starting a session:
```bash
gh pr list --label "agent-generated,awaiting-review" --json number,title,createdAt
```

**Rule**: If this returns 3 or more PRs, review existing work orders before starting a new session.

### **C. Update `.cursorrules` for Provenance**

Add to your `.cursorrules` file:

```markdown
## Commit Format for Agent-Generated Work Orders

Every commit must include these trailers:
- Work-Order: WO-XXX (the work order ID)
- Agent: [Your model] ([Tool]) e.g. "Claude Sonnet 4.5 (Cursor)"
- Co-Authored-By: [Your model] <noreply@anthropic.com>

Do not commit without these fields on agent-generated work.
```

---

## Step 7: Verify Full Setup (10 minutes)

### **Checklist**

- [ ] Cursor installed and configured
- [ ] .cursorrules file created (includes provenance commit format)
- [ ] 8090 Software Factory account created and CLI installed
- [ ] CI/CD pipeline running on GitHub
- [ ] Pre-commit hooks blocking bad code
- [ ] Git commit template configured with provenance fields
- [ ] GitHub labels created for queue tracking

### **Test End-to-End**

1. Create simple work order in 8090 Software Factory
2. Load work order in Cursor
3. Agent generates code
4. Tests pass
5. Try to commit → Pre-commit hook runs
6. Push → CI pipeline runs
7. ✅ Success

---

## Troubleshooting

**Issue**: Cursor can't connect to 8090 Software Factory
- Check API key in `.cursor/config.json`
- Verify network connection
- Check 8090 Software Factory status: https://status.8090.dev

**Issue**: Pre-commit hook fails
- Run tests manually: `npm test`
- Check linter: `npm run lint`
- Fix issues, retry commit

**Issue**: CI pipeline fails
- Check GitHub Actions tab for error logs
- Fix failing tests/linter
- Push again

---

**Last Updated**: February 19, 2026
