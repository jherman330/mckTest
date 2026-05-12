---
name: pdlc-slice-scope-brownfield
description: |
  Define a vertical slice for a brownfield documentation pass: scope
  boundaries, code anchors, ID prefix, and user journey flows.
  Triggers: "define slice", "slice scope", "vertical slice",
  "scope feature", "code anchors", "establish slice", "new slice".
---

# Slice Scope — Brownfield

Define the vertical slice that bounds a single reverse-engineering pass.
One slice = one feature or subsystem. All subsequent brownfield skills
read this file to determine what code is in scope and what PREFIX to use
for IDs.

## When to Activate

- Human asks to define, create, or update a vertical slice
- A new feature or subsystem is about to be documented
- Code anchors for an existing slice need updating after a refactor

**Skip this skill for:** repo-wide documentation passes. If the human
wants to document the whole codebase at once, push back and recommend
starting with a single feature slice.

## Operating Rules

> **RULE-BROWNFIELD** — Code is ground truth. The slice file records what
> the code actually does, not what was intended. Inferred claims are marked
> [PARTIAL].

> **RULE-SINGLE-FILE** — Each slice has exactly one canonical file. Edit
> the existing `<docs-root>/slices/slice-<slug>.md` directly if it exists. Never
> produce a "v2" or candidate copy.

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree (created
  by `pdlc-docs-init`)
- **Source root(s)** (`<src-roots>`) — one or more source code paths to
  scan for evidence
- **Slice name** — human title for this slice (e.g., "Authentication",
  "Checkout", "Sync worker")

## Process

### Step 1: Check for existing slice file

Check whether `<docs-root>/slices/slice-<slug>.md` already exists (derive
the slug as kebab-case from the slice name).

- **File exists →** Load it completely. Update sections that are stale
  (code anchors, user journeys, scope boundaries). Keep the slug and
  PREFIX stable.
- **File missing →** Draft the slice file in
  `.agents/work/YYYYMMDD_HHMM-slice-<slug>.md` using the structure below.
  Present the draft for human approval before writing the approved content
  to `<docs-root>/slices/slice-<slug>.md`.

### Step 2: Analyze source roots

Scan `<src-roots>` to identify:
- Primary entry points, packages, services, or modules for this slice
- Code paths that belong inside vs. outside the slice boundary
- Existing user-visible behavior that the slice mediates

Use this analysis to populate the Code anchors and User journey flows.

### Step 3: Write the slice file

`<docs-root>/slices/slice-<slug>.md` must contain these sections:

1. **Slice name** — human title
2. **In scope** — user-visible features, boundaries, and data this slice
   owns
3. **Out of scope** — adjacent areas explicitly deferred (name them)
4. **Code anchors** — hyperlinked dirs, packages, or globs under
   `<src-roots>` that bound this slice. These are the paths agents read
   first for brownfield evidence. Be specific; avoid repo-root wildcards.
5. **ID prefix** — `REQ-<PREFIX>-###` / `AC-<PREFIX>-###.#` for this
   slice. Propose a short (2–5 char) prefix derived from the slice name.
   This prefix is stable for the life of the slice.
6. **User journey flows** — one or more Mermaid diagrams showing
   user-facing journeys through this slice. **Mandatory** for slices that
   touch user-visible behavior.

   For each journey:
   - Use `flowchart TD` or `sequenceDiagram` — choose whichever
     communicates the flow more clearly
   - Start from the user action or entry point; end at the observable
     outcome
   - Scope diagrams to what this slice owns; show adjacent slices or
     external systems as boundary nodes
   - If a journey is inferred (not fully traceable), mark the diagram
     title with [PARTIAL] and add a note

   If the slice is purely infrastructure with no user-visible behavior,
   note that explicitly and skip the diagram.

7. **Toggle & configuration matrix** — **mandatory** when the slice has
   feature flags, environment toggles, config switches, or any
   combinatorial runtime knobs. If the slice has none, note that
   explicitly and skip.

   Contents:
   - **Matrix table** — rows are toggle/config names; columns include:
     description, possible values, default value, scope (per-user /
     per-tenant / global), and behavioral impact summary.
   - **Combination impact diagram** — a Mermaid diagram (`flowchart` or
     `stateDiagram-v2`) showing how key toggle combinations alter the
     slice's behavior. Focus on combinations that change user-visible
     outcomes or activate/deactivate major code paths.
   - **Dangerous / unsupported combinations** — call out toggle states
     that are mutually exclusive, deprecated, or known to cause issues.
     Mark inferred entries with [PARTIAL].

   This section is `role: core` in `agent_sections` — toggles and config
   combinations dictate real requirements and must always be loaded by
   downstream skills.

8. **Related FRD / specification** (optional) — paths under
   `product/features/` and `design/features/` once paired artifacts exist.
   Omit this section on first creation; add it when FRD and feature
   specification skills produce the paired files.

9. **`agent_sections` front matter** (required) — add a YAML front matter
   block at the top of the file following the Slice File Loading Protocol
   in `../_references/pdlc-artifacts/brownfield-conventions.md`.

   Role classification:
   - Sections 1–7 → `role: core` (scope, anchors, journeys, toggles)
   - Metrics, architectural observations → `role: reference` with
     `skip_unless` keywords and `lines` ranges (informational only, safe
     to skip when not relevant to the task)

### Step 4: Update INDEX.md

Add a link to the new or updated slice file in `<docs-root>/INDEX.md`
under the **Slices** (or **Scope**) subsection. Use relative paths.

## Output

- `<docs-root>/slices/slice-<slug>.md` — canonical slice scope file
  (updated directly if existing, or created after draft approval)
- Updated `<docs-root>/INDEX.md` — links to slice file under Slices
  section

## Verification

- Slice file contains all 7 required sections (Slice name, In scope, Out
  of scope, Code anchors, ID prefix, User journey flows, Toggle &
  configuration matrix) — or the toggle section explicitly notes no
  toggles/config exist
- Toggle matrix table has columns: description, possible values, default,
  scope, and behavioral impact
- Combination impact diagram is present when multiple toggles interact
- `agent_sections` YAML front matter is present with toggle matrix marked
  `role: core`
- Code anchors point to real paths that exist under `<src-roots>`
- PREFIX is proposed (not left as `<PREFIX>`)
- User journey Mermaid diagram is present for user-visible slices
- INDEX.md Slices section links to the new file
- No FRD or specification content is in the slice file (scope only)

## Escalation

Stop and ask the human if:
- `<docs-root>` does not contain a `slices/` folder — run
  `pdlc-docs-init` first
- The slice scope is ambiguous (e.g., "the whole auth system" spans 3
  services) — recommend splitting into sub-slices
- An existing PREFIX would conflict with a new slice — show both and ask
  the human to choose

## Reference

> **Recipe**: `../_references/pdlc-artifacts/recipes/brownfield-index.md`
> **Conventions**: `../_references/pdlc-artifacts/brownfield-conventions.md` — Slices Folder
> Convention and Slice File Loading Protocol sections
> **Examples**: `../_references/pdlc-artifacts/examples/` — worked slice examples

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
