# ADR-001: Symlink-Based Plugin Installation

## Status

Superseded by ADR-006 (Dual Install Strategy)

## Context

Plugins need to be installed into harness-specific config directories
(`~/.cursor/skills/`, `~/.factory/droids/`, etc.) while remaining editable
from their canonical source location in `plugins/<name>/`. Three mechanisms
were considered:

1. **File copy** — Copy files into target directories
2. **Symlinks** — Create symbolic links from target to source
3. **Registry-based resolution** — Harnesses resolve plugin references at
   runtime via a registry file

## Decision

Use symlinks for all plugin installation.

## Rationale

- **Zero-copy editing**: Changes to plugin source files are immediately
  visible to the harness without re-installing. This is critical during
  plugin development.
- **Universal harness compatibility**: All three supported harnesses (Droid,
  Cursor, and Copilot) expect filesystem presence — real files or
  symlinks at fixed paths. None supports registry-based resolution.
- **Idempotent operations**: Symlink creation is naturally idempotent;
  checking if a link already points to the correct target is a single
  `readlink` call.
- **Clean uninstall**: Removing a symlink leaves no residual files. The
  source directory is untouched.
- **File copy was rejected** because it creates drift between source and
  installed copies, requiring explicit re-install after every edit.
- **Registry-based resolution was rejected** because no harness supports it
  today, and adding it would require forking or patching each harness.

## Consequences

- **WSL limitation**: Symlinks created on `/mnt/c/` may not be visible to
  Windows-native applications. The installer detects WSL and emits warnings.
- **Broken link risk**: If the plugin source directory is moved or deleted,
  symlinks break silently. The status script mitigates this by resolving
  symlinks and filtering to the `plugins/` prefix.
- **Project-level gitignore**: Symlinks in project directories must be
  excluded from version control. The installer manages `.git/info/exclude`
  (local-only) to avoid polluting `.gitignore`.

## Related

- ADR-002 (Cross-Harness Component Mapping)
- ADR-003 (Git Exclude over Gitignore)
- ADR-006 (Dual Install Strategy) — supersedes this ADR
