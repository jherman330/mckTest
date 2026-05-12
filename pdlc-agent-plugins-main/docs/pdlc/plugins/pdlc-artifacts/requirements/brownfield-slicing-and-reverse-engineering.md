# Brownfield Slicing and Reverse Engineering Requirements

## Problem

Existing codebases often lack trustworthy Product and Design documentation.
Agents can generate large amounts of prose from code, but without a bounded
slice, evidence rules, and a verification pass, that prose quickly becomes
architecture fiction. Teams need a local-file workflow that lets an agent
reverse-engineer one vertical slice at a time and clearly distinguish traced
facts from inference.

## Users

- Repository maintainers who need to recover documentation for existing
  systems.
- Product and engineering leads who need current-state requirements before
  planning changes.
- AI coding agents that need a bounded evidence map before authoring or
  editing PDLC artifacts.

## Scope

This feature introduces a standalone `pdlc-artifacts` plugin for brownfield
documentation. It works entirely against local files and source roots. It does
not require 8090 Software Factory, MCP servers, remote sync, or network access.

## Functional Requirements

### REQ-BRS-001: Local documentation initialization

The plugin shall provide a skill that creates the folder structure and
navigation index for a local PDLC documentation tree.

Acceptance criteria:

- AC-BRS-001.1: The generated docs tree includes slices, Product, Design,
  Implementation, traceability, and `INDEX.md` locations.
- AC-BRS-001.2: Initialization is idempotent and does not overwrite existing
  documentation without first reading it.

### REQ-BRS-002: Vertical slice scoping

The plugin shall provide a skill that defines one vertical slice for a
reverse-engineering pass.

Acceptance criteria:

- AC-BRS-002.1: A slice file records in-scope behavior, out-of-scope behavior,
  code anchors, and a stable requirement ID prefix.
- AC-BRS-002.2: User-visible slices include user journey flows.
- AC-BRS-002.3: Slices with flags or runtime configuration include a toggle
  and configuration matrix.
- AC-BRS-002.4: Slice files include agent loading metadata so downstream
  skills can load only the relevant sections.

### REQ-BRS-003: Code-first artifact extraction

The plugin shall provide skills that reverse-engineer Product and Design
artifacts from source code.

Acceptance criteria:

- AC-BRS-003.1: Product artifacts describe observable behavior and avoid HOW
  details such as class names, endpoints, and schemas.
- AC-BRS-003.2: Design artifacts identify real containers, components, data
  shapes, and relationships found in code.
- AC-BRS-003.3: Existing artifacts are reconciled in place, preserving stable
  IDs where the behavior still matches code.
- AC-BRS-003.4: Planned or unimplemented behavior is isolated from behavior
  found in code.

### REQ-BRS-004: Evidence and traceability

The plugin shall provide a dedicated traceability skill that links
requirements and specifications to source evidence.

Acceptance criteria:

- AC-BRS-004.1: Traceability matrices identify complete, partial, and missing
  evidence for requirement and specification claims.
- AC-BRS-004.2: Only the traceability skill modifies files under the target
  docs tree's traceability directory.
- AC-BRS-004.3: Traceability rows include file or line evidence when evidence
  exists.

### REQ-BRS-005: Skeptic verification pass

The plugin shall provide a skeptic pass that attempts to falsify generated or
reconciled documentation against source code.

Acceptance criteria:

- AC-BRS-005.1: Contradicted claims are corrected to match code or removed.
- AC-BRS-005.2: Unverified claims are marked as partial or untraced instead of
  being presented as fact.
- AC-BRS-005.3: The skill produces a changelog of corrections, removals, and
  remaining uncertainty.

### REQ-BRS-006: Installed reference availability

The installer shall make plugin reference material available to installed
skills through a stable path.

Acceptance criteria:

- AC-BRS-006.1: Installing a plugin with `references/` installs those
  references under `skills/_references/<plugin>/`.
- AC-BRS-006.2: Uninstalling the plugin removes its installed references.
- AC-BRS-006.3: Cursor copy-mode installs track reference ownership in the
  plugin manifest.

### REQ-BRS-007: Companion drift detection and routing

The brownfield workflow shall identify `pdlc-sync-check` from
`pdlc-quality-gates` as the companion skill for detecting drift between a
PDLC docs root and source code.

Acceptance criteria:

- AC-BRS-007.1: The workflow documents when to run drift detection: after
  refactors, before relying on recovered docs, and before turning planned docs
  into implementation work.
- AC-BRS-007.2: Drift detection routes findings to the owning brownfield
  skills instead of introducing a duplicate artifact-authoring skill.
- AC-BRS-007.3: Source code changes remain approval-gated when docs represent
  planned behavior not yet implemented.
- AC-BRS-007.4: Traceability updates remain owned by
  `pdlc-traceability-brownfield`, and index refresh remains owned by
  `pdlc-index-refresh`.

## Non-Goals

- Synchronizing documents with 8090 Software Factory.
- Writing to remote blueprint or requirements APIs.
- Adding MCP-driven work-order execution.
- Introducing the full greenfield artifact authoring suite.
- Adding a duplicate brownfield drift-detection skill inside `pdlc-artifacts`.

## Success Measures

- A user can install `pdlc-artifacts` and run the brownfield tutorial against
  a local repository without 8090 credentials.
- Installed skills can load templates and conventions through
  `../_references/pdlc-artifacts/`.
- The installer reference behavior has focused test or smoke coverage.
