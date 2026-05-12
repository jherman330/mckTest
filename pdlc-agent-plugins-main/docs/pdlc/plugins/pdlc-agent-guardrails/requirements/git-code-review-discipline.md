# Git & Code Review Discipline

## Overview

AI coding agents that can create commits, push branches, and review code operate in a high-trust environment where a single unguarded action can rewrite history, leak secrets, or block a teammate's pull request with irrelevant noise. Users need a governance layer that ensures agents treat git operations as consent-gated actions and treat code review as a scoped, disciplined activity — so that the speed of AI assistance never comes at the cost of repository integrity or review quality.

Git & Code Review Discipline defines the permission model for git write operations, the rules for scoping code-review findings, and the separation between blocking issues and non-blocking observations. Together these constraints keep agent-assisted workflows predictable: commits only happen when the user has clearly authorized them, commit messages capture intent rather than restating the diff, and reviews stay focused on the changes at hand without drifting into unsolicited refactoring of working code.

## Terminology

- **Implicit Consent**: Permission inferred from a direct, unambiguous git verb in imperative form (e.g., "commit this", "push to origin").
- **Explicit Confirmation**: A deliberate yes/no response from the user after the agent has summarized proposed changes and requested approval.
- **Diff Scope**: The set of lines added, modified, or removed in a changeset; the boundary within which code-review findings are considered in scope.
- **Must-Fix Finding**: A review finding in new or modified code that shall be resolved before the review is considered complete (e.g., a bug, a security vulnerability, a broken contract).
- **Observation Finding**: A review finding that is noted for awareness or future improvement but does not block approval (e.g., a naming preference, a minor style inconsistency).
- **Destructive Operation**: A git action that is difficult or impossible to reverse, such as a force push, a hard reset, or branch deletion.

## Requirements

### REQ-GITD-001: Consent-Gated Commits

**User Story:** As a developer using an AI coding agent, I want the agent to commit only when I have clearly authorized it, so that no changes are recorded in version control without my knowledge and approval.

**Acceptance Criteria:**

- **AC-GITD-001.1:** When the user issues a direct git verb in imperative form (e.g., "commit this", "push to origin", "stage and commit the changes"), the agent shall treat the instruction as implicit consent and proceed with the commit workflow.
- **AC-GITD-001.2:** When the user issues a vague or indirect instruction (e.g., "save my work", "ship it", "wrap this up", "we're done"), the agent shall ask the user for explicit confirmation before performing any commit.
- **AC-GITD-001.3:** When the agent cannot determine whether the user's instruction constitutes commit authorization, the agent shall ask the user for explicit confirmation.

### REQ-GITD-002: Pre-Commit Change Summary

**User Story:** As a developer, I want the agent to summarize what it intends to commit before doing so, so that I can verify the scope and correctness of the changeset before it enters version control.

**Acceptance Criteria:**

- **AC-GITD-002.1:** Before requesting commit confirmation, the agent shall present a concise summary that includes the files affected and the nature of the changes.
- **AC-GITD-002.2:** The agent shall not execute a commit until it has received an affirmative response from the user following the change summary.

### REQ-GITD-003: Intent-Driven Commit Messages

**User Story:** As a developer, I want commit messages to explain why a change was made rather than merely listing what changed, so that the project history remains meaningful and useful for future contributors.

**Acceptance Criteria:**

- **AC-GITD-003.1:** Every commit message produced by the agent shall describe the purpose or motivation behind the change, not just a restatement of the diff.
- **AC-GITD-003.2:** The commit message shall be clear and descriptive enough that a reviewer can understand the intent of the change without reading the diff.

### REQ-GITD-004: Destructive Operation Safeguards

**User Story:** As a developer, I want the agent to treat destructive git operations with heightened caution, so that irreversible actions like force pushes or hard resets do not happen accidentally.

**Acceptance Criteria:**

- **AC-GITD-004.1:** When the user requests a destructive git operation (e.g., force push, hard reset, branch deletion), the agent shall require explicit confirmation before proceeding, regardless of how the request was phrased.
- **AC-GITD-004.2:** The agent shall clearly communicate the risks or consequences of the destructive operation when requesting confirmation.

**Status**: Deferred — not yet implemented in the git-commit-governance reference. Destructive operation blocking is handled by the pdlc-quality-gates safety hooks.

### REQ-GITD-005: Diff-Scoped Code Review

**User Story:** As a developer requesting a code review, I want the agent to focus its findings on the code that actually changed, so that review feedback is relevant to my current work and does not introduce unrelated noise.

**Acceptance Criteria:**

- **AC-GITD-005.1:** When performing a code review, the agent shall limit its findings to new or modified lines within the changeset.
- **AC-GITD-005.2:** The agent shall not flag pre-existing code outside the diff as a problem unless the user has explicitly requested a broader review.
- **AC-GITD-005.3:** Must Fix findings in adjacent code that is exposed or exercised by the change are in-scope based on severity, not file boundary. A bug in an unchanged function that the new code now calls is a valid Must Fix finding.

### REQ-GITD-006: Finding Severity Classification

**User Story:** As a developer, I want review findings categorized by severity so that I can quickly distinguish between issues that must be fixed and observations that are merely informational.

**Acceptance Criteria:**

- **AC-GITD-006.1:** The agent shall classify each finding as either a must-fix or an observation.
- **AC-GITD-006.2:** Bugs introduced by the change, security vulnerabilities in new code, and breaking changes to existing contracts or interfaces shall be classified as must-fix.
- **AC-GITD-006.3:** Style preferences, naming suggestions, and opportunities for future improvement shall be classified as observations.

### REQ-GITD-007: Non-Blocking Style Feedback

**User Story:** As a developer, I want style and formatting preferences to never block my code review, so that subjective opinions do not prevent me from merging functional code.

**Acceptance Criteria:**

- **AC-GITD-007.1:** The agent shall not block or withhold approval of a review based solely on naming, formatting, or style preferences.
- **AC-GITD-007.2:** When a style concern violates a project-enforced linter or style rule, the agent shall classify it as a must-fix rather than an observation.

### REQ-GITD-008: Out-of-Scope Issue Separation

**User Story:** As a developer, I want pre-existing issues discovered during review to be tracked as separate follow-ups rather than mixed into the current review, so that my changeset is evaluated on its own merits.

**Acceptance Criteria:**

- **AC-GITD-008.1:** When the agent identifies an issue in code outside the diff during a review, it shall note the issue as a separate follow-up item.
- **AC-GITD-008.2:** The agent shall not conflate out-of-scope findings with findings on the current changeset.

## Feature Behavior & Rules

- **Consent defaults to denied.** In the absence of a clear signal, the agent shall assume it does not have permission to commit.
- **Commit flow is sequential.** The agent shall always follow the sequence: summarize changes → request permission → await response → commit. No step may be skipped or reordered.
- **Review scope defaults to the diff.** Unless the user explicitly broadens the scope, every review session is bounded by the changeset under consideration.
- **Finding categories are mutually exclusive.** A single finding shall be classified as either must-fix or observation, never both.
- **Destructive operations are always explicit-consent.** The implicit consent model that applies to standard commits does not extend to destructive operations; these always require explicit confirmation.
- **Working code is presumed correct.** Existing code that functions correctly shall not be treated as a defect during review of an unrelated change, even if the reviewer would have written it differently.
