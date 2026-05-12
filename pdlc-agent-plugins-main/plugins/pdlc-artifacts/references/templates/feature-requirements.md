# Feature Requirements Document (FRD) Template

Every FRD has four top-level sections: Overview, Terminology, Requirements,
and Feature Behavior & Rules. FRDs define WHAT the feature does and WHY users
need it. Never prescribe HOW it is built.

One FRD represents one feature. Do not use this template to create
multi-feature requirements documents, feature-group containers, or summary
statistics across multiple features.

---

## Template

```markdown
# [Feature Name]

## Overview
[1-2 narrative paragraphs explaining what the feature does and why users need it. A stakeholder should understand the feature's purpose in under a minute. Focus on the problem being solved and the value delivered — not mechanisms or implementation.]

### Personas and Channels
| Persona | Description | Channel / Context |
|---|---|---|
| [Persona Name] | [Role description and need] | [Portal, workflow, API consumer, operational context] |

### Constraints
- [Hard constraint or boundary that must not be violated]
- [Non-goal or explicit out-of-scope behavior]

## Terminology
[Define terms specific to this feature that might be ambiguous. Use brief, precise definitions. Only include terms directly relevant to understanding this feature — do not define obvious industry-standard terms.]

- **[Term]**: [Definition]
- **[Term]**: [Definition]

## Requirements

### REQ-[PREFIX]-001: [Requirement Name]
**User Story:** As a [role], I want to [action], so that I can [outcome].

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-001.1 | [Precondition / context] | [Action or trigger] | The system shall/should/may [expected outcome] |
| AC-[PREFIX]-001.2 | [Precondition / context] | [Action or trigger] | The system shall/should/may [expected outcome] |

### REQ-[PREFIX]-002: [Requirement Name]
**User Story:** As a [role], I want to [action], so that I can [outcome].

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-002.1 | [Precondition / context] | [Action or trigger] | The system shall/should/may [expected outcome] |

## Feature Behavior & Rules
[Use paragraphs and logical groupings to clarify how requirements behave in practice and interact with each other. Explain cross-requirement interactions, defaults, constraints, and edge conditions. Do not prescribe UI layouts — focus on system behavior.]

### Business Rules
| Rule | Description | Applies When |
|---|---|---|
| [Rule name] | [Configurable policy or decision rule] | [Condition or scope] |

### Permissions
| Action | [Persona / Role] | [Persona / Role] | [Persona / Role] |
|---|---|---|---|
| [Action] | Yes / No | Yes / No | Yes / No |

### Error Scenarios
| Scenario | Expected System Behavior |
|---|---|
| [Error condition] | [Observable response, recovery path, or user/system feedback] |
```

---

## ID Convention

- **PREFIX**: Short abbreviation from feature name (e.g., CHK=Checkout, AUTH=Authentication, SRCH=Search, NOTIF=Notifications)
- **Numbering**: Zero-padded three digits, sequential within the feature (001, 002, 003...)
- **Feature prefixes**: Use one stable prefix per feature. If scope splits into
  independent features, assign each feature its own prefix.
- **AC numbering**: Parent REQ number + dot + sequential sub-number (001.1, 001.2, 001.3...)

## Requirement Quality Checklist

Each requirement MUST be:

- [ ] **User-centered** — Describes what users need, not internal system mechanics
- [ ] **Testable** — Every AC is specific enough to write a test for
- [ ] **Atomic** — Each AC covers exactly one behavior; compound behaviors are split
- [ ] **Unambiguous** — No room for interpretation; "handled appropriately" or "show a message" are never acceptable
- [ ] **Uses correct modal verbs** — shall (mandatory), should (recommended), may (optional) — in the Then column
- [ ] **Persona-aware** — Personas and channels are clear when behavior differs by user type or context
- [ ] **Rules captured** — Business rules, permissions, constraints, and error scenarios are documented when they affect behavior

## Acceptance Criteria Patterns

Use these as coverage prompts. Final ACs should still follow the canonical
`AC-[PREFIX]-NNN.N` ID format and use shall/should/may correctly in the Then column.

### CRUD Pattern

```markdown
| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-001.1 | A [thing] does not yet exist | A [persona] creates a [thing] | The system shall associate it with [owning entity] |
| AC-[PREFIX]-001.2 | A [thing] exists | A [persona] updates the [thing] | The system shall save the changed fields and preserve unchanged fields |
| AC-[PREFIX]-001.3 | A [thing] exists | A [persona] deletes the [thing] | The system shall remove it from active use |
| AC-[PREFIX]-001.4 | A [thing] was recently changed | A [persona] views [owning entity] | The system shall reflect the latest permitted changes |
```

### Validation Pattern

```markdown
| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-002.1 | A [limit] is defined | A [persona] attempts to exceed it | The system shall reject the action with a message that identifies the limit |
| AC-[PREFIX]-002.2 | A [field] has a required format | A [persona] submits invalid [input] | The system shall identify the invalid field and preserve valid input |
| AC-[PREFIX]-002.3 | [Required condition] is not met | A [persona] attempts the action | The system shall block the action and explain the unmet condition |
```

### Conditional Logic Pattern

```markdown
| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-003.1 | [Condition A] is true | A [persona] performs [action] | The system shall apply [outcome A] |
| AC-[PREFIX]-003.2 | [Condition B] is true | A [persona] performs [action] | The system shall apply [outcome B] |
| AC-[PREFIX]-003.3 | No configured condition matches | A [persona] performs [action] | The system shall apply [default outcome] |
```

### Integration Pattern

```markdown
| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-004.1 | External data is available | A [persona] triggers [feature behavior] | The system shall use the external data to complete the action |
| AC-[PREFIX]-004.2 | An external service is unavailable | A [persona] triggers [feature behavior] | The system shall provide a recoverable error without losing user input |
| AC-[PREFIX]-004.3 | External data changes after the user starts the flow | A [persona] reaches final confirmation | The system shall refresh or revalidate before confirming |
```

### Multi-Actor Pattern

```markdown
| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-[PREFIX]-005.1 | [Actor A] has completed [action] | [Actor B] views the affected [entity] | The system shall make the result visible to [actor B] according to permissions |
| AC-[PREFIX]-005.2 | Multiple actors are editing the same [entity] | A conflict is detected | The system shall prevent silent overwrite |
```

## Feature Boundary Rules

- **Split** into separate feature FRDs when each capability is independently
  valuable, separately releasable, or owned by different roles.
- **Keep together** only when the behavior cannot stand alone, requirements
  break without each other, or the outcome is describable as one coherent
  feature.
- **Do not nest child FRDs.** If a requested scope contains sibling
  capabilities, write separate feature FRDs instead of parent/child documents.
