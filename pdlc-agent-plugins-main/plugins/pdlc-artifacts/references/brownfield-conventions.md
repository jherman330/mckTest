# Brownfield Conventions

Conventions for code-first (brownfield) documentation workflows using the
PDLC methodology. This is a deep reference. Runtime skills should load
`references/brownfield/core-rules.md` first and consult this file only when
they need the full workflow sequence, decision gates, file naming rules, or
slice-loading protocol.

For shared artifact authoring conventions, see
`references/artifact-authoring-conventions.md`. For general document taxonomy
and writing principles, see `references/methodology.md`.

---

## Operating Rules

The following rules apply to every brownfield documentation task. Shared rules
such as RULE-DRAFT-FIRST, RULE-LOADFIRST, RULE-SINGLE-FILE,
RULE-NO-HOW-IN-REQUIREMENTS, and RULE-TRACE-SEPARATE are defined in
`references/artifact-authoring-conventions.md`.

> **RULE-BROWNFIELD** — Code is ground truth. Documents are derived from
> or updated to match the source roots (`<src-roots>`). Prose intent
> (README, ADRs, tickets) is hypothesis until corroborated by code or
> explicitly marked forward-looking.

> **RULE-LOADFIRST (brownfield narrowing)** — Reconcile existing artifacts
> against `<src-roots>`: correct text that contradicts code, tighten weak
> claims, add missing sections, and mark [PARTIAL]/[UNTRACED] where evidence is
> unclear. Only create files or sections that are missing.

> **RULE-TRACE-SEPARATE (brownfield owner)** — Traceability updates are
> performed exclusively via the `pdlc-traceability-brownfield` skill. After any
> recipe that changes REQ/AC or specifications, run
> `pdlc-traceability-brownfield` as a separate step.

> **RULE-PLANNED-LABEL** — When describing behavior not yet reflected in
> code, isolate it under a clearly labeled subsection (e.g. **Planned /
> not in code**). Never mix planned behavior into reverse-engineered
> REQ/AC as if it were shipped.

---

## Skill Disambiguation

This plugin ships multiple skills. Several share the trigger phrase "reverse
engineer." When the user says "reverse engineer [feature]" without
specifying an artifact type:

1. **Ask which phase** — Product (FRD), Design (specification), or the
   full brownfield pipeline?
2. **If the user says "everything" or "full pass"** — run the canonical
   §0–§14 sequence from the Brownfield Workflow Sequence below.
3. **If a slice file already exists** — default to the next uncompleted
   step in the brownfield workflow for that slice.

When in doubt, present the Brownfield Workflow Sequence table to the user
and let them choose.

---

## Artifact Authoring Guardrails

These guardrails apply to all brownfield documentation tasks in addition to the
shared guardrails in `references/artifact-authoring-conventions.md`.

**Specifications are code-grounded:** `#ComponentName` mentions must
correspond to actual runtime components. `` `ElementName` `` mentions
must correspond to actual schemas, types, or models. Architecture
fiction is the primary failure mode.

**Skeptic pass is mandatory:** First-pass documentation is provisional.
Run `pdlc-skeptic-pass-brownfield` after every documentation session
before relying on the docs.

---

## Brownfield Workflow Sequence

The canonical order for reverse-engineering a codebase into PDLC
documentation. Skills map to these steps.

| Step | Action | Skill |
|------|--------|-------|
| 1 | Create the docs tree and INDEX.md | `pdlc-docs-init` |
| 2 | Define vertical slice scope (optional context for Product Overview) | `pdlc-slice-scope-brownfield` |
| 3 | Reverse-engineer product overview narratives | `pdlc-product-overview-brownfield` |
| 4 | Reverse-engineer system diagrams | `pdlc-foundation-specifications-brownfield` (diagrams) |
| 5 | Reverse-engineer container specifications | `pdlc-foundation-specifications-brownfield` (containers) |
| 6 | Reverse-engineer component specifications | `pdlc-foundation-specifications-brownfield` (components) |
| 7 | Reverse-engineer FRDs | `pdlc-product-brownfield` |
| 8 | Reverse-engineer feature specifications | `pdlc-design-brownfield` |
| 9 | Update traceability matrices | `pdlc-traceability-brownfield` |
| 10 | Skeptic pass (second review) | `pdlc-skeptic-pass-brownfield` |
| 11 | Update traceability after skeptic pass | `pdlc-traceability-brownfield` |
| 12 | Factory discipline review | `pdlc-discipline-review` |
| 13 | Refresh INDEX.md | `pdlc-index-refresh` |
| 14 | Generate work items for planned changes | `pdlc-work-items` |

Step 2 is optional context for Product Overview and required context for the
later per-slice skills. Step 3 is product or product-area level and can use
slice files as optional additional context. Steps 4–8 are per-slice. Run them
as a group for one slice before starting the next. Steps 9–13 are hygiene
operations; run them as needed. Step 14 is forward-engineering — run it after
the relevant current-state FRD and specification are documented. Slice files
are useful context for Step 14, not hard implementation boundaries.

Optional companion: run `pdlc-sync-check` from `pdlc-quality-gates` when
docs/code drift is suspected, after refactors, before relying on recovered
docs, or before turning planned docs into implementation work. In brownfield
docs-root mode it reports drift and routes findings back to the owning
skills above; traceability still runs after source docs settle, and
`INDEX.md` refresh still runs last.

---

## Slices Folder Convention

A **vertical slice** is one feature or subsystem bounded for a single
reverse-engineering pass. Every slice has exactly one canonical file under
`<docs-root>/slices/`.

### Slice File Location

```
<docs-root>/slices/slice-<slug>.md
```

The `<slug>` is kebab-case and stable for the life of the slice (e.g.,
`authentication`, `checkout`, `sync-worker`). The `slice-` prefix is
mandatory — it distinguishes slice scope files from other content that
may live alongside them.

### Required Sections in Every Slice File

1. **Slice name** — human title (e.g. "Authentication", "Checkout",
   "Sync worker")
2. **In scope** — user-visible features, boundaries, and data owned by
   this slice
3. **Out of scope** — adjacent areas explicitly deferred
4. **Code anchors** — hyperlinked dirs, packages, services, or globs
   under `<src-roots>` that bound reverse-engineering evidence for this
   slice. The agent reads these paths first.
5. **ID prefix** — `REQ-<PREFIX>-###` / `AC-<PREFIX>-###.#` for this
   slice. One PREFIX per slice file; stable for the life of the slice.
6. **User journey flows** — one or more Mermaid diagrams showing
   user-facing journeys through this slice. Mandatory for slices that
   touch user-visible behavior. If the slice is purely infrastructure,
   note that explicitly and skip the diagram.
7. **Toggle & configuration matrix** — matrix table and combination
   impact diagram for feature flags, environment toggles, and config
   switches. Mandatory when the slice has toggles/config; note
   explicitly and skip if none exist. Includes dangerous/unsupported
   combinations. Always `role: core`.

Optional:
8. **Related FRD / specification** — paths under `product/features/` and
   `design/features/` once they exist.

Required:
9. **`agent_sections` front matter** — see the Slice File Loading
   Protocol below.

### INDEX.md Links

After creating or updating a slice file, add a link to it in
`<docs-root>/INDEX.md` under a **Slices** or **Scope** subsection.

---

## File Naming Conventions

All artifact paths are relative to `<docs-root>/`.

| Artifact Type | Path Pattern | Notes |
|---|---|---|
| Slice file | `slices/slice-<slug>.md` | One per slice; slug is stable |
| FRD | `product/features/<slug>.md` | Slug matches slice slug unless slice overrides |
| Feature specification | `design/features/<slug>.md` | Same basename as paired FRD |
| Container specification | `design/building-blocks/<name>-container.md` | Name matches real service/app name |
| Component specification | `design/building-blocks/<name>-component.md` | Kebab-case capability name |
| System diagram | `design/system-diagrams/<name>.md` | One perspective per file |
| Work item file | `implementation/work-items/<feature-slug>-wi-<N>-<short-slug>.md` | One atomic work item per file |
| Traceability (reqs) | `traceability/requirements-traceability.md` | Managed by traceability skill only |
| Traceability (bp) | `traceability/specification-traceability.md` | Managed by traceability skill only |
| INDEX | `INDEX.md` | Navigation hub at docs root |

---

## Slice File Loading Protocol

Slice files must include an `agent_sections` YAML front matter block that
declares each section's role and relevance keywords. Follow this protocol
to reduce token consumption on large slice files.

### Protocol Steps

1. Read the front matter first (everything between opening `---` and
   closing `---`).
2. Always load `role: core` sections — they define scope, code anchors,
   and user journeys.
3. Skip `role: reference` sections by default. Load them only if the
   current task matches any keyword in that section's `skip_unless` list.
4. Use `Read(offset=, limit=)` to skip reference sections — the `lines`
   field in each entry gives start and end line numbers for targeted reads.

This protocol reduces token consumption by ~60–70% for tasks that don't
need reference material (metrics, architectural observations).

### Example Front Matter Skeleton

```yaml
---
agent_sections:
  - heading: "Slice name / In scope / Out of scope"
    role: core
    lines: [1, 30]
  - heading: "Code anchors"
    role: core
    lines: [31, 45]
  - heading: "User journey flows"
    role: core
    lines: [46, 90]
  - heading: "Toggle & configuration matrix"
    role: core
    lines: [91, 150]
  - heading: "Metrics & architectural observations"
    role: reference
    skip_unless: [metrics, architecture, observations]
    lines: [151, 190]
---
```

Update `lines` values after editing the slice file to keep them accurate.

---

## Decision Gate Pattern

The decision gate is the core brownfield pattern for every artifact type.
Apply it before writing any artifact file.

```
Does the target file already exist under <docs-root>/?
    │
    ├─ YES → Load the file completely.
    │        Reconcile each section against <src-roots>:
    │          - Correct text that contradicts code
    │          - Add missing sections
    │          - Mark [PARTIAL]/[UNTRACED] where code is unclear
    │          - Keep stable IDs where behavior still matches
    │        Edit the existing file directly (RULE-SINGLE-FILE).
    │
    └─ NO  → Draft the file under .agents/work/ from the appropriate template.
             Fill it using code evidence from <src-roots>.
             Apply the same [PARTIAL]/[UNTRACED] markers where evidence is thin.
             Present the draft for human approval before writing the final file.
```

This gate prevents overwrites and enforces reconcile-first behavior
(RULE-LOADFIRST). It is embedded in the Process section of every
brownfield skill.

### Status Markers

| Marker | Meaning |
|--------|---------|
| [TRACED] | Claim fully traced — file/line evidence available |
| [PARTIAL] | Claim partial or uncertain — evidence thin or inferred |
| [UNTRACED] | Claim contradicted by code or no evidence found |

---

## Mention Syntax (Brownfield Specifications)

Use the same mention syntax as general specifications:

| Syntax | References | Example |
|--------|-----------|---------|
| `#PascalCase` | Runtime components that exist in code | `#AuthService` |
| `` `CamelOrSnakeTypes` `` | Schemas, DTOs, models, enums | `` `UserToken` `` |
| `@DocumentTitle` | Cross-references to other artifacts | `@Authentication FRD` |

Reference large type definitions once and link with backticks rather than
duplicating across specifications.

---

## Relationship to Other Reference Files

| File | Scope |
|------|-------|
| `references/methodology.md` | General authoring conventions — document taxonomy, ID formats, writing principles. Not modified for brownfield. |
| `references/artifact-authoring-conventions.md` | Shared authoring rules used by both greenfield and brownfield workflows. |
| `references/brownfield-conventions.md` | This file — brownfield-specific conventions. |
| Installed from a skill: `../_references/pdlc-artifacts/prompt-recipes.md`; source: `plugins/pdlc-artifacts/references/prompt-recipes.md`; installed from this reference directory: `prompt-recipes.md` | Recipe router that points skills to focused files under `recipes/`. References this file for rule definitions. |
| `references/brownfield-syntax-guide.md` | Brownfield mention syntax, ID conventions, component/model block syntax, Specification section headers, authoring checklist. |
| `references/traceability/` | Traceability guides loaded by `pdlc-traceability-brownfield`. |

All paths are relative to this file's plugin root.
