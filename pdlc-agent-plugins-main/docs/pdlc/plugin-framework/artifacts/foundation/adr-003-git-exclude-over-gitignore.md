# ADR-003: Git Exclude over Gitignore for Project-Level Installs

## Status

Accepted

## Context

When plugins are symlinked into a project's config directory (e.g.,
`.cursor/skills/my-plugin`), those symlinks must be excluded from version
control. Two mechanisms exist:

1. **`.gitignore`** — Committed to the repo, visible to all collaborators
2. **`.git/info/exclude`** — Local-only, never committed, per-clone

## Decision

Use `.git/info/exclude` for all project-level plugin install exclusions.

## Rationale

- **Local-only intent**: Plugin installations are per-developer choices. One
  developer installing a plugin for Cursor should not add `.gitignore`
  entries that affect all collaborators.
- **No accidental commits**: `.git/info/exclude` is inside the `.git/`
  directory and cannot be staged or committed. `.gitignore` changes could
  be accidentally committed alongside other work.
- **No credential leakage risk**: Symlinked plugin content may reference
  secret management paths or configuration. Keeping exclusion rules local
  prevents accidental exposure of install patterns.
- **Clean uninstall**: Removing entries from `.git/info/exclude` has no
  commit history. Removing `.gitignore` entries would require a commit and
  could create confusing diffs.

## Consequences

- **Non-portable**: Each clone needs its own install. `.git/info/exclude`
  entries do not propagate. This is intentional — plugin installation is
  a developer-local action.
- **Visibility**: Collaborators cannot see what is excluded without
  inspecting `.git/info/exclude` directly. This is acceptable because the
  exclusions are for symlinked content that only exists on the developer's
  machine.
- **Entry format**: The installer computes the relative path from repo root
  to the target config directory and prepends it to each component entry
  (e.g., `.cursor/skills/my-plugin`).
