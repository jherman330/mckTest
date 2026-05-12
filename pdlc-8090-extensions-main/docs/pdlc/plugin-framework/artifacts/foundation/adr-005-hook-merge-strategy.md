# ADR-005: Hook JSON Merge Strategy

## Status

Accepted — implemented in `lib/merge_hooks.py`

## Context

Hooks require special handling because multiple plugins can contribute hook
definitions to the same `hooks.json` file in a harness config directory.
Unlike skills and agents (which are individual files or directories), hooks
are aggregated into a single configuration object.

Three approaches were considered:

1. **Symlink `hooks.json`** — One plugin's hooks.json replaces the target
2. **Concatenate** — Append entries from each plugin
3. **Merge with attribution** — Deep merge with `__plugin` metadata

## Decision

Use merge with attribution via `lib/merge_hooks.py`. Each hook entry is
tagged with `__plugin: <plugin-name>` metadata. Uninstall removes only
entries attributed to the uninstalling plugin.

## Rationale

- **Multi-plugin support**: Symlinking would mean only the last-installed
  plugin's hooks would be active. Merging allows all plugins' hooks to
  coexist.
- **Clean uninstall**: The `__plugin` tag enables precise removal of a
  single plugin's hooks without disturbing others. Simple concatenation
  would require diffing against the original to determine what to remove.
- **Auditability**: The `__plugin` metadata makes it clear which plugin
  contributed each hook entry, aiding debugging when hooks conflict or
  behave unexpectedly.

## Consequences

- **Merge conflicts**: If two plugins define the same hook key with
  different values, the merge script must resolve the conflict. Intended
  behavior: last-installed wins for top-level keys, array entries are
  appended.
- **Hook scripts vs hooks.json**: Individual hook scripts (`.sh` files) are
  still symlinked normally. Only `hooks.json` uses the merge strategy.
- **Non-executable warnings**: The installer checks `chmod +x` on hook
  scripts and warns if missing.

## Per-Harness Hook Layout

Since this ADR was written, a second hook authoring pattern has been
adopted: **per-harness layout**. Instead of a single `hooks/hooks.json`,
plugins use subdirectories that mirror each harness's target structure:

```
hooks/
├── factory/     # Droid hooks (merged into ~/.factory/)
├── cursor/      # Cursor hooks (merged into .cursor/)
└── copilot/     # Copilot hooks (installed to .github/hooks/)
```

Per-harness hooks reduce the need for JSON merging because each harness
has its own config format. Copilot hooks, for example, use standalone
JSON files that differ from both Cursor and Droid formats.
`pdlc-quality-gates` uses this layout.

The merge-with-attribution strategy from this ADR still applies to the
**legacy flat** layout and remains the fallback when plugins use a single
`hooks/hooks.json`.

## Implementation Status

**Implemented.** `lib/merge_hooks.py` implements the merge-with-attribution
strategy described above. It handles both Cursor (`hooks.json` with
`version` key) and Droid (`settings.json`) formats. Entries are tagged
with `__plugin` for precise per-plugin unmerge. The script is invoked by
`plugins-install.sh` during hook installation and uninstallation.

The per-harness layout is handled directly by `plugins-install.sh`,
which detects subdirectories (`hooks/cursor/`, `hooks/factory/`,
`hooks/copilot/`) and copies their contents into the corresponding target
directories without merge.
