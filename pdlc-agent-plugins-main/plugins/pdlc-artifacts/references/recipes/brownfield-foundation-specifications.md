# Brownfield Foundation Specification Recipes

Load `brownfield-operating-rules.md` first.

Use for system diagrams, container specifications, and component
specifications derived from existing code. Product overview narratives
use `brownfield-product-overview.md`.

## System Diagrams

Read existing files under `<docs-root>/design/system-diagrams/`.
Discover deployable units from entrypoints, Dockerfiles, CI jobs,
Compose/Kubernetes files, build roots, and daemon configs.

Update or draft focused diagrams:

- System architecture/container topology
- Entity relationship
- Flow diagram
- Component interaction

Label diagrams with the slice files that bound in-focus containers.

## Container Specifications

For each in-scope deployable unit:

- Existing specification in `<docs-root>/design/building-blocks/` is
  loaded and reconciled.
- Missing specification is drafted under `.agents/work/` from
  `../templates/container-specification.md` and written only after approval.

## Component Specifications

For shared components exercised by the slice:

- Existing specification is loaded and reconciled.
- Missing specification is drafted under `.agents/work/` from
  `../templates/component-specification.md` and written only after approval.

Use code-grounded `#Component` and `` `Type` `` mentions. Run
`pdlc-traceability-brownfield` after specifications change. Diagram-only
changes are a traceability no-op unless they alter or expose
specification claims.
