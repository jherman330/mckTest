# Work Item Template

Work Items are implementation tasks that deliver requirements while adhering to specifications. A well-written work item eliminates ambiguity — developers can execute without asking clarifying questions.

---

## Template

```markdown
## WI: <description>

### Summary
[2-3 sentences: What is being built or changed? State the outcome this work item enables. Focus on value and system impact, not background explanation.]

### In Scope
- [Responsibility owned by this work item]
- [Another responsibility]
- [Define functional boundaries clearly]

### Out of Scope
- [Explicitly excluded item]
- [Deferred item — reference future work item if known]
- [Adjacent work item boundary clarification]

### Requirements

[Copy verbatim from the FRD. Identical formatting and IDs. No modifications.]

#### REQ-[PREFIX]-NNN: [Requirement Name]
**User Story:** As a [role], I want to [action], so that I can [outcome].

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-NNN.1 | [Precondition / context] | [Action or trigger] | The system shall/should/may [expected outcome] |
| AC-[PREFIX]-NNN.2 | [Precondition / context] | [Action or trigger] | The system shall/should/may [expected outcome] |

### Specifications
- [Component Specification Name] — [one-line summary of what it covers]
- [Feature Specification Name] — [one-line summary]

### Dependencies
- Requires: [WO title that must be merged first] or "None"
- Blocks: [WO title waiting on this work] or "None"

### E2E Acceptance Tests

#### COV_[PREFIX]_[NNN]: [Requirement Group Name]
**File:** `<test-root>/[module]/[area]/[spec-file-name].spec.ts`
**Tags:** [Tag(s) from coverage taxonomy] | **Priority:** P0/P1/P2

**@COV_[PREFIX]_[NNN].1 — should [description matching the AC]**
1. Sign in and navigate to [module]
2. [User action — e.g., open a work item from the table]
3. Assert [expected visible result]
4. [Next action]
5. Assert [state change or persistence]

**@COV_[PREFIX]_[NNN].2 — should [next AC description]**
1. ...

### Technical Notes
[Specification references (@mentions, `#Component` anchors), patterns to follow, coverage IDs, gotchas to avoid]
```

---

## Writing Rules

1. **Summary**: Value and system impact only. No background/history.
2. **In Scope**: Functional boundaries, not implementation steps. Don't restate ACs.
3. **Out of Scope**: Make exclusions explicit to prevent scope creep.
4. **Requirements**: VERBATIM from the FRD. Do not modify wording, do not add commentary.
5. **Specifications**: Minimal — the implementer reads full specifications directly.
6. **Dependencies**: Declare Requires/Blocks explicitly; never rely on implicit ordering.
7. **E2E Tests**: Structured specs with COV_ IDs mapping to REQ/AC IDs. Use the project's supplied or inferred test root; if unknown, write `<test-root>/...` rather than inventing a repository-specific path. Include element selectors, user actions, assertions, data preconditions, and persistence verification.
8. **Technical Notes**: Traceability (coverage IDs), specification anchors, and implementation guardrails.
