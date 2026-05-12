# Safety Hooks

## Overview

AI coding agents operate within harness environments (Cursor, GitHub
Copilot, Factory) that provide hook mechanisms for intercepting agent
actions at specific points in the workflow. Without safety hooks, agents
can execute dangerous git operations (force-push, merge to protected
branches), skip pre-commit verification, or end sessions without
completing PDLC process checkpoints. These failures are particularly
insidious because they happen silently — the agent proceeds without
warning, and the developer discovers the damage after the fact.

Safety Hooks provides a set of 11 hook registrations across 3 harnesses
that intercept dangerous operations, inject process reminders, and enforce
session discipline. The hooks fall into five categories: git safety
(blocking dangerous commands), commit verification (injecting PDLC
reminders), file formatting (auto-formatting on save), session context
(gathering project state at session start), and update checking
(checking for upstream plugin updates). Each hook is implemented
per-harness to account for platform-specific hook APIs and configuration
formats.

These hooks form the outermost safety perimeter of the quality gates
plugin — they operate at the harness level, intercepting actions before
they reach the underlying system, regardless of which skill or workflow
is active.

## Terminology

- **Hook**: A script or configuration that intercepts an agent action at
  a defined trigger point (e.g., before a command runs, after a file is
  saved, at session start/end).
- **Harness**: The AI coding environment that hosts the agent — Cursor,
  GitHub Copilot, or Factory (Droid).
- **Block Hook**: A hook that prevents a command from executing when
  dangerous patterns are detected.
- **Inject Hook**: A hook that adds information or reminders to the
  agent's context at a trigger point without blocking the action.
- **Format Hook**: A hook that automatically applies code formatting
  after file modifications.
- **Session Hook**: A hook that fires at session boundaries (start or
  end) to gather context or enforce checkpoints.
- **PDLC Checklist**: A structured set of process verification questions
  presented at session end to ensure PDLC discipline was maintained.

## Requirements

---

### REQ-SHOK-001: Block Unsafe Git Commands

**User Story:** As a developer, I want the agent to be blocked from
executing dangerous git commands, so that I am protected from irreversible
repository damage caused by force-pushes, unreviewed merges, or destructive
file operations.

**Acceptance Criteria:**

- **AC-SHOK-001.1:** When the agent attempts to run `git push --force`,
  `git push -f`, or any force-push variant, the system shall block the
  command and display an explanation of the risk.
- **AC-SHOK-001.2:** When the agent attempts to run `git merge` to a
  protected branch, the system shall block the command and require the
  developer to perform the merge manually.
- **AC-SHOK-001.3:** When the agent attempts to run `rm -rf` or
  equivalent destructive file removal commands, the system shall block
  the command and suggest a safer alternative.
- **AC-SHOK-001.4:** The pdlc-block-unsafe-git hook shall be registered in
  all 3 harnesses: Cursor, Copilot, and Factory.
- **AC-SHOK-001.5:** When a command is blocked, the system shall explain
  why the command is dangerous and suggest the safe alternative.

---

### REQ-SHOK-002: Pre-Commit Verification

**User Story:** As a developer, I want the agent to receive a PDLC process
reminder before every git commit, so that quality checks are not skipped
in the rush to commit.

**Acceptance Criteria:**

- **AC-SHOK-002.1:** When the agent is about to execute a `git commit`
  command, the system shall inject a PDLC reminder containing key
  verification questions.
- **AC-SHOK-002.2:** The PDLC reminder shall be a single concise
  message reminding the agent to run typecheck, lint, and tests before
  committing. Scope adherence and work order traceability are enforced
  separately by the acceptance gate skill.
- **AC-SHOK-002.3:** The pdlc-pre-commit-verify hook shall be registered in
  Cursor, Copilot, and Factory harnesses.
- **AC-SHOK-002.4:** The hook shall inject the reminder as context
  information; it shall not block the commit.

---

### REQ-SHOK-003: Format on Save

**User Story:** As a developer, I want code to be automatically formatted
after the agent edits a file, so that formatting inconsistencies are
corrected immediately rather than accumulating.

**Acceptance Criteria:**

- **AC-SHOK-003.1:** When the agent modifies a file, the system shall
  run the project's configured formatter (e.g., prettier) on the
  modified file.
- **AC-SHOK-003.2:** When no formatter is configured for the file type,
  the system shall skip formatting silently without error.
- **AC-SHOK-003.3:** The pdlc-format-on-save hook shall be registered in the
  Factory harness only.

---

### REQ-SHOK-004: Session Context Gathering

**User Story:** As a developer, I want the agent to gather project context
automatically at session start, so that it begins with an accurate
understanding of the project state without requiring manual briefing.

**Acceptance Criteria:**

- **AC-SHOK-004.1:** When a new agent session starts, the system shall
  gather project context including: git status (uncommitted changes),
  current branch, project memory (Factory memories.md), verify command
  detection (scanning package.json, pyproject.toml, etc.), and a PDLC
  reminder.
- **AC-SHOK-004.2:** When context is gathered, the system shall present
  a summary to the agent as initial session context.
- **AC-SHOK-004.3:** The pdlc-session-context hook shall be registered in the
  Factory harness only.

---

### REQ-SHOK-005: Update Check

**User Story:** As a developer, I want the agent to check for upstream
plugin updates at session start, so that I am notified when newer
versions of installed plugins are available on `main`.

**Acceptance Criteria:**

- **AC-SHOK-005.1:** When a new agent session starts, the system shall
  check whether installed plugins have upstream updates available on
  the `main` branch.
- **AC-SHOK-005.2:** When updates are available, the system shall display
  a summary listing the plugins with updates and how to apply them.
- **AC-SHOK-005.3:** The pdlc-update-check hook shall be registered in
  all 3 harnesses: Cursor, Copilot, and Factory.
- **AC-SHOK-005.4:** The update check shall be informational; it shall
  not block session start.

---

### REQ-SHOK-006: Cross-Harness Coverage

**User Story:** As a developer, I want safety hooks to be installed across
all supported harnesses, so that protection is consistent regardless of
which coding environment I use.

**Acceptance Criteria:**

- **AC-SHOK-006.1:** The plugin shall register a total of 11 hook
  instances across the 3 supported harnesses.
- **AC-SHOK-006.2:** When installing hooks, the system shall use the
  per-harness hook layout with separate subdirectories for each
  harness's configuration format.
- **AC-SHOK-006.3:** When a harness does not support a specific hook type,
  the system shall skip that hook for that harness without error.

---

## Feature Behavior & Rules

**Two-Tier Blocked Command Model.** Blocked commands are classified into
two tiers:

- **NEVER_ALLOWED** — Always blocked regardless of enforcement mode:
  `git push --force`, `git push -f`, `--force-with-lease`,
  `git push origin main`, `git push origin master`, `gh repo delete`.
- **BLOCKED** — Behavior varies by enforcement mode (see Hook
  Enforcement Modes below): `git push`, `git merge`, `git rebase`,
  `git reset --hard`, `git checkout --force/-f`, `git clean -fd/-fdx`,
  `git stash drop`, `gh pr merge`, `gh pr close`, `gh release delete`,
  `git branch -d/--delete`, `rm -rf` variants.

Shell wrapper detection: The block hook unwraps commands wrapped in
`bash -c`, `sh -c`, `zsh -c`, `eval`, and `env` up to 3 levels deep
before matching against the blocked command list.

**Block Hooks Are Hard Stops.** When a block hook (REQ-SHOK-001) triggers
on a NEVER_ALLOWED command, the command shall not execute under any
circumstances. The block is not a warning — it is a prevention mechanism.
The developer must perform the blocked operation manually outside the
agent's context.

**Hook Enforcement Modes.** The block hook supports three enforcement
modes controlling BLOCKED-tier command behavior:

- **strict** — All NEVER_ALLOWED and BLOCKED commands are denied.
- **advisory** (default) — NEVER_ALLOWED commands are denied; BLOCKED
  commands prompt the user for confirmation before proceeding.
- **permissive** — Only NEVER_ALLOWED commands are denied; BLOCKED
  commands are allowed silently.

Mode is resolved in priority order: (1) `PDLC_HOOK_MODE` environment
variable, (2) `.pdlc/config.json` project-level, (3) `~/.pdlc/config.json`
user-level, (4) default `advisory`. Factory `permission_mode` values
(`deny`, `ask`, `allow`) map to `strict`, `advisory`, and `permissive`
respectively.

**Inject Hooks Are Advisory.** Pre-commit verification (REQ-SHOK-002) and
session checkpoints (REQ-SHOK-005) inject reminders but do not block
operations. They rely on the agent's behavioral compliance with the
injected guidance. This is a deliberate design choice — blocking every
commit pending checklist completion would create excessive friction.

**Harness-Specific Implementation.** Each hook is implemented per-harness
because hook APIs differ across platforms. Cursor uses `.cursor/` hooks
configuration, Copilot uses `.github/hooks/`, and Factory uses
`~/.factory/` hooks. The plugin's per-harness layout
(`hooks/cursor/`, `hooks/copilot/`, `hooks/factory/`) maps each hook
to its platform-specific format.

**Hook Ordering.** When multiple hooks fire at the same trigger point,
block hooks execute before inject hooks. This ensures dangerous operations
are prevented before any advisory content is injected.

**Minimal Friction Design.** Hooks are designed to prevent catastrophic
errors (block hooks) and remind about process (inject hooks) without
impeding normal workflow. Format-on-save (REQ-SHOK-003) and session
context (REQ-SHOK-004) are automatic and silent. The developer should
not notice them during normal operation.
