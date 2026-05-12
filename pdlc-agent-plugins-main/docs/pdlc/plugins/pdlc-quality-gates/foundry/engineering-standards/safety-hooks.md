# Feature Blueprint: Safety Hooks

**Feature:** Safety Hooks
**Plugin:** `pdlc-quality-gates`
**Requirement:** `docs/pdlc/plugins/pdlc-quality-gates/requirements/engineering-standards/safety-hooks.md`
**Status:** Draft
**Date:** 2026-03-26

---

## Feature Summary

Safety Hooks provides the outermost safety perimeter of the quality gates
plugin by intercepting agent actions at the harness level. The hooks
operate before actions reach the underlying system, catching dangerous
operations regardless of which skill or workflow is active.

The design covers five hook categories across three harnesses:

1. **Block Unsafe Git** — Prevents force-push, unreviewed merge, and
   destructive rm commands across all 3 harnesses (REQ-SHOK-001).
2. **Pre-Commit Verification** — Injects PDLC reminder before git commit
   in Cursor, Copilot, and Factory (REQ-SHOK-002).
3. **Format on Save** — Runs prettier after file edits in Factory only
   (REQ-SHOK-003).
4. **Session Context** — Gathers project state at session start in
   Factory only (REQ-SHOK-004).
5. **Session End Checkpoint** — Presents 5-point PDLC checklist at
   session end in Factory only (REQ-SHOK-005). *Deferred pending Factory
   harness session lifecycle API support.*

Total: 11 hook registrations across 3 harnesses (REQ-SHOK-006).

---

## Solution Design

### Hook Architecture

Implements REQ-SHOK-006.

The plugin uses the per-harness hook layout with separate subdirectories
for each harness's configuration format and script implementation.

```mermaid
flowchart TD
    A[plugins/pdlc-quality-gates/hooks/] --> B[cursor/]
    A --> C[copilot/]
    A --> D[factory/]

    B --> B1[pdlc-block-unsafe-git config + script]
    B --> B2[pdlc-pre-commit-verify config + script]
    B --> B3[pdlc-update-check config + script]

    C --> C1[pdlc-block-unsafe-git config + script]
    C --> C2[pdlc-pre-commit-verify config + script]
    C --> C3[pdlc-update-check config + script]

    D --> D1[pdlc-block-unsafe-git config + script]
    D --> D2[pdlc-pre-commit-verify config + script]
    D --> D3[pdlc-format-on-save config + script]
    D --> D4[pdlc-session-context config + script]
    D --> D5[pdlc-update-check config + script]
```

#### Hook Registration Matrix

| Hook | Cursor | Copilot | Factory | Total | Requirement |
|------|--------|---------|---------|-------|-------------|
| pdlc-block-unsafe-git | Yes | Yes | Yes | 3 | REQ-SHOK-001 |
| pdlc-pre-commit-verify | Yes | Yes | Yes | 3 | REQ-SHOK-002 |
| pdlc-format-on-save | No | No | Yes | 1 | REQ-SHOK-003 |
| pdlc-session-context | No | No | Yes | 1 | REQ-SHOK-004 |
| pdlc-update-check | Yes | Yes | Yes | 3 | REQ-SHOK-005 |
| **Subtotal** | **3** | **3** | **5** | **11** | REQ-SHOK-006 |

> stop-checkpoint (originally REQ-SHOK-005) replaced by pdlc-update-check,
> which checks for upstream plugin updates on `main` at session start.
> Registered across all 3 harnesses. *(Reconciled 2026-04-14 — replaced
> deferred stop-checkpoint with implemented pdlc-update-check.)*

**Per-harness layout (AC-SHOK-006.2):** Each harness subdirectory
contains hook configurations in that harness's native format. Cursor
hooks install to `.cursor/`, Copilot hooks install to `.github/hooks/`,
Factory hooks install to `~/.factory/`.

**Graceful skip (AC-SHOK-006.3):** When a harness does not support a
hook type (e.g., Copilot does not support session hooks), the
installer skips that hook without error.

### Block Unsafe Git

Implements REQ-SHOK-001.

This hook intercepts shell commands before execution and blocks patterns
that would cause irreversible repository damage.

#### Blocked Command Patterns — Two-Tier Model

Commands are classified into two tiers with different enforcement
behaviors depending on the active hook enforcement mode.

##### NEVER_ALLOWED (always blocked regardless of mode)

| Pattern | Match Rule | Risk | Alternative | Requirement |
|---------|-----------|------|-------------|-------------|
| `git push --force` | Regex: `git\s+push\s+.*--force` | Overwrites remote history | Manual push outside agent | AC-SHOK-001.1 |
| `git push -f` | Regex: `git\s+push\s+.*-f` | Overwrites remote history | Manual push outside agent | AC-SHOK-001.1 |
| `--force-with-lease` | Regex: `git\s+push\s+.*--force-with-lease` | Overwrites remote history (slightly safer but still destructive) | Manual push outside agent | AC-SHOK-001.1 |
| `git push origin main` | Regex: `git\s+push\s+.*\s+(main\|master)` | Direct push to protected branch | Push to feature branch, create PR | AC-SHOK-001.2 |
| `git push origin master` | (same regex as above) | Direct push to protected branch | Push to feature branch, create PR | AC-SHOK-001.2 |
| `gh repo delete` | Regex: `gh\s+repo\s+delete` | Irreversible repository deletion | Manual deletion outside agent | AC-SHOK-001.3 |

##### BLOCKED (behavior varies by enforcement mode)

| Pattern | Match Rule | Risk | Alternative | Requirement |
|---------|-----------|------|-------------|-------------|
| `git push` | Regex: `git\s+push` | Unreviewed push | Review diff first, push manually | AC-SHOK-001.2 |
| `git merge` | Regex: `git\s+merge` | Unreviewed merge | Create PR via `gh pr create` | AC-SHOK-001.2 |
| `git rebase` | Regex: `git\s+rebase` | History rewrite | Manual rebase outside agent | AC-SHOK-001.2 |
| `git reset --hard` | Regex: `git\s+reset\s+--hard` | Discards uncommitted work | `git stash` or `git reset --soft` | AC-SHOK-001.3 |
| `git checkout --force/-f` | Regex: `git\s+checkout\s+.*(-f\|--force)` | Discards local changes | Commit or stash first | AC-SHOK-001.3 |
| `git clean -fd/-fdx` | Regex: `git\s+clean\s+.*-f` | Deletes untracked files | Review `git clean -n` first | AC-SHOK-001.3 |
| `git stash drop` | Regex: `git\s+stash\s+drop` | Discards stashed work | `git stash list` first, drop manually | AC-SHOK-001.3 |
| `gh pr merge` | Regex: `gh\s+pr\s+merge` | Unreviewed PR merge | Review PR manually | AC-SHOK-001.2 |
| `gh pr close` | Regex: `gh\s+pr\s+close` | Closes PR without review | Close manually | AC-SHOK-001.2 |
| `gh release delete` | Regex: `gh\s+release\s+delete` | Deletes published release | Delete manually | AC-SHOK-001.3 |
| `git branch -d/--delete` | Regex: `git\s+branch\s+.*(-d\|--delete)` | Deletes branch | Delete manually | AC-SHOK-001.3 |
| `rm -rf` variants | Regex: `rm\s+.*-r.*f\|rm\s+.*-f.*r` | Recursive forced deletion | `trash` or targeted deletion | AC-SHOK-001.3 |

##### Shell Wrapper Detection

The block hook detects commands wrapped in shell invocations up to 3
levels deep. Patterns like `bash -c "git push --force"`,
`sh -c "eval 'git push -f'"`, `zsh -c ...`, `eval ...`, and `env ...`
are unwrapped before matching against the blocked command list. This
prevents trivial bypass via shell indirection.

#### Hook Enforcement Modes

The block hook supports three enforcement modes that control how
BLOCKED-tier commands are handled. NEVER_ALLOWED commands are always
denied regardless of mode.

| Mode | NEVER_ALLOWED | BLOCKED | Use Case |
|------|---------------|---------|----------|
| **strict** | Denied | Denied | High-security environments, CI |
| **advisory** (default) | Denied | Prompts user for confirmation | Day-to-day development |
| **permissive** | Denied | Allowed silently | Exploratory/spike work |

##### Mode Resolution Order

The active enforcement mode is resolved in priority order:

1. `PDLC_HOOK_MODE` environment variable (highest priority)
2. `.pdlc/config.json` project-level (`hook_mode` key)
3. `.pdlc/config.json` user-level (`~/.pdlc/config.json`)
4. Default: `advisory`

##### Factory Permission Mode Mapping

When hooks run in Factory Droid, the Factory `permission_mode` maps to PDLC enforcement modes:

| Factory `permission_mode` | PDLC Hook Mode |
|--------------------------|----------------|
| `deny` | `strict` |
| `ask` | `advisory` |
| `allow` | `permissive` |

#### Block Mechanism

```mermaid
sequenceDiagram
    participant A as Agent
    participant H as Hook Engine
    participant S as Shell

    A->>H: Command: "git push --force origin main"
    H->>H: Match against blocked patterns
    H-->>A: BLOCKED: "Force-push overwrites remote history. Use --force-with-lease instead."
    Note over S: Command never reaches shell
```

**Hard stop:** When a command matches a blocked pattern, the command is
not executed (AC-SHOK-001.5). The hook returns an error message
explaining the risk and suggesting a safe alternative. The agent cannot
override the block — it is a harness-level prevention, not a behavioral
suggestion.

### Pre-Commit Verification

Implements REQ-SHOK-002.

This hook injects a PDLC reminder into the agent's context before a
git commit executes. It is advisory, not blocking.

#### PDLC Reminder Content

The pre-commit reminder is a single concise message reminding the agent
to run typecheck, lint, and tests before committing (AC-SHOK-002.2).
Scope adherence and work order traceability are enforced separately by
the acceptance gate skill, not by this hook.

#### Injection Mechanism

```mermaid
sequenceDiagram
    participant A as Agent
    participant H as Hook Engine
    participant S as Shell

    A->>H: Command: "git commit -m 'implement feature'"
    H->>A: INJECT: "PDLC Pre-Commit Reminder: [4 items]"
    A->>S: git commit -m "implement feature"
    Note over S: Commit proceeds normally
```

**Non-blocking (AC-SHOK-002.4):** The reminder is injected as context.
The commit proceeds regardless of whether the agent addresses the
items. This is a deliberate choice — blocking every commit pending
checklist completion would create excessive friction for routine commits.

### Format on Save

Implements REQ-SHOK-003.

This hook runs the project's configured formatter after the agent
modifies a file. It is automatic and silent.

#### Format Mechanism

```mermaid
flowchart TD
    A[Agent modifies file] --> B{Formatter configured for file type?}
    B -->|Yes| C[Run formatter on modified file]
    B -->|No| D[Skip silently]
    C --> E[File formatted]
    D --> E
```

**Silent skip (AC-SHOK-003.2):** If no formatter is configured for the
file type (e.g., no prettier config, or the file is a binary), the hook
skips without error. The agent and user see no output.

**Factory only (AC-SHOK-003.3):** This hook is registered only in the
Factory harness, which has a file-save hook trigger point. Cursor and
Copilot handle formatting through their own editor-level mechanisms.

### Session Context Gathering

Implements REQ-SHOK-004.

This hook fires at session start and gathers project context so the
agent begins with an accurate understanding of project state.

#### Gathered Context

| # | Context Item | Source | Requirement |
|---|-------------|--------|-------------|
| 1 | Git status (uncommitted changes) | `git status --short` | AC-SHOK-004.1 |
| 2 | Current branch | `git branch --show-current` | AC-SHOK-004.1 |
| 3 | Project memory | Factory `memories.md` | AC-SHOK-004.1 |
| 4 | Verify command detection | Scans `package.json`, `pyproject.toml`, etc. | AC-SHOK-004.1 |
| 5 | PDLC reminder | Process discipline prompt | AC-SHOK-004.1 |

**Summary presentation (AC-SHOK-004.2):** The gathered context is
formatted as a structured summary and injected as initial session
context. The agent receives this automatically without the user needing
to brief it.

### Session End Checkpoint

Implements REQ-SHOK-005.

This hook fires at session end and presents a PDLC completion checklist
populated with actual session state.

#### 5-Point PDLC Checklist

| # | Item | Populated With | Requirement |
|---|------|---------------|-------------|
| 1 | Work order completion | Current WO status, tasks done/remaining | AC-SHOK-005.1 |
| 2 | Test execution results | Test counts: passed, failed, skipped | AC-SHOK-005.1 |
| 3 | Uncommitted changes | `git status` output summary | AC-SHOK-005.1 |
| 4 | Documentation updates | Files modified in docs/ during session | AC-SHOK-005.1 |
| 5 | Sync check status | Last sync check result, or "Not run" | AC-SHOK-005.1 |

**State-populated (AC-SHOK-005.2):** Each checklist item shows actual
session state, not generic prompts. "3 tests passed, 1 failed" is
useful; "Did you run tests?" is not.

**Non-blocking (AC-SHOK-005.4):** The checklist is informational. It
does not prevent session termination. This prevents the checkpoint from
becoming a nuisance that users dismiss reflexively.

---

## System Contracts

### Contract: Block Hook Absoluteness

**Parties:** Block hook engine -> Shell executor
**Invariant:** Commands matching blocked patterns shall never reach the
shell for execution.
**Violation behavior:** If a blocked command executes, it indicates a
hook registration failure. The hook system re-validates its registration.
**Requirements:** REQ-SHOK-001 (AC-001.1, AC-001.2, AC-001.3)

### Contract: Hook Ordering

**Parties:** Hook engine -> Hook registry
**Invariant:** When multiple hooks fire at the same trigger point, block
hooks execute before inject hooks.
**Violation behavior:** If an inject hook fires before a block hook at
the same trigger, the ordering is corrected.
**Requirements:** Feature Behavior (Hook Ordering)

### Contract: Cross-Harness Registration

**Parties:** Plugin installer -> Harness hook directories
**Invariant:** The plugin installs exactly 11 hook registrations across
3 harnesses as specified in the registration matrix.
**Violation behavior:** If the installed hook count does not match
the expected count, the installer reports the discrepancy.
**Requirements:** REQ-SHOK-006 (AC-006.1)

### Contract: Non-Blocking Advisory Hooks

**Parties:** Advisory hook -> Agent workflow
**Invariant:** Pre-commit verification and session checkpoints inject
information but do not block the triggering operation.
**Violation behavior:** If an advisory hook blocks an operation, it is
reconfigured as non-blocking.
**Requirements:** REQ-SHOK-002 (AC-002.4), REQ-SHOK-005 (AC-005.4)

---

## Architecture Decision Records

### ADR-SHOK-01: Per-Harness Layout Over Legacy Flat Layout

**Context:** Hooks could use the legacy flat layout (single hooks.json
merged into all harnesses) or the per-harness layout with separate
subdirectories.

**Decision:** Use the per-harness layout with separate `hooks/cursor/`,
`hooks/copilot/`, and `hooks/factory/` subdirectories.

**Rationale:** (1) Hook APIs differ across harnesses — Cursor hooks
use a different configuration format than Factory hooks. (2) Some hooks
are harness-specific (pdlc-format-on-save is Factory only) and should not be
installed in other harnesses. (3) Per-harness layout allows each
harness's hooks to use native configuration formats and script
implementations.

**Trade-off:** More files to maintain (hook config per harness instead
of one merged config). The benefit of harness-native implementation
outweighs the maintenance cost.

**Grounding:** REQ-SHOK-006 (AC-006.2)

### ADR-SHOK-02: Advisory Pre-Commit Over Blocking Pre-Commit

**Context:** Pre-commit verification could block the commit until the
checklist is confirmed, or inject a reminder without blocking.

**Decision:** Inject a PDLC reminder without blocking the commit.

**Rationale:** (1) Blocking every commit pending checklist completion
creates excessive friction for routine commits. (2) The acceptance gate
(from Work Order Execution) provides the actual verification when needed;
the pre-commit hook is a reminder, not a replacement. (3) Developers who
skip the reminder accept the risk of committing unverified code — the
safety net is the acceptance gate, not the pre-commit hook.

**Trade-off:** A developer who ignores the reminder may commit unverified
code. This is mitigated by the acceptance gate, which provides a formal
verification mechanism when the developer is ready.

**Grounding:** REQ-SHOK-002 (AC-002.4)

### ADR-SHOK-03: State-Populated Checklist Over Generic Prompts

**Context:** The session-end checklist could present generic questions
("Did you run tests?") or actual session state ("3 tests passed,
1 failed").

**Decision:** Populate each checklist item with actual session state.

**Rationale:** (1) Generic prompts are routinely dismissed without
thought. (2) State-populated items provide actionable information — "1
test failed" demands attention in a way that "Did you run tests?" does
not. (3) The session-context hook (REQ-SHOK-004) already gathers the
project state needed to populate the checklist.

**Trade-off:** State gathering at session end adds a small latency.
This is acceptable because session-end is not a time-critical operation.

**Grounding:** REQ-SHOK-005 (AC-005.2)

### ADR-SHOK-04: Block via Harness Hook Over Behavioral Rule

**Context:** Dangerous git commands could be blocked by a harness-level
hook (preventing execution) or by a behavioral rule (instructing the
agent not to run them).

**Decision:** Block via harness-level hook for git safety commands.

**Rationale:** (1) Harness-level hooks are structurally enforced — the
command cannot reach the shell regardless of LLM behavior. (2) Behavioral
rules depend on the LLM following instructions, which is probabilistic.
(3) Per the guardrail reliability spectrum, structural enforcement is the
strongest tier and is appropriate for preventing irreversible damage.

**Trade-off:** Harness-level hooks require harness support for command
interception. All three supported harnesses (Cursor, Copilot, Factory)
provide this capability.

**Grounding:** REQ-SHOK-001

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|-------------|-------------------|----------|
| REQ-SHOK-001 | Block Unsafe Git | Full — all ACs addressed |
| REQ-SHOK-002 | Pre-Commit Verification | Full — all ACs addressed |
| REQ-SHOK-003 | Format on Save | Full — all ACs addressed |
| REQ-SHOK-004 | Session Context Gathering | Full — all ACs addressed |
| REQ-SHOK-005 | Session End Checkpoint | Full — all ACs addressed |
| REQ-SHOK-006 | Hook Architecture, Registration Matrix | Full — all ACs addressed |
