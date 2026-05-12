# Technical Requirements

## Security

- **Project-level isolation**: Symlinked plugin content at project level shall
  be excluded from version control via `.git/info/exclude` (local-only, never
  committed), preventing accidental credential or config leakage.

## Performance

- **Install latency**: Plugin installation shall complete in under 5 seconds
  for local symlink-based installs.
- **Status scan**: `plugins-status.sh` shall scan all harness layers and
  produce output in under 3 seconds for up to 50 installed plugins.

## Reliability

- **Idempotent installation**: Running `plugins-install.sh` multiple
  times for the same plugin and harness shall produce identical results
  ("Already linked" messages, no duplicate symlinks).
- **Dry run preview**: The `--dry-run` flag shall show all operations that
  would be performed (symlink creation, directory creation, hook merging)
  without modifying the filesystem, enabling pre-install validation.
- **Force overwrite**: The `--force` flag shall overwrite non-symlink files
  that would otherwise be skipped with "exists and is not a symlink, skipping"
  messages, with the installer offering `--force` re-runs when conflicts are
  detected.
- **Conflict detection**: The installer shall reject project-level installs
  when the same plugin is already installed at user level, preventing
  shadowed skills.

## Compliance

- **No secrets in version control**: The toolkit shall never commit auth
  tokens, API keys, or `.env` files. `.git/info/exclude` entries are
  managed automatically for project-level installs.

## Infrastructure Constraints

- **Filesystem**: Dual install strategy by harness. Droid and Copilot use
  symlinks; Cursor defaults to file-copy installs and supports `--symlink`
  as an opt-in override.
- **Python 3 required**: Both `plugins-status.sh` and `plugins-install.sh`
  delegate to inline Python for path resolution, JSON handling, and
  cross-platform compatibility. `python3` must be on `PATH`.
- **Supported platforms**: macOS (Darwin) and Linux. WSL is detected and
  produces warnings about symlink visibility across the Linux/Windows boundary.
  Other operating systems prompt for confirmation before proceeding.
- **Harness directory conventions** (fixed, not configurable):

  | Harness | User-Level Config | Agent Dir | Hooks | Commands |
  |---------|------------------|-----------|-------|----------|
  | Droid | `~/.factory/` | `droids/` | YES | YES |
  | Cursor | `~/.cursor/` | `agents/` | YES | YES |
  | Copilot | `.github/copilot/` | `agents/` | NO | NO |

## Install-Time Intelligence

- **Prerequisite surfacing**: Before installation, the plugin-installer skill
  shall read the plugin's `README.md` for sections headed Prerequisites,
  Requirements, Setup, or Getting Started (case-insensitive) and present
  extracted content for user confirmation before proceeding.
- **Python dependency detection**: After installation, the skill shall scan
  the plugin root and component subdirectories (`skills/`, `droids/`,
  `commands/`) for `pyproject.toml` or `requirements.txt` files and offer to
  install dependencies via `uv sync` (preferred) or `pip install` (fallback).
  Dev dependencies (`uv sync --dev`) are noted but not installed by default.
- **Sibling project resolution**: Project-level installs shall accept bare
  project names (e.g., `--project my-service`) resolving to sibling
  directories relative to the repo root. The installer shall list available
  siblings when a name is not found.

## Agent Skill Requirements

- **Intent inference**: The plugin-installer skill shall infer the operation
  and CLI flags directly from natural-language requests, mapping phrases like
  "install X for cursor" to `X --cursor` without requiring a fixed wizard
  sequence.
- **Ambiguity-only clarification**: When harness, scope, or project path
  cannot be inferred from the request, the skill shall ask at most one
  targeted clarifying question before executing. If intent is clear, it
  shall execute immediately.
- **Error recovery table**: The skill shall map known error conditions (plugin
  not found, user-level conflicts, non-symlink conflicts, missing python3,
  sibling project not found) to specific actionable responses per a built-in
  error recovery table.
