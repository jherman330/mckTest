# ADR-006: Dual Install Strategy (Symlink + File Copy)

## Status

Accepted — supersedes ADR-001

## Context

ADR-001 established symlinks as the sole installation mechanism. In practice,
Cursor does not reliably resolve symlinks — agents and IDE features sometimes
fail to read through them. This created a gap between Droid/Copilot (where
symlinks work fine) and Cursor (where they cause intermittent failures).

A file-copy strategy was implemented for Cursor installs, with a manifest
file (`.plugin-manifest.json`) to track which files were installed by which
plugin. The `--symlink` flag was added to override the default when users
confirm symlinks work in their Cursor environment.

## Decision

Use a **dual install strategy**:

- **Droid and Copilot**: Symlink-based installation (unchanged from ADR-001).
- **Cursor**: File-copy installation by default, with `--symlink` override.

When file-copy mode is active:

1. A `.plugin-manifest.json` in the target directory records each installed
   file's source path, plugin name, and component type.
2. `--reinstall` deletes the existing copy-mode install and re-installs from
   source, providing the update path that symlinks get for free.
3. `plugins-verify.sh` validates manifest integrity alongside symlink health.

## Rationale

- **Cursor reliability**: File copies eliminate the symlink resolution
  failures observed in Cursor's agent mode and settings readers.
- **Zero-copy editing preserved for Droid/Copilot**: The symlink model
  from ADR-001 remains optimal for harnesses that support it.
- **Manifest tracking**: The `.plugin-manifest.json` enables correct
  uninstall, dependency checking, conflict detection, status reporting,
  and verification — capabilities that symlinks provide implicitly via
  `readlink` resolution.
- **Opt-in symlinks for Cursor**: Users who confirm symlinks work in
  their environment can pass `--symlink` to get the ADR-001 behavior.

## Consequences

- **Drift risk for Cursor**: File copies do not automatically reflect
  source changes. Users must `--reinstall` to pick up updates. The
  `plugins-update-check.sh` script mitigates this by detecting upstream
  changes.
- **Manifest maintenance**: The manifest must be kept in sync with the
  filesystem. Concurrent installs are not supported.
- **Two code paths**: Install, uninstall, verify, and status operations
  must handle both strategies. The `USE_COPY` flag in `plugins-install.sh`
  gates the strategy selection.

## Related

- ADR-001 (Symlink-Based Installation) — superseded
- ADR-002 (Cross-Harness Component Mapping)
- ADR-003 (Git Exclude over Gitignore)
