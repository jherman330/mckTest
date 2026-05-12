# PDLC Artifacts — Development Guardrails

> **Scope:** This file applies only when developing the `pdlc-artifacts`
> plugin inside the `pdlc-agent-plugins` repo. It is NOT installed with the
> plugin — agents in target projects consume `skills/` and `references/`
> directly. Installed guardrails live in `references/brownfield-conventions.md`.

## Plugin Purpose

This plugin provides standalone PDLC artifact methodology: skills for
greenfield Product Overview authoring, brownfield vertical slicing,
reverse-engineering Product and Design artifacts from existing codebases,
maintaining traceability, and reviewing extracted claims against code. It also
provides the reference material (templates, examples, syntax guide,
traceability guides) that defines how those artifacts should be structured.

## Artifact Authoring Guardrails

### Draft Before Commit

All artifact authoring follows a draft-review-approve cycle:

1. Write draft to `.agents/work/YYYYMMDD_HHMM-<type>-<slug>.md`
2. Present draft to user for review
3. On approval, write to final destination (local file under `docs/pdlc/`)

Never write directly to the target documentation tree without user approval.

**Brownfield reconciliation note:** Brownfield skills use this rule:

- **Existing artifact** — load the file completely and reconcile directly
  in place (per RULE-LOADFIRST). This is expected behavior, not a
  guardrail violation.
- **Missing artifact** — draft the new file under `.agents/work/`, present
  it for human approval, then write the approved content to the final
  docs path.

### Requirements Are Implementation-Agnostic

Requirements (FRDs) define WHAT and WHY, never HOW. If you find yourself
writing class names, API endpoints, or database schemas in a requirement,
stop — that content belongs in a specification.

### Specifications Are Code-Grounded

Specifications must reference real components and types from the codebase.
`#ComponentName` mentions should correspond to actual runtime components.
`` `ElementName` `` mentions should correspond to actual schemas, types,
or models. Architecture fiction (components that sound good but don't exist
in code) is the primary failure mode.

### Work Items Are Atomic

Each work item does ONE thing. Apply this test: "Can I describe this work
item in one sentence without using 'and' or 'also'?" If not, split it.

### Read Before Write

- Read upstream requirements before authoring a specification
- Read the specification before generating work items
- Read existing local files before overwriting them

### Traceability for Reverse Engineering

When extracting documentation from existing code (brownfield), every
significant claim must link back to source code evidence. Use the
traceability guides in `references/traceability/` and mark entries with
validation status prefixes (TRACED / PARTIAL / UNTRACED).

### Skeptic Pass Is Mandatory

First-pass documentation is provisional. Perform a second reverse-engineering
pass in skeptic mode before relying on extracted docs. Challenge every major
claim against the codebase; fix or delete what does not hold.

## Testing

- All tests must pass before implementation work is considered complete.
  This includes pre-existing failures — if the suite is red when you
  start, fix it first.
- Use pytest fixtures, not unittest.
- Mock external dependencies — never make real calls in tests.
- Test both success and failure paths for any validation logic.

## Scope Discipline

When authoring PDLC artifacts:

- Implement ONLY what is explicitly requested
- Do not add "helpful" improvements to documents not in scope
- When you find improvements needed in adjacent documents, log them in
  `.agents/work/` — do not implement
- For slice-scoped brownfield skills, use one vertical slice per authoring
  session

## Plugin Structure

```
pdlc-artifacts/
  README.md                     # Human-facing overview
  AGENTS.md                     # This file — agent guardrails
  prereqs.json                  # Recommended companion plugins
  skills/                       # Agent skills
    pdlc-product-authoring/SKILL.md  # Requirements conventions + quality rules
    pdlc-design-authoring/SKILL.md   # Specification conventions + quality rules
    pdlc-implementation-authoring/SKILL.md  # Work item conventions + scoping rules
    # Greenfield / intent-first skills
    pdlc-product-overview-greenfield/SKILL.md
    pdlc-product-greenfield/SKILL.md
    pdlc-foundation-specifications-greenfield/SKILL.md
    pdlc-feature-blueprint/SKILL.md
    pdlc-work-items/SKILL.md
    # Shared brownfield helpers
    pdlc-index-refresh/SKILL.md      # Rebuild INDEX.md ToC and cross-references
    pdlc-discipline-review/SKILL.md  # Discipline review — syntax, IDs, conventions
    pdlc-docs-init/SKILL.md          # Create docs folder tree and INDEX.md
    # Brownfield / reverse-engineering skills
    pdlc-slice-scope-brownfield/SKILL.md
    pdlc-product-overview-brownfield/SKILL.md
    pdlc-foundation-specifications-brownfield/SKILL.md
    pdlc-product-brownfield/SKILL.md
    pdlc-design-brownfield/SKILL.md
    pdlc-traceability-brownfield/SKILL.md
    pdlc-skeptic-pass-brownfield/SKILL.md
  references/                   # Methodology reference material
    methodology.md
    brownfield-conventions.md
    syntax-guide.md
    brownfield-syntax-guide.md
    engineering-dimensions.md
    beat-taxonomy.md
    templates/
    examples/
    traceability/
  docs/
    prompt-recipes.md
    tutorial-brownfield.md
```

## When Things Go Wrong

### Local Directories Don't Exist
- If `docs/pdlc/` or its subdirectories don't exist, create them.
- If `.agents/work/` doesn't exist, create it with a `.gitignore`
  containing `**/*`.

### User Rejects a Draft
- Ask what needs to change. Revise and re-present.
- Do not discard work unless the user explicitly asks.

## Installed Guardrails

The disambiguation rules and artifact authoring guardrails in this file
are mirrored in `references/brownfield-conventions.md` — which is the
copy that actually gets installed to the user's harness. When updating
guardrails, edit `references/brownfield-conventions.md` first; this
file is only visible inside the plugin source repo.

## Relationship to Other Plugins

- **Plugin-installer** — Use to install/uninstall this plugin across
  harness configurations.
- **pdlc-focus-model** (recommended) — Think/do separation and coherence
  pipeline. Useful for multi-session brownfield documentation passes
  where context recovery matters.
- **pdlc-quality-gates** (recommended) — Provides `pdlc-sync-check`,
  the companion skill for detecting and routing docs/code drift after
  refactors, before relying on recovered docs, or before planned
  implementation work.
