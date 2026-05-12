# {{PROJECT_NAME}} — Agent Harness Configuration

This file documents the agent capabilities installed for the **{{HARNESS_LABEL}}** harness. Project-level guardrails (conventions, testing, commands, phase gates) live in the root `AGENTS.md`.

---

## Bundled Skills

| Skill | Role |
|-------|------|
| `pdlc-think-then-do` | Separate analysis from implementation (Cap 5). |
| `pdlc-work-order-execute` | End-to-end discipline for a single atomic work order. |
| `pdlc-testing` | Unit and integration tests (scope-parameterized). |
| `pdlc-contract-testing` | Consumer/provider contracts and interface fidelity. |
| `pdlc-atdd` | Acceptance-test-driven flow from scenarios to code. |
| `pdlc-bdd` | Expand or refine BDD scenarios (expand mode) and review quality (review mode). |
| `pdlc-acceptance-gate` | Gate user-journey / acceptance coverage before merge. |
| `pdlc-mutation-testing` | Stress-test the test suite's ability to catch defects. |
| `pdlc-test-review` | Deep review of tests (falsification, isolation, determinism). |
| `pdlc-principal-engineer-review` | Broad engineering quality bar across multiple dimensions. |
| `pdlc-sync-check` | Detect and reconcile spec/code drift (Cap 6). |

---

## Hooks

Agent hooks enforce guardrails at key moments in the development workflow:

| Hook | Trigger | Purpose |
|------|---------|---------|
| `pdlc-block-unsafe-git.py` | Before command | Block force-push, hard reset, and other destructive git operations. |
| `pdlc-pre-commit-verify.py` | Before command | Verify pre-commit hooks are installed and active. |
| `pdlc-update-check.py` | Session start | Check for upstream pdlc-agent-plugins updates. |

Wire these in your harness hook config so unsafe git operations are blocked, verification runs at the right times, and session context is captured consistently.

---

## Rules

Rules provide always-on behavioral guidance to the agent:

| Rule | Purpose |
|------|---------|
| `pdlc-conventions.md` | Code style, naming, and structural conventions. |
| `pdlc-drift-awareness.md` | Stay alert to spec/code drift during implementation. |
| `pdlc-right-size-effort.md` | Match effort to task complexity — don't over-engineer. |
| `pdlc-security.md` | Security-first defaults for code and configuration. |
| `pdlc-testing.md` | Testing mandate and quality expectations. |
| `pdlc-verify-before-done.md` | Always run verify before declaring work complete. |

---

## Agents / Droids

| Agent | Role |
|-------|------|
| `pdlc-reviewer` | Code review with quality-gate lens. |
| `pdlc-spec-reviewer` | Review specs, blueprints, and requirements for coherence. |
| `pdlc-worker` | Execute work orders following PDLC discipline. |

---

## Pre-commit

`.pre-commit-config.yaml` runs on every `git commit` via the [pre-commit](https://pre-commit.com) framework. Baseline checks: trailing whitespace, EOF fixer, YAML/JSON validation, large file blocking, secret scanning (gitleaks). Extend with project-specific hooks as needed.
