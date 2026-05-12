---
name: pdlc-implementation-authoring
description: |
  Decompose specifications into atomic work items as local PDLC files.
  Triggers: "plan work items", "plan feature", "decompose specification",
  "generate work items", "create work items", "implementation planning",
  "implementation authoring".
disable-model-invocation: false
---

# Implementation Authoring

Decompose technical specifications into atomic, independently executable work
items following PDLC Implementation-phase conventions.

Work items are downstream of specifications, which are downstream of
requirements. Always read the corresponding specification (and optionally the
requirement) as input context before generating work items.

---

## What Is a Work Item?

A work item is an atomic unit of implementation work scoped for a single
agent to complete in one session. Each work item traces to a specification
(how) and requirement (what/why), and produces a single commit.

The key invariant: the system must remain runnable after every work item
is merged. Work items are sequenced so each builds on merged predecessors
without depending on uncommitted work.

---

## Work Item Structure

When drafting or repairing the work item body, load
`../_references/pdlc-artifacts/templates/work-item.md`.

Required sections: Summary, In Scope, Out of Scope, Requirements,
Specifications, Dependencies, E2E Acceptance Tests, and Technical Notes.

### Description Guidelines

- Clearly answer: "What is being built or changed?"
- State the outcome this work item enables.
- Focus on value and system impact, not background explanation.
- Copy requirements and acceptance criteria VERBATIM — do not modify
  wording.
- Name the source specification(s) that inform implementation.

---

## Conventions

### Coverage IDs

Coverage IDs trace work items back to the requirements they satisfy:

| Format | Purpose | Example |
|--------|---------|---------|
| `COV_CHK_001` | Work item covers requirement CHK-001 | In description body |
| `@COV_CHK_001` | Mention in Specification Composition sections | Cross-document reference |

Include coverage IDs in the work item's Technical Notes section to create
an explicit traceability chain: Requirement → Specification → Work Item.

### Test Paths

Use the project's supplied or inferred test root for E2E file paths. If the
test location is unknown, write `<test-root>/...` and keep the `COV_*` IDs as
the portable PDLC anchor.

### Sequencing Rule

Sequence work items so the system remains runnable after each one:

1. Database migration → system runs (table exists, unused)
2. API endpoint → system runs (endpoint works, no UI calls it)
3. UI component → system runs (feature complete)

### Dependency Declaration

For each work item, explicitly state:

- **Requires**: Work items that must be MERGED before this one starts
- **Blocks**: Work items that cannot start until this one is merged

Never create implicit dependencies. Never assume work from other work
items is available unless explicitly declared.

---

## Scoping Rules

These rules are mandatory when generating work items. Violations produce
poorly scoped work that causes drift, rework, and failed implementations.

### Rule 1: Single Responsibility

Each work item does ONE thing. Apply this test:

> "Can I describe this work item in one sentence without using 'and'
> or 'also'?"

- YES → properly scoped
- NO → split it

### Rule 2: YAGNI

Scope work items to implement ONLY what the specification specifies. Never
add error handling beyond what's specified, abstractions for hypothetical
future needs, helper utilities that "might be useful", or refactoring of
adjacent code.

If it's not in the specification, it's not in the work item.

### Rule 3: Atomicity

One work item = one commit = one reviewable change.

The executing agent must be able to complete the work item and commit
without depending on uncommitted work from other work items.

### Rule 4: Size Constraints

Scope each work item to:

- Touch a maximum of 5-7 files
- Be completable in under 45 minutes of agent execution time
- Have a single, verifiable outcome

If a work item exceeds these limits, split it.

---

## Splitting Strategies

### Vertical Slice (Preferred)

Slice features end-to-end rather than by layer:

CORRECT:
- WI: Basic user registration (minimal form + API + DB insert)
- WI: Add email format validation (frontend + backend)
- WI: Add password strength validation (frontend + backend)

INCORRECT:
- WI: Create all user database models
- WI: Create all user API endpoints
- WI: Create all user UI components

### By Operation

For CRUD features, split by operation:
- WI: Implement Create operation
- WI: Implement Read/List operations
- WI: Implement Update operation
- WI: Implement Delete operation

### By Safety

For risky or complex changes:
- WI: Add new implementation behind feature flag (flag OFF)
- WI: Enable feature flag, deprecate old path
- WI: Remove old implementation

---

## Scope Boundary Enforcement

### Include in Work Item Scope

- Implementation of ONE feature slice
- Tests for that specific implementation
- Direct documentation updates
- Schema migrations required for THIS work item only

### Exclude from Work Item Scope

- Refactoring code outside the specified files
- Adding functionality not in the specification
- Performance optimizations not explicitly requested
- Code cleanup unrelated to the change
- "Nice to have" improvements

### Handling Scope Discovery

When generating work items, if additional work is identified beyond the
specification:

1. Do NOT expand work item scope
2. Create a SEPARATE work item for discovered needs
3. Add it to the backlog or dependency chain as appropriate
4. Note the discovery in the new work item's context

---

## Example

Load `../_references/pdlc-artifacts/examples/e-commerce-work-item.md` only
when work item granularity, coverage IDs, or sequencing examples are needed.

---

## Validation Checklist

Before finalizing any work item, verify ALL of these:

- [ ] Describable in one sentence without "and"?
- [ ] Modifies 7 or fewer files?
- [ ] Completable in under 45 minutes of agent time?
- [ ] System runnable after completion?
- [ ] No dependencies on uncommitted work?
- [ ] Acceptance criteria specific and testable?
- [ ] No scope creep (only specification-specified work)?
- [ ] YAGNI respected?
- [ ] Coverage IDs present (COV_{PREFIX}_{NNN})?

If ANY check fails, revise or split before finalizing.

### Beat Completeness And Dimensional Scoring

Load `../_references/pdlc-artifacts/beat-taxonomy.md` and
`../_references/pdlc-artifacts/engineering-dimensions.md` when performing a
formal quality pass. Mandatory vocabulary stays inline: missing
`scope_bounded`, `requirement_linked`, `specification_referenced`, or
`test_specified` is Critical; missing `dependency_declared` is Significant;
Atomicity below 5 means split the work item.

---

## Local Files as Working Memory

Local work item plan files under `<docs-root>/` track planned decomposition
alongside the codebase.

```
Implementation (work items)  ←→  Local files in <docs-root>/  ←→  Code
```

---

### When to Challenge

| Trigger | Response |
|---------|----------|
| Specification is too thin to decompose (missing component blocks, no contracts, only narrative) | Ask: "This specification lacks implementation detail. Should I proceed with assumptions, or would you like to flesh out the specification first?" |
| Feature scope would produce >15 work items | Ask: "This decomposes into {N} work items. Should the feature be split into smaller features first?" |
| Work item would touch >7 files | Warn: "This work item spans {N} files. Should I split it further?" |
| Circular dependencies detected in work item graph | Warn: "Work items {A} and {B} have a circular dependency. Propose: extract shared concern into a separate WI." |

> If `pdlc-agent-guardrails` is installed, central push-back principles
> are available at
> `../_references/pdlc-agent-guardrails/push-back-principles.md`.

---

## Workflows

### Generate Work Items from Specification

Trigger: "plan work items for ...", "decompose specification ...",
"generate work items"

1. **Read the specification** — the primary input from local `<docs-root>/`.
2. **Read the requirement** — for acceptance criteria and scope context
   from local docs.
3. **Verify specification currency** — compare REQ-IDs referenced in the
   specification against the current FRD. If the FRD contains requirements
   not addressed in the specification, or if referenced REQ-IDs no longer
   exist in the FRD, warn the user that the specification may be stale and
   ask whether to proceed or update the specification first. Skip this check
   if no FRD exists (the user may be working specification-first).
4. **Gather additional context**: codebase analysis, user conversation,
   existing local work item plans if any.
5. **Decompose** the specification into atomic work items following the
   Scoping Rules and Splitting Strategies above
6. **Write draft** to `.agents/work/YYYYMMDD_HHMM-implementation-<feature-slug>.md`
7. **Present draft** to user. Do not proceed without approval.
8. **On approval**, write each approved work item to
   `<docs-root>/implementation/work-items/<feature-slug>-wi-<N>-<short-slug>.md`
   (one file per work item)

### Reconcile Back Drift (implementation → work items)

Trigger: "reconcile work items", "back drift implementation"

1. **Inventory**: scan
   `<docs-root>/implementation/work-items/*-wi-*-*.md` (or
   `<docs-root>/*/implementation/work-items/*-wi-*-*.md` when scope
   subdirectories are used) and `.agents/work/*-implementation-*.md` for
   local work item plans. List them.
2. **User selects scope**: which features to analyze.
3. **Analyze**: compare the selected work item plans against the current
   codebase. Use inference to identify completed work, scope changes,
   and new work discovered during implementation.
4. **Generate gap analysis** →
   `.agents/work/YYYYMMDD_HHMM-drift-implementation-<slug>.md` with sections:
   Executive Summary, Completed Work, Scope Changes, New Work Discovered,
   Proposed Updates.
5. **On approval**, update the local work item plan files.

### Local File Conventions

- **Drafts**: `.agents/work/YYYYMMDD_HHMM-implementation-<feature-slug>.md`
- **Persistent**: `<docs-root>/implementation/work-items/<feature-slug>-wi-<N>-<short-slug>.md`
  (one file per work item)

---

## Anti-Patterns

| Anti-Pattern | Do Instead |
|---|---|
| Kitchen Sink WI ("implement registration with validation, error handling, email confirmation, and analytics") | Split into 4+ focused work items |
| Refactor Bundling ("add search and refactor query utilities") | Separate WIs: refactor first, then add search |
| Future-Proofing ("build API to support pagination, filtering, sorting we'll need later") | Build only what's needed now |
| Implicit Dependencies (WI assumes uncommitted code exists) | Explicit dependencies only on MERGED work items |
| Scope Creep Language ("also clean up...", "while we're at it...") | Separate work item for each distinct change |
| Generating WIs without reading the specification | Always ground work items in their upstream specification |

---

## Further Reading

For deep dives beyond what's inline above:

- `../_references/pdlc-artifacts/templates/work-item.md` — full work item template
- `../_references/pdlc-artifacts/examples/e-commerce-work-item.md` — complete worked example
- `../_references/pdlc-artifacts/methodology.md` — document taxonomy, work item section
  structure
- `../_references/pdlc-artifacts/syntax-guide.md` — coverage ID conventions (COV_/@COV_)
- `../pdlc-design-authoring/SKILL.md` — upstream specification authoring
- `../pdlc-product-authoring/SKILL.md` — upstream requirements authoring

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
