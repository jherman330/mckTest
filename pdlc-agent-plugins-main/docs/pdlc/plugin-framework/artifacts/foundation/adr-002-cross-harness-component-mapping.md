# ADR-002: Cross-Harness Component Mapping

## Status

Accepted

## Context

Plugins contain five component types: skills, droids/agents, rules, commands,
and hooks. Each harness uses different directory names and supports different
subsets of these components:

- Droid uses `droids/`; Cursor and Copilot use `agents/`
- Copilot does not support commands; hooks require per-harness layout (`.github/hooks/`)
- Cursor does not support hooks at user level
- Rules are installed via `template-install.sh`, not `plugins-install.sh`

We needed to decide where the mapping logic lives and how component
authoring conventions are standardized.

## Decision

Author plugins using Droid conventions (`droids/`, `hooks/`, `commands/`,
`skills/`, `rules/`). The install script maps component directories to each
harness's expected names at install time. Unsupported components are skipped
with informational messages. Rules follow a separate installation path
through `template-install.sh` rather than `plugins-install.sh`.

## Rationale

- **Single canonical source**: Plugin authors write once. The mapping is
  mechanical and deterministic — it belongs in the installer, not in the
  plugin.
- **Droid as baseline**: Droid has the most permissive capability set (all
  component types, user + project level). Authoring to the most capable
  harness and mapping down is simpler than authoring to the least capable
  and mapping up.
- **Informational skip messages**: Silently dropping components would
  confuse authors. Explicit messages like "Copilot does not support
  commands. Skipping commands/." make capability gaps visible.
- **Embedded capability matrix**: The mapping is defined as a comment block
  in the script header, making it the single source of truth for harness
  capabilities.

## Consequences

- **New harness support** requires adding a row to the capability matrix and
  a new flag (`--<harness>`).
- **Component renaming**: If a harness changes its directory convention, only
  the install script needs updating — no plugin changes required.
- **Copilot is reduced**: Plugins with only commands and hooks have no
  installable components for Copilot. The installer emits a warning.

## Mapping Table

| Plugin Dir | Droid | Cursor | Copilot | Install Mechanism |
|-----------|-------|--------|---------|-------------------|
| `skills/` | `skills/` | `skills/` | `skills/` | `plugins-install.sh` |
| `droids/` | `droids/` | `agents/` | `agents/` | `plugins-install.sh` |
| `rules/` | `rules/` | `rules/` | `rules/` | `template-install.sh` |
| `commands/` | `commands/` | `commands/` | *(skipped)* | `plugins-install.sh` |
| `hooks/` | `hooks/` | `hooks/` (project only) | Per-harness layout only (`.github/hooks/`) | `plugins-install.sh` |
