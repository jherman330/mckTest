---
name: pdlc-foundation-specifications-brownfield
description: |
  Reverse-engineer foundation specifications from an existing codebase —
  system diagrams, container specifications, and component specifications.
  Detects mode from user intent; can also be set explicitly.
  Triggers: "reverse engineer system diagrams",
  "system architecture from code", "container topology",
  "architecture diagrams from code", "discover containers",
  "reverse engineer container specifications",
  "container specifications from code", "deployable units",
  "specification containers from code", "document containers",
  "reverse engineer component specifications",
  "component specifications from code", "shared capabilities",
  "document shared components",
  "specification shared capabilities from code",
  "foundation specifications from code".
---

# Foundation Specifications — Brownfield

Reverse-engineer foundation-level specifications from source code. This skill
covers three artifact types, selected by **mode**:

| Mode | Artifact | Output path |
|------|----------|-------------|
| `diagrams` | System diagrams (Mermaid) | `<docs-root>/design/system-diagrams/` |
| `containers` | Container specifications (deployable units) | `<docs-root>/design/building-blocks/<name>-container.md` |
| `components` | Component specifications (shared capabilities) | `<docs-root>/design/building-blocks/<name>-component.md` |

**Recommended execution order:** diagrams → containers → components. Container
boundaries scope component discovery; diagram evidence feeds container
identification.

---

## Mode Detection

Detect mode from the user's request:

| Keywords | Mode |
|----------|------|
| "system diagrams", "architecture diagrams", "container topology", "discover containers" | `diagrams` |
| "container specifications", "deployable units", "document containers" | `containers` |
| "component specifications", "shared capabilities", "shared components" | `components` |

If the request is ambiguous, ask which mode to use. If the user says "all
foundation specifications" or "full foundation pass", run all three modes in
the order above.

---

## Operating Rules

> **RULE-BROWNFIELD** — Code is ground truth. Specifications describe what the
> code actually deploys, not what was intended.

> **RULE-LOADFIRST** — Before writing, check whether the target file exists. If
> it does, load and reconcile against code. Only create what is missing.

> **RULE-SINGLE-FILE** — Each container/component has exactly one canonical
> specification file. Edit it directly. No scratch or candidate copies.
> *(containers and components modes only)*

> **RULE-TRACE-SEPARATE** — After specifications change, run
> `pdlc-traceability-brownfield` as a separate step. Do not update
> `<docs-root>/traceability/` files here.
> *(containers and components modes only; diagram-only changes are no-op
> unless they alter or expose specification claims)*

> **RULE-PLANNED-LABEL** — Behavior not reflected in code must be isolated
> under `Planned / not in code`. Do not mix planned topology,
> containers, or components into reverse-engineered current-state claims.

Use [TRACED]/[PARTIAL]/[UNTRACED] honestly for diagram, container, and
component claims whose evidence is complete, incomplete, or missing.

---

## Inputs Required

- **Docs root** (`<docs-root>`) — path to the documentation tree
- **Source root(s)** (`<src-roots>`) — one or more source code paths
- **Slice file(s)** — one or more `<docs-root>/slices/slice-<slug>.md` that
  define the in-focus scope for this pass

---

## Mode: diagrams

Discover all deployable units, classify them relative to the slice scope, and
produce or reconcile Mermaid diagrams.

### When to Activate

- `<docs-root>/design/system-diagrams/` is empty or out of date
- A refactor has changed container topology and diagrams need reconciling

### Process

1. **Load slice files.** The union of Code anchors identifies in-focus
   containers. Other containers appear in diagrams but from structural
   evidence only.

2. **Load existing diagrams progressively.** Start with the docs index and
   slice-referenced diagram files under `<docs-root>/design/system-diagrams/`.
   Expand to additional diagram files only when discovery finds a dependency or
   topology edge that needs reconciliation.

3. **Discover all containers.** Scan `<src-roots>` for evidence:
   - Dockerfiles and docker-compose services
   - CI job definitions (build targets, deployment jobs)
   - Kubernetes manifests and Helm charts
   - Application entrypoints (main, index, app, server)
   - `pom.xml` / `build.gradle` / `pyproject.toml` roots
   - Daemon configs or systemd service definitions

   Record evidence files and in-focus vs contextual status per container.

4. **Update or draft diagrams.** Per file under
   `<docs-root>/design/system-diagrams/` using
   `../_references/pdlc-artifacts/templates/system-diagram.md`:
   - **Exists →** Update Mermaid and narrative to match code.
   - **Missing →** Draft in `.agents/work/YYYYMMDD_HHMM-system-diagram-<name>.md`.
     Present for approval before writing to final path.

   Produce at minimum `system-overview.md` with full C4 container-level
   topology. Additional diagrams per perspective:

   | Diagram type | Purpose |
   |---|---|
   | System Architecture | C4 container topology — all deployable units and interactions |
   | Entity Relationship Diagram | Cross-service domain model relationships |
   | Flow Diagram | End-to-end process or data flows spanning containers |
   | Component Interaction | Capability wiring where container view is too coarse |

### Output

- Updated or approved diagram files under `<docs-root>/design/system-diagrams/`
- Container evidence list

### Verification

- `system-overview.md` exists
- Every discovered container appears in at least one diagram
- In-focus containers are distinguished from contextual ones
- Each Mermaid diagram is syntactically valid
- No diagrams reference containers not found in the codebase

---

## Mode: containers

Reverse-engineer container specifications for every deployable unit within
the slice scope.

### When to Activate

- `<docs-root>/design/building-blocks/` is missing container specifications
- A container has been significantly refactored

### Process

1. **Load slice files.** Use Code anchors to identify in-scope containers.

2. **Identify in-scope containers.** From `<src-roots>` within slice anchors:
   - Services and APIs (entrypoints, Dockerfiles, docker-compose)
   - Workers and background jobs
   - Databases, caches, and message queues referenced by slice code
   - External gateways invoked from within the slice

   Reuse evidence from diagrams mode if available.

3. **Apply decision gate per container.** Check for
   `<docs-root>/design/building-blocks/<name>-container.md`:
   - **Exists →** Load and reconcile. Fix stale responsibilities, add missing
     components, mark [PARTIAL]/[UNTRACED] where evidence is thin.
   - **Missing →** Draft in `.agents/work/YYYYMMDD_HHMM-container-<name>.md`
     using `../_references/pdlc-artifacts/templates/container-specification.md`.
     Final filename: `<name>-container.md` matching the real service name.
     Present for approval.

4. **Apply mention syntax.** `#PascalCase` for runtime components,
   `` `CamelOrSnakeTypes` `` for schemas/DTOs/models.

### Output

- Container specification files under `<docs-root>/design/building-blocks/`,
  named `<name>-container.md`

### Verification

- One specification file per in-scope container
- Filename matches real service name
- Every specification cites at least one file/line as evidence
- No traceability files modified (RULE-TRACE-SEPARATE)

---

## Mode: components

Reverse-engineer component specifications for shared capabilities the slice
code uses or implements. Run after containers mode so container boundaries
are established.

### When to Activate

- `<docs-root>/design/building-blocks/` is missing component specifications
- A shared capability has been refactored

### Process

1. **Load slice files.** Restrict to shared components the slice code uses.

2. **Identify shared components.** From `<src-roots>` within slice anchors:
   - Authentication and authorization modules shared across features
   - Notification or messaging services
   - Persistence gateways, repositories, or ORMs
   - Shared domain services (pricing, tax calculation, search indexing)
   - Utilities and libraries imported by multiple containers

   Exclude capabilities purely internal to one container (those belong in
   container specifications) and feature-specific components (those belong in
   feature specifications via `pdlc-design-brownfield`).

3. **Apply decision gate per component.** Check for
   `<docs-root>/design/building-blocks/<name>-component.md`:
   - **Exists →** Load and reconcile. Fix stale responsibilities, mark
     [PARTIAL]/[UNTRACED] where evidence is thin.
   - **Missing →** Draft in `.agents/work/YYYYMMDD_HHMM-component-<name>.md`
     using `../_references/pdlc-artifacts/templates/component-specification.md`.
     Final filename: `<name>-component.md` (kebab-case). Present for approval.

4. **Apply mention syntax.** `#PascalCase` for runtime components,
   `` `CamelOrSnakeTypes` `` for schemas/DTOs/models.

### Output

- Component specification files under `<docs-root>/design/building-blocks/`,
  named `<name>-component.md`

### Verification

- One specification file per in-scope shared component
- Filename uses kebab-case capability name
- Every specification cites at least one file/line as evidence
- No traceability files modified (RULE-TRACE-SEPARATE)
- No feature-specific components placed in `building-blocks/`

---

## Escalation

Stop and ask the human if:
- No slice files are provided — this skill requires slice scope
- Container name is ambiguous (multiple Dockerfiles without clear names)
- A capability appears partially in multiple packages — unclear if one
  component or several
- A component also appears in a container specification — confirm whether it
  should be standalone or remain inside the container

## Reference

> **Recipes**: `../_references/pdlc-artifacts/recipes/brownfield-foundation-specifications.md`
> **Methodology**: `../pdlc-design-authoring/SKILL.md` — conventions,
> composition-first principle, mention syntax, quality checklist
> **Templates**:
>   `../_references/pdlc-artifacts/templates/system-diagram.md`
>   `../_references/pdlc-artifacts/templates/container-specification.md`
>   `../_references/pdlc-artifacts/templates/component-specification.md`
> **Examples**: `../_references/pdlc-artifacts/examples/e-commerce-component-specification-brownfield.md`
> **Core Rules**: `../_references/pdlc-artifacts/brownfield/core-rules.md`
> **Core Syntax**: `../_references/pdlc-artifacts/syntax/core-ids-and-mentions.md`
> **Deep References**: load `brownfield-syntax-guide.md` or
> `brownfield-conventions.md` only for full workflow sequence, structured block
> detail, or checklist review.

Reference paths use installed locations under `../_references/pdlc-artifacts/`. In a source checkout, the same files live under `plugins/pdlc-artifacts/references/`.
