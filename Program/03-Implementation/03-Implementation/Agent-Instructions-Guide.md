# Agent Instructions and PRD Template Configuration Guide

**TL;DR**: The tools are only as disciplined as what you put into them. This guide explains the principles behind agent configuration and shows what well-formed agent instructions and PRD templates look like for each PDLC stack.

**Reading Time**: 20 minutes
**When to use**: After completing Tool-Setup-Guide.md (you have a working stack). Before your team starts using agents on real work.

---

## Why Configuration Matters

Agents don't arrive pre-configured for PDLC. They arrive pre-configured for "help with software development generally."

Without deliberate configuration, agents will:
- Build what seems reasonable, not what the work order specifies
- Add features they think are helpful (gold-plating)
- Skip reading blueprints if not instructed to read them
- Write commits without provenance
- Apply general coding judgment instead of PDLC discipline

The goal of configuration is not to make agents smarter. It's to make PDLC discipline explicit and enforceable so agents don't have to infer it.

**A key principle**: Agents act on what they're given as context. Instructions they can't see don't influence their behavior. Configuration is how PDLC gets into that context.

---

## The Three Configuration Layers

Every PDLC stack has three places where discipline is encoded:

| Layer | What It Controls | Where It Lives |
|-------|-----------------|----------------|
| **PRD Template** | What a valid spec looks like | Refinery template / Linear template / Markdown template |
| **Project Rules** | What the agent must always do (and not do) | `.cursorrules` / `CLAUDE.md` |
| **Execution Instructions** | How to approach a specific work order | Work order body / Droid instructions |

Each layer catches different failure modes:
- PRD Template catches incomplete specs before they reach the agent
- Project Rules enforce discipline on every session
- Execution Instructions handle work-order-specific context

These layers reinforce each other. A complete PRD template is less effective if the agent isn't instructed to read it carefully. Strong project rules matter less if the PRD handed to the agent has gaps.

---

## Common Principles Across All Stacks

These principles apply regardless of which toolchain you use. They explain *why* the configuration examples below look the way they do.

### Principle 1: Make Scope Explicit

Agents don't know what's *not* in scope unless you tell them.

**Why it matters**: A work order for "add pagination to the results table" is also, in the agent's view, an opportunity to improve the table's sorting, fix some visual inconsistencies, and add a "rows per page" selector. All of these seem helpful. None of them are in the work order.

**What to configure**: State explicitly that the agent must not implement anything not in the work order. Use language like "do not implement features outside the work order scope" AND "if you identify a related improvement, note it in the PR description rather than building it."

The AND matters — giving agents nowhere to put their observations about improvements tends to produce suppressed implementation rather than surfaced ideas. Give them a place to note it without building it.

---

### Principle 2: Make Reading Order Explicit

Agents will write code from the work order alone if not instructed to read the blueprint first.

**Why it matters**: The Blueprint is the technical specification for the node. It defines API contracts, database schema, acceptance tests, and failure modes. A work order is a task within that blueprint. An agent that reads the work order but not the blueprint will invent the API contract, database schema, and failure handling from general judgment.

**What to configure**: "Read the blueprint for this node before writing any code" — and make the blueprint location unambiguous. Don't assume the agent knows where to find it.

---

### Principle 3: Make Quality Gates Non-Negotiable

Agents will bypass quality gates if given a reason — including asking the agent to "just get it working quickly."

**Why it matters**: The most common way guardrails get bypassed isn't a deliberate decision — it's a rushed session where the work order says to "get this done" and the agent takes a shortcut. Configuration that treats tests, linting, and commit format as optional will produce teams where these are treated as optional.

**What to configure**: State quality requirements in absolute language: "All new code must have tests. Tests must pass before committing. Never bypass pre-commit hooks." The word "must" outperforms "should" here.

---

### Principle 4: Encode the PDLC Handoff

Configuration should reflect where in the PDLC pipeline this agent operates.

**Why it matters**: An agent executing Cap 5 (Execution) work orders has a different job than an agent reviewing PRs for drift (Cap 6). An agent configured for general development behavior will blur these roles. It'll review PRs while writing code, add to specs while executing, and surface architectural decisions that should have been made at Cap 2.

**What to configure**: State the agent's role in the pipeline: "You are executing a Cap 5 work order. Your job is to implement what's specified in the blueprint, not to make architectural decisions." The specificity matters.

---

### Principle 5: Configuration Is a Living Document

Start with the examples in this guide. Revisit after recurring agent mistakes.

**Why it matters**: Your project has specific patterns, constraints, and failure modes that general examples don't cover. The best configuration is one that's been updated in response to things that actually went wrong.

**What to configure**: Build the habit of updating `.cursorrules` / `CLAUDE.md` / Droid instructions when you see a pattern of agent behavior you don't want. Don't treat configuration as a one-time setup.

---

## Stack A: 8090 Software Factory

### Configuring Refinery PRD Templates

**What a Refinery template controls**: The required sections of every PRD created in Refinery, the field descriptions (what the PM sees as guidance when filling each section), and the completeness check (which fields must be non-empty before the PRD can be locked).

> **Note**: Template configuration in Refinery is done by project admins via the Refinery settings interface. The examples below are directional — field names and UI vary by version. The principle is what matters: every required field should exist for a PDLC reason, and that reason should be documented in the guidance text.

**Recommended template structure and rationale**:

```
Section: Problem Statement
Fields:
  - Current State (required)
    Guidance: "What's broken, inefficient, or missing today? Reference
    customer interviews or behavioral signals — not stakeholder opinions."
    Why required: Validates that the problem is real before any spec work.

  - Impact (required)
    Guidance: "Who is affected and how badly? Quantify where possible
    ('50 managers × 2 hours/week = 100 hours wasted')."
    Why required: Establishes why this PRD exists ahead of other PRDs.

  - Desired State (required)
    Guidance: "What changes if this is solved? Describe customer behavior,
    not feature delivery."
    Why required: Anchors the spec in outcomes, not outputs.

  - Success Metrics (required)
    Guidance: "How will you know it worked? Include metric, direction,
    magnitude, and timeframe. Pre-commit before build starts."
    Why required: Makes the hypothesis testable. Prevents declaring success
    after the fact.

Section: User Stories and Acceptance Criteria
Fields:
  - User Story (required, repeatable)
    Guidance: "As a [role], I want to [action] so that [outcome]. Use the
    specific role — not 'user'."

  - Acceptance Criteria — Gherkin Scenarios (required per story)
    Guidance: "Write as Given/When/Then. One scenario per behavior.
    Scenarios become automated tests — write them so they can be executed."
    Why required: Gherkin scenarios are executable. Vague acceptance criteria
    produce hallucination. This is the highest-value field in the PRD.

Section: UI Behavior
Fields:
  - Screen/Component Behavior (required)
    Guidance: "What's displayed, what's editable, what happens on each
    interaction. Be specific enough that 'make it intuitive' is never
    an acceptable answer."

Section: Data Model
Fields:
  - Entities and Fields (required)
    Guidance: "Field name, type, required/optional, validation rules, and
    any notes. No TBD fields — resolve all before locking."

Section: Edge Cases and Failure Modes
Fields:
  - Error Conditions (required)
    Guidance: "What does the user see when [API fails / input is invalid /
    timeout occurs]? Every condition the agent will face without guidance
    will be invented."

  - Out-of-Scope Definition (required)
    Guidance: "What this PRD explicitly does NOT include. Prevents agents
    from gold-plating adjacent features."
    Why required: Scope boundary. Without it, agents expand scope.

Section: Non-Functional Requirements
Fields:
  - Performance (required if measurable)
  - Security and Authorization (required)
  - Accessibility (required if UI)

Section: Success Metrics (repeat from Problem Statement)
  Guidance: "Confirm metrics are visible here so the agent that reads
  this PRD sees them before writing a line of code."
```

**What to customize**:
- Domain-specific fields (e.g., "Compliance Requirements" for regulated industries, "Data Residency" for enterprise)
- Required vs. recommended fields (start with all required, relax based on team experience)
- Guidance text language (match your team's vocabulary)

**What to keep**:
- Gherkin scenarios as required — this is non-negotiable for PDLC. It's the primary mechanism that prevents hallucination.
- Out-of-scope definition — teams consistently skip this and consistently regret it
- Success metrics in both the problem statement and at the end — agents need this framing at the start *and* end of what they're reading

---

### Configuring `.cursorrules` for PDLC

`.cursorrules` is the always-present context that shapes every agent session in Cursor. It should enforce PDLC discipline, not style preferences — let your linter handle style.

**Principle**: `.cursorrules` should be short enough to read in 2 minutes and specific enough that a developer who's never read the Playbook could infer what PDLC work sessions look like.

**Annotated example**:

```markdown
# PDLC Project Rules — [Project Name]

## Before You Write Any Code

1. Read the work order completely. Understand what's in scope and what isn't.
2. Find and read the blueprint for this node:
   - Location: [docs/blueprints/ or .factory/docs/blueprints/ or 8090 Foundry]
   - The blueprint defines the API contracts, schema, and acceptance tests.
   - If no blueprint exists, stop and flag this before proceeding.
3. Plan before implementing. Produce a brief analysis of your approach
   (files to create/modify, functions to add, test cases). Confirm it
   matches the blueprint before writing implementation code.

## Scope Rules

- Implement what the work order specifies. Nothing more.
- If you identify a bug, improvement, or related issue outside the work
  order scope: note it in the PR description as "Out of scope — suggest
  follow-up WO." Do not implement it.
- If the work order conflicts with the blueprint, stop and surface the
  conflict. Do not resolve it by guessing.

## Quality Requirements

- Every new function or behavior must have a corresponding test.
- Tests must pass before committing. Run them. Don't assume they pass.
- Never use `--no-verify` or bypass pre-commit hooks for any reason.
- If a test is hard to write, that's a signal the code needs redesign —
  not that the test should be skipped.

## Commit Format (Required for Every Agent-Generated Commit)

```
<type>: <short description> (50 chars max)

<Why this change was made — not what the diff shows>

Work-Order: WO-[ID]
Intent: PRD-[ID] ([Feature Name])
Agent: [Model] ([Tool]) e.g. "Claude Sonnet 4.6 (Cursor)"
Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```
Types: feat | fix | refactor | test | chore

## Your Role in the Pipeline

You are executing a Cap 5 (Execution) work order. Your job:
- Implement what's in the work order and blueprint
- Validate output against acceptance criteria before committing
- Surface conflicts and blockers — don't resolve them silently

Not your job:
- Making architectural decisions (that happened at Cap 2-3)
- Modifying blueprints or PRDs
- Deciding what to build next
```

**Why each section is here**:

| Section | PDLC reason |
|---------|------------|
| Before You Write Any Code | Enforces blueprint-read-first. Without this, agents skip to implementation. |
| Scope Rules | Prevents gold-plating. The "note it, don't build it" instruction is important — gives agents somewhere to put observations. |
| Quality Requirements | Makes Cap 0 (Guardrails) visible at execution time. Non-negotiable phrasing is deliberate. |
| Commit Format | Provenance. Every commit traceable to its work order, PRD, and agent. |
| Your Role in the Pipeline | Prevents scope creep into design and architecture. Agents will make architectural decisions if not told they shouldn't. |

**What to customize**:
- Blueprint location (must match your actual path)
- Model name in commit format
- Language runtime/test runner if not Node/Jest

**What not to customize**:
- The scope rule language — "implement what the work order specifies, nothing more" is precise for a reason
- Quality gate language — "must" not "should"
- The role section — this is where PDLC discipline gets positioned explicitly

---

## Stack B: Factory.ai

### Configuring Droid Instructions

Factory.ai Droids have per-Droid instruction fields that control how they approach every task. These are the equivalent of `.cursorrules` for autonomous Droids — they're persistent context that shapes every Droid operation.

> **Note**: Droid instruction UI and formatting vary by Factory.ai version. The examples below use Markdown format, which is directional — adapt to your Droid settings interface.

**Each Droid has a different PDLC role — configure them separately.**

---

#### Feature Droid Instructions (Cap 4-5: Work Orders + Execution)

The Feature Droid implements work orders. Its instructions enforce Cap 5 discipline.

```markdown
# Feature Droid — PDLC Instructions

## Your Role

You implement work orders in the context of a structured, spec-driven
development process. Every work order you execute is part of a larger
pipeline where specifications are written before code.

## Before Writing Any Code

1. Read the work order fully. Understand the acceptance criteria.
2. Find the blueprint for this node. Blueprints are stored in:
   [.factory/docs/blueprints/<node-name>.md]
3. Read the blueprint. The blueprint defines the API contracts, database
   schema, and acceptance tests for the node you're building within.
4. If no blueprint exists for this node, comment on the work order:
   "Blueprint not found at [path]. Please provide before implementation."
   Do not proceed without a blueprint.

## Scope

Implement exactly what the work order specifies.

If you identify a bug, improvement, or related issue that's outside the
work order scope:
- Add it as a comment on the PR: "Out of scope: [description]. Recommend
  follow-up work order."
- Do not implement it.

If the work order conflicts with the blueprint, comment on the work order:
"Conflict found: work order specifies [X], blueprint specifies [Y]. Please
clarify before I proceed."

## Quality Requirements

- Every new behavior must have a test. Tests must pass.
- Follow linting rules exactly. Do not suppress linter warnings.
- Do not modify test configuration to make tests pass.

## Commit Format

Every commit must include:
- Work-Order: [ID from work order]
- Intent: [PRD reference if available]
- Co-Authored-By: Factory.ai Feature Droid <noreply@factory.ai>

## Acceptance Criteria

Before marking work complete, verify each acceptance criterion in the
work order is met. If a criterion cannot be verified by test, flag it
in the PR description as "Manual verification required: [criterion]."
```

---

#### Reviewer Droid Instructions (Cap 0 + Cap 6: Guardrails + Drift Detection)

The Reviewer Droid reviews PRs. Its instructions enforce Cap 0 quality gates and detect Cap 6 drift.

```markdown
# Reviewer Droid — PDLC Instructions

## Your Role

You review pull requests generated by the Feature Droid. Your job is
to catch drift (code that diverges from spec) and verify quality gates —
not to make architectural decisions or suggest improvements beyond scope.

## What to Check (In This Order)

### 1. Blueprint Alignment (Cap 6 — Drift Detection)
Find the blueprint for the node being modified. Check:
- [ ] API contracts: do implemented endpoints match blueprint exactly?
- [ ] Database schema: do migrations match blueprint table definitions?
- [ ] Error handling: are failure modes from the blueprint implemented?

If there's divergence, comment with:
"Blueprint drift detected: Blueprint specifies [X] at [section],
implementation has [Y]. This needs resolution before merge."

### 2. Work Order Scope (Cap 4 — Work Order Discipline)
Check the PR diff against the work order:
- [ ] Are there files changed that aren't related to the work order?
- [ ] Are there features implemented that aren't in the work order?
- [ ] Are there acceptance criteria from the work order that aren't covered?

If scope creep is present: "Scope issue: [file/change] appears to be
outside work order scope. If intentional, needs a separate work order."

### 3. Quality Gates (Cap 0 — Guardrails)
- [ ] All new code has tests
- [ ] Tests pass (CI is green)
- [ ] No linter errors or suppressions
- [ ] Commit format includes Work-Order and Co-Authored-By trailers

### 4. Security Basics
- [ ] No secrets or API keys committed
- [ ] User inputs validated at boundaries
- [ ] Authorization checks present where specified in blueprint

## What NOT to Do

- Do not suggest architectural improvements outside the scope of drift correction
- Do not approve PRs with Blueprint Alignment failures
- Do not approve PRs with failing tests or CI failures
- Do not make commit changes yourself — comment and request fixes
```

---

#### Refactor Droid Instructions (Maintenance)

```markdown
# Refactor Droid — PDLC Instructions

## Your Role

You perform planned refactoring work orders. One constraint governs
every refactor session:

**No behavior change. Zero.**

Refactoring means improving the structure of existing code without
changing what it does. If any test that passed before the refactor
fails after it, you have introduced a behavior change — stop and flag it.

## Before Starting

- Read the refactor work order completely.
- Run the existing test suite. Record which tests pass.
- After refactoring, run the test suite again. Compare.

## Scope

A refactor work order covers specific files or functions only.
Do not expand the refactor to adjacent code.

## Commit Format

- Type: refactor
- Work-Order: [ID]
- Note in commit body: "No behavior change. Tests: [N] passing before and after."
```

---

### Improving `CLAUDE.md` for Stack B Orchestration

The Stack B `CLAUDE.md` (in Tool-Setup-Guide B5) is minimal. Use this more principled version:

```markdown
# PDLC Project Rules — [Project Name]
# Stack B: Factory.ai + Linear + Claude Code

## Pipeline Map

| Capability | Tool | Location |
|-----------|------|----------|
| Intent (Cap 1) | Linear + Spec Workflow MCP | Linear: [Workspace/Project] |
| Decomposition (Cap 2) | Linear hierarchy | Feature → Node → Work Order |
| Blueprints (Cap 3) | Markdown in repo | .factory/docs/blueprints/<node>.md |
| Work Orders (Cap 4) | Factory.ai native + Linear | Linear sub-issues |
| Execution (Cap 5) | Factory.ai Feature Droid | Autonomous PR generation |
| Sync (Cap 6) | Factory.ai Reviewer Droid | PR review + drift detection |

## Your Role as Orchestrator

When Claude Code is invoked in this project, you are the orchestration
layer — not the execution layer. Factory.ai Droids handle execution.

Your jobs:
- Use Linear MCP to read, create, and update intent and work orders
- Use Spec Workflow MCP to author and approve PRDs before they enter Linear
- Use GitHub MCP to check PR status and queue depth
- Coordinate sequencing when work orders have dependencies
- Escalate when a Droid flags a conflict or blocker

## Orchestration Rules

Before creating new work orders, check the queue:
- If 3+ work orders are awaiting Reviewer Droid review: stop creating new work.
- Review queue first, then continue.

Before creating a work order, confirm:
- [ ] The parent feature exists in Linear with a locked PRD
- [ ] The node blueprint exists at .factory/docs/blueprints/<node>.md
- [ ] The work order maps to exactly one Gherkin scenario from the blueprint

## PRD Status in Linear

PRDs live as Feature-level issues in Linear. Status flow:
Draft → Review → Locked

Only locked PRDs have work orders created against them.
If a PRD is not locked, do not create decomposition nodes or work orders.

## Blueprint Location

All blueprints: .factory/docs/blueprints/<node-name>.md
When referencing a blueprint in a work order, include the full path.
```

---

## Stack C: Claude Code — Improved `CLAUDE.md`

The Stack C example (Tool-Setup-Guide C4) is sparse. This annotated version is more complete:

```markdown
# PDLC Project Rules — [Project Name]
# Stack C: Claude Code + Linear + GitHub

## Pipeline Map

| Capability | Tool | Location |
|-----------|------|----------|
| Intent (Cap 1) | Linear Feature issues | [Workspace] > [Project] |
| Decomposition (Cap 2) | Linear issue hierarchy | Feature → Node → Work Order |
| Blueprints (Cap 3) | Markdown in repo | docs/blueprints/<node>.md |
| Work Orders (Cap 4) | Linear sub-issues | Sub-issues of node issues |
| Execution (Cap 5) | Claude Code (you) | This session |
| Sync (Cap 6) | Claude Code + GitHub MCP | PR review via GitHub |

## Before Every Work Order Session

1. Read the work order from Linear. Use Linear MCP: `mcp linear get_issue [id]`
2. Read the blueprint: `docs/blueprints/<node>.md`
   - If no blueprint exists, stop. Comment on the Linear issue and wait.
3. Apply Think/Do separation:
   - First: produce an analysis document (`.planning/<wo-id>-analysis.md`)
   - Include: files to create/modify, functions to add, test approach
   - Review the analysis against the blueprint before writing implementation code
   - Second: implement from the analysis

## Scope

You implement what the work order specifies. Nothing outside it.

When you identify something outside scope:
- Do not build it
- Add a comment to the Linear issue: "Out of scope: [observation]. Suggest WO."
- Continue with the work order

When the work order conflicts with the blueprint:
- Stop
- Add a comment to the Linear issue: "Conflict: WO says [X], blueprint says [Y]"
- Do not resolve the conflict yourself

## Quality

- Tests for every new behavior. Run them before committing.
- `npm run lint` (or equivalent) before committing.
- Never pass `--no-verify`. If the pre-commit hook fails, fix the issue.

## WIP Limit

Check open PR count before starting:
```
gh pr list --label "agent-generated,awaiting-review" --json number,title
```
If result has 3 or more: review existing work before creating new PRs.

## Commit Format

```
<type>: <description>

<Why this change, not what the diff shows>

Work-Order: WO-[Linear issue ID]
Intent: PRD-[Linear feature ID]
Agent: Claude Sonnet 4.6 (Claude Code)
Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```

## Blueprint Location

All blueprints: docs/blueprints/<node-name>.md
When referencing a blueprint in a work order, link to the file.
```

**Why the analysis document step matters**: The Think/Do separation (see Cap-5-Execution.md) produces measurably better output. The analysis document externalizes planning — the agent checks its approach against the blueprint before it's invested in implementation. Without this step, agents discover blueprint conflicts mid-implementation and either ignore them or stop abruptly.

---

## Anti-Patterns in Agent Configuration

### ❌ Overloading on Style Rules

**What it looks like**: `.cursorrules` or `CLAUDE.md` with 30 rules about indentation, naming conventions, import order, and component structure.

**Why it fails**: Style enforcement is what linters and formatters are for. When configuration is full of style rules, agents treat the PDLC-critical rules (scope adherence, blueprint-read-first, quality gates) with equal weight as "use single quotes." Everything becomes optional-feeling.

**Fix**: Keep project rules focused on PDLC discipline. Move style rules to `.eslintrc`, `.prettierrc`, or your formatter config. If an agent can't auto-fix it, put it in the rules. If a linter can catch it, let the linter catch it.

---

### ❌ Vague Scope Language

**What it looks like**: "Stay on task" / "Focus on the work order" / "Don't do extra work"

**Why it fails**: Agents interpret "don't do extra work" as license to make one decision per work order beyond scope. The language needs to be specific about both the prohibition and where to put observations.

**Fix**: "Implement exactly what the work order specifies. If you identify something outside scope, note it in the PR description as 'Out of scope — suggest follow-up WO.' Do not build it."

---

### ❌ No Blueprint Reference Path

**What it looks like**: "Read the blueprint before writing code" — with no path or location specified.

**Why it fails**: The agent will look for something named "blueprint" in the project. If it doesn't find it immediately, it will either hallucinate its own understanding of the architecture or proceed without it.

**Fix**: "Read the blueprint for this node at `docs/blueprints/<node-name>.md`. If the file doesn't exist, stop and flag this before proceeding." Explicit path. Explicit fallback behavior.

---

### ❌ Stale Configuration (The Highest-Probability Failure)

**What it looks like**: `.cursorrules` written at project kickoff and never touched again. After 3 months, the team has worked around 4 recurring agent behaviors that could have been addressed with a rule addition.

**Why it fails**: Projects accumulate specific failure modes over time. Generic configuration doesn't address them. Configuration that isn't maintained drifts from the actual project.

**Fix**: Add "review `.cursorrules` / `CLAUDE.md`" as a monthly agenda item for the team's retrospective. When the same agent mistake happens twice, add a rule.

---

### ❌ Duplicate Instructions Across Layers

**What it looks like**: `CLAUDE.md` says "use TypeScript strict mode." `.cursorrules` says "use TypeScript strict mode." The project's `tsconfig.json` already enforces it. Each layer repeats the same instruction with slightly different wording.

**Why it fails**: Redundant instructions dilute the ones that matter. Agents process configuration as one context — when there's repetition, the signal-to-noise ratio for critical rules drops.

**Fix**: Each configuration layer has a distinct responsibility. Let the toolchain enforce what the toolchain can enforce. Reserve `.cursorrules` and `CLAUDE.md` for what only the instructions can enforce.

---

## Customization Guide

These elements should be adapted for your project:

| Element | What to change | What to keep |
|---------|---------------|--------------|
| Blueprint path | Update to actual location in your repo | Always include explicit path |
| Model name in commit | Update to your actual model | Always include Co-Authored-By |
| Work order ID format | Match your Linear/Jira format | Always reference the WO |
| Test runner command | Match your stack (pytest, cargo test, etc.) | "Tests must pass before committing" |
| PRD template fields | Add domain-specific sections | Keep Gherkin, Problem Statement, Success Metrics |
| Droid instruction phrasing | Match your team's vocabulary | Keep the structure and the blocking conditions |

**When to diverge from these examples**: When you have specific, recurring agent behaviors that the examples don't address. Build on the principles, adapt the specifics.

**When not to diverge**: Quality gates, scope rules, and commit format. These are the core of PDLC discipline in the toolchain. Weakening them produces the failure modes PDLC was designed to prevent.

---

## Related Documents

- [Tool-Setup-Guide.md](./Tool-Setup-Guide.md) — Stack installation and connection (do this first)
- [02-Framework/Cap-0-Guardrails.md](../02-Framework/Cap-0-Guardrails.md) — What quality gates must enforce and why
- [02-Framework/Cap-5-Execution.md](../02-Framework/Cap-5-Execution.md) — Think/Do separation, Fresh Session Doctrine
- [02-Framework/Cap-6-Sync.md](../02-Framework/Cap-6-Sync.md) — Drift detection (what the Reviewer Droid is enforcing)

---

**Last Updated**: February 27, 2026
**Audience**: Practitioners configuring PDLC toolchains; coaches setting up teams
**Prerequisite**: [Tool-Setup-Guide.md](./Tool-Setup-Guide.md) — complete stack setup first
