# Brownfield Slicing and Reverse Engineering Blueprint

## Overview

Add a standalone `pdlc-artifacts` plugin that helps agents reverse-engineer
trustworthy PDLC documentation from existing code. The plugin is intentionally
local-file first: it reads source roots, writes or reconciles Markdown
artifacts under a caller-provided docs root, and does not depend on 8090
Software Factory services.

## Plugin Structure

```text
plugins/pdlc-artifacts/
  README.md
  AGENTS.md
  prereqs.json
  sync-manifest.json
  skills/
    pdlc-docs-init/
    pdlc-slice-scope-brownfield/
    pdlc-product-overview-brownfield/
    pdlc-foundation-specifications-brownfield/
    pdlc-product-brownfield/
    pdlc-design-brownfield/
    pdlc-traceability-brownfield/
    pdlc-skeptic-pass-brownfield/
    pdlc-discipline-review/
    pdlc-index-refresh/
    pdlc-work-items/
    pdlc-product-authoring/
    pdlc-design-authoring/
    pdlc-implementation-authoring/
  references/
    brownfield-conventions.md
    brownfield-syntax-guide.md
    templates/
    examples/
    traceability/
  docs/
    tutorial-brownfield.md
    prompt-recipes.md
```

The product/design/implementation authoring skills are retained as methodology
support references for the brownfield skills. Greenfield workflow skills are
out of scope for this PR.

## Workflow

The brownfield workflow runs one vertical slice at a time:

1. `pdlc-docs-init` creates the docs tree and `INDEX.md`.
2. `pdlc-slice-scope-brownfield` defines the slice, source anchors, ID prefix,
   user journeys, and toggle/configuration matrix.
3. `pdlc-product-overview-brownfield` optionally reconciles product overview docs.
4. `pdlc-foundation-specifications-brownfield` (diagrams mode) derives architecture diagrams.
5. `pdlc-foundation-specifications-brownfield` (containers mode) derives deployable-unit specs.
6. `pdlc-foundation-specifications-brownfield` (components mode) derives shared-capability specs.
7. `pdlc-product-brownfield` derives an FRD from observed behavior.
8. `pdlc-design-brownfield` derives the feature specification.
9. `pdlc-traceability-brownfield` updates evidence matrices.
10. `pdlc-skeptic-pass-brownfield` challenges extracted claims against code.
11. `pdlc-traceability-brownfield` refreshes evidence after corrections.
12. `pdlc-discipline-review` checks syntax, IDs, and conventions.
13. `pdlc-index-refresh` rebuilds navigation.
14. `pdlc-work-items` creates work items only for planned changes
    after current behavior is documented.

Optional companion: `pdlc-sync-check` from `pdlc-quality-gates` runs when
docs/code drift is suspected, after refactors, before relying on recovered
docs, or before turning planned docs into implementation work. In brownfield
docs-root mode it compares slice-scoped docs to source roots, produces a
drift report, and routes findings back to the owning brownfield skills.

## File Ownership Rules

The plugin uses four core brownfield rules:

- Code is ground truth.
- Existing docs are loaded and reconciled before writing.
- Each artifact has one canonical path; do not create side-by-side versions.
- Traceability files are modified only by `pdlc-traceability-brownfield`.

New artifact creation follows the plugin guardrail of drafting to
`.agents/work/` for user review. Brownfield reconciliation may edit existing
canonical docs in place after loading them because the task is to bring the
single source document back into alignment with code.

## Reference Installation

`plugins-install.sh` installs plugin references to:

```text
skills/_references/<plugin-name>/
```

The `pdlc-artifacts` skills resolve templates, examples, syntax guides, and
traceability guides through:

```text
../_references/pdlc-artifacts/
```

Cursor copy installs track the installed reference directory in
`.plugin-manifest.json` using component type `reference`. Symlink installs add
the path to `.git/info/exclude` like other installed plugin content.

## Installer Changes

The installer change is generic and applies to any plugin with a `references/`
directory:

- Install `references/` after skills so installed skills have a stable sibling
  reference path.
- Remove the reference directory or symlink during uninstall.
- Include `references` in help text and no-component warnings.
- Document the harness mapping in the root `AGENTS.md`.

## Status and Traceability Policy

Traceability matrices use text prefixes for portability:

- `[TRACED]`: complete source evidence found.
- `[PARTIAL]`: some source evidence found, but derivation is incomplete.
- `[UNTRACED]`: no source evidence found.

The copied PR #23 material may also mention visual markers in examples or
guides. Text prefixes are the canonical status representation for this repo.

## Validation Plan

Run focused unit tests:

```sh
pytest lib/tests/test_plugin_manifest.py
```

Run installer smoke checks in a temporary project:

```sh
tmp="$(mktemp -d)"
./plugins-install.sh pdlc-artifacts --cursor --project "$tmp"
test -d "$tmp/.cursor/skills/_references/pdlc-artifacts"
test -f "$tmp/.cursor/skills/pdlc-slice-scope-brownfield/SKILL.md"
./plugins-install.sh pdlc-artifacts --cursor --project "$tmp" --uninstall
test ! -e "$tmp/.cursor/skills/_references/pdlc-artifacts"
```

Before opening the PR, run the broader repository tests and installer help
checks:

```sh
pytest
./plugins-install.sh --help
./plugins-status.sh --help
```

## Risks

- The copied skills can drift into greenfield or 8090-specific assumptions.
  Mitigation: keep this PR scoped to local-file brownfield skills and search
  for forbidden 8090/API/MCP terminology before review.
- Reference installation changes affect all plugins. Mitigation: test existing
  plugins without `references/` and the new plugin with `references/`.
- Large slices can exceed agent context. Mitigation: require slice files with
  code anchors and section-loading metadata before downstream extraction.
- Drift detection can duplicate brownfield artifact ownership if implemented
  as another authoring skill. Mitigation: keep `pdlc-sync-check` as the
  companion router and leave Product, Design, traceability, and index edits
  with their existing owners.
