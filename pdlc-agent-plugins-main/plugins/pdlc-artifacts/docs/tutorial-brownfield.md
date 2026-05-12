# Brownfield Documentation Tutorial

A step-by-step guide to reverse-engineering PDLC documentation from an
existing codebase using the brownfield skills in this plugin.

**Brownfield** means: the code already exists and is ground truth.
Documentation is derived from — and reconciled against — source code.
This tutorial covers brownfield/code-first documentation only.

---

## Prerequisites

- The PDLC artifacts plugin is installed in your agent harness
- You have an existing codebase you want to document
- Your agent harness supports skill invocation (Droid, Cursor, Copilot)

No existing documentation is required. The brownfield workflow starts
from zero.

---

## Workflow at a Glance

**One time per project:**

| Step | Skill | Output |
|------|-------|--------|
| 1 | `pdlc-docs-init` | Docs folder tree + `INDEX.md` |

**Optional scope/context pass:**

| Step | Skill | Output |
|------|-------|--------|
| 2 | `pdlc-slice-scope-brownfield` | `slices/slice-<slug>.md` + updated `INDEX.md` |

**Project or product-level pass:**

| Step | Skill | Output |
|------|-------|--------|
| 3 | `pdlc-product-overview-brownfield` | Up to 6 product overview documents |

**Repeating — once per slice, as many slices as you need:**

| Step | Skill | Output |
|------|-------|--------|
| 4 | `pdlc-foundation-specifications-brownfield` (diagrams) | Architecture diagrams |
| 5 | `pdlc-foundation-specifications-brownfield` (containers) | Container specifications |
| 6 | `pdlc-foundation-specifications-brownfield` (components) | Component specifications |
| 7 | `pdlc-product-brownfield` | Feature Requirements Document (FRD) |
| 8 | `pdlc-design-brownfield` | Feature Specification |
| 9 | `pdlc-traceability-brownfield` | Traceability matrices |
| 10 | `pdlc-skeptic-pass-brownfield` | Corrected docs + changelog |
| 11 | `pdlc-traceability-brownfield` | Traceability updated post-skeptic |
| 12 | `pdlc-discipline-review` | Issue list + must-fix corrections |
| 13 | `pdlc-index-refresh` | Updated `INDEX.md` |

**On demand — when you have a planned change:**

| Step | Skill | Output |
|------|-------|--------|
| 14 | `pdlc-work-items` | Work items |

**Optional companion — when docs/code drift is suspected:**

| Skill | Output |
|-------|--------|
| `pdlc-sync-check` from `pdlc-quality-gates` | Drift report + routing to owning brownfield skills |

```
[Once] Init
    │
    ├─► [Optional context] Slice
    │
    ├─► [Product pass] Product Overview
    │
    └─► [Per slice, repeat] Diagrams →
        Container Specs → Component Specs → FRD → Feature Spec →
        Traceability → Skeptic → Traceability → Hygiene
            │
            └─► [On demand] Implementation
```

---

## Walkthrough: Documenting an Authentication Module

This example walks through documenting an existing authentication system.
Authentication is sample data for the walkthrough, not a privileged plugin
concept. Reuse the same sequence for any feature or subsystem by replacing
`Authentication`, `src/auth/`, `tests/auth/`, and `REQ-AUTH-*` with your
chosen slice name, source roots, tests, and ID prefix.

The codebase has:
- A web API written in Python
- Auth code under `src/auth/` (JWT tokens, role checks, session management)
- A PostgreSQL database with a users table
- Tests under `tests/auth/`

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

`INDEX.md` is written explaining each folder and the Product → Design →
Implementation pipeline flow.

---

### Step 2 — Establish the slice boundary

Ask your agent:

```
Run `pdlc-slice-scope-brownfield`. Slice name: Authentication. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The slice file is the control document for later slice-scoped brownfield
skills. Those skills read it to determine the evidence boundary, out-of-scope
behavior, and stable requirement ID prefix. In this walkthrough, the slice
boundary happens to be Authentication.

The agent analyzes the source roots and writes
`docs/pdlc/slices/slice-authentication.md` containing:
- **Slice name**: Authentication
- **In scope**: Login, logout, JWT token issuance and validation, role-based
  access control, session management
- **Out of scope**: User registration, password reset (separate slices)
- **Code anchors**: `src/auth/`, `tests/auth/`
- **ID prefix**: `REQ-AUTH-###`
- **User journey flows**: Mermaid diagram of login flow (user → API →
  validate credentials → issue token → response)
- **Toggle & configuration matrix**: Relevant auth flags, environment
  settings, defaults, and behavior changes. If there are no runtime knobs,
  the section explicitly says so.
- **`agent_sections` front matter**: Loading metadata that marks scope,
  anchors, journeys, and configuration as core sections for downstream
  brownfield skills.

`INDEX.md` is updated with a Slices section linking to the new file.

---

### Step 3 — Reverse-engineer product overview narratives

Ask your agent:

```
Run `pdlc-product-overview-brownfield`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`. Additional context: `docs/pdlc/slices/slice-authentication.md`.
```

The agent scans the source roots for code evidence. If a slice file is supplied
as additional context, its code anchors are inspected first. The skill creates
or reconciles up to six product-level overview documents under
`docs/pdlc/product/product-overview/`:

- `business-problem.md` — Why authentication exists (from README, comments)
- `current-state.md` — What auth mechanism is in use (from config files,
  middleware)
- `personas.md` — User roles discovered in auth code (from role checks,
  permission guards)
- `product-description.md` — What the auth module does (from entry points,
  public API surface)
- `success-metrics.md` — What success looks like (from telemetry, logging)
- `technical-requirements.md` — Security posture (from security configs,
  encryption code)

Thin sections are left sparse with [PARTIAL] markers rather than invented.
For large slices, ask for a subset of the overview documents and return later;
the skill reconciles existing files instead of creating side-by-side copies.

---

### Step 4 — Reverse-engineer system diagrams

Ask your agent:

```
Run `pdlc-foundation-specifications-brownfield` in diagrams mode for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/`, `tests/`. Docs root: `docs/pdlc/`.
```

The agent discovers all containers (API server, database, any workers)
and produces:
- `docs/pdlc/design/system-diagrams/system-overview.md` — C4 topology
  with the API server, PostgreSQL database, and their interactions

---

### Step 5 — Reverse-engineer container specifications

Ask your agent:

```
Run `pdlc-foundation-specifications-brownfield` in containers mode for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/`, `tests/`. Docs root: `docs/pdlc/`.
```

The agent identifies the containers used by the auth slice (API server,
users database) and creates:
- `docs/pdlc/design/building-blocks/api-server-container.md`
- `docs/pdlc/design/building-blocks/users-db-container.md`

---

### Step 6 — Reverse-engineer component specifications

Ask your agent:

```
Run `pdlc-foundation-specifications-brownfield` in components mode for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The agent identifies shared capabilities in the auth code and creates:
- `docs/pdlc/design/building-blocks/auth-component.md` — JWT issuance,
  validation, role checking
- `docs/pdlc/design/building-blocks/session-component.md` — session
  management (if it is a reusable capability)

---

### Step 7 — Reverse-engineer the FRD

Ask your agent:

```
Run `pdlc-product-brownfield` for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The agent reads the slice file (for feature name, code anchors,
PREFIX = AUTH) and creates:
```
docs/pdlc/product/features/authentication.md
```

The FRD contains `REQ-AUTH-001` (login), `REQ-AUTH-002` (token validation),
`REQ-AUTH-003` (role-based access), etc. — each with testable ACs grounded
in code. Unclear behaviors are marked [PARTIAL].

---

### Step 8 — Reverse-engineer the feature specification

Ask your agent:

```
Run `pdlc-design-brownfield` for slice `docs/pdlc/slices/slice-authentication.md`. FRD: `docs/pdlc/product/features/authentication.md`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The agent reads the slice, FRD, and foundation specifications, then creates:
```
docs/pdlc/design/features/authentication.md
```

The feature specification lists which component specifications are composed
(`#AuthComponent`, `#SessionComponent`) and documents the feature-specific
JWT signing configuration.

---

### Step 9 — Update traceability matrices

Ask your agent:

```
Run `pdlc-traceability-brownfield` for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The agent creates or updates:
- `docs/pdlc/traceability/requirements-traceability.md` — each
  `REQ-AUTH-*` / `AC-AUTH-*` with [TRACED]/[PARTIAL]/[UNTRACED] status and file+line evidence
- `docs/pdlc/traceability/specification-traceability.md` — each specification
  component with code evidence

---

### Step 10 — Skeptic pass

Ask your agent:

```
Run `pdlc-skeptic-pass-brownfield` for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The agent reads all documents in scope and attempts to falsify every
major claim. For example:
- Claims about token expiry are checked against the actual JWT
  configuration
- Role names in the FRD are checked against the permission guard code
- Any claim with no code evidence is marked [UNTRACED] or deleted

The agent delivers a changelog: "Corrected token expiry claim in
REQ-AUTH-002 (was 24h, code shows 1h). Removed invented claim about
refresh tokens (not implemented). Left [PARTIAL] on session invalidation — code
path unclear."

---

### Step 11 — Update traceability after skeptic pass

Ask your agent:

```
Run `pdlc-traceability-brownfield` for slice `docs/pdlc/slices/slice-authentication.md`. Source roots: `src/auth/`, `tests/auth/`. Docs root: `docs/pdlc/`.
```

The agent updates the traceability matrices to reflect the corrections
from step 10.

---

### Step 12 — Hygiene: discipline review

Ask your agent:

```
Run `pdlc-discipline-review` for docs root `docs/pdlc/`.
```

The agent produces an issue list. Example must-fix items:
- AC-AUTH-003.1 says "using JWT library" — implementation detail, must
  restate as observable behavior
- `#AuthService` mention in specification not found in code — narrow or
  remove

Fix any must-fix items before refreshing navigation.

---

### Step 13 — Refresh the documentation index

Ask your agent:

```
Run `pdlc-index-refresh` for docs root `docs/pdlc/`.
```

`INDEX.md` is rebuilt with accurate links to all slice files, FRDs,
specifications, and traceability matrices.

---

### Optional — Sync docs and code

Run this after refactors, before relying on recovered docs, or before turning
planned docs into implementation work:

```
Run `pdlc-sync-check` in brownfield docs-root mode. Docs root: `docs/pdlc/`.
Source roots: `src/`. Slice: `docs/pdlc/slices/slice-authentication.md`.
Mode: detect-only.
```

The agent produces a drift report and routes findings to the owning
brownfield skills. It does not change code or canonical docs in detect-only
mode.

Use the report to choose a sync direction:

| Mode | Use when | What happens |
|------|----------|--------------|
| `docs-from-code` | Code changed and docs are stale | Route doc updates through the owning brownfield skills |
| `code-from-docs` | Docs contain approved planned behavior | Route missing behavior to `pdlc-work-items` |
| `bidirectional` | Drift source is mixed or unknown | Classify each finding, then route docs and implementation separately |

To update docs from current code:

```
Run `pdlc-sync-check` in brownfield docs-root mode. Docs root: `docs/pdlc/`.
Source roots: `src/`. Slice: `docs/pdlc/slices/slice-authentication.md`.
Mode: docs-from-code. Route stale artifacts to their owning brownfield skills.
```

Common follow-up order:

1. Fix stale slice scope, Product, and Design docs with the routed skills.
2. Run `pdlc-skeptic-pass-brownfield` if claims were uncertain or overstated.
3. Run `pdlc-traceability-brownfield` after source docs settle.
4. Run `pdlc-index-refresh` last if files or links changed.

To implement approved planned docs:

```
Run `pdlc-sync-check` in brownfield docs-root mode. Docs root: `docs/pdlc/`.
Source roots: `src/`. Slice: `docs/pdlc/slices/slice-authentication.md`.
Mode: code-from-docs. Only treat sections labeled `Planned / not in code` as
authoritative for implementation planning.
```

The agent should generate or route implementation work items; it should not
edit source code from documentation claims without explicit approval.

---

### Step 14 — Work items (for planned changes)

Only when you have a planned change:

```
Run `pdlc-work-items`. Change intent: Add OAuth2 login.
FRD: `docs/pdlc/product/features/authentication.md`. Specification:
`docs/pdlc/design/features/authentication.md`. Source roots: `src/auth/`,
`tests/auth/`. Optional context: `docs/pdlc/slices/slice-authentication.md`.
```

The agent decomposes the change into numbered work items under
`docs/pdlc/implementation/work-items/`. Work item planning is led by the
approved change intent, current code, FRD, and specification. The slice file
is useful for the original scope, prefix, and known anchors, but it is not a
hard fence; if the change crosses the original slice boundary, the agent
should call that out and ask whether to expand scope or split the work.

---

## Tips and Common Pitfalls

### Keep slices small

One feature or subsystem per slice. "Authentication" is good; "the entire
backend" is too large. A slice that spans 20+ code files will produce
unreliable documentation because the agent cannot hold all evidence in
context at once.

### Always run the skeptic pass

First-pass documentation is provisional. The agent makes inferences from
code and will sometimes get them wrong. The skeptic pass (`step 10`)
is what turns a provisional draft into documentation you can trust.
Never skip it.

### Reject uncited claims

If a document makes a claim without a file/line citation, treat it as
hypothesis. Push back: "What code supports this?" Mark it [PARTIAL] or delete
it. Uncited documentation drifts faster than cited documentation.

### Run traceability after every authoring session

`pdlc-traceability-brownfield` maintains the link between documents and
code. Run it after every session that changes REQ/AC or specifications, and
again after the skeptic pass. Stale traceability matrices are worse than
no matrices.

### Document today's code before planning changes

Complete the relevant current-state FRD, specification, traceability, and
skeptic pass before running `pdlc-work-items`.
Work items use current-state FRD REQ/AC for shipped behavior plus an
approved planned-change delta for future behavior. Label planned behavior
as **Planned / not in code** until code exists and traceability can be
refreshed. Treat the slice as context for implementation planning, not as a
hard boundary when the approved change and codebase point elsewhere.

### Use partial runs for large slices

The product overview skill (`step 3`) produces up to six documents. For
large source scopes or product areas, run it in multiple sessions: ask for
"Business Problem and Personas only" in the first session, then the remaining
documents later.
The decision gate (RULE-LOADFIRST) ensures each subsequent run reconciles
rather than overwrites.

### Re-use examples when tone is unclear

When you are unsure whether a requirement or specification matches the
expected tone and structure, point your agent at
`references/examples/` for worked examples.

---

## Skipping Steps

Not all projects need all steps. Common shortcuts:

| Scenario | Steps to skip |
|---|---|
| No product context needed | Skip step 3 (product overviews) |
| Monolith with one container | Skip step 4 (system diagrams) |
| No reusable shared components | Skip step 6 (component specifications) |
| No planned changes | Skip step 14 (implementation planning) |

---

## Reference

| Resource | Path |
|---|---|
| Brownfield conventions & operating rules | `references/brownfield-conventions.md` |
| Recipe router for focused brownfield recipes | `docs/prompt-recipes.md` |
| Syntax guide (ID formats, mention syntax) | `references/brownfield-syntax-guide.md` |
| Document templates | `references/templates/` |
| Worked examples | `references/examples/` |
| Traceability guides | `references/traceability/` |

All paths are relative to the plugin root.
