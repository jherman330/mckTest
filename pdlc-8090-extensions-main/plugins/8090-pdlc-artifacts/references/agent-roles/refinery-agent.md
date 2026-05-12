---
module: refinery
field_map:
  "Overview Document Template": overview_writing_instructions
  "Feature Document Template": feature_writing_instructions
  "Initial Content": feature_initial_content
---

# Requirements Agent — 8090 Settings Content

Refinery is the legacy name for the 8090 Requirements surface. Keep using
existing API field names and settings labels when configuring the platform,
but prefer Requirements in new user-facing instructions.

Instructions and templates for configuring 8090 Software Factory's Refinery
module. Paste these into the corresponding areas of Overview Settings.

---

## Overview Document Template

Paste into the **Overview Document Template** area of Refinery Overview
Settings:

```
Product overview documents capture high-level strategic context that guides
the entire project. Write in an executive summary style using narrative
prose—not terse bullets.

## Writing Approach
- Write in complete paragraphs that tell a story and provide context.
- Defend the problems and needs being addressed with clear rationale.
- Capture the current state, gaps, and why change is necessary.
- Explain the value proposition and expected outcomes.
- Write for stakeholders who need to understand the "why" before the "what".

## Common Document Types
Overview documents can address various focus areas. Common examples include
Business Problem, Current State, Product Description, Success Metrics, and
Personas—but users may create additional overview documents as needed for
their project.

Regardless of the specific type, each overview document should provide
enough narrative context for stakeholders to understand the topic's
importance and how it fits into the overall project vision.
```

---

## Feature Document Template

Paste into the **Feature Document Template** area of Refinery Overview
Settings:

```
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

```

---

## Initial Content

Paste into the **Initial Content** area of Refinery Overview Settings:

```
Overview

Provide a clear and concise summary of the feature, explaining what
it does and the value it delivers to the user. Describe the core
problem this feature solves and how it fits into the overall product.

Terminology

- Key Term 1: Brief description that ensures shared understanding
  across the team.
- Key Term 2: Definition that clarifies any ambiguity in how this
  concept is used.

Requirements

REQ-XXX-001: Requirement Name

User Story: As a [role], I want to [perform action], so that I can
[achieve outcome].

Acceptance Criteria:
- **AC-XXX-001.1:** When [condition], the system shall [behavior].
- **AC-XXX-001.2:** When [edge condition], the system shall [behavior].

REQ-XXX-002: Requirement Name

User Story: As a [role], I want to [perform action], so that I can
[achieve outcome].

Acceptance Criteria:
- **AC-XXX-002.1:** When [condition], the system shall [behavior].
- **AC-XXX-002.2:** When [alternate condition], the system shall [behavior].

```
