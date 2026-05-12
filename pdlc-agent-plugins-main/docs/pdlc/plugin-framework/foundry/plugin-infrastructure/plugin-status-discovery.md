# Blueprint: Plugin Status & Discovery

## Overview

`plugins-status.sh` is a Bash/Python hybrid script that scans all harness
installation layers, resolves symlinks to identify installed plugins, and
reports both installed and available plugins with component-level detail.

## Architecture

### Scan Strategy

The script delegates all scanning logic to an inline Python script, passing
configuration as positional arguments. The Python code builds a list of
"layers" — each a tuple of `(label, base_path, component_map)` — and
iterates them uniformly.

```mermaid
flowchart LR
    subgraph Bash
        A[Parse flags] --> B[Resolve paths]
        B --> C[Invoke inline Python]
    end
    subgraph Python
        C --> D[Build layer list]
        D --> E[Scan each layer]
        E --> F[Resolve symlinks]
        F --> G[Match to plugins/ prefix]
        G --> H[Detect merged hooks]
        H --> I[Discover available plugins]
        I --> J[Format output]
    end
```

### Layer Construction

Five layers are constructed:

| # | Layer | Base Path | Component Map |
|---|-------|-----------|---------------|
| 1 | User Droid | `~/.factory/` | skills, commands, droids, hooks |
| 2 | User Cursor | `~/.cursor/` | skills, commands, agents |
| 3 | Project Droid | `cwd/.factory/` | skills, commands, droids, hooks |
| 4 | Project Cursor | `cwd/.cursor/` | skills, commands, agents, hooks |
| 5 | Project Copilot | `cwd/.github/copilot/` | skills, agents |

### Symlink Resolution Algorithm

For each layer and component directory:

1. Check if the component directory exists; skip if not
2. Iterate sorted directory entries
3. For each symlink, resolve to absolute path via `os.path.realpath()`
4. Check if the resolved path starts with `<repo_root>/plugins/`
5. Extract the plugin name from the first path segment after `plugins/`
6. Record the `component_type: entry_name` mapping

### Merged Hook Detection

If `hooks/hooks.json` exists and is **not** a symlink (i.e., it was
produced by hook merging, not direct linking), the script parses the JSON
and extracts `__plugin` fields from both top-level dict values and
array items to attribute hook entries to their source plugins.

### Available Plugin Discovery

The script enumerates `plugins/*/` directories, skipping hidden dirs, and
reads the first non-heading paragraph from `README.md` for the description.
In verbose or JSON mode, it also calls `detect_components()` to check for
the presence of each component type directory.

### Output Formatting

**Human-readable** (default): Installed plugins grouped by layer label,
followed by not-installed plugins with descriptions.

**JSON** (`--json`): Structured output with three keys:

```json
{
  "installed": {
    "<layer-label>": {
      "<plugin-name>": ["<component>: <entry>", ...]
    }
  },
  "not_installed": [
    {"name": "...", "description": "...", "components": [...]}
  ],
  "all_available": [
    {"name": "...", "description": "...", "components": [...]}
  ]
}
```

## Data Flow

```mermaid
flowchart TD
    A[Harness config dirs] -->|symlink resolution| B[Installed plugin map]
    C[plugins/ directory] -->|README.md parse| D[Available plugin list]
    B --> E{Set difference}
    D --> E
    E --> F[Not-installed list]
    B --> G[Output formatter]
    F --> G
    D --> G
    G -->|--json| H[JSON stdout]
    G -->|default| I[Human-readable stdout]
```

## Error Handling

- Missing `python3` exits with error code 1
- Missing or unparseable `README.md` falls back to "No description
  available"
- Non-existent layer directories are silently skipped
- Broken symlinks are handled by `os.path.realpath()` returning the
  original path (won't match `plugins/` prefix, so ignored)
