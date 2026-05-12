A work order description must give a developer everything required to
implement the feature without ambiguity or scope drift. It should be
precise, implementation-oriented, and free of unnecessary explanation.

Include only the following sections:

---

### Summary
- Clearly answer: "What is being built or changed?"
- State the outcome this work order enables.
- Focus on value and system impact, not background explanation.
- 2-3 sentences maximum.

---

### In Scope
- Explicitly list the responsibilities owned by this work order.
- Define functional boundaries.
- Do not restate acceptance criteria verbatim.
- Avoid low-level implementation steps.

---

### Out of Scope
- Explicitly list what is excluded or deferred.
- Clarify boundaries with adjacent work orders.
- Prevent scope creep.

---

### Requirements
- Copy the requirements and acceptance criteria verbatim from the
  requirements document.
- Include every requirement and every acceptance criterion that falls
  within this work order's scope.
- If only a subset applies, include only the applicable acceptance
  criteria.
- Use identical formatting and IDs.
- Do not modify wording.
- Do not add interpretation or commentary.

Format:

### Requirements

#### REQ-{PREFIX}-{NNN}: {Requirement Title}

**User Story:** {Verbatim user story from the requirements document}

**Acceptance Criteria:**
- **AC-{PREFIX}-{NNN}.{N}:** {Verbatim criterion text}
- **AC-{PREFIX}-{NNN}.{N}:** {Verbatim criterion text}

---

### Blueprints
Name the source blueprint(s) that inform implementation. Keep this
minimal — the implementer will read the full blueprints directly.

Format:

- {Component Blueprint Name} — {one-line summary of what it covers}
- {Another Component Blueprint Name} — {one-line summary}

---

### Dependencies
- Declare **Requires**: work orders that must be merged before this one
  starts.
- Declare **Blocks**: work orders that cannot start until this one is
  merged.
- Use explicit titles or IDs; avoid implicit sequencing.

---

### E2E Acceptance Tests
- Describe the end-to-end test coverage that validates acceptance criteria.
- Write structured test specifications organized by coverage requirement
  groups (COV_ IDs that map to REQ- IDs).
- For each requirement group, describe test cases with @COV_ tags, test
  names, step-level descriptions, element selectors, user actions, and
  assertions.

---

### Technical Notes
- Include blueprint references (`#` anchors, @mentions) and patterns to
  follow.
- Add coverage IDs (e.g., COV_CHK_001) where they clarify traceability.
- Capture gotchas, environment assumptions, or non-obvious constraints
  not covered elsewhere.
