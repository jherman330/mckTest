# Greenfield Documentation Tutorial

A step-by-step guide to authoring PDLC documentation for a new product,
service, platform, or feature using the greenfield skills in this plugin.

**Greenfield** means: stakeholder intent is ground truth. Documentation is
derived from product goals, discovery context, constraints, and human decisions
before implementation exists or before existing code is treated as canonical.
This tutorial covers greenfield/intent-first documentation only.

---

## Prerequisites

- The PDLC artifacts plugin is installed in your agent harness
- You have product intent, discovery notes, stakeholder input, or a feature idea
- Your agent harness supports skill invocation (Droid, Cursor, Copilot)

No existing code is required. The greenfield workflow starts from intent and
turns that intent into reviewable product artifacts.

---

## Workflow at a Glance

**One time per project:**

| Step | Skill | Output |
|------|-------|--------|
| 1 | `pdlc-docs-init` | Docs folder tree + `INDEX.md` |
| 2 | `pdlc-product-overview-greenfield` | Up to 6 product overview drafts, then approved documents |

**Repeating — once per feature, as many passes as needed:**

| Step | Skill | Output |
|------|-------|--------|
| 3 | `pdlc-product-greenfield` | Feature Requirements Document (FRD) draft, then approved FRD |
| 4 | `pdlc-foundation-specifications-greenfield` *(optional)* | System diagrams, container specs, and shared component specs |
| 5 | `pdlc-feature-blueprint` | Implementation-ready feature blueprint |
| 6 | `pdlc-work-items` | Atomic work item drafts, then approved work item files |
| 7 | `pdlc-discipline-review` | Issue list + must-fix corrections |
| 8 | `pdlc-index-refresh` | Updated `INDEX.md` |

```
[Once] Init
    │
    └─► [Once] Product Overview
            │
            └─► [Per feature] FRD → [Optional Foundation Specs] → Feature Blueprint → Work Items → Discipline Review → Index Refresh
```

---

## Walkthrough: Defining a Team Scheduling Product

This example walks through defining documentation for a new team scheduling
product. Scheduling is sample data for the walkthrough, not a privileged plugin
concept. Reuse the same sequence for any product or feature by replacing
`Team Scheduling`, `Availability Sharing`, and `REQ-AVAIL-*` with your chosen
product name, feature boundary, and ID prefix.

The team knows:

- Customer success teams struggle to coordinate recurring coverage across time
  zones
- Managers need visibility into who is available before committing support
  windows
- Individual team members need a simple way to publish availability and
  exceptions
- The first feature should focus on sharing availability, not shift assignment
  or payroll

### Step 1 — Initialize the docs tree *(once per project)*

Ask your agent:

```
Run `pdlc-docs-init`. Docs root: `docs/pdlc/`.
```

The agent creates:

```
docs/pdlc/
  slices/
  product/product-overview/
  product/features/
  design/building-blocks/
  design/system-diagrams/
  design/features/
  implementation/work-items/
  traceability/
  INDEX.md
```

`INDEX.md` is written as the human navigation hub explaining the folder layout
and the Product → Design → Implementation flow.

Greenfield work may leave `slices/` and `traceability/` empty. They exist so a
project can later add brownfield documentation, trace code evidence, or combine
intent-first planning with code-grounded verification.

---

### Step 2 — Author product overview narratives

Ask your agent:

```
Run `pdlc-product-overview-greenfield` for product `Team Scheduling`.
Docs root: `docs/pdlc/`.
Intent: Customer success teams need a simpler way to coordinate recurring
coverage across time zones. Managers need visibility before committing support
windows. Individual team members need a low-friction way to publish availability
and exceptions. First release excludes shift assignment, time tracking, payroll,
and automated staffing optimization.
```

You can also bring your own artifacts into the intent-setting prompt. Treat
these as discovery context, not code evidence. Slice files, when present, are
additional context for scope, naming, journeys, or boundaries; they are not
required for Product Overview authoring.

```
Run `pdlc-product-overview-greenfield` for product `Team Scheduling`.
Docs root: `docs/pdlc/`.
Use these artifacts as additional context:
- `discovery/customer-interviews.md` — interview notes from support managers
- `strategy/support-coverage-brief.md` — business goals and release boundaries
- `research/manual-scheduling-workarounds.csv` — current spreadsheet fields and
  pain points
- `diagrams/current-planning-flow.mmd` — current manual planning flow
- `docs/pdlc/slices/slice-scheduling.md` — optional slice context, if one
  already exists

Intent: Use the artifacts to establish confirmed facts, assumptions, and open
questions. Do not invent metrics or capabilities that the artifacts do not
support. Draft all six Product Overview documents for review.
```

The agent turns stakeholder intent into Product Overview drafts. For missing
overview files, it writes drafts under `.agents/work/` first and presents them
for review before writing final files under
`docs/pdlc/product/product-overview/`.

The full overview set is:

- `business-problem.md` — why scheduling coordination matters and what pain it
  causes today
- `current-state.md` — spreadsheets, chat threads, calendar checks, and other
  current workarounds
- `personas.md` — managers, team members, and operations stakeholders
- `product-description.md` — what the scheduling product is and which
  capabilities belong in the product boundary
- `success-metrics.md` — adoption, coverage confidence, planning time, and
  anti-metrics
- `technical-requirements.md` — cross-cutting constraints such as privacy,
  accessibility, reliability, time zone handling, integrations, and auditability

When inputs are incomplete, the agent marks assumptions and open questions
instead of inventing precise facts. For example, it should not create a metric
such as "reduce planning time by 37%" unless that target was supplied or clearly
marked as an assumption requiring confirmation.

For large or early-stage products, ask for a subset first:

```
Run `pdlc-product-overview-greenfield` for product `Team Scheduling`.
Docs root: `docs/pdlc/`.
Create Business Problem, Current State, and Personas only.
Use the same intent as above. Mark success metrics as open questions.
```

Return later for the remaining documents. Existing overview files are loaded
and reconciled rather than overwritten blindly.

---

### Step 3 — Review and approve overview drafts

The greenfield overview skill follows draft-first discipline. The agent should
show you each new draft before writing final documents.

Review for:

- **Confirmed facts** — stakeholder decisions, known constraints, supplied
  target users, real current-state workflows
- **Assumptions** — reasonable but unconfirmed interpretations the team accepts
  for now
- **Open questions** — decisions that would change product scope,
  prioritization, metrics, or constraints

Useful approval prompt:

```
Approve the Product Overview drafts for `Team Scheduling`.
Write approved drafts to `docs/pdlc/product/product-overview/`.
Keep open questions in the documents where decisions are still pending.
```

If the drafts are not correct, respond with targeted changes:

```
Revise the Personas draft. Split "Operations Lead" and "Support Manager" into
separate personas. Remove the assumption that team members sync Google Calendar
in v1. Keep calendar integration as a future open question.
```

The agent revises the drafts and presents them again. It should not write final
greenfield documents until you approve the draft content.

---

### Step 4 — Select one feature boundary

Before writing an FRD, narrow the product area to one feature. One FRD
represents one feature, not a feature group.

For the scheduling product, good feature boundaries are:

| Feature | Why it is a good FRD boundary |
|---------|-------------------------------|
| Availability Sharing | Users publish recurring availability and exceptions |
| Coverage Window Planning | Managers define support windows that need coverage |
| Coverage Gap Review | Managers identify unstaffed or risky windows |

"Scheduling Platform" is too broad for one FRD because it contains several
independently useful features.

In this walkthrough, choose **Availability Sharing** as the first feature.

---

### Step 5 — Author the first FRD

Ask your agent:

```
Run `pdlc-product-greenfield` for feature `Availability Sharing`.
Docs root: `docs/pdlc/`.
Use Product Overview docs under `docs/pdlc/product/product-overview/`.
ID prefix: AVAIL.
Personas: Team Member, Support Manager.
Goal: Team members can publish recurring availability and one-off exceptions so
managers can understand coverage before committing support windows.
In scope: recurring weekly availability, unavailable exceptions, visibility to
managers, basic conflict warnings.
Out of scope: shift assignment, approval workflows, payroll, time tracking,
automated optimization, calendar sync.
```

When a feature has its own supporting artifacts, attach them to the FRD prompt
too:

```
Run `pdlc-product-greenfield` for feature `Availability Sharing`.
Docs root: `docs/pdlc/`.
Use Product Overview docs under `docs/pdlc/product/product-overview/`.
Use these artifacts as additional context:
- `discovery/availability-sharing-notes.md` — stakeholder notes for this
  feature
- `mockups/availability-calendar.png` — rough concept only; do not prescribe UI
  layout unless explicitly approved
- `ops/time-zone-policy.md` — supported regions and daylight-saving constraints

ID prefix: AVAIL.
Goal: Team members can publish recurring availability and one-off exceptions so
managers can understand coverage before committing support windows.
Separate confirmed behavior from assumptions and open questions.
```

The agent drafts:

```
.agents/work/YYYYMMDD_HHMM-product-availability-sharing.md
```

After approval, it writes:

```
docs/pdlc/product/features/availability-sharing.md
```

The FRD should contain:

- **Overview** — what Availability Sharing does and why users need it
- **Personas and channels** — who uses the feature and in what context
- **Constraints** — explicit non-goals and hard boundaries
- **Terminology** — terms such as availability window, recurring availability,
  exception, and coverage window
- **Requirements** — `REQ-AVAIL-001`, `REQ-AVAIL-002`, etc.
- **Acceptance Criteria** — `AC-AVAIL-001.1`, `AC-AVAIL-001.2`, etc.
- **Feature Behavior & Rules** — business rules, permissions, and error
  scenarios

Example requirement shape:

```
### REQ-AVAIL-001: Publish Recurring Availability
**User Story:** As a team member, I want to publish my recurring availability,
so that managers can plan coverage using my normal working pattern.

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-AVAIL-001.1 | A team member has defined recurring availability | The team member saves recurring availability | The system shall make the saved availability visible to permitted managers |
| AC-AVAIL-001.2 | A team member is submitting availability | The team member submits overlapping availability windows | The system shall reject the change and identify the overlap |
```

The requirement describes observable behavior. It does not prescribe tables,
API endpoints, component names, framework choices, or database schemas.

---

### Step 6 — Review and approve the FRD draft

Review the FRD for product correctness before writing it to the final docs
tree.

Good review questions:

- Does the FRD describe exactly one feature?
- Are all REQ/AC IDs using the same prefix?
- Is every acceptance criterion testable?
- Are product decisions separated from assumptions?
- Are implementation details absent from requirements?
- Are permissions, business rules, and error scenarios covered where relevant?

Approval prompt:

```
Approve the Availability Sharing FRD draft.
Write it to `docs/pdlc/product/features/availability-sharing.md`.
```

Revision prompt:

```
Revise the Availability Sharing FRD before final write.
Move calendar sync from in-scope behavior to open questions.
Add an error scenario for invalid time zones.
Keep the ID prefix `AVAIL`.
```

Stable IDs matter once a document is approved. If you later edit an existing
FRD, preserve `REQ-*` and `AC-*` IDs when the behavior still means the same
thing. Do not reuse retired IDs for different behavior.

---

### Step 7 — Optionally author foundation specifications

If the product needs shared architecture before feature design, run
`pdlc-foundation-specifications-greenfield` after Product Overview and FRD
context exist. This is useful when multiple features will compose the same
containers or shared capabilities.

Start with diagrams when topology is unclear:

```
Run `pdlc-foundation-specifications-greenfield` in diagrams mode.
Docs root: `docs/pdlc/`.
Product: `Team Scheduling`.
Use Product Overview docs under `docs/pdlc/product/product-overview/` and FRD:
`docs/pdlc/product/features/availability-sharing.md`.
Intent: Browser users publish availability through a scheduling web app. The
web app talks to a scheduling API. The API stores availability, emits audit
events, and integrates later with calendar providers. Calendar sync is out of
scope for v1 but should appear as a future external dependency.
Draft diagrams first and mark uncertain topology as assumptions.
```

Then define deployable units:

```
Run `pdlc-foundation-specifications-greenfield` in containers mode.
Docs root: `docs/pdlc/`.
Product: `Team Scheduling`.
Target containers: Scheduling Web App, Scheduling API, Availability Store,
Audit Event Stream.
Use existing diagrams under `docs/pdlc/design/system-diagrams/`.
Document runtime boundaries, inbound/outbound dependencies, cross-cutting
concerns, contracts, ADRs, assumptions, and open questions.
```

Finally define shared capabilities that feature blueprints will compose:

```
Run `pdlc-foundation-specifications-greenfield` in components mode.
Docs root: `docs/pdlc/`.
Product: `Team Scheduling`.
Shared capabilities: Availability Management, Time Zone Normalization, Audit
Logging.
Use container specs under `docs/pdlc/design/building-blocks/`.
Keep feature-specific UI and business flows out of building-block specs.
```

Foundation specifications may include implementation architecture. They should
stay feature-agnostic: shared containers and reusable capabilities belong in
`design/building-blocks/`; Availability Sharing-specific workflows belong in
the feature blueprint.

---

### Step 8 — Author an implementation-ready feature blueprint

After the FRD is approved, create the feature blueprint before moving to the
next feature. This keeps each product pass complete: product intent, feature
requirements, implementation design, review, and index refresh.

Ask your agent:

```
Run `pdlc-feature-blueprint` for feature `Availability Sharing`.
Use FRD: `docs/pdlc/product/features/availability-sharing.md`.
Use Product Overview docs under `docs/pdlc/product/product-overview/`.
Use foundation specs under `docs/pdlc/design/building-blocks/` if present.
Write the blueprint as a draft first.
```

The feature blueprint can include:

- Domain model and lifecycle states
- Workflows and edge cases
- UI, API, service, and data contracts
- Architecture decisions
- Requirement-to-blueprint coverage

Unlike an FRD, a blueprint may include implementation detail. Keep the boundary
clear: Product docs define WHAT and WHY; blueprints define HOW after product
intent is approved.

---

### Step 9 — Generate implementation work items

After the feature blueprint is approved, decompose it into atomic work items:

```
Run `pdlc-work-items` for feature `Availability Sharing`.
Docs root: `docs/pdlc/`.
Use FRD: `docs/pdlc/product/features/availability-sharing.md`.
Use feature blueprint: `docs/pdlc/design/features/availability-sharing.md`.
Use foundation specs under `docs/pdlc/design/building-blocks/` if present.
Draft work items first.
```

The work items skill is a thin orchestration layer over
`pdlc-implementation-authoring`. It copies applicable REQ/AC text verbatim,
references the approved blueprint/specification, adds COV-tagged E2E
acceptance tests, and keeps each work item independently executable. Because
this is intent-grounded planning, source-code evidence is optional.

Work items should be small enough for one agent session and one commit. If a
work item would touch too many files or has more than one responsibility, split
it before approval.

Expected draft:

```
.agents/work/YYYYMMDD_HHMM-implementation-availability-sharing.md
```

After approval, work items are written one file at a time:

```
docs/pdlc/implementation/work-items/availability-sharing-wi-1-<short-slug>.md
docs/pdlc/implementation/work-items/availability-sharing-wi-2-<short-slug>.md
```

---

### Step 10 — Repeat for the next feature

After Availability Sharing is approved, create another FRD only when the next
feature boundary is clear. For each feature, repeat the full loop: FRD,
feature blueprint, work items, discipline review, and index refresh.

Example prompt:

```
Run `pdlc-product-greenfield` for feature `Coverage Gap Review`.
Docs root: `docs/pdlc/`.
Use Product Overview docs under `docs/pdlc/product/product-overview/` and the
approved Availability Sharing FRD for context.
ID prefix: GAP.
Goal: Support managers can identify support windows with insufficient published
availability before finalizing coverage commitments.
In scope: gap detection, manager review, risk indicators, exportable gap list.
Out of scope: automatic assignment, escalation rules, payroll, time tracking.
```

Expected output after approval:

```
docs/pdlc/product/features/coverage-gap-review.md
```

Keep one feature per FRD. If a request naturally splits into multiple
independent user outcomes, create multiple FRDs instead of one large grouped
document.

---

### Step 11 — Hygiene: discipline review

Ask your agent:

```
Run `pdlc-discipline-review` for docs root `docs/pdlc/`.
```

The agent reviews FRDs and specifications for PDLC discipline. In a greenfield
product-first pass, common must-fix items include:

- An acceptance criterion says "using PostgreSQL" — implementation detail,
  must be removed from the requirement
- `AC-AVAIL-001.2` says "handle invalid availability appropriately" — vague,
  must define observable behavior
- `REQ-AVAIL-003` uses a different prefix than the rest of the file
- One FRD contains both Availability Sharing and Coverage Gap Review — split
  into separate feature documents

The discipline review applies must-fix corrections only. Nice-to-have wording
changes should remain optional unless you explicitly approve them.

---

### Step 12 — Refresh the documentation index

Ask your agent:

```
Run `pdlc-index-refresh` for docs root `docs/pdlc/`.
```

`INDEX.md` is rebuilt with accurate links to product overview documents, FRDs,
and any later design or work item files.

In a greenfield pass, the index should show each approved FRD alongside its
feature blueprint once the per-feature loop is complete.

---

## Tips and Common Pitfalls

### Start with intent, not architecture

Greenfield docs are anchored in goals, users, constraints, and decisions.
Avoid starting with database tables, endpoints, queues, or framework choices.
Those choices belong in downstream specifications or blueprints.

### Separate facts, assumptions, and questions

When context is incomplete, label it. A useful assumption can unblock a draft;
an unlabeled assumption turns into product fiction. Keep open questions visible
until a stakeholder resolves them.

### Keep one FRD per feature

"Team Scheduling" is a product area. "Availability Sharing" is a feature.
FRDs should cover one independently understandable feature, with one stable ID
prefix and one coherent set of user outcomes.

### Do not invent metrics

Use precise targets only when supplied. If the team has not chosen targets,
write placeholders such as "Target to be confirmed" or list candidate
measurement methods without pretending the target is approved.

### Preserve stable IDs after approval

After an FRD is approved, downstream specs, work items, tests, and reviews may
reference its `REQ-*` and `AC-*` IDs. Preserve IDs for unchanged behavior. Add
new IDs for new behavior. Retire IDs rather than reassigning them.

### Use draft-first review for missing artifacts

Greenfield skills draft missing Product Overview documents and FRDs under
`.agents/work/` before writing final files. This gives stakeholders a review
point before intent becomes canonical documentation.

### Run discipline review before handoff

`pdlc-discipline-review` catches issues that make downstream design and
implementation harder: vague ACs, mixed prefixes, implementation details in
requirements, and over-broad FRDs.

### Re-use examples when tone is unclear

When you are unsure whether a requirement or overview document matches the
expected tone and structure, point your agent at `references/examples/` and
`references/templates/`.

---

## Skipping Steps

Not all projects need all steps. Common shortcuts:

| Scenario | Steps to skip |
|---|---|
| Product overview already exists and is current | Skip step 2; load existing overview docs before writing FRDs |
| Foundation topology is already decided or not needed | Skip step 4; compose existing building-block specs in the feature blueprint if present |
| Only one feature needs planning | Complete one FRD, feature blueprint, and work item set, then run discipline review and index refresh |
| Metrics are undecided | Draft `success-metrics.md` with open questions; do not invent targets |
| Existing code is the source of truth | Use `tutorial-brownfield.md` instead |

---

## Reference

| Resource | Path |
|---|---|
| Product overview greenfield skill | `skills/pdlc-product-overview-greenfield/SKILL.md` |
| Product greenfield FRD skill | `skills/pdlc-product-greenfield/SKILL.md` |
| Foundation specifications greenfield skill | `skills/pdlc-foundation-specifications-greenfield/SKILL.md` |
| Work items skill | `skills/pdlc-work-items/SKILL.md` |
| Docs init skill | `skills/pdlc-docs-init/SKILL.md` |
| Discipline review skill | `skills/pdlc-discipline-review/SKILL.md` |
| Index refresh skill | `skills/pdlc-index-refresh/SKILL.md` |
| Feature blueprint skill | `skills/pdlc-feature-blueprint/SKILL.md` |
| Greenfield conventions | `references/greenfield-conventions.md` |
| Syntax guide | `references/syntax-guide.md` |
| Document templates | `references/templates/` |
| Worked examples | `references/examples/` |

All paths are relative to the plugin root.
