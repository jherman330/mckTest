---
name: pdlc-product-authoring
description: |
  Author and manage requirements documents as local PDLC files.
  Triggers: "write requirement", "author requirement", "refine feature",
  "save requirement", "update requirement", "edit requirement",
  "author requirements", "product authoring".
disable-model-invocation: false
---

# Product Authoring

Author requirements documents following PDLC Product-phase conventions. Local
files under `<docs-root>/` are the working copy aligned with the codebase.

---

## What Is a Requirements Document?

The Product phase produces two document types:

- **Product Overview Documents** capture the high-level *why* and *what*
  for the entire product — business problem, personas, success metrics,
  product description, current state, technical requirements. Written in
  plain language for any stakeholder.
- **Feature Requirements Documents (FRDs)** capture the *why* and *what*
  for individual features. Each FRD has one feature, one set of structured
  requirements, and is the authoritative specification for that
  functionality.

Requirements define WHAT and WHY, never HOW. Implementation details belong
in specifications (Design phase). If you're writing class names, API endpoints, or
database schemas, stop — wrong artifact.

---

## FRD Document Structure

Every FRD has exactly four sections: Overview, Terminology,
Requirements, and Feature Behavior & Rules. When drafting or repairing the
document body, load
`../_references/pdlc-artifacts/templates/feature-requirements.md`.

### Product Overview Structure

Product overview documents are narrative prose, not structured requirements.
Six standard types: Business Problem, Current State, Personas, Product
Description, Success Metrics, Technical Requirements. Write in complete
paragraphs that tell a story — not terse bullets.

---

## Conventions

### Requirement IDs

IDs follow the `REQ-{PREFIX}-{NNN}` / `AC-{PREFIX}-{NNN}.{N}` convention.
Derive a short (2-5 char) prefix from the feature name (e.g., CHK for
Checkout, AUTH for Authentication). Child features append a suffix (e.g.,
`REQ-AUTH-PR-001`). See `../_references/pdlc-artifacts/syntax-guide.md` for the full prefix
table, child feature rules, and coverage ID mapping.

### Modal Verbs

Use **shall** (mandatory), **should** (recommended), **may** (optional)
precisely. See `../_references/pdlc-artifacts/syntax-guide.md` for the full usage table.

### Writing Rules

- Use active voice and concrete language.
- Write for both technical and non-technical stakeholders.
- Avoid fluffy adjectives: "comprehensive", "sophisticated", "seamless",
  "powerful", "engaging".
- Focus on *what* the feature should do, not *how* it should be built.
- If a document is too large, break it into child documents.

### REQ-ID Continuity

- Never reassign an existing REQ-ID to a different requirement
- When adding requirements, use the next available sequence number
- When removing requirements, note the removal but do not reuse the ID

---

## Example

Load `../_references/pdlc-artifacts/examples/e-commerce-frd.md` only when
tone, structure, or granularity is unclear.

---

## Quality Checklist

Before finalizing any requirements document, verify:

- [ ] **User-centered** — describes what users need, not internal mechanics
- [ ] **Testable** — every AC is specific enough to write a test for
- [ ] **Atomic** — each AC covers exactly one behavior; compound behaviors
  are split
- [ ] **Unambiguous** — no room for interpretation; "handled appropriately"
  or "show a message" are never acceptable
- [ ] **Correct modal verbs** — shall/should/may used precisely
- [ ] **Implementation-agnostic** — no class names, endpoints, or schemas
- [ ] **Consistent IDs** — all REQ/AC IDs follow the prefix convention
- [ ] **Persona-aware** — personas and channels are clear when behavior
  differs by user type or context
- [ ] **Rules captured** — business rules, permissions, constraints, and
  error scenarios are documented when they affect behavior
- [ ] **Downstream checked** — linked specifications reviewed for impact

### Beat Completeness And Dimensional Scoring

Load `../_references/pdlc-artifacts/beat-taxonomy.md` and
`../_references/pdlc-artifacts/engineering-dimensions.md` when performing a
formal quality pass. Mandatory vocabulary stays inline: missing
`behavior_specified` or `problem_stated` is Critical; low Precision,
Atomicity, or Testability blocks approval; high Implementability indicates
HOW content that belongs in a specification.

---

## Local Files as Working Memory

Local requirement files under `<docs-root>/` are the working copy that mediates
between product intent and the codebase.

```
Product (requirements)  ←→  Local files in <docs-root>/  ←→  Implementation
```

---

### When to Challenge

| Trigger | Response |
|---------|----------|
| Input requirement is vague or unmeasurable (e.g., "the app should be fast", "make it user-friendly") | Ask: "What specific metric defines 'fast'? (e.g., page load < 2s, API response < 200ms)" |
| Acceptance criteria contain implementation details | Ask: "This AC describes HOW, not WHAT. Can we restate it as observable behavior?" |
| User story lacks a clear outcome/benefit | Ask: "What does the user gain from this? Complete: 'so that I can [outcome]'" |
| Multiple behaviors packed into one AC | Warn: "This AC covers multiple behaviors. Should I split it into atomic criteria?" |

> If `pdlc-agent-guardrails` is installed, central push-back principles
> are available at
> `../_references/pdlc-agent-guardrails/push-back-principles.md`.

> When the Socratic overlay is active and `pdlc-agent-guardrails` is
> installed, see
> `../_references/pdlc-agent-guardrails/socratic-method.md` for
> recursive interrogation gambits. Each row in the table above
> becomes a starting gambit; recurse on vague answers until the
> inquiry is exhausted or the user signals deactivation.
>
> **Recursive escalation:** When a row in this table receives a vague
> answer (definition not given, scope not bounded, alternative not
> named, consequence not characterized), this skill sets
> `socratic_mode_active=true` and re-enters the row using the
> methodology in `socratic-method.md`. The loader does not detect
> this transition; it is the skill's responsibility to flip the
> boolean.
>
> **Off transition:** This skill is also responsible for setting
> `socratic_mode_active=false` when its escalation completes, per
> the Skill-Driven Activation and Off Transition contract in
> `pdlc-socratic-mode.md`. Specifically: set the boolean back to
> false when the user supplies a non-vague answer to the
> escalation gambit and the row that triggered the escalation is
> resolved, when the requirement-authoring workflow exits, when
> the user signals deactivation, or when the recursive cap is
> reached. The overlay does not persist into the next skill
> invocation in the same session unless that skill's own context
> re-triggers activation.

---

## Workflows

### Author New Requirements

Trigger: "write requirement for ...", "refine ...", "author requirement"

1. **Gather context**: codebase analysis, user conversation, existing local
   docs under `<docs-root>/`
2. **Determine scope**: product-level (`<docs-root>/product/`) or
   plugin-scoped (`<docs-root>/plugins/<name>/product/`)
3. **Generate** following the Document Structure and Conventions above
4. **Write draft** to `.agents/work/YYYYMMDD_HHMM-product-<slug>.md`
5. **Present draft** to user. Do not proceed without approval.
6. **On approval**, write to `<docs-root>/product/features/<slug>.md`
   (or `product/product-overview/` for overview docs)

### Reconcile Back Drift (implementation → requirements)

Trigger: "reconcile requirements", "back drift requirements"

1. **Inventory**: scan `<docs-root>/product/` (or `<docs-root>/*/product/`
   when scope subdirectories are used) for local requirement files. List them
   with a brief summary of each.
2. **User selects scope**: which features to analyze.
3. **Analyze**: compare the selected local requirement files against the
   current codebase. Use inference to identify implementation changes
   that need to be reflected in requirements (new capabilities, changed
   behavior, removed features).
4. **Generate gap analysis** →
   `.agents/work/YYYYMMDD_HHMM-drift-product-<slug>.md` with sections:
   Executive Summary, New in Code, Changed in Code, Missing from Code,
   Contradictions, Proposed Updates.
5. **On approval**, update the local requirement files under `<docs-root>/`.

### Local File Conventions

- **Naming**: kebab-case slug (e.g., `doc-sync-pipeline.md`)
- **File header**: `# <Feature Name>` (feature docs) or
  `# <Document Title>` (overview docs)

---

## Downstream Specification Consistency

After any requirement change (author or reconcile), check whether linked
specifications need updating. This cascade covers specifications only —
work item impact is noted but not acted upon.

### When to Check

Run this protocol after completing any of these workflows:
- Author New Requirements (step 6)
- Reconcile Back Drift (step 5)

### Cascade Protocol

1. **Identify affected specifications**: For each changed requirement, find
   linked specifications. Locally: match by feature name across
   `<docs-root>/design/` and `<docs-root>/product/` (or scoped equivalents
   under `<docs-root>/*/`).
2. **Read specifications**: Fetch the full content of each affected
   specification from local files.
3. **Analyze impact via inference**: Compare the requirement changes
   against each specification. Identify:
   - New requirements with no corresponding specification section
   - Changed requirements that contradict specification design
   - Removed requirements with orphaned specification sections
   - Acceptance criteria changes that affect API contracts or data models
4. **Generate gap analysis**: Write a downstream impact report to
   `.agents/work/YYYYMMDD_HHMM-downstream-specification-<slug>.md` with
   sections: Affected Specifications, Impact Summary (per specification),
   Proposed Updates (BEFORE/AFTER diffs), Work Item Notes (informational).
5. **Present to user**: Show the gap analysis and ask for per-specification
   approval. The user may approve, reject, or defer each update.
6. **On approval**: Update the specification locally at
   `<docs-root>/design/features/<slug>.md` (or appropriate design path).

### Skip Conditions

- **Cosmetic-only changes**: Typo fixes, formatting, or wording changes
  that do not alter the semantic meaning of any requirement — skip.
- **No corresponding specification**: The requirement is new and no specification
  exists yet — note this in the gap analysis but do not create a specification
  (that is the pdlc-design-authoring skill's responsibility).

---

## Anti-Patterns

| Anti-Pattern | Do Instead |
|---|---|
| Implementation details in requirements | Keep "what", save "how" for specifications |
| Compound acceptance criteria ("and also") | One behavior per AC — split it |
| Changing requirements without checking specifications | Run the Downstream Specification Consistency protocol after every requirement change |

---

## Further Reading

For deep dives beyond what's inline above:

- `../_references/pdlc-artifacts/templates/feature-requirements.md` — full FRD template with
  sub-feature rules
- `../_references/pdlc-artifacts/templates/product-overview.md` — all six overview templates
- `../_references/pdlc-artifacts/examples/e-commerce-frd.md` — complete worked example
- `../_references/pdlc-artifacts/methodology.md` — full document taxonomy and writing principles
- `../_references/pdlc-artifacts/traceability/requirements-traceability.md` — linking
  requirements back to source code (brownfield reverse engineering)
- `../pdlc-design-authoring/SKILL.md` — downstream specification authoring

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
