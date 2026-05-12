# Feature Requirements Document (FRD) Template

Every FRD has three sections: Overview, Terminology, and Requirements.
FRDs define WHAT the feature does and WHY users need it. Never prescribe HOW it is built.

---

## Template

```markdown
# [Feature Name]

## Overview
[1-2 narrative paragraphs explaining what the feature does and why users need it. A stakeholder should understand the feature's purpose in under a minute. Focus on the problem being solved and the value delivered — not mechanisms or implementation.]

## Terminology
[Define terms specific to this feature that might be ambiguous. Use brief, precise definitions. Only include terms directly relevant to understanding this feature — do not define obvious industry-standard terms.]

- **[Term]**: [Definition]
- **[Term]**: [Definition]

## Requirements

### REQ-[PREFIX]-001: [Requirement Name]
**User Story:** As a [role], I want to [action], so that I can [outcome].

**Acceptance Criteria:**
- **AC-[PREFIX]-001.1:** When [condition], the system shall [behavior].
- **AC-[PREFIX]-001.2:** When [condition], the system shall [behavior].

### REQ-[PREFIX]-002: [Requirement Name]
**User Story:** As a [role], I want to [action], so that I can [outcome].

**Acceptance Criteria:**
- **AC-[PREFIX]-002.1:** When [condition], the system shall [behavior].
```

---

## ID Convention

- **PREFIX**: Short abbreviation from feature name (e.g., CHK=Checkout, AUTH=Authentication, SRCH=Search, NOTIF=Notifications)
- **Numbering**: Zero-padded three digits, sequential within the feature (001, 002, 003...)
- **Child features**: Append child suffix to parent prefix (e.g., AUTH-PR for Password Reset under Auth)
- **AC numbering**: Parent REQ number + dot + sequential sub-number (001.1, 001.2, 001.3...)

## Requirement Quality Checklist

Each requirement MUST be:

- [ ] **User-centered** — Describes what users need, not internal system mechanics
- [ ] **Testable** — Every AC is specific enough to write a test for
- [ ] **Atomic** — Each AC covers exactly one behavior; compound behaviors are split
- [ ] **Unambiguous** — No room for interpretation; "handled appropriately" or "show a message" are never acceptable
- [ ] **Uses correct modal verbs** — shall (mandatory), should (recommended), may (optional)

## Sub-Feature Rules

- **Split** into separate features when each is independently valuable, or different roles own different parts
- **Keep together / Merge** when requirements break without each other, or describable in one sentence
- **Nest as child** when: parent delivers value alone, child enhances but is not required, child is meaningless without parent

Parent FRD example:
```markdown
# User Management

## Overview
User Management lets administrators create, view, edit, and deactivate user accounts...

## Requirements
### REQ-UM-001: ...
```

Child FRD example:
```markdown
# User Roles (child of User Management)

## Overview
User Roles lets admins assign roles to control what users can access...

## Requirements
### REQ-UM-RL-001: ...
```
