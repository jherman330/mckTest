# Agent Prompt Recipes: 8090-Style Docs

Copy-paste prompts for a coding agent. Assumes **brownfield / code-first**
where the existing codebase is ground truth. Adjust paths, feature names,
and `PREFIX` values to match your repository.

**Typical order:** §1 → §2 → §3-§7 (as needed) → §10 (skeptic) → §8-§9
(planned changes) → §11-§13 (hygiene).

---

## 0. Session Bootstrap

```markdown
You are working in a repo that uses Software Factory-style documentation.

Read the 8090-pdlc-artifacts plugin references:
1. `references/methodology.md` — document types, ID formats, workflow
2. `references/syntax-guide.md` — mentions and structured blocks

Our docs root is: `<docs-root>/`
Source code root is: `<src-root>/`

Brownfield / code-first: code is ground truth; documents are derived or
updated to match it. If product intent exists in prose (README, ADRs,
tickets), treat it as hypothesis until corroborated by code or explicitly
marked as forward-looking.

Do not invent files or behaviors: ground claims in the codebase.

When you must describe planned behavior not yet in code, isolate it under
a clearly labeled subsection (e.g. **Planned / not in code**) and do not
mix it into reverse-engineered REQ/AC as if it were shipped.

Quality bar: Treat the first documentation pass as provisional. A second
skeptical reverse-engineering pass is expected before anyone relies on the
docs (see recipe §10). Traceability files are for spot-checking claims
with file/line evidence — they do not replace re-reading the code
skeptically.
```

---

## 1. Create the Docs Tree + INDEX

```markdown
Create `<docs-root>/` with this structure (empty files OK except INDEX):

- requirements/product-overview/
- requirements/features/
- blueprints/foundation/
- blueprints/system-diagrams/
- blueprints/features/
- planner/                 # <feature-slug>-workorders.md per feature
- traceability/

Write `<docs-root>/INDEX.md` that explains:
- What each folder holds
- The Requirements → Blueprints → Work Orders flow
  (legacy names: Refinery → Foundry → Planner)
- How traceability files are used
```

---

## 2. Establish Vertical Slice Scope

```markdown
Before drafting artifacts, define the vertical slice for this effort.

Produce a short markdown section (can live in `<docs-root>/INDEX.md` or
`<docs-root>/scope-<slice>.md`) containing:

1. **Slice name** — e.g. "authentication", "checkout", "sync worker"
2. **In scope** — user-visible capabilities, boundaries, and data owned
   by this slice
3. **Out of scope** — adjacent areas explicitly deferred
4. **Code anchors** — top-level dirs, packages, services, or globs the
   agent should read first (actual paths under `<src-root>/`)
5. **ID prefix** — proposed REQ-<PREFIX>-### / AC-<PREFIX>-###.# for this
   slice (stable for the life of the slice)

Do not write FRDs or blueprints in this step — only scope and navigation
hints for later prompts.
```

---

## 3. Reverse Engineer: Product Overview Narratives

```markdown
Under `<docs-root>/requirements/product-overview/`, create the six narrative
overview documents using `references/templates/product-overview.md`.

For each document, gather evidence from the codebase:
- Business Problem: README, issue patterns, "TODO"/"FIXME" comments
- Current State: integration code, migration scripts, adapter patterns
- Personas: auth/authz code, API routes, UI components, test fixtures
- Product Description: entry points, feature flags, public API surface
- Success Metrics: analytics/telemetry code, logging, dashboards
- Technical Requirements: security configs, perf tests, CI/CD pipelines

Rules:
- Write in plain language, executive-readable
- Cite evidence: link to files/lines that support each claim
- Mark uncertain inferences with "Inferred:" prefix and 🟡 status
- Do not invent claims without code evidence — leave sections sparse if
  evidence is thin

Output:
- Six product overview documents under `<docs-root>/requirements/product-overview/`
- A brief evidence summary at the end of each document listing key source
  files
```

---

## 4. Reverse Engineer: System Diagram + Containers

```markdown
From `<src-root>/`, produce:

1. `<docs-root>/blueprints/system-diagrams/system-overview.md` using
   `references/templates/system-diagram.md`
   - Mermaid for major containers and data flows
   - Narrative for anything ambiguous

2. One container blueprint per deployable unit under
   `<docs-root>/blueprints/foundation/` using
   `references/templates/container-blueprint.md`
   - Names must match real services/apps in the repo (package names,
     Docker compose services, k8s deployments, etc.)

Start by listing evidence: which files prove each container exists.
```

---

## 5. Reverse Engineer: Component Blueprints

```markdown
Identify shared capabilities in `<src-root>/` (auth, notifications,
persistence, shared domain services).

For each capability, add a Component Blueprint under
`<docs-root>/blueprints/foundation/` using
`references/templates/component-blueprint.md`.

Rules:
- Use `#PascalCase` for runtime components that exist in code
- Use `CamelOrSnakeTypes` for schemas/DTOs/models
- Do not duplicate type definitions across blueprints

Then append entries to `<docs-root>/traceability/blueprint-traceability.md`
following `references/traceability/blueprint-traceability.md`.
```

---

## 6. Reverse Engineer: FRD from Code

```markdown
Feature slice: "<feature-name>"
Requirement prefix: REQ-<PREFIX>-### and AC-<PREFIX>-###.#

From `<src-root>/`, draft `<docs-root>/requirements/features/<slug>.md` using
`references/templates/feature-requirements.md`.

Constraints:
- Requirements describe observable behavior (WHAT/WHY), not implementation
- Each AC is testable and atomic (one behavior)
- Use shall/should/may correctly

Then create `<docs-root>/traceability/requirements-traceability.md` per
`references/traceability/requirements-traceability.md`.

Mark 🟡/🔴 honestly where code paths are unclear or missing.
```

---

## 7. Feature Blueprint (Compose + Feature-Specific Design)

```markdown
Using:
- FRD: `<docs-root>/requirements/features/<slug>.md`
- Component blueprints in `<docs-root>/blueprints/foundation/`

Author `<docs-root>/blueprints/features/<slug>-blueprint.md` using
`references/templates/feature-blueprint.md`.

Composition-first:
- List which component blueprints are composed and how
- Only then document feature-specific components and contracts

Cross-link with `@FRD title` style references where helpful.
```

---

## 8. Evolve Docs for a Planned Change

Use when the slice is already documented from code (§6-§7) and you want
FRD + feature blueprint to describe a delta you will implement. Current
code informs the baseline; the prompt updates artifacts for the next state.

```markdown
We intend to change the system (not only document it).

Inputs:
- Current FRD: `<docs-root>/requirements/features/<slug>.md`
- Current feature blueprint: `<docs-root>/blueprints/features/<slug>-blueprint.md`
- Change intent: "<short description>"

Tasks:
1. Update the FRD: add or revise REQ-* / AC-* (atomic, testable,
   implementation-agnostic)
2. Update the feature blueprint to implement those requirements
3. Keep IDs stable where behavior is unchanged

Do not produce work orders unless explicitly asked.
```

---

## 9. Work Orders for a Planned Change

```markdown
We are changing: "<short change description>"

Inputs:
- FRD: `<docs-root>/requirements/features/<slug>.md`
- Feature blueprint: `<docs-root>/blueprints/features/<slug>-blueprint.md`

Produce work orders as `<docs-root>/planner/<feature-slug>-workorders.md`
(one file per feature) using `references/templates/work-order.md`.

Follow scoping rules:
- One responsibility per work order (no "and also")
- Vertical slices preferred
- Touch ≤5-7 files per WO; system runnable after each
- Requirements section copies FRD text verbatim

Include suggested branch names or sequencing notes if dependencies exist.
```

---

## 10. Skeptic Pass: Second Reverse-Engineering Review

```markdown
Pass 2 — skeptic mode. The documents under `<docs-root>/` are provisional.
Your job is to disprove them with the codebase.

For each major claim:
1. Find contradicting or missing evidence in `<src-root>/`
2. Fix or delete the document text so it matches code
3. Tighten cross-references and IDs

Update `<docs-root>/traceability/*.md` as a spot-check aid: adjust 🟢🟡🔴,
file+line links, and Coverage Report tables. Traceability supports
verification; it does not replace skeptical reading of the code.

Deliver a short changelog summary (what you corrected, what you removed,
what stayed 🟡/🔴 and why).
```

---

## 11. Traceability Audit (Mid-Sprint Hygiene)

Use after refactors or before release to spot-check and maintain
traceability artifacts.

```markdown
Audit `<docs-root>/traceability/` against current `<src-root>/`.

For each partial or untraced entry, either:
- Upgrade to traced with new file+line evidence, or
- Narrow the FRD/blueprint claim so it matches code, or
- Mark as deferred with explicit reason

Update the Coverage Report tables.
```

---

## 12. Factory Discipline Review

```markdown
Review these paths for Software Factory discipline (do not rewrite for
style alone):

- FRDs: `<docs-root>/requirements/features/` (and product overview if in scope)
- Blueprints: `<docs-root>/blueprints/`

Using `references/syntax-guide.md` and comparing to `references/examples/`:
- Requirements: implementation-agnostic; one behavior per AC; correct
  shall/should/may
- Blueprints: code-grounded # / backtick usage; composition-first feature
  blueprints; no duplicated model walls of text
- IDs: consistent PREFIX, no orphaned REQ/AC references across
  FRD ↔ blueprint ↔ work orders

Output a concise issue list (severity: must-fix vs nice-to-have) with
file paths; apply fixes only where must-fix.
```

---

## 13. Refresh INDEX.md

Use after the docs tree grows or changes (new FRDs, feature blueprints,
guides, or folders). Ground the hub in what actually exists under
`<docs-root>/`, not a remembered list.

```markdown
Refresh `<docs-root>/INDEX.md` as the human navigation hub.

### 1. Rebuild the table of contents from the filesystem
- Walk `<docs-root>/` (top-level markdown, `requirements/`, `blueprints/`,
  `planner/`, `traceability/`, and any other doc folders).
- Replace or update the ToC / document index so every linked path exists.
  Use relative links consistent with the rest of the file.
- Group entries the way humans browse: e.g. Guides, Requirements,
  Blueprints & Diagrams, Work Orders, Traceability. Include legacy names
  (Refinery, Foundry, Planner) only where existing docs still use them.

### 2. Requirements ↔ feature blueprints cross-reference
- Under `requirements/features/`, list each FRD.
- Under `blueprints/features/`, list each feature blueprint.
- Add or update a single table mapping FRD path → matching feature
  blueprint path (same feature slug / stable ID prefix where applicable).
- Call out gaps explicitly: FRD with no blueprint, blueprint with no FRD.
- Do not invent files: only rows for paths that exist.

### 3. Consistency pass
- Keep tone aligned with the existing INDEX (hub for humans, not agent
  instructions).

Deliver: updated `<docs-root>/INDEX.md` only.
```

---

## Tips for Humans

- **Keep slices small** — one feature or one subsystem per pass; read real
  entrypoints and tests before writing narrative docs
- **Always schedule pass 2** — run recipe §10 (skeptic) after any
  first-pass draft you care about
- **Reject uncited claims** — if there is no file/line anchor, it belongs
  in questions, not requirements
- **Document shipped behavior first** — complete §6-§7 (and §10) for the
  current slice before §8-§9; work orders should copy REQ/AC that match
  today's code unless §8 has explicitly updated them for the change
- **Re-use examples** — point the agent at `references/examples/` when
  tone or structure is unclear
- **Hub hygiene** — after adding or renaming FRDs/feature blueprints, run
  recipe §13 so `INDEX.md` stays a truthful map of the tree
