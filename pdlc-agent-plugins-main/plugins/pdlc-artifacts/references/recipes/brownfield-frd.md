# Brownfield FRD Recipe

Load `brownfield-operating-rules.md` first.

Use when shipping behavior exists under `<src-roots>` and the goal is to
reverse-engineer or reconcile a Feature Requirements Document.

## Inputs

- Docs root: `<docs-root>/`
- Source roots: `<src-roots>`
- Slice file: `<docs-root>/slices/slice-<slug>.md`

Read the slice first. Use its Slice name, Code anchors, and ID prefix as
authoritative. The FRD filename should match the slice slug unless the
slice explicitly names another FRD path.

## Decision Gate

Target: `<docs-root>/product/features/<slug>.md`

- **File exists** — Load it completely and reconcile against code inside
  the slice anchors. Fix contradictions, add missing observed behavior,
  narrow stale claims, keep stable IDs when behavior still matches, and
  mark [PARTIAL]/[UNTRACED] honestly.
- **File missing** — Draft under `.agents/work/` using
  `../templates/feature-requirements.md` and code evidence. Present the
  draft for approval before writing the canonical file.

## Writing Rules

- Requirements describe observable behavior: WHAT/WHY, never HOW.
- Each AC is testable and atomic.
- Use shall/should/may correctly.
- Use `REQ-<PREFIX>-###` and `AC-<PREFIX>-###.#`; PREFIX must match the
  slice.
- Planned behavior goes under `Planned / not in code`.
- Do not modify traceability files from this recipe.

## Outputs

- Reconciled or approved FRD at `<docs-root>/product/features/<slug>.md`
- Optional Related FRD link in the slice file
- Follow-up instruction to run `pdlc-traceability-brownfield`
