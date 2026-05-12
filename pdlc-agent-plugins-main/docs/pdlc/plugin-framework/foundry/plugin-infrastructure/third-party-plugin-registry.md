# 3rd-Party Plugin Registry — Feature Blueprint

## Feature Summary

The 3rd-Party Plugin Registry extends `plugins-install.sh` with the ability to
install plugins from external git repositories. It uses a Markdown-based index
file as a plugin catalog, clones external repos into a local staging directory,
and then feeds the cloned path into the same install pipeline used for built-in
plugins — achieving full feature parity without code duplication.

## Component Blueprint Composition

### @Index Parser (`plugins-install.sh::parse_3p_index()`)

Inline Python regex parser that reads `plugins/3rd-party/index.md`, splits on
`## ` heading boundaries, and extracts `- **key**: value` fields into a JSON
array written to stdout. The parser handles the three known fields (`repo`,
`clone-path`, `description`) plus any additional future fields via the generic
regex pattern. (FR-1)

### @Listing (`plugins-install.sh::list_3p_entries()`)

Pipes the JSON output from `parse_3p_index()` into an inline Python formatter
that prints each entry's name (left-aligned, 30 chars) and description
(truncated to 80 chars with ellipsis) to stderr. Called in listing mode
(no plugin name) and when a lookup fails (showing available options). (FR-5)

### @3rd-Party Orchestrator (`plugins-install.sh::run_3rd_party()`)

Core lifecycle function that handles clone, update, uninstall, and listing:

1. Parses the index via `parse_3p_index()`
2. If no plugin name specified → calls `list_3p_entries()` and exits
3. Case-insensitive name lookup in the parsed entries
4. Extracts `repo` URL and `clone-path` (default `/`)
5. Clone/update/uninstall based on flags
6. Resolves `PLUGIN_DIR` to the clone + clone-path subdirectory
7. Sets `PLUGIN_NAME_DISPLAY` with `(3rd-party)` suffix
8. Returns — downstream install logic takes over

The function integrates at a single pivot point in the main install flow: after
`run_3rd_party()` returns, `PLUGIN_DIR` is set regardless of whether the plugin
is built-in or 3rd-party. (FR-2, FR-3, FR-4, FR-7)

### @Guard Rails (`plugins-install.sh`)

Mutual exclusion between `--all` and `--3rd-party` is enforced at argument
parsing time. The `--all` directory scan explicitly skips entries named
`3rd-party` or starting with `.`. Dry-run support flows through the standard
`$DRY_RUN` flag. (FR-6)

## Solution Design

### Architecture

```mermaid
flowchart TD
    START["--3rd-party flag"] --> PARSE["parse_3p_index()"]
    PARSE --> HAS_NAME{"Plugin name\nprovided?"}
    HAS_NAME -->|No| LIST["list_3p_entries()"]
    LIST --> EXIT_LIST["Exit 0"]

    HAS_NAME -->|Yes| LOOKUP["Case-insensitive\nname lookup"]
    LOOKUP --> FOUND{"Found in\nindex?"}
    FOUND -->|No| ERR["Error + list available"]
    ERR --> EXIT_ERR["Exit 1"]

    FOUND -->|Yes| MODE{"Operation\nmode?"}
    MODE -->|Install| CLONED{"Already\ncloned?"}
    CLONED -->|No| CLONE["git clone → plugins/3rd-party/<name>/"]
    CLONED -->|Yes| HINT["Already cloned hint"]
    CLONE --> RESOLVE

    MODE -->|Update| PULL["git pull --ff-only"]
    PULL --> RESOLVE

    MODE -->|Uninstall| UNINSTALL["Standard uninstall pipeline"]
    UNINSTALL --> NOTE["Note: clone remains on disk"]

    RESOLVE["Resolve PLUGIN_DIR\n(clone + clone-path)"] --> STANDARD["Standard install pipeline\n(skills, commands, droids, hooks, ...)"]
```

### Index File Format

```markdown
## example-plugin
- **repo**: https://github.com/org/example-plugins.git
- **clone-path**: /plugins/example
- **description**: Example plugin for demonstration

## another-plugin
- **repo**: https://github.com/org/another.git
- **clone-path**: /
- **description**: Another plugin with full repo as root
```

## System Contracts

### Key Contracts

| Contract | Description | Enforced By | Req |
|----------|-------------|-------------|-----|
| Transparent integration | 3rd-party plugins install identically to built-in | `PLUGIN_DIR` global override | FR-7 |
| Clone preservation | Uninstall removes components, not the cloned repo | Explicit skip in uninstall path | FR-4 |
| Mutual exclusion | `--all` never processes 3rd-party plugins | Argument validation + directory skip | FR-6 |

### Integration Contracts

| Surface | Contract | Detail |
|---------|----------|--------|
| `plugins-install.sh` | `PLUGIN_DIR` global | After `run_3rd_party()`, all downstream logic uses `PLUGIN_DIR` transparently |
| Git | Clone and pull | `git clone` for initial install, `git pull --ff-only` for updates |
| Index file | Markdown format | `plugins/3rd-party/index.md` with `## name` headings and `- **key**: value` fields |

## Architecture Decision Records

### ADR-001: Markdown Index Over JSON or YAML Registry

**Context:** The 3rd-party plugin registry needs a catalog format that is easy
to read, edit, and review in pull requests.

**Decision:** Use a Markdown file with `## <name>` headings and bold-key
metadata lines. Parse with inline Python regex rather than requiring a schema
validator.

**Consequences:** Human-readable and git-diff-friendly. Trade-off: no schema
validation — malformed entries silently produce incomplete records. The regex
parser tolerates extra fields gracefully.

### ADR-002: Clone-Path for Monorepo Support

**Context:** Some external repos are monorepos where plugins live in a
subdirectory rather than at the repo root.

**Decision:** The `clone-path` field allows specifying a subdirectory within
the cloned repo to use as the plugin component root. Defaults to `/` (repo
root) when not specified.

**Consequences:** Supports both single-plugin repos and monorepo layouts. The
resolved path is validated — if the subdirectory doesn't exist in the clone,
a warning is printed and the operation exits gracefully (not an error).
