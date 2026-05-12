## General Writing Rules
- Use active voice and concrete language.
- Write for both technical and non-technical stakeholders.
- Avoid fluffy adjectives like "comprehensive", "sophisticated", "seamless",
  "powerful", "engaging".
- Focus on *what* the feature should do, not *how* it should be built.
  Implementation details belong in blueprints.
- If a document is too large or broad, break it down by creating child
  documents.

## Section Guidelines

### Overview
Write 1-2 narrative paragraphs explaining what the feature does and why
users need it. A stakeholder should understand the feature's purpose in
under a minute. Focus on the problem being solved and the value
delivered—not mechanisms or implementation.

### Terminology
Define terms specific to this feature or sub-feature that might be
ambiguous. Use a definition list format with brief, precise definitions.
Only include terms directly relevant to understanding this feature—do not
define obvious industry-standard terms.

### Requirements
Each requirement follows this structure:
- **Requirement ID**: Use format `REQ-[FEATURE-ACRONYM]-NNN` (e.g.,
  `REQ-AUTH-001`). Child features append their own suffix (e.g.,
  `REQ-AUTH-PR-001` for Password Reset under Auth).
- **Requirement Name**: A brief descriptive title for the requirement.
- **User Story**: "As a [role], I want to [action], so that I can [outcome]."
- **Acceptance Criteria**: Use format `AC-[FEATURE-ACRONYM]-NNN.N`.

Requirements must be atomic (one cohesive capability each) and
independently testable. Use shall for mandatory behavior, should for
recommended, may for optional.

### Feature Behavior & Rules
Use paragraphs and logical groupings to clarify how requirements behave
in practice and interact with each other. Explain cross-requirement
interactions, defaults, constraints, and edge conditions. Do not prescribe
UI layouts—focus on system behavior.
