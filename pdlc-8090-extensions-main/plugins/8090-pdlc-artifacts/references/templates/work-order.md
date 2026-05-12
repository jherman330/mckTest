# Work Order Template

Work Orders are implementation tasks that deliver requirements while adhering to blueprint specifications. A well-written work order eliminates ambiguity — developers can execute without asking clarifying questions.

---

## Template

```markdown
## WO: <description>

### Summary
[2-3 sentences: What is being built or changed? State the outcome this work order enables. Focus on value and system impact, not background explanation.]

### In Scope
- [Responsibility owned by this work order]
- [Another responsibility]
- [Define functional boundaries clearly]

### Out of Scope
- [Explicitly excluded item]
- [Deferred item — reference future work order if known]
- [Adjacent work order boundary clarification]

### Requirements

[Copy verbatim from the FRD. Identical formatting and IDs. No modifications.]

### REQ-[PREFIX]-NNN: [Requirement Name]
**User Story:** As a [role], I want to [action], so that I can [outcome].

**Acceptance Criteria:**
- **AC-[PREFIX]-NNN.1:** When [condition], the system shall [behavior].
- **AC-[PREFIX]-NNN.2:** When [condition], the system shall [behavior].

### Blueprints
- [Component Blueprint Name] — [one-line summary of what it covers]
- [Feature Blueprint Name] — [one-line summary]

### E2E Acceptance Tests

### COV_[PREFIX]_[NNN]: [Requirement Group Name]
**File:** `e2e-validator/tests/[module]/[area]/[spec-file-name].spec.ts`
**Tags:** [Tag(s) from coverage taxonomy] | **Priority:** P0/P1/P2

**@COV_[PREFIX]_[NNN].1 — should [description matching the AC]**
1. Sign in and navigate to [module]
2. [User action — e.g., open a work order from the table]
3. Assert [expected visible result]
4. [Next action]
5. Assert [state change or persistence]

**@COV_[PREFIX]_[NNN].2 — should [next AC description]**
1. ...
```

---

## Writing Rules

1. **Summary**: Value and system impact only. No background/history.
2. **In Scope**: Functional boundaries, not implementation steps. Don't restate ACs.
3. **Out of Scope**: Make exclusions explicit to prevent scope creep.
4. **Requirements**: VERBATIM from the FRD. Do not modify wording, do not add commentary.
5. **Blueprints**: Minimal — the implementer reads full blueprints directly.
6. **E2E Tests**: Structured specs with COV_ IDs mapping to REQ/AC IDs. Include element selectors, user actions, assertions, data preconditions, and persistence verification.
