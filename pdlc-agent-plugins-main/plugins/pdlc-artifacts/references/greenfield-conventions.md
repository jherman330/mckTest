# Greenfield Conventions

Conventions for intent-first documentation workflows using the PDLC
methodology. Greenfield work starts from stakeholder intent, discovery
context, constraints, and approved human decisions rather than source code.

For shared artifact authoring conventions, see
`references/artifact-authoring-conventions.md`. For code-first reverse
engineering, see `references/brownfield-conventions.md`.

---

## Operating Rules

The following rules apply to every greenfield documentation task. Shared rules
such as RULE-DRAFT-FIRST, RULE-LOADFIRST, RULE-SINGLE-FILE,
RULE-NO-HOW-IN-REQUIREMENTS, and RULE-TRACE-SEPARATE are defined in
`references/artifact-authoring-conventions.md`.

> **RULE-GREENFIELD** — Stakeholder intent and approved upstream docs are the
> primary source. Separate confirmed facts from assumptions and open questions.

> **RULE-NO-FICTIONAL-METRICS** — Do not invent precise metrics, targets, or
> baselines. Use numbers only when provided by the human or supplied artifacts,
> or clearly mark them as assumptions requiring confirmation.

> **RULE-NO-CODE-FICTION** — Do not claim runtime evidence that has not been
> validated. Intended containers, components, APIs, and data shapes may be
> named from design intent, but uncertain design choices must be labeled as
> assumptions or open questions.

> **RULE-TRACE-SEPARATE (greenfield narrowing)** — Greenfield Product and
> Design artifacts may include requirement references and blueprint coverage
> tables, but no greenfield skill updates files under
> `<docs-root>/traceability/`. Traceability is maintained separately when the
> project has code-grounded evidence to record.

---

## Skill Disambiguation

This plugin supports both intent-first and code-first authoring. When the user
asks to "document," "write requirements," or "create specifications," choose
the greenfield skill only when stakeholder intent, discovery material, or
planned behavior is the source of truth.

Brownfield and greenfield workflows produce the same artifact shapes wherever
possible: Product Overview docs, FRDs, foundation specifications, feature
blueprints/specifications, work items, discipline review, and INDEX refresh.
The difference is the evidence model:

- **Greenfield** — intent evidence: confirmed facts, assumptions, and open
  questions.
- **Brownfield** — code evidence: file/line anchors and traceability status.

Use greenfield skills when:

- No implementation exists yet
- Existing code is not being treated as canonical for this pass
- The human is planning a new product, feature, platform, service, or target
  architecture
- The output should describe approved intent before implementation

Switch to brownfield skills when:

- The user asks to ground claims in source code
- Existing behavior is the source of truth
- Requirements or specifications need file/line evidence
- Traceability matrices need [TRACED], [PARTIAL], or [UNTRACED] status against
  real code

When a request mixes planned behavior with existing code, separate the work:
document shipped behavior with brownfield skills, then document approved
planned deltas as greenfield intent or work-item input labeled **Planned / not
in code**.

---

## Artifact Authoring Guardrails

These guardrails apply to all greenfield documentation tasks in addition to the
shared guardrails in `references/artifact-authoring-conventions.md`.

**Blueprints are implementation-ready:** Feature blueprints may include HOW
details: domain models, state machines, UI and service components, APIs,
schemas, contracts, events, ADRs, and requirement coverage. They should compose
foundation specifications instead of redefining shared capabilities.

---

## Greenfield Workflow Sequence

The canonical order for intent-first PDLC documentation. Steps 1-2 are usually
one-time project setup. Steps 3-8 repeat per feature.

| Step | Action | Skill |
|------|--------|-------|
| 1 | Create the docs tree and INDEX.md | `pdlc-docs-init` |
| 2 | Author Product Overview narratives | `pdlc-product-overview-greenfield` |
| 3 | Author one FRD | `pdlc-product-greenfield` |
| 4 | Author foundation diagrams/specifications | `pdlc-foundation-specifications-greenfield` |
| 5 | Author one feature blueprint | `pdlc-feature-blueprint` |
| 6 | Generate work items | `pdlc-work-items` |
| 7 | Discipline review | `pdlc-discipline-review` |
| 8 | Refresh INDEX.md | `pdlc-index-refresh` |

Step 4 is optional for small features that compose existing foundation
capabilities. Run it when the feature needs new target topology, deployable
units, or shared components.

---

## File Naming Conventions

Use the shared file naming conventions in
`references/artifact-authoring-conventions.md`.

Greenfield work may leave `slices/` and `traceability/` empty. They exist so a
project can later add brownfield documentation, code evidence, or mixed
intent/code workflows.

---

## Product Overview Rules

Product Overview documents establish product-level context before feature
requirements or design work.

The standard document set is:

| Document | Purpose |
|---|---|
| `business-problem.md` | Why the product should exist and what problem it solves |
| `current-state.md` | How the problem is handled today and why that is insufficient |
| `personas.md` | Who the product serves, their goals, pain points, and success criteria |
| `product-description.md` | What the product is, its capabilities, journeys, and boundaries |
| `success-metrics.md` | How success will be measured and what outcomes matter |
| `technical-requirements.md` | Cross-cutting constraints across features |

Write only the documents the human requests. For missing documents, draft
first. For existing documents, load and reconcile in place after summarizing
the proposed changes unless the human asked for direct updates.

---

## FRD Rules

FRDs define one planned feature in Product terms.

Every FRD must:

- Use `REQ-<PREFIX>-###` and `AC-<PREFIX>-###.#` IDs
- Include one user story per requirement
- Include at least one acceptance criterion per requirement
- Keep each AC atomic, testable, and unambiguous
- Use **shall** for mandatory behavior, **should** for recommended behavior,
  and **may** for optional behavior
- Preserve existing REQ/AC IDs when behavior meaning is unchanged
- Avoid class names, endpoint names, schemas, frameworks, database tables, and
  component designs

If the feature boundary is too broad, ask the human to choose one feature or
propose separate FRDs.

---

## Foundation Specification Rules

Foundation specifications describe target architecture shared by features.

Run foundation modes in this order when doing a full pass:

1. **Diagrams** — target topology and cross-system perspectives
2. **Containers** — deployable or runnable units
3. **Components** — shared reusable capabilities

Each intended container, component, dependency, or boundary must be grounded in
supplied intent, approved upstream docs, architecture sketches, or a labeled
assumption. Do not imply code evidence unless code was actually inspected and
the pass has switched to brownfield validation.

---

## Feature Blueprint Rules

Feature blueprints translate requirements into implementation-ready design for
one feature.

Blueprints may include:

- Feature summary and boundaries
- Composition of foundation specifications and shared capabilities
- State machines and domain models
- Mechanisms, workflows, and compensation behavior
- Feature-specific frontend/backend components
- Data models, schemas, cache keys, and validation rules
- System contracts, APIs, integration events, and ADRs
- Requirement-to-blueprint coverage

Do not split one feature into parent and child blueprint files. If the feature
is too large for one blueprint, split the upstream FRD first.

---

## Work Item Rules

Work items decompose an approved FRD and feature specification/blueprint into
small implementation steps.

Use `pdlc-work-items` after the relevant Product and Design artifacts are
approved. Include current-state requirements verbatim and label planned-change
requirements as **Planned / not in code** when working in mixed brownfield /
greenfield contexts.

Keep each work item atomic, reviewable, and independently runnable after
completion. Prefer vertical slices, and keep expected file touch count small
enough for a reviewer to reason about.

---

## Verification Checklist

Before finalizing greenfield artifacts, verify:

- Confirmed facts, assumptions, and open questions are clearly distinguishable
- Design artifacts do not claim unverified runtime evidence
- No greenfield task modified `<docs-root>/traceability/`

Also apply the shared verification checklist in
`references/artifact-authoring-conventions.md`.
