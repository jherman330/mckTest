# Drift Awareness

> Keep implementation aligned with design artifacts. Flag divergence early.

- If `docs/pdlc/` artifacts exist for the area you're changing, check them
  before starting. Note any mismatch between the blueprint and what you
  plan to implement.
- If your implementation intentionally diverges from a blueprint or
  requirement, flag it in your response so the divergence can be tracked.
- Working files (scratch notes, analysis, investigation logs) go in
  `.agents/work/` with the naming format `YYYYMMDD_HHMM-<slug>.md`.
  These are ephemeral and git-ignored — never commit them.
- If a working file produces results worth preserving, move the content
  into the appropriate `docs/pdlc/` location.
