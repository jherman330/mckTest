# Getting Started: 8090-Style Documentation

This guide walks a **human** through producing **Software Factory-style
artifacts** (requirements, blueprints, work orders) using a **coding agent**
against an existing repository.

## What "8090-like" Means

You are not required to use the 8090 SaaS product. "8090-like" means:

1. **Structured markdown artifacts** that follow the templates under
   `references/templates/`.
2. **Stable IDs and conventions** — `REQ-*`, `AC-*`, `#ComponentName`,
   `` `ElementName` ``, `@DocumentName`, and optional `component` / `model`
   blocks (see `references/syntax-guide.md`).
3. **A pipeline mindset** — Requirements (what/why) → Blueprints (how
   structured) → Work Orders (atomic execution units). Legacy names:
   Refinery → Foundry → Planner.

The coding agent's job is to **read the codebase**, **draft or update
documents**, and **keep claims grounded** in files you can open.

## Prerequisites

- A coding agent with repository access (Cursor, Copilot, etc.)
- This plugin installed (provides skills, templates, and methodology)
- Familiarity with the PDLC pipeline (read the `pdlc-8090-pdlc` skill)

## Pick Your Direction

| Situation | Start With | Then |
|-----------|------------|------|
| **Greenfield / intent first** | Product overview + FRDs (Requirements, legacy: Refinery) | Feature blueprints → component blueprints (Blueprints, legacy: Foundry) → Work Orders (legacy: Planner) |
| **Brownfield / code first** | Container + system diagram + component blueprints (Blueprints, legacy: Foundry) | FRDs from existing behavior (Requirements, legacy: Refinery) → feature blueprints → Work Orders for *changes* |

The official factory flow assumes requirements lead. **Reverse engineering**
is supported via the traceability guides — treat **source code as ground
truth** and make the docs *derived artifacts* with evidence links.

## Recommended Folder Layout

```
<docs-root>/
  INDEX.md                 # Human navigation + hierarchy explanation
  requirements/
    product-overview/      # Narrative sections: problem, personas, metrics
    features/              # One FRD per feature (REQ/AC)
  blueprints/
    foundation/            # Container + component blueprints
    system-diagrams/       # Mermaid and narrative
    features/              # Feature blueprints
  planner/                 # <feature-slug>-workorders.md — atomic WOs per feature
  traceability/            # Optional — recommended for reverse engineering
    requirements-traceability.md
    blueprint-traceability.md
```

## Step-by-Step: Working with an Agent

### 1. Point the Agent at the Methodology

Ask the agent to read:
- `references/methodology.md` — document taxonomy and conventions
- The relevant template(s) from `references/templates/`
- For reverse engineering: the appropriate traceability guide from
  `references/traceability/`

### 2. Establish Scope for the First Slice

Choose **one vertical slice** (e.g., "authentication", "checkout", "sync
worker") instead of "document the entire repo." Narrow scope keeps IDs
consistent and traceability honest.

### 3. Reverse-Engineering Pass (Code → Docs)

Typical order:

1. **System diagram** — deployments, data stores, external integrations
2. **Container blueprints** — each deployable unit
3. **Component blueprints** — shared capabilities referenced by many features
4. **FRDs** — behavior as `REQ-*` / `AC-*` without implementation detail
5. **Feature blueprints** — composition of components + feature-specific design

After each batch, add or update **traceability entries** so every important
claim links to file + line evidence (see traceability guides for status
markers 🟢🟡🔴).

### 4. Forward Pass (Change → Docs)

When you intend to *change* the system:

1. Update or add `REQ/AC` in the FRD
2. Update the feature blueprint to match
3. Have the agent draft work orders using the scoping rules in the
   `pdlc-8090-work-orders` skill (single responsibility, small batches, runnable
   after each WO)

Requirements copied into work orders should stay **verbatim** from the FRD.

### 5. Review for Factory Discipline

Use the checklist in `references/syntax-guide.md` and compare tone to
`references/examples/`:

- Requirements stay **implementation-agnostic** (what/why, not how)
- Blueprints stay **code-grounded** (real components, real types)
- One **behavior per AC**; avoid compound "and also" criteria

## Common Pitfalls

| Pitfall | Mitigation |
|---------|------------|
| Assuming documents are correct after a single agent pass | Run a **second skeptical pass** — challenge every major claim against the codebase |
| Documents drift from code | Mandatory traceability links for reverse-engineered claims; re-run agent passes after large refactors |
| "Architecture fiction" | Require file/line citations before accepting blueprint prose |
| Bloated work orders | Enforce planner rules: one sentence without "and", ≤5-7 files, vertical slices |
| ID chaos | Pick a stable `PREFIX` per feature early (`REQ-AUTH-001`, `AC-AUTH-001.1`, ...) |

## Where to Go Next

- **Copy-paste prompts**: `docs/prompt-recipes.md`
- **Worked examples**: `references/examples/`
- **Syntax reference**: `references/syntax-guide.md`
