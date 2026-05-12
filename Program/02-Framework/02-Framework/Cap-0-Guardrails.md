# Capability 0: Guardrails

**TL;DR**: Non-negotiable quality gates that AI agents cannot bypass. Without guardrails, agents write broken code fast instead of slow.

**Reading Time**: 15 minutes

![Guardrails Concept](../images/pdlc-maturity-adapted.png)

---

## What It Is

**Guardrails** = Automated quality gates that enforce standards before code ships.

**These are not optional**. They're the foundation that makes AI-native development safe.

**Guardrails include**:
- **Pre-commit hooks** (tests must pass before commit)
- **CI/CD pipelines** (automated testing on every commit)
- **Linting and formatting** (enforced automatically)
- **Security scanning** (block vulnerable patterns)
- **Testing discipline** (every feature has tests)

**Without guardrails**: Agents write code fast → Code breaks → Rework.

**With guardrails**: Agents write code fast → Tests pass → Ship confidently.

---

## Why It Matters

**AI agents amplify whatever system they're applied to**:
- Good system + AI = Fast, high-quality delivery
- Broken system + AI = Fast, high-volume technical debt

**Example**:
- **No tests**: Agent writes 100 lines of untested code in 5 minutes → Breaks in production
- **With tests**: Agent writes 100 lines + tests → Tests fail → Agent fixes → Ships confidently

**The ROI**: Guardrails catch 80-90% of defects **before** code review. Teams spend less time debugging, more time shipping.

---

## What Good Looks Like

**Teams with strong guardrails**:
- Can't commit code that breaks tests
- Can't commit code that fails linting
- Can't commit code with security vulnerabilities
- Every feature has automated tests

**In PDLC**:
- Pre-commit hooks block bad code automatically
- CI/CD runs on every commit
- Agents can't bypass quality gates
- Broken builds are fixed within 10 minutes

**Proof**: Try to commit untested code. It should be rejected automatically.

---

## How to Build This Capability

### **Step 1: Set Up CI/CD Pipelines**

**Continuous Integration** means code is tested on every commit.

**Required setup**:
- [ ] Automated test suite (unit, integration, E2E)
- [ ] CI pipeline runs on every commit (GitHub Actions, GitLab CI, Jenkins)
- [ ] Builds must pass before merge
- [ ] Broken builds block deployment

**Example** (GitHub Actions):
```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run tests
        run: npm test
      - name: Run linter
        run: npm run lint
```

**Why**: Every commit is validated. No manual "remember to run tests."

---

### **Step 2: Configure Pre-Commit Hooks**

**Pre-commit hooks** block commits that don't meet standards.

**Required hooks**:
- [ ] Run tests before commit
- [ ] Run linter before commit
- [ ] Run formatter before commit
- [ ] Block commits with TODOs in production code

**Example** (using Husky + lint-staged):
```json
{
  "husky": {
    "hooks": {
      "pre-commit": "lint-staged"
    }
  },
  "lint-staged": {
    "*.{js,ts}": ["eslint --fix", "prettier --write", "npm test"]
  }
}
```

**Why**: Catch issues **before** they enter version control.

---

### **Step 3: Enforce Linting and Formatting**

**Linting** catches code quality issues. **Formatting** enforces style consistency.

**Required setup**:
- [ ] Linter configured (ESLint, Pylint, RuboCop, etc.)
- [ ] Formatter configured (Prettier, Black, gofmt, etc.)
- [ ] Auto-fix on save (IDE integration)
- [ ] CI blocks commits that fail linting

**Example** (.eslintrc.json):
```json
{
  "extends": "airbnb-base",
  "rules": {
    "no-console": "error",
    "no-any": "error",
    "no-unused-vars": "error"
  }
}
```

**Why**: Consistent code is easier to review and maintain.

---

### **Step 4: Security Scanning**

**Security scanning** blocks vulnerable patterns before they ship.

**Required setup**:
- [ ] Dependency scanning (Snyk, Dependabot, npm audit)
- [ ] Secret scanning (detect API keys, passwords)
- [ ] SAST (Static Application Security Testing)
- [ ] Automated security alerts

**Example** (GitHub):
```yaml
- name: Run security scan
  run: npm audit --audit-level=high
```

**Why**: Prevent security vulnerabilities from entering production.

---

### **Step 5: Testing Discipline**

**Every feature must have tests.** No exceptions.

**Test pyramid**:
- **Unit tests** (many, fast): Test individual functions
- **Integration tests** (some, medium): Test components together
- **E2E tests** (few, slow): Test user flows

**Required setup**:
- [ ] Code coverage > 80%
- [ ] New features require tests before merge
- [ ] Tests run in < 2 minutes (unit + integration)
- [ ] E2E tests run nightly

**Example** (Jest config):
```json
{
  "collectCoverage": true,
  "coverageThreshold": {
    "global": {
      "branches": 80,
      "functions": 80,
      "lines": 80
    }
  }
}
```

**Why**: Tests are the safety net. Without them, agents write code that breaks silently.

---

## Guardrails in PDLC Context

| Guardrail | How PDLC Uses It |
|-----------|------------------|
| **Pre-commit hooks** | Block untested work orders from being committed |
| **CI/CD** | Run on every work order; broken builds block next work order |
| **Linting** | Enforce code style so agents don't introduce inconsistencies |
| **Security scanning** | Catch vulnerabilities agents might introduce |
| **Testing discipline** | Every work order includes tests; agents write tests alongside code |

**The pattern**: Guardrails are automated. Teams don't "remember" to test. The system enforces it.

---

## Anti-Patterns (What Kills Guardrails)

### ❌ **Disabling Hooks to "Move Faster"**

**What it looks like**:
- "Tests are failing, but I need to commit now"
- `git commit --no-verify` (bypasses pre-commit hooks)
- "We'll fix tests later"

**Root cause**: Confusing "fast" with "reckless."

**Fix**: Broken tests = broken code. Fix the tests, then commit.

---

### ❌ **Manual Testing (No Automation)**

**What it looks like**:
- "QA will test it manually next week"
- No automated tests
- Deployments blocked waiting for manual validation

**Root cause**: Testing seen as optional, not automated.

**Fix**: Automate tests. Manual QA is a bottleneck.

---

### ❌ **Ignoring CI Failures**

**What it looks like**:
- CI fails, but code merges anyway
- "The tests are flaky, ignore them"
- Broken builds accumulate

**Root cause**: CI is theater (not enforced).

**Fix**: CI failures block merge. Fix the build before moving forward.

---

### ❌ **No Security Scanning**

**What it looks like**:
- Dependencies never updated
- No scanning for vulnerabilities
- API keys committed to version control

**Root cause**: Security treated as someone else's problem.

**Fix**: Automate security scanning. Block vulnerable dependencies.

---

## Exit Criteria (How You Know You're Ready)

Your team has mastered Cap 0 when:

- [ ] **CI/CD runs on every commit** (no exceptions)
- [ ] **Pre-commit hooks block bad code** (tests, linting, formatting)
- [ ] **Broken tests block commits** (teams fix tests before committing)
- [ ] **Security vulnerabilities are caught automatically** (no manual scanning)
- [ ] **Code coverage > 80%** (new features require tests)
- [ ] **Teams understand why guardrails exist** (not just "following rules")

**Test**: Try to commit untested code with security vulnerabilities. It should be rejected automatically.

---

## Implementation Checklist

Use this to set up guardrails for your team.

### **CI/CD Setup**
- [ ] Choose CI tool (GitHub Actions, GitLab CI, Jenkins)
- [ ] Configure pipeline to run on every commit
- [ ] Require passing builds before merge
- [ ] Set up deployment automation (optional for Cap 0, required for Cap 5)

### **Pre-Commit Hooks**
- [ ] Install hook tool (Husky, pre-commit, etc.)
- [ ] Configure hooks to run tests
- [ ] Configure hooks to run linter
- [ ] Configure hooks to run formatter
- [ ] Test that hooks block bad commits

### **Linting & Formatting**
- [ ] Choose linter (ESLint, Pylint, RuboCop, etc.)
- [ ] Configure linter rules
- [ ] Choose formatter (Prettier, Black, gofmt, etc.)
- [ ] Configure IDE to auto-fix on save

### **Security Scanning**
- [ ] Enable dependency scanning (Snyk, Dependabot)
- [ ] Enable secret scanning (GitHub Advanced Security, GitGuardian)
- [ ] Configure SAST (Semgrep, SonarQube, etc.)
- [ ] Set up automated alerts

### **Testing Discipline**
- [ ] Set code coverage threshold (>80%)
- [ ] Require tests for new features
- [ ] Document testing standards (unit, integration, E2E)
- [ ] Train team on test-first development

---

## For Coaches: How to Teach Guardrails

### **Demonstration (15 minutes)**

1. **Show what happens without guardrails**:
   - Write untested code
   - Commit it
   - Deploy it
   - Watch it break in production

2. **Show what happens with guardrails**:
   - Write untested code
   - Try to commit → Pre-commit hook blocks it
   - Write tests
   - Commit succeeds

**Lesson**: Guardrails catch errors before they become expensive.

---

### **Practice (1 week)**

**Week 1 tasks**:
- Set up CI/CD pipeline as a team
- Configure pre-commit hooks
- Install linter and formatter
- Enable security scanning
- Write tests for one feature

**Goal**: By end of Week 1, guardrails are enforced automatically.

---

### **Validation (Day 7)**

**Test 1**: Try to commit code that breaks tests. (Should be blocked.)
**Test 2**: Try to commit code with linting errors. (Should be blocked.)
**Test 3**: Try to commit code with hardcoded secrets. (Should be blocked.)

**If all 3 tests pass**: Team is ready for Cap 1.

---

## Common Questions

**Q: What if CI is slow (> 5 minutes)?**
A: Parallelize tests. Run unit tests first (<1 min), integration tests next (<2 min), E2E tests last (nightly).

**Q: What if tests are flaky?**
A: Fix flaky tests immediately. Flaky tests = broken tests. Don't ignore them.

**Q: Can we skip guardrails to move faster?**
A: No. Guardrails **enable** speed by catching errors early. Without guardrails, you'll spend more time debugging.

**Q: What if the team resists?**
A: Demonstrate the pain of no guardrails (broken production, long debugging sessions). Then show how guardrails prevent that pain.

---

## System Constraints and Guardrails

Guardrails enforce rules. System Constraints define what the rules are. You need both.

**System Constraints** = *What* is non-negotiable across all features. The explicit, versioned document that captures your organization's global standards — security rules, performance SLAs, reliability requirements, observability requirements, organizational rules.

**Guardrails** = *How* those standards are enforced automatically. The pre-commit hooks and CI pipeline gates that verify every commit complies.

**Without both**: Guardrails are arbitrary gates nobody can explain. System Constraints with no enforcement are aspirations.

**Example**:
- System Constraint: "All SQL queries must use parameterized statements"
- Guardrail: SAST rule in pre-commit hook that detects unparameterized queries and blocks the commit

Every team should maintain their System Constraints in `02-Framework/System-Constraints.md` and load them into agent sessions before starting work orders.

**See**: [System-Constraints.md](System-Constraints.md)

---

## Recommended Pre-Commit Gate Order

When adding guardrails, order matters. Fast, deterministic checks go first — they run in seconds and don't require AI compute. Agent-assisted review goes last, only on code that's already mechanically sound.

| Order | Gate | Blocks commit? | Why first/last |
|-------|------|----------------|----------------|
| 1 | Lint and format | Yes | Fastest; catches style before anything else |
| 2 | Type check | Yes | Catches structural errors cheaply |
| 3 | Secret scan | Yes | Critical; must catch before any further processing |
| 4 | SAST (static security analysis) | Yes | Pattern-based; fast and deterministic |
| 5 | Accessibility lint | Warns only | Non-blocking feedback |
| 6 | Agent-assisted review (when configured) | Yes | Last — only runs on mechanically sound code |

Running AI-assisted review on code with a type error wastes compute and produces noise. Fix the mechanical issues first, then ask for judgment.

---

## The Bottom Line

**Cap 0 is non-negotiable.**

Without guardrails, AI agents amplify chaos. With guardrails, agents amplify productivity.

**Guardrails are the foundation**. Everything else (Cap 1-6) depends on Cap 0.

**Next**: Once guardrails are in place, move to [Cap-1-Intent.md](Cap-1-Intent.md) to learn how to write specs that prevent hallucination.

---

## Resources

### Tools
- **CI/CD**: GitHub Actions, GitLab CI, Jenkins, CircleCI
- **Pre-commit**: Husky, pre-commit, lint-staged
- **Linting**: ESLint, Pylint, RuboCop, golangci-lint
- **Formatting**: Prettier, Black, gofmt, rustfmt
- **Security**: Snyk, Dependabot, GitHub Advanced Security, Semgrep

### Books
- *Continuous Delivery* by Jez Humble, David Farley
- *Accelerate* by Forsgren, Humble, Kim (DORA metrics)

---

**Last Updated**: February 19, 2026
**Audience**: Teams, coaches, DevOps engineers
**Source**: PDLC Capability Framework, CI/CD best practices
