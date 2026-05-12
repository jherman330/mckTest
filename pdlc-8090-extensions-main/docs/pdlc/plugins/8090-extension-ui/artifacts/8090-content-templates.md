# 8090 Content Templates & Validation Rules

Reference for skill maintainers. Maps the expected document structures for
each PDLC artifact type to the validation rules enforced by
`lib/content_validator.py`.

**Sources**:
- `plugins/8090-pdlc-artifacts/references/templates/feature-requirements.md`
- `plugins/8090-pdlc-artifacts/references/templates/feature-blueprint.md`
- `plugins/8090-pdlc-artifacts/references/templates/work-order.md`

---

## Requirement Document Template (Refinery)

Expected structure for feature requirement documents:

```markdown
## Overview
[1-2 paragraphs: what the feature does and why users need it]

## Terminology
- Term 1: Definition
- Term 2: Definition

## Requirements

### REQ-[PREFIX]-001: [Requirement Title]

As a [role], I want to [action], so that I can [outcome].

**Acceptance Criteria:**
- AC-[PREFIX]-001.1: [Specific, testable criterion]
- AC-[PREFIX]-001.2: [Specific, testable criterion]

### REQ-[PREFIX]-002: [Next Requirement]
...

## Feature Behavior & Rules
[Cross-requirement interactions, defaults, constraints, edge conditions]
```

**Conventions**:
- Requirement IDs: `REQ-[FEATURE-ACRONYM]-NNN` (e.g., `REQ-AUTH-001`)
- Child features append suffix: `REQ-AUTH-PR-001` (Password Reset under Auth)
- Acceptance criteria: `AC-[FEATURE-ACRONYM]-NNN.N`
- `shall` = mandatory, `should` = recommended, `may` = optional
- Write for both technical and non-technical stakeholders
- Focus on WHAT, not HOW (implementation details belong in blueprints)

---

## Blueprint Document Template (Blueprints)

Expected structure for feature blueprints:

```markdown
## Feature Summary
[2-3 sentence user-centered summary referencing the corresponding Requirements Document.]

## Component Blueprint Composition

### @[Component Blueprint Name]
[How this feature composes shared capabilities; name #Components and data/contracts crossing boundaries.]

## Feature-Specific Components

```component
name: FeatureSpecificComponent
container: Container Name
responsibilities:
  - Responsibility referencing `Element` and `#SharedComponent`
```

## System Contracts

### Key Contracts
[Invariants and correctness rules.]

### Integration Contracts
[Events, APIs, and composition expectations.]

## Architecture Decision Records

### ADR-001: [Decision Title]
**Context:** [Why the decision was needed]
**Decision:** [What was chosen and how]
**Consequences:** [Trade-offs and implications]
```

**Conventions**:
- Do not redefine components from Component Blueprints; describe how the
  feature composes them.
- Use `@document` mentions for Blueprints and `#component` mentions for
  runtime components.
- Feature-specific components get full `component` blocks.
- Composition paragraphs name concrete components, state direction, identify
  data/contracts crossing boundaries, and explain why.

---

## Work Order Document Template (Planner)

Expected structure:

```markdown
## Objective
[One sentence: what this work order accomplishes]

## Scope

**Files to modify:**
- path/to/file.py -- [specific change]

**Files NOT to modify:**
- All other files

**Out of scope:**
- [Related work that belongs in other WOs]

## Acceptance Criteria
- [ ] [Specific, testable criterion]
- [ ] All existing tests pass
- [ ] New tests cover added functionality

## Dependencies
- Requires: [WO-YYY] or "None"
- Blocks: [WO-ZZZ] or "None"

## Technical Notes
[Blueprint references, patterns to follow, gotchas]
```

**Conventions**:
- Title: single sentence, no "and" or "also" (single-responsibility test)
- One WO = one commit = one reviewable change
- Max 5-7 files per WO
- Completable in < 45 minutes of agent execution time
- Acceptance criteria must be specific and independently testable

---

## Validation Rule Catalog

### Requirement Rules

| Rule ID | Severity | Check | Source |
|---------|----------|-------|--------|
| `SCAFFOLD_DETECTED` | warning | Template placeholders present (`[role]`, `REQ-XXX-001`) | 8090-refinery.md |
| `HAS_OVERVIEW` | info | Has an "Overview" section | 8090-refinery.md |
| `HAS_REQUIREMENTS` | warning | Has a "Requirements" section | 8090-refinery.md |
| `REQ_ID_FORMAT` | warning | IDs match `REQ-[A-Z]+-\d{3}` | 8090-refinery.md |
| `AC_ID_FORMAT` | warning | IDs match `AC-[A-Z]+-\d{3}\.\d+` | 8090-refinery.md |
| `USER_STORY_FORMAT` | warning | "As a ..., I want to ..., so that I can ..." | 8090-refinery.md |
| `HAS_BEHAVIOR_RULES` | info | Has "Feature Behavior & Rules" section | 8090-refinery.md |

### Blueprint Rules

| Rule ID | Severity | Check | Source |
|---------|----------|-------|--------|
| `SCAFFOLD_DETECTED` | warning | Placeholder text ("Decision 1", "Decision 2") | legacy foundry-agent.md |
| `HAS_BLUEPRINT_STRUCTURE` | warning | Has composition-first Feature Blueprint sections or legacy "Solution Design" | 8090-pdlc-artifacts feature-blueprint.md |
| `HAS_FEATURE_SUMMARY` | warning | Partial composition-first blueprint has "Feature Summary" | 8090-pdlc-artifacts feature-blueprint.md |
| `HAS_COMPONENT_COMPOSITION` | warning | Partial composition-first blueprint has "Component Blueprint Composition" | 8090-pdlc-artifacts feature-blueprint.md |
| `HAS_FEATURE_SPECIFIC_COMPONENTS` | warning | Partial composition-first blueprint has "Feature-Specific Components" | 8090-pdlc-artifacts feature-blueprint.md |
| `HAS_SYSTEM_CONTRACTS` | warning | Partial composition-first blueprint has "System Contracts" | 8090-pdlc-artifacts feature-blueprint.md |
| `HAS_ADRS` | warning | Partial composition-first blueprint has "Architecture Decision Records" | 8090-pdlc-artifacts feature-blueprint.md |
| `HAS_DATA_MODEL` | info | Legacy-shaped content has "Data Model" when entities are referenced | legacy foundry-agent.md |
| `HAS_API_SECTION` | info | Legacy-shaped content has "API" section when endpoints are referenced | legacy foundry-agent.md |
| `ENDPOINT_FORMAT` | info | Endpoints use `#### \`METHOD /path\`` heading format | legacy foundry-agent.md |

### Work Order Rules

| Rule ID | Severity | Check | Source |
|---------|----------|-------|--------|
| `SINGLE_RESPONSIBILITY_TITLE` | warning | Title lacks "and" / "also" | 8090-planner.md |
| `HAS_OBJECTIVE` | info | Has "Objective" section | 8090-planner.md |
| `HAS_SCOPE` | info | Has "Scope" section | 8090-planner.md |
| `HAS_ACCEPTANCE_CRITERIA` | info | Has "Acceptance Criteria" section | 8090-planner.md |
| `HAS_DEPENDENCIES` | info | Has "Dependencies" section | 8090-planner.md |
| `HAS_SUMMARY` | info | Has "Summary" section (Description Guidelines) | 8090-planner.md |
| `HAS_IN_SCOPE` | info | Has "In Scope" section (Description Guidelines) | 8090-planner.md |
| `HAS_OUT_OF_SCOPE` | info | Has "Out of Scope" section (Description Guidelines) | 8090-planner.md |
| `HAS_WO_REQUIREMENTS` | info | Has "Requirements" section in description | 8090-planner.md |
| `HAS_WO_BLUEPRINTS` | info | Has "Blueprints" section in description | 8090-planner.md |
| `REQ_REFERENCES_VALID` | warning | REQ-* references use consistent prefixes | 8090-planner.md |
