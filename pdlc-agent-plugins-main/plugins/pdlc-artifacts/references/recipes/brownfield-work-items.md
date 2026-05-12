# Brownfield Work Items Recipe

Load `brownfield-operating-rules.md` first.

Use when planning a future implementation change from current-state
FRDs/specifications plus approved planned deltas.

## Inputs

- Change description
- Source roots
- FRD: `<docs-root>/product/features/<slug>.md`
- Feature specification or blueprint:
  `<docs-root>/design/features/<slug>.md`
- Approved planned-change delta labeled `Planned / not in code`
- Optional slice context: `<docs-root>/slices/slice-<slug>.md`

## Process

1. Copy current-state FRD requirements and AC verbatim where they apply.
2. Label planned behavior clearly as `Planned / not in code`.
3. Use the existing codebase as implementation-planning ground truth.
4. Draft numbered work items under `.agents/work/` using
   `../templates/work-item.md`.
5. Present the draft for approval before writing canonical work items
   under `<docs-root>/implementation/work-items/`.

## Work Item Rules

- One responsibility per work item.
- Prefer vertical slices.
- Keep the system runnable after each work item.
- Keep touch set small, usually no more than 5-7 files.
- Call out sequencing, dependencies, and branch-name suggestions where
  useful.

## Outputs

- Approved work item files under `<docs-root>/implementation/work-items/`
- Sequencing notes
- Follow-up traceability update if REQ/AC IDs shifted
