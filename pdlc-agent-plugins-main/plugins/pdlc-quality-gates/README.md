# pdlc-quality-gates

Execution-phase quality enforcement for AI coding agents. This plugin
restricts high-risk shell behavior, enforces testing and review discipline,
and provides role-separated execution droids for implementation workflows.

---

## Table of Contents

1. [What Gets Restricted](#what-gets-restricted)
2. [Installation](#installation)
3. [Skills Reference](#skills-reference)
4. [Hooks](#hooks)
5. [Rules](#rules)
6. [Droids](#droids)

---

## What Gets Restricted

- **Destructive git & shell operations** — Hooks intercept every shell
  command before execution. Force push, push to main/master, hard reset,
  branch deletion, `rm -rf`, and repository deletion are blocked outright.
  Regular push, merge, rebase, and PR merge require human intervention —
  the agent is denied and told to let the human run the command.
- **Commits without verification** — A pre-commit hook reminds the agent to
  run tests before committing. The hook is advisory — it always allows the
  commit but emits a reminder when verification is missing.
- **Coding without planning** — The `pdlc-think-then-do` skill (in
  `pdlc-focus-model`) forces explicit analysis before implementation.
- **Role violations** — Droids enforce hard authority boundaries: pdlc-reviewer
  cannot implement (except minor auto-fixes), pdlc-worker cannot touch git,
  pdlc-spec-reviewer is read-only on code.
- **Skipping tests** — The pdlc-testing rule mandates tests for every work order
  that changes behavior: minimum 1 test file, 3+ test cases, BDD-style
  naming, deterministic data, red-before-green.
- **Security shortcuts** — The pdlc-security rule blocks hardcoded secrets,
  credential logging, unvalidated input, and admin credentials in
  application code.

### Skills at a Glance

| Skill | What it enforces |
|-------|------------------|
| `pdlc-acceptance-gate` | Blocks completion until all acceptance criteria are demonstrably met |
| `pdlc-atdd` | Forces acceptance tests to exist before implementation begins |
| `pdlc-bdd` | BDD lifecycle — expand requirements into scenarios and review against 52-check rubric |
| `pdlc-contract-testing` | Verifies API contracts between services are maintained |
| `pdlc-testing` | Unit and integration testing (scope-parameterized) |
| `pdlc-mutation-testing` | Validates test strength — proves tests actually catch bugs |
| `pdlc-principal-engineer-review` | Deep architectural review against a 58-check rubric |
| `pdlc-sync-check` | Detects and routes drift between specs/docs and implementation |
| `pdlc-test-review` | Reviews test suites for coverage gaps and anti-patterns |
| `pdlc-work-order-execute` | End-to-end execution with mandatory quality checkpoints |

### Hooks — The Hard Blocks

Hooks intercept tool invocations before they execute. The agent cannot
bypass them.

| Hook | What it blocks |
|------|----------------|
| `pdlc-block-unsafe-git.py` | Force push, push to main/master, hard reset, `rm -rf`, repo deletion, and more. Regular push/merge/rebase require human intervention. |
| `pdlc-pre-commit-verify.py` | Advisory — allows commits but reminds the agent to verify tests first |
| `pdlc-session-context.py` | *(Factory only)* Prints git status and PDLC reminders at session start |
| `pdlc-format-on-save.py` | *(Factory only)* Auto-formats files on save |

### Hook Enforcement Modes

Control how strictly `pdlc-block-unsafe-git.py` enforces guardrails.
Catastrophic operations (`NEVER_ALLOWED` — force push, push to
main/master, repo deletion) are always blocked regardless of mode.

| Mode | NEVER_ALLOWED | BLOCKED | Description |
|------|---------------|---------|-------------|
| `strict` | Block | Block | All violations denied |
| `advisory` (default) | Block | Ask user | Risky operations prompt for approval |
| `permissive` | Block | Allow | Only catastrophic operations blocked |

Set the mode with `pdlc-hook-mode.sh`:

```bash
./pdlc-hook-mode.sh set advisory              # user-level
./pdlc-hook-mode.sh set permissive --project . # project-level
./pdlc-hook-mode.sh reset                     # revert to advisory (default)
./pdlc-hook-mode.sh                           # show current effective mode
```

Trigger phrases for mode changes:

- "set hooks to strict" -> `./pdlc-hook-mode.sh set strict`
- "set hooks to advisory" -> `./pdlc-hook-mode.sh set advisory`
- "set hooks to permissive" -> `./pdlc-hook-mode.sh set permissive`
- "set project hooks to strict" -> `./pdlc-hook-mode.sh set strict --project .`
- "set project hooks to advisory" -> `./pdlc-hook-mode.sh set advisory --project .`
- "set project hooks to permissive" -> `./pdlc-hook-mode.sh set permissive --project .`
- "what is the current hook mode?" -> `./pdlc-hook-mode.sh`
- "reset hook mode" -> `./pdlc-hook-mode.sh reset`
- "reset project hook mode" -> `./pdlc-hook-mode.sh reset --project .`

The `PDLC_HOOK_MODE` environment variable overrides all config files.

When running under Factory/Droid, the harness's own `permission_mode` is
respected unless `PDLC_HOOK_MODE` is explicitly set. The mapping is:
`off`/`auto-high` → `permissive`, `auto-medium` → `advisory`,
`auto-low`/`spec` → `strict`.

### Rules — Always-On Constraints

| Rule | What it enforces |
|------|------------------|
| `pdlc-conventions.md` | Match existing code style — no introducing new patterns without precedent |
| `pdlc-security.md` | No hardcoded secrets, no credential logging, validate all input, least privilege |
| `pdlc-testing.md` | Mandatory tests for every behavior change: 3+ cases, BDD naming, red-before-green |
| `pdlc-drift-awareness.md` | Check design artifacts before coding; flag any intentional divergence |

Global behavioral rules (`pdlc-right-size-effort.md`,
`pdlc-verify-before-done.md`) are now owned by the `pdlc-agent-guardrails` plugin.
Install both plugins for complete governance + execution enforcement.

### Droids — Role Separation

| Droid | Authority boundaries |
|-------|---------------------|
| `pdlc-reviewer` | Can auto-fix minor issues (formatting, typos). Cannot fix failing tests, security issues, or architectural concerns — must report them. |
| `pdlc-worker` | Can read, edit, write, and run commands. Cannot commit, push, or create branches — no git operations at all. |
| `pdlc-spec-reviewer` | Can read code and search the web. Cannot edit files or run shell commands — fully read-only on the codebase. |

### Harness Compatibility — Subagents

| Harness | Install Level | Model Diversity | Notes |
|---------|--------------|-----------------|-------|
| Droid   | User or Project | Supported | `model:` field in frontmatter is respected |
| Cursor  | **Project only** | Not supported | Must be file copies in `.cursor/agents/`. User-level agents are not discoverable via `/`. Cursor ignores the `model:` field and uses the active session model. |
| Copilot | Project only | TBD | |

**Cursor workaround for user-level installs:** If you installed agents
at user level (`~/.cursor/agents/`), copy them to each project:

```bash
sync-agents() {
  cp ~/.cursor/agents/*.md "${1:-.}/.cursor/agents/"
}
```

---

## Installation

```bash
./plugins-install.sh pdlc-quality-gates --cursor
```

After installation, hooks are active immediately — every shell command
the agent runs passes through `pdlc-block-unsafe-git.py` before execution.
Rules are loaded on every request. Skills are available on demand.

### Prerequisites

- No external dependencies — all enforcement is instruction-based or
  stdlib Python

### Recommended Companions

These plugins are not required, but installing them alongside
`pdlc-quality-gates` enhances the experience:

- `pdlc-focus-model` — Think-vs-do and coherence methodology;
  includes the `pdlc-think-then-do` skill

---

## Skills Reference

### pdlc-acceptance-gate

Final quality checkpoint before completing a work order. Verifies that all
acceptance criteria from the requirement are demonstrably met by tests,
implementation, and documentation.

**Trigger phrases:** "run acceptance gate", "verify acceptance criteria",
"final check"

### pdlc-atdd

Acceptance Test-Driven Development. Reads acceptance criteria from the
requirement and writes executable acceptance tests before implementation begins.

**Trigger phrases:** "write acceptance tests", "ATDD", "acceptance test driven"

### pdlc-bdd

BDD lifecycle skill with two modes: expand (convert requirements into
Given/When/Then scenarios using Example Mapping) and review (evaluate
existing scenarios against a 52-check rubric across 8 dimensions).

**Trigger phrases:** "expand to BDD", "write BDD scenarios", "BDD expand",
"review BDD", "check scenarios", "BDD review"

### pdlc-contract-testing

Verifies that API contracts between services are maintained. Generates
consumer-driven contract tests.

**Trigger phrases:** "contract test", "API contract", "consumer-driven"

### pdlc-mutation-testing

Validates test suite strength by introducing mutations and checking that
tests detect them. Reports mutation score and identifies weak spots.

**Trigger phrases:** "mutation test", "test strength", "mutation score"

### pdlc-principal-engineer-review

Deep architectural review from a principal engineer perspective. Evaluates
design decisions, scalability, maintainability, and alignment with system
architecture.

**Trigger phrases:** "principal review", "architecture review", "deep review"

### pdlc-sync-check

Verifies that implementation stays aligned with specifications and
documentation. Supports execution-phase sync for blueprints, requirements,
and work orders, plus brownfield docs-root sync when paired with the
`pdlc-artifacts` plugin.

Default behavior is detect-only: produce a sync report, classify drift, and
recommend the owning skill or workflow before changing code or canonical docs.
Brownfield docs-root mode routes stale Product, Design, traceability, and
`INDEX.md` findings back to the relevant `pdlc-artifacts` skills.

**Trigger phrases:** "sync check", "check alignment", "verify sync",
"detect drift", "documentation drift", "docs/code drift"

### pdlc-test-review

Reviews test suites for coverage gaps, anti-patterns, flaky tests, and
adherence to project testing standards.

**Trigger phrases:** "review tests", "test review", "check test quality"

### pdlc-testing

Unit and integration testing skill with scope detection. Unit scope for
fast, isolated business logic tests (Red->Green->Refactor, AAA pattern).
Integration scope for real-infrastructure boundary validation
(Testcontainers, WireMock).

**Trigger phrases:** "unit test", "write unit tests", "integration test",
"service test", "write tests", "add tests"

### pdlc-work-order-execute

End-to-end work order execution with built-in quality checkpoints. Loads
a work order, reads its upstream context, implements it, runs quality gates,
and produces a structured completion report.

**Trigger phrases:** "execute work order", "implement WO", "run work order"
