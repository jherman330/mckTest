# Feature Blueprint: Git & Code Review Discipline

**Plugin:** `pdlc-agent-guardrails`
**Feature:** Git & Code Review Discipline
**Status:** Draft
**Date:** 2026-03-23

---

## Feature Summary

Git & Code Review Discipline governs two high-trust surfaces of agent
behavior: git write operations and code review feedback. It defines a
two-tier consent model for commits (implicit and explicit), enforces a
sequential commit flow with mandatory change summaries, gates destructive
operations behind explicit confirmation, scopes review findings to the
diff, and classifies findings into a binary severity system (must-fix
vs. observation). The feature is delivered as two reference documents
loaded on-demand by the `pdlc-agent-guardrails` skill when the agent's context
involves git operations or code review.

**Requirements covered:** REQ-GITD-001 through REQ-GITD-008.

---

## Solution Design

### Architecture

Git & Code Review Discipline is not a standalone runtime component. It is
a pair of behavioral reference documents that the `pdlc-agent-guardrails` skill
loads into the calling agent's context when relevant signals are detected.

**Reference documents:**

| Document | Path (relative to skill) | Loaded when |
|---|---|---|
| Git Commit Governance | `../../references/git-commit-governance.md` | Context involves git operations |
| Code Review Scope | `../../references/code-review-scope.md` | Context involves code review |

**Loading mechanism:** The `pdlc-agent-guardrails` skill (at
`plugins/pdlc-agent-guardrails/skills/pdlc-agent-guardrails/SKILL.md`) uses a
relevance table to match context signals to reference files. When a
request involves git operations, `git-commit-governance.md` is loaded.
When a request involves code review, `code-review-scope.md` is loaded.
Both may be loaded simultaneously for compound requests (e.g., "review
these changes and commit them").

**Loading priority:** Git and code review references are domain-specific
and load after the core guardrail references. The full priority order
defined by the skill is:

1. `action-intent-detection.md`
2. `push-back-principles.md`
3. `operational-guardrails.md`
4. `output-self-check.md`
5. `work-evidence.md`
6. `artifact-persistence.md`
7. Domain-specific references (`git-commit-governance.md`,
   `code-review-scope.md`, `session-handoff.md`)

This priority order matters because upstream references constrain
downstream behavior. Action-intent detection classifies the request mode
(ACTION vs. CONSIDERATION) before git governance rules apply.
Push-back principles establish the escalation tiers (Question → Warn →
Refuse) that destructive operation safeguards rely on.

**Interaction with upstream guardrails:**

- **Action Intent Detection** (REQ-GITD-001, REQ-GITD-004): The consent
  model depends on correct mode classification. A "commit this" request
  is ACTION mode with implicit consent. A "should we commit?" request is
  CONSIDERATION mode — the agent analyzes but does not act. Mode
  classification occurs before consent evaluation.
- **Push-Back Principles** (REQ-GITD-004): Destructive operations map to
  the Refuse tier when proceeding would cause irreversible harm, and to
  the Warn tier when the operation is valid but risky. The user retains
  override authority after being informed of the risk.

### Commit Governance

Commit governance is defined in `git-commit-governance.md` and implements
REQ-GITD-001 through REQ-GITD-004.

#### Consent Model

The consent model uses a default-deny posture: the agent assumes it does
not have permission to commit unless a clear signal is present
(REQ-GITD-001).

**Tier 1 — Implicit Consent** (AC-GITD-001.1): A direct git verb in
imperative form grants permission without further confirmation. Recognized
patterns:

- "commit this"
- "push to origin"
- "stage and commit the changes"

The signal is the presence of an unambiguous git verb (`commit`, `push`,
`stage`) in imperative form. No confirmation prompt is generated.

**Tier 2 — Explicit Confirmation** (AC-GITD-001.2, AC-GITD-001.3):
Vague or indirect instructions require the agent to ask before proceeding.
Examples of non-granting phrases:

- "save my work"
- "ship it"
- "wrap this up"
- "we're done"

When intent is ambiguous, the agent defaults to explicit confirmation.
This aligns with the push-back Question tier: a five-second clarification
prevents a five-minute rollback.

#### Sequential Commit Flow

Every commit follows a fixed four-step sequence. No step may be skipped
or reordered (REQ-GITD-002).

```
1. Summarize changes    → files affected, nature of changes
2. Request permission   → yes/no confirmation from user
3. Wait for response    → block until user confirms
4. Commit               → intent-driven commit message
```

- **Step 1** (AC-GITD-002.1): The summary includes files affected and the
  nature of the changes. This gives the user a chance to catch scope
  errors before the commit is recorded.
- **Step 2–3** (AC-GITD-002.2): The agent does not execute the commit
  until it receives an affirmative response following the summary.
- **Step 4** (AC-GITD-003.1, AC-GITD-003.2): The commit message explains
  the *why*, not just the *what*. A reviewer should be able to understand
  the intent of the change without reading the diff.

#### Intent-Driven Commit Messages

Commit messages produced by the agent describe the purpose or motivation
behind the change (REQ-GITD-003). The reference document states the rule
as: "Use a clear, descriptive commit message that explains the *why*,
not just the *what*."

This means:

- **Acceptable:** "Fix race condition in session cleanup that caused stale
  locks under concurrent requests"
- **Not acceptable:** "Update session.py — change cleanup method"

The first message communicates intent (why the change was made). The
second merely restates the diff (what files changed). AC-GITD-003.2
requires the message to be self-sufficient: a reviewer can understand the
change's purpose from the message alone.

### Destructive Operation Safeguards

> **Status**: Deferred — not yet implemented in the git-commit-governance reference. Destructive operation blocking is handled by the pdlc-quality-gates safety hooks.

Destructive operations receive heightened protection that overrides the
normal consent model (REQ-GITD-004).

**Definition:** A destructive operation is a git action that is difficult
or impossible to reverse. The requirement document enumerates:

- Force push (`git push --force`)
- Hard reset (`git reset --hard`)
- Branch deletion (`git branch -D`)

**Safeguard rules:**

1. **Always explicit-consent** (AC-GITD-004.1): The implicit consent
   model does not extend to destructive operations. Even a direct
   imperative ("force push this") requires explicit confirmation.
2. **Risk communication** (AC-GITD-004.2): When requesting confirmation,
   the agent must clearly state the consequences of the operation (e.g.,
   "This will overwrite remote history and may affect other contributors
   who have already pulled this branch").

**Integration with push-back tiers:** Destructive operations map to the
push-back escalation model:

| Scenario | Push-back tier | Behavior |
|---|---|---|
| User explicitly requests destructive op | Warn and Proceed | State risk, request confirmation, proceed if confirmed |
| Destructive op would cause data loss of uncommitted work | Refuse | Explain risk, propose safe alternative (stash/commit first) |
| User overrides after being warned | Yield | Log the override, execute the operation |

### Code Review Protocol

Code review discipline is defined in `code-review-scope.md` and
implements REQ-GITD-005 through REQ-GITD-008.

#### Diff-Scoped Review

The core principle: review only what changed (REQ-GITD-005).

- **In scope** (AC-GITD-005.1): New or modified lines within the
  changeset. These are the lines the agent may flag.
- **Out of scope** (AC-GITD-005.2): Pre-existing code outside the diff.
  The agent does not flag these unless the user explicitly requests a
  broader review.

The scope boundary is the diff itself. If surrounding context is needed
to understand a change, the agent reads the context but does not generate
findings against it.

#### Out-of-Scope Issue Handling

When the agent discovers an issue in code outside the diff during review
(REQ-GITD-008):

1. **Note as follow-up** (AC-GITD-008.1): Record the issue as a separate
   follow-up item, clearly marked as outside the current changeset.
2. **Do not conflate** (AC-GITD-008.2): The follow-up item must be
   visually and logically separated from findings on the current
   changeset. The changeset is evaluated on its own merits.

This ensures that a developer's PR is not held hostage by pre-existing
technical debt they did not introduce.

#### Working Code Presumption

Existing code that functions correctly is presumed correct during review
of unrelated changes, even if the reviewer would have written it
differently. This is a behavioral rule stated in both the requirement
document and `code-review-scope.md`: "If existing code functions
correctly, do not flag it as a problem during review of unrelated
changes."

### Severity Classification

Every review finding is classified into exactly one of two categories.
The categories are mutually exclusive — a finding is never both
(REQ-GITD-006).

#### Must-Fix

Issues in new or modified code that must be resolved before the review
is complete (AC-GITD-006.2):

| Must-Fix Category | Example |
|---|---|
| Bug introduced by the change | Null dereference in new function |
| Security vulnerability in new code | SQL injection in added query |
| Breaking change to existing contract | Removed required field from public API |
| Linter/style rule violation | Violation of project-enforced ESLint rule (AC-GITD-007.2) |

The fourth row bridges REQ-GITD-006 and REQ-GITD-007: style concerns
that violate a project-enforced linter or style rule are promoted from
observation to must-fix.

#### Observation

Issues worth noting but that do not block approval (AC-GITD-006.3):

| Observation Category | Example |
|---|---|
| Style or naming preference | "Consider renaming `x` to `count`" |
| Future improvement opportunity | "This could be extracted to a shared util" |
| Minor convention inconsistency | "Other files use camelCase for this pattern" |

**Non-blocking guarantee** (REQ-GITD-007, AC-GITD-007.1): The agent
shall not block or withhold approval based solely on observations.
Observations are informational. The developer may act on them or not;
either way, the review can be approved.

---

## System Contracts

### Contract: Consent Evaluation

**Input:** User message text.
**Output:** One of `IMPLICIT_CONSENT`, `EXPLICIT_CONFIRMATION_REQUIRED`.

| Condition | Result |
|---|---|
| Direct git verb in imperative form | `IMPLICIT_CONSENT` |
| Vague or indirect instruction | `EXPLICIT_CONFIRMATION_REQUIRED` |
| Ambiguous intent | `EXPLICIT_CONFIRMATION_REQUIRED` |
| Destructive operation (any phrasing) | `EXPLICIT_CONFIRMATION_REQUIRED` |

**Traceability:** REQ-GITD-001 (AC-001.1, AC-001.2, AC-001.3),
REQ-GITD-004 (AC-004.1).

### Contract: Commit Flow Sequence

**Precondition:** Consent evaluated as `IMPLICIT_CONSENT` or user has
provided explicit confirmation.

**Sequence (invariant — no step may be skipped or reordered):**

1. Present change summary (files + nature of changes).
2. Request yes/no confirmation.
3. Block until affirmative response received.
4. Execute commit with intent-driven message.

**Traceability:** REQ-GITD-002 (AC-002.1, AC-002.2), REQ-GITD-003
(AC-003.1, AC-003.2).

### Contract: Review Finding Classification

**Input:** A code review finding with location metadata.

**Decision tree:**

```
Is the finding in new or modified code (within the diff)?
├── No  → Out-of-scope: record as separate follow-up (REQ-GITD-008)
└── Yes →
    Is it a bug, security vulnerability, or breaking contract change?
    ├── Yes → MUST-FIX (REQ-GITD-006, AC-006.2)
    └── No  →
        Does it violate a project-enforced linter or style rule?
        ├── Yes → MUST-FIX (REQ-GITD-007, AC-007.2)
        └── No  → OBSERVATION (REQ-GITD-006, AC-006.3; REQ-GITD-007, AC-007.1)
```

**Traceability:** REQ-GITD-005 through REQ-GITD-008.

### Contract: Reference Loading

**Owner:** `pdlc-agent-guardrails` skill.

| Context Signal | References Loaded |
|---|---|
| Git operation detected | `git-commit-governance.md` |
| Code review detected | `code-review-scope.md` |
| Git operation + code review | Both, in priority order |
| Simple unambiguous request | None (no guardrail overhead) |

**Traceability:** Skill architecture; supports all REQ-GITD requirements
by ensuring rules are present in agent context when needed.

---

## Architecture Decision Records

### ADR-GITD-01: Behavioral References Over Structural Enforcement

**Context:** The push-back principles reference acknowledges a reliability
spectrum: structural enforcement (forced tool sequences) > behavioral
enforcement (checklists, self-checks) > aspirational guidance (prose).
Commit governance and review scoping could theoretically be enforced
structurally (e.g., a pre-commit hook that validates consent, or a tool
wrapper that gates `git commit`).

**Decision:** Implement as behavioral reference documents loaded into
agent context, not as structural tool wrappers.

**Rationale:**

- The `pdlc-agent-guardrails` plugin operates across multiple harnesses
  (Cursor, Copilot, Droid) with different tool APIs. A
  structural wrapper would need per-harness implementation.
- Consent evaluation requires natural language understanding (parsing
  "commit this" vs. "save my work") that cannot be enforced by a simple
  tool gate.
- The on-demand loading mechanism keeps guardrail overhead at zero for
  requests that do not involve git or review operations.

**Consequences:** Compliance depends on the agent correctly applying
loaded reference content. This is a known limitation of behavioral
guardrails. The risk is mitigated by keeping rules concrete and
actionable (specific trigger phrases, explicit flow steps) rather than
abstract.

**Traceability:** REQ-GITD-001 through REQ-GITD-008 (all).

### ADR-GITD-02: Default-Deny Consent Posture

**Context:** The consent model could default to either granting or
denying commit permission.

**Decision:** Default to denied. In the absence of a clear signal, the
agent assumes it does not have permission to commit.

**Rationale:** A false positive (committing without permission) is
significantly more costly than a false negative (asking when permission
was already implied). Unwanted commits pollute history, may include
incomplete work, and erode user trust. An unnecessary confirmation prompt
costs five seconds.

**Traceability:** REQ-GITD-001 (AC-001.3).

### ADR-GITD-03: Binary Severity Classification

**Context:** Many code review systems use three or more severity levels
(critical, major, minor, info). The requirement specifies two: must-fix
and observation.

**Decision:** Use a binary classification. Every finding is exactly one
of must-fix or observation. The categories are mutually exclusive.

**Rationale:** Binary classification eliminates ambiguity about whether
a finding blocks approval. With three+ levels, reviewers and authors
spend time debating whether something is "major" vs. "minor." With two
levels, the question is simple: does this block the review or not? The
linter-rule escalation path (AC-GITD-007.2) handles the edge case where
a style issue has structural backing and should block.

**Traceability:** REQ-GITD-006 (AC-006.1), REQ-GITD-007.

### ADR-GITD-04: Destructive Operations Override Implicit Consent

**Context:** Implicit consent (Tier 1) allows the agent to proceed
without a confirmation prompt for direct git verbs. This could extend to
destructive operations phrased as direct imperatives (e.g., "force push
this").

**Decision:** Destructive operations always require explicit
confirmation, regardless of phrasing. The implicit consent tier does not
apply.

**Rationale:** The asymmetry of consequences justifies the asymmetry of
consent requirements. A normal commit is easily amended or reverted. A
force push can overwrite collaborators' work with no built-in recovery
path. The cost of an extra confirmation is negligible compared to the
cost of an accidental force push.

**Traceability:** REQ-GITD-004 (AC-004.1, AC-004.2).

### ADR-GITD-05: Out-of-Scope Issues as Separate Follow-Ups

**Context:** During diff-scoped review, the agent may notice issues in
surrounding code that is not part of the changeset. Options: ignore
silently, include in the review, or separate into follow-ups.

**Decision:** Note out-of-scope issues as separate follow-up items,
visually and logically separated from in-scope findings.

**Rationale:** Ignoring issues entirely loses potentially valuable
information. Including them in the current review conflates the
developer's changeset with pre-existing debt, making it unclear what the
developer is responsible for. Separation preserves the information while
keeping the current review focused.

**Traceability:** REQ-GITD-008 (AC-008.1, AC-008.2).
