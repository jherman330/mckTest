#!/usr/bin/env bash
# ============================================================================
# plugins-install.sh — Install plugin components into ~/.factory/,
# ~/.cursor/, or .github/copilot/ for local development, bypassing the
# Enterprise Plugin Registry.
#
# Droid and Copilot use symlinks.  Cursor uses file copies (symlinks are
# unreliable in Cursor) tracked by a .plugin-manifest.json manifest.
# ============================================================================
set -euo pipefail

_INSTALL_STARTED=false
cleanup_on_error() {
    if [[ $? -ne 0 ]] && $_INSTALL_STARTED && ! ${UNINSTALL:-false}; then
        echo "" >&2
        echo "Error: Install did not complete. Run with --uninstall to clean up partial state." >&2
    fi
}
trap cleanup_on_error EXIT

# Harness Capability Matrix:
#   Harness  | Config Dir       | Agent Dir | User Hooks | Project Hooks | Home Env Var
#   ---------+------------------+-----------+------------+---------------+-------------
#   Droid    | .factory         | droids    | YES        | YES           | FACTORY_HOME
#   Cursor   | .cursor          | agents    | YES        | YES           | CURSOR_HOME
#   Copilot  | .github/copilot  | agents    | NO         | YES           | (project-only)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"

readonly PLUGINS_DIR="$SCRIPT_DIR/plugins"
readonly FACTORY_HOME="${FACTORY_HOME:-$HOME/.factory}"
readonly CURSOR_HOME="${CURSOR_HOME:-$HOME/.cursor}"

require_python3

usage() {
    cat <<EOF
Usage: $(basename "$0") <plugin-name> [--cursor|--copilot] [--uninstall] [--dry-run] [--project DIR]
       $(basename "$0") --all [--cursor|--copilot] [--project DIR] [--with-deps] [--dry-run]

Install plugin components into ~/.factory/ (Droid), ~/.cursor/ (Cursor),
or .github/copilot/ (GitHub Copilot) for local development, bypassing the
Enterprise Plugin Registry.

Cursor installs use file copies by default (tracked by .plugin-manifest.json)
because Cursor does not reliably follow symlinks. Use --symlink to force
symlink-based installation for Cursor. Droid and Copilot always use symlinks.

Targets:
  (default)     Install to ~/.factory/ for Droid
  --cursor      Install to ~/.cursor/ for Cursor IDE
  --copilot     Install to .github/copilot/ for GitHub Copilot (project-level only)
  --project DIR Install to .factory/ (or .cursor/) in the specified project
                directory. DIR is required:
                  --project .                (current directory)
                  --project /path/to/repo    (absolute path)
                  --project ./relative/path  (relative to cwd)
                  --project my-service       (sibling project -- resolves to ../my-service)

Options:
  --uninstall   Remove installed components for the given plugin
  --reinstall   Uninstall then reinstall (refresh to current state)
  --dry-run     Show what would be done without making changes
  --force       Overwrite existing files at target paths
  --symlink     Force symlink mode for Cursor (overrides default file-copy)
  --all         Install all available plugins (dependency-order aware)
  --with-deps   Auto-install Python dependencies (pyproject.toml / requirements.txt)
  --json        Machine-readable JSON summary output
  --verify      (Moved to plugins-verify.sh)

Component mapping (Droid -> Cursor / Copilot):
  skills/   -> skills/     (same SKILL.md format)
  droids/   -> agents/     (same YAML frontmatter)
  commands/ -> commands/   (same .md format; Copilot: not supported)
  hooks/    -> hooks/      (Cursor/Copilot: project-level only)
                           Per-harness hooks: hooks/<harness>/ with harness-specific
                           config and scripts (cursor/, factory/, copilot/).
                           Copilot hooks install to .github/hooks/ (not .github/copilot/).

Project-level installs add entries to .git/info/exclude (local-only,
never committed) to keep symlinked plugin content out of version control.

Examples:
  $(basename "$0") 8090-pdlc-artifacts
  $(basename "$0") 8090-extension-mcp --cursor
  $(basename "$0") 8090-software-factory-api --copilot --project .
  $(basename "$0") 8090-extension-ui --copilot --project my-service
  $(basename "$0") 8090-pdlc-artifacts --project .
  $(basename "$0") 8090-extension-mcp --project my-service
  $(basename "$0") 8090-extension-ui --cursor --project /path/to/repo
  $(basename "$0") 8090-extension-mcp --uninstall
  $(basename "$0") 8090-extension-ui --reinstall --cursor
  $(basename "$0") --all --cursor
  $(basename "$0") --all --cursor --with-deps --dry-run
  $(basename "$0") 8090-extension-ui --cursor --dry-run
EOF
    exit 1
}

# --- 3rd-party index parser ---
parse_3p_index() {
    local index_file="$SCRIPT_DIR/plugins/3rd-party/index.md"
    if [[ ! -f "$index_file" ]]; then
        echo "Error: No 3rd-party index found at plugins/3rd-party/index.md" >&2
        echo "Use plugins-3rd-party-add.sh <repo-url> to register a 3rd-party plugin." >&2
        exit 1
    fi
    python3 -c "
import re, sys, json
text = open(sys.argv[1]).read()
entries = re.split(r'\n## ', text)
result = []
for entry in entries[1:]:
    lines = entry.strip().split('\n')
    name = lines[0].strip()
    fields = {'name': name}
    for line in lines[1:]:
        m = re.match(r'- \*\*(\w[\w-]*)\*\*:\s*(.*)', line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    result.append(fields)
json.dump(result, sys.stdout)
" "$index_file"
}

list_3p_entries() {
    local entries
    entries="$(parse_3p_index)"
    echo "Available 3rd-party plugins (from plugins/3rd-party/index.md):" >&2
    echo "$entries" | python3 -c "
import json, sys
entries = json.load(sys.stdin)
for e in entries:
    desc = e.get('description', 'No description')
    if len(desc) > 80:
        desc = desc[:77] + '...'
    print(f\"  {e['name']:30s} {desc}\")
" >&2
}

run_3rd_party() {
    local entries repo_url clone_path clone_dir

    entries="$(parse_3p_index)"

    if [[ -z "$PLUGIN_NAME" ]]; then
        list_3p_entries
        exit 0
    fi

    read -r repo_url clone_path < <(echo "$entries" | python3 -c "
import json, sys
name = sys.argv[1].lower()
for e in json.load(sys.stdin):
    if e['name'].lower() == name:
        print(e.get('repo',''), e.get('clone-path','/'))
        sys.exit(0)
print('', '')
sys.exit(1)
" "$PLUGIN_NAME") || {
        echo "Error: 3rd-party plugin '$PLUGIN_NAME' not found in index." >&2
        list_3p_entries
        exit 1
    }

    if [[ -z "$repo_url" ]]; then
        echo "Error: No repo URL found for '$PLUGIN_NAME' in index." >&2
        exit 1
    fi

    clone_dir="$SCRIPT_DIR/plugins/3rd-party/$PLUGIN_NAME"

    if $UNINSTALL; then
        if [[ ! -d "$clone_dir" ]]; then
            echo "Error: 3rd-party plugin '$PLUGIN_NAME' is not cloned at $clone_dir" >&2
            exit 1
        fi
    else
        # Clone or update
        if [[ -d "$clone_dir" ]]; then
            if $UPDATE_3P; then
                echo "  Updating $PLUGIN_NAME..."
                if $DRY_RUN; then
                    echo "  [dry-run] Would run: git -C $clone_dir pull --ff-only"
                else
                    (cd "$clone_dir" && git pull --ff-only) || {
                        echo "Error: Failed to update $PLUGIN_NAME. Try deleting and re-cloning." >&2
                        exit 1
                    }
                fi
            else
                echo "  Already cloned: $PLUGIN_NAME (use --update to refresh)"
            fi
        else
            echo "  Cloning $PLUGIN_NAME from $repo_url..."
            if $DRY_RUN; then
                echo "  [dry-run] Would run: git clone $repo_url $clone_dir"
            else
                git clone "$repo_url" "$clone_dir" || {
                    echo "Error: Failed to clone $repo_url" >&2
                    exit 1
                }
            fi
        fi
    fi

    # Resolve component root
    local component_root="$clone_dir"
    if [[ "$clone_path" != "/" && -n "$clone_path" ]]; then
        component_root="$clone_dir/${clone_path#/}"
    fi

    # Override PLUGIN_DIR to point to the cloned repo's component root
    PLUGIN_DIR="$component_root"
    PLUGIN_NAME_DISPLAY="$PLUGIN_NAME (3rd-party)"

    if [[ ! -d "$PLUGIN_DIR" ]] && ! $DRY_RUN; then
        echo "Warning: Component path '$clone_path' not found in cloned repo." >&2
        echo "Warning: Plugin '$PLUGIN_NAME' has no installable components." >&2
        exit 0
    fi
}

# --- WSL / OS detection (via lib/common.sh) ---
detect_os
IS_WSL="$_COMMON_IS_WSL"
IS_WINDOWS_BASH="$_COMMON_IS_WINDOWS_BASH"

warn_wsl() {
    if ! $IS_WSL; then return; fi
    local target_dir="$1"
    # Warn if installing to Linux-native $HOME while Windows apps won't see it
    if [[ "$target_dir" != /mnt/* ]]; then
        echo "Warning: WSL detected. Installing to '$target_dir' which is inside" >&2
        echo "  the Linux filesystem. Windows-native apps (Cursor, Droid) cannot" >&2
        echo "  read these paths. Set FACTORY_HOME or CURSOR_HOME to a /mnt/c/..." >&2
        echo "  path, or use --project with a Windows-side directory." >&2
    fi
    # Warn about symlink limitations on Windows-mounted filesystems
    if [[ "$target_dir" == /mnt/* ]]; then
        echo "Warning: WSL detected. Symlinks created on /mnt/c/ may not be visible" >&2
        echo "  to Windows-native apps. Consider copying files instead of symlinking" >&2
        echo "  if the consuming tool runs on the Windows side." >&2
    fi
}

[[ $# -lt 1 ]] && usage

PLUGIN_NAME=""
UNINSTALL=false
DRY_RUN=false
FORCE=false
CURSOR_MODE=false
COPILOT_MODE=false
PROJECT_MODE=false
PROJECT_DIR=""
THIRD_PARTY=false
UPDATE_3P=false
ALL_MODE=false
WITH_DEPS=false
REINSTALL=false
JSON_OUTPUT=false
FORCE_SYMLINK=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --uninstall) UNINSTALL=true ;;
        --reinstall) REINSTALL=true ;;
        --dry-run)   DRY_RUN=true ;;
        --force)     FORCE=true ;;
        --cursor)    CURSOR_MODE=true ;;
        --copilot)   COPILOT_MODE=true ;;
        --symlink)   FORCE_SYMLINK=true ;;
        --all)       ALL_MODE=true ;;
        --with-deps) WITH_DEPS=true ;;
        --json)      JSON_OUTPUT=true ;;
        --verify)
            echo "Note: --verify has moved to plugins-verify.sh" >&2
            echo "  Run: ./plugins-verify.sh [--cursor|--copilot] [--project DIR]" >&2
            exit 0
            ;;
        --3rd-party)
            echo "Error: 3rd-party plugins are not supported by pdlc-8090-extensions." >&2
            exit 1
            ;;
        --update)
            echo "Error: --update is only used for unsupported 3rd-party plugin flows." >&2
            exit 1
            ;;
        --project)
            PROJECT_MODE=true
            if [[ ${2:-} && ! "$2" =~ ^-- ]]; then
                PROJECT_DIR="$2"
                shift
            else
                echo "Error: --project requires a path argument." >&2
                echo "  Use --project . for the current directory." >&2
                exit 1
            fi
            ;;
        -h|--help)   usage ;;
        -*)          echo "Unknown option: $1" >&2; usage ;;
        *)           PLUGIN_NAME="$1" ;;
    esac
    shift
done

if $UNINSTALL && $FORCE; then
    echo "Note: --force is ignored during --uninstall (only symlinks are removed)." >&2
    FORCE=false
fi

if $REINSTALL && $UNINSTALL; then
    echo "Error: --reinstall and --uninstall are mutually exclusive." >&2
    exit 1
fi

if $ALL_MODE && $THIRD_PARTY; then
    echo "Error: --all cannot be combined with --3rd-party." >&2
    exit 1
fi

if $ALL_MODE && [[ -n "$PLUGIN_NAME" ]]; then
    echo "Error: --all installs every plugin. Do not specify a plugin name." >&2
    exit 1
fi

require_single_harness "$CURSOR_MODE" "$COPILOT_MODE"

if $UPDATE_3P && ! $THIRD_PARTY; then
    echo "Error: --update can only be used with --3rd-party." >&2
    exit 1
fi

require_supported_os
if $IS_WINDOWS_BASH; then
    echo "Note: Windows Bash detected ($_COMMON_OS)." >&2
    echo "  If symlink creation fails, enable Developer Mode or run the shell with symlink privileges." >&2
fi

# Verify mode has moved to plugins-verify.sh (handled above in flag parsing)

if ! $THIRD_PARTY && ! $ALL_MODE; then
    [[ -z "$PLUGIN_NAME" ]] && usage
    validate_plugin_name "$PLUGIN_NAME" || exit 1
fi

# Resolve project directory for --project mode
if $PROJECT_MODE; then
    if [[ -z "$PROJECT_DIR" ]]; then
        echo "Error: --project requires a path argument." >&2
        exit 1
    elif [[ "$PROJECT_DIR" != /* && "$PROJECT_DIR" != ./* && "$PROJECT_DIR" != ../* && "$PROJECT_DIR" != "." && "$PROJECT_DIR" != ".." ]]; then
        # Bare project name -> sibling directory of this repo
        _SIBLING_RESOLVED=true
        PROJECT_DIR="$SCRIPT_DIR/../$PROJECT_DIR"
    fi

    # Validate directory exists
    if [[ ! -d "$PROJECT_DIR" ]]; then
        if [[ "${_SIBLING_RESOLVED:-false}" == "true" ]]; then
            local_name="$(basename -- "$PROJECT_DIR")"
            parent_dir="$(cd "$SCRIPT_DIR/.." && pwd)"
            echo "Error: Sibling project '$local_name' not found at ${parent_dir}/${local_name}" >&2
            echo "" >&2
            echo "Available sibling directories:" >&2
            for d in "$SCRIPT_DIR"/../*/; do
                [[ -d "$d" ]] && printf '  %s\n' "$(basename -- "$d")" >&2
            done
        else
            echo "Error: Directory not found: $PROJECT_DIR" >&2
        fi
        exit 1
    fi

    # Resolve to absolute path
    PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
    echo "Target project: $PROJECT_DIR"

    # Self-install protection: prevent installing into this repo
    SCRIPT_REAL="$(cd "$SCRIPT_DIR" && pwd)"
    if [[ "$PROJECT_DIR" == "$SCRIPT_REAL" ]]; then
        echo "Error: Cannot install plugins into the pdlc-8090-extensions repo itself." >&2
        echo "  Use --project with a different target directory." >&2
        exit 1
    fi
fi

# Resolve target directory and agent directory name
if $COPILOT_MODE; then
    if ! $PROJECT_MODE; then
        echo "Error: --copilot requires --project <path>." >&2
        echo "  Copilot is project-level only. Specify the target project." >&2
        echo "  Example: --copilot --project ." >&2
        exit 1
    fi
    resolve_harness_config copilot "$PROJECT_DIR"
    TARGET_DIR="$CONFIG_DIR"
    TARGET_LABEL="Copilot"
elif $CURSOR_MODE; then
    if $PROJECT_MODE; then
        resolve_harness_config cursor "$PROJECT_DIR"
        TARGET_DIR="$CONFIG_DIR"
    else
        resolve_harness_config cursor
        TARGET_DIR="$CURSOR_HOME"
        HOOKS_TARGET_DIR="$TARGET_DIR"
    fi
    TARGET_LABEL="Cursor"
else
    if $PROJECT_MODE; then
        resolve_harness_config factory "$PROJECT_DIR"
        TARGET_DIR="$CONFIG_DIR"
    else
        resolve_harness_config factory
        TARGET_DIR="$FACTORY_HOME"
        HOOKS_TARGET_DIR="$TARGET_DIR"
    fi
    TARGET_LABEL="Droid"
fi

# --symlink overrides Cursor's default file-copy strategy.
# MANIFEST_FILE tracks provenance for copy-mode installs.
if $FORCE_SYMLINK; then
    USE_COPY=false
fi
MANIFEST_FILE=""
if $USE_COPY; then
    MANIFEST_FILE="$TARGET_DIR/.plugin-manifest.json"
fi

# User-level Cursor installs need command path rewriting: source hooks.json
# uses relative .cursor/hooks/ paths (correct for project-level) but
# user-level hooks run with CWD=project, so paths must be $HOME-based.
HOOKS_PREFIX_REWRITE=""
if ! $PROJECT_MODE && $CURSOR_MODE; then
    # shellcheck disable=SC2016
    HOOKS_PREFIX_REWRITE='.cursor/hooks:$HOME/.cursor/hooks'
fi

warn_wsl "$TARGET_DIR"

# --- --all mode: install every plugin in dependency order ---
# Plugins are installed sequentially to avoid race conditions when multiple
# plugins merge entries into the same hooks.json config file.
if $ALL_MODE; then
    all_plugins=()
    for d in "$PLUGINS_DIR"/*/; do
        [[ -d "$d" ]] || continue
        name="$(basename -- "$d")"
        [[ "$name" == "3rd-party" || "$name" == .* ]] && continue
        all_plugins+=("$name")
    done

    if [[ ${#all_plugins[@]} -eq 0 ]]; then
        echo "Error: No plugins found in $PLUGINS_DIR" >&2
        exit 1
    fi

    sorted_plugins=()
    while IFS= read -r line; do
        [[ -n "$line" ]] && sorted_plugins+=("$line")
    done < <(python3 -c "
import json, pathlib, sys

plugins_dir = pathlib.Path(sys.argv[1])
names = sys.argv[2:]

graph = {n: [] for n in names}
for n in names:
    pf = plugins_dir / n / 'prereqs.json'
    if pf.exists():
        try:
            deps = json.loads(pf.read_text()).get('depends_on', [])
            graph[n] = [d for d in deps if d in graph]
        except Exception:
            pass

visited, in_stack, order = set(), set(), []
def visit(node):
    if node in in_stack:
        print(f'ERROR: circular dependency detected involving: {node}', file=sys.stderr)
        sys.exit(1)
    if node in visited:
        return
    visited.add(node)
    in_stack.add(node)
    for dep in graph.get(node, []):
        visit(dep)
    in_stack.discard(node)
    order.append(node)

for n in sorted(names):
    visit(n)
print('\n'.join(order))
" "$PLUGINS_DIR" "${all_plugins[@]}")

    pass_through=()
    $CURSOR_MODE && pass_through+=(--cursor)
    $COPILOT_MODE && pass_through+=(--copilot)
    $PROJECT_MODE && pass_through+=(--project "$PROJECT_DIR")
    $DRY_RUN && pass_through+=(--dry-run)
    $FORCE && pass_through+=(--force)
    $FORCE_SYMLINK && pass_through+=(--symlink)
    $WITH_DEPS && pass_through+=(--with-deps)
    $REINSTALL && pass_through+=(--reinstall)

    total=${#sorted_plugins[@]}
    succeeded=0
    failed=0
    failed_names=()
    for plugin in "${sorted_plugins[@]}"; do
        echo "=== [$((succeeded + failed + 1))/$total] $plugin ==="
        json_flag=()
        $JSON_OUTPUT && json_flag=("--json")
        if "$0" "$plugin" ${pass_through[@]+"${pass_through[@]}"} ${json_flag[@]+"${json_flag[@]}"}; then
            succeeded=$((succeeded + 1))
        else
            failed=$((failed + 1))
            failed_names+=("$plugin")
            echo "  Warning: $plugin failed (continuing with remaining plugins)" >&2
        fi
        echo ""
    done

    echo "============================================================"
    echo "Batch Install Complete: $succeeded/$total succeeded, $failed failed"
    if [[ $failed -gt 0 ]]; then
        echo "  Failed: ${failed_names[*]}"
    fi
    if ! $DRY_RUN; then
        if $CURSOR_MODE || $COPILOT_MODE; then
            echo "Reload the $TARGET_LABEL window (Cmd+Shift+P → 'Developer: Reload Window') to pick up changes."
        else
            echo "Restart $TARGET_LABEL to pick up changes."
        fi
    fi
    exit $((failed > 0 ? 1 : 0))
fi

# --- --reinstall: uninstall first, then fall through to install ---
if $REINSTALL; then
    reinstall_flags=()
    [[ -n "$PLUGIN_NAME" ]] && reinstall_flags+=("$PLUGIN_NAME")
    $CURSOR_MODE && reinstall_flags+=(--cursor)
    $COPILOT_MODE && reinstall_flags+=(--copilot)
    $PROJECT_MODE && reinstall_flags+=(--project "$PROJECT_DIR")
    $DRY_RUN && reinstall_flags+=(--dry-run)
    $THIRD_PARTY && reinstall_flags+=(--3rd-party)
    $FORCE_SYMLINK && reinstall_flags+=(--symlink)
    "$0" "${reinstall_flags[@]}" --uninstall || true
    echo ""
fi

PLUGIN_NAME_DISPLAY="$PLUGIN_NAME"

if $THIRD_PARTY; then
    run_3rd_party
else
    PLUGIN_DIR="$PLUGINS_DIR/$PLUGIN_NAME"
    if [[ ! -d "$PLUGIN_DIR" ]]; then
        echo "Error: Plugin '$PLUGIN_NAME' not found at $PLUGIN_DIR" >&2
        echo "Available plugins:" >&2
        for d in "$PLUGINS_DIR"/*/; do [[ -d "$d" ]] && printf '  %s\n' "$(basename -- "$d")" >&2; done
        exit 1
    fi
fi

# --- Safe dependency check — only allows known command patterns ---
safe_dep_check() {
    local check_cmd="$1"
    # Allow only 'command -v <name>' patterns
    if [[ "$check_cmd" =~ ^command\ -v\ ([a-zA-Z0-9._-]+)$ ]]; then
        command -v "${BASH_REMATCH[1]}" &>/dev/null
        return $?
    fi
    # Allow 'which <name>' patterns
    if [[ "$check_cmd" =~ ^which\ ([a-zA-Z0-9._-]+)$ ]]; then
        command -v "${BASH_REMATCH[1]}" &>/dev/null
        return $?
    fi
    # Allow 'python3 -c "import <module>"' patterns
    if [[ "$check_cmd" =~ ^python3\ -c\ \"import\ ([a-zA-Z0-9._]+)\"$ ]]; then
        python3 -c "import ${BASH_REMATCH[1]}" &>/dev/null
        return $?
    fi
    echo "  Warning: Skipping unrecognized dependency check: $check_cmd" >&2
    return 1
}

# --- Guard: check plugin prerequisites before install ---
if ! $UNINSTALL && ! $DRY_RUN; then
    _prereqs_file="$PLUGIN_DIR/prereqs.json"
    if [[ -f "$_prereqs_file" ]]; then
        _missing_deps=()
        _missing_details=()
        while IFS='|' read -r dep_name dep_check dep_desc dep_required dep_min_ver; do
            [[ -z "$dep_name" ]] && continue
            _dep_ok=false
            if safe_dep_check "$dep_check"; then
                if [[ -n "$dep_min_ver" && "$dep_min_ver" != "null" ]]; then
                    case "$dep_name" in
                        node)
                            _have_ver="$(node --version 2>/dev/null | sed 's/^v//')"
                            if [[ "$dep_min_ver" != *.*.* ]]; then
                                dep_min_ver+=".0"
                            fi
                            if printf '%s\n%s\n' "$dep_min_ver" "$_have_ver" | sort -V | head -n1 | grep -qxF "$dep_min_ver"; then
                                _dep_ok=true
                            fi
                            ;;
                        rtk)
                            _have_ver="$(rtk --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)"
                            if [[ -n "$_have_ver" ]] && printf '%s\n%s\n' "$dep_min_ver" "$_have_ver" | sort -V | head -n1 | grep -qxF "$dep_min_ver"; then
                                _dep_ok=true
                            fi
                            ;;
                        *) _dep_ok=true ;;
                    esac
                else
                    _dep_ok=true
                fi
            fi
            if ! $_dep_ok && [[ "$dep_required" == "true" ]]; then
                _missing_deps+=("$dep_name")
                _ver_hint=""
                [[ -n "$dep_min_ver" && "$dep_min_ver" != "null" ]] && _ver_hint=" (>= $dep_min_ver)"
                _missing_details+=("$dep_name${_ver_hint} — $dep_desc")
            fi
        done < <(python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
for name, info in data.get('dependencies', {}).items():
    check = info.get('check', '')
    desc = info.get('description', '')
    req = str(info.get('required', True)).lower()
    ver = info.get('min_version', '')
    print(f'{name}|{check}|{desc}|{req}|{ver}')
" "$_prereqs_file")

        if [[ ${#_missing_deps[@]} -gt 0 ]]; then
            echo "" >&2
            echo "Error: Plugin '$PLUGIN_NAME' has unmet dependencies:" >&2
            for detail in "${_missing_details[@]}"; do
                echo "  - $detail" >&2
            done
            echo "" >&2
            echo "Install missing dependencies by running:" >&2
            echo "  ./setup.sh" >&2
            echo "" >&2
            echo "Or see SETUP.md for manual install instructions." >&2
            exit 1
        fi
    fi

    # --- Guard: check inter-plugin dependencies (depends_on) ---
    if [[ -f "$_prereqs_file" ]]; then
        _missing_plugins=()
        while IFS= read -r dep_plugin; do
            [[ -z "$dep_plugin" ]] && continue
            _dep_found=false
            # Check manifest first (copy-mode installs)
            if [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]] && \
               python3 "$SCRIPT_DIR/lib/plugin_manifest.py" is-installed "$MANIFEST_FILE" "$dep_plugin" 2>/dev/null; then
                _dep_found=true
            fi
            # Fall back to symlink-based detection
            if ! $_dep_found; then
                for component_dir in skills commands "$AGENT_DIR_NAME"; do
                    _scan_dir="$TARGET_DIR/$component_dir"
                    [[ -d "$_scan_dir" ]] || continue
                    for entry in "$_scan_dir"/*; do
                        [[ -L "$entry" ]] || continue
                        _link_target="$(resolve_link "$entry")"
                        if [[ "$_link_target" == */plugins/"$dep_plugin"/* ]]; then
                            _dep_found=true
                            break 2
                        fi
                    done
                done
            fi
            if ! $_dep_found; then
                # Also check hooks config for merged entries
                for _hc in "$TARGET_DIR/hooks.json" "$TARGET_DIR/hooks/hooks.json" "$TARGET_DIR/settings.json"; do
                    if [[ -f "$_hc" ]] && python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
hooks = data.get('hooks', data)
items = hooks if isinstance(hooks, list) else [v for vs in hooks.values() if isinstance(vs, list) for v in vs]
sys.exit(0 if any(i.get('__plugin') == sys.argv[2] for i in items if isinstance(i, dict)) else 1)
" "$_hc" "$dep_plugin" 2>/dev/null; then
                        _dep_found=true
                        break
                    fi
                done
            fi
            if ! $_dep_found; then
                _missing_plugins+=("$dep_plugin")
            fi
        done < <(python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
for d in data.get('depends_on', []):
    print(d)
" "$_prereqs_file")

        if [[ ${#_missing_plugins[@]} -gt 0 ]]; then
            echo "" >&2
            echo "Error: Plugin '$PLUGIN_NAME' depends on plugins that are not installed:" >&2
            for mp in "${_missing_plugins[@]}"; do
                _hint="$(basename "$0") $mp"
                $CURSOR_MODE && _hint+=" --cursor"
                $COPILOT_MODE && _hint+=" --copilot"
                $PROJECT_MODE && _hint+=" --project $PROJECT_DIR"
                echo "  - $mp  (install: $_hint)" >&2
            done
            echo "" >&2
            echo "Install the required plugin(s) first, or use --all to install everything in dependency order." >&2
            exit 1
        fi
    fi
fi

# --- Guard: reject project-level install if already installed at user level ---
# Copilot is project-only so there's never a user-level conflict.
if $PROJECT_MODE && ! $UNINSTALL && ! $COPILOT_MODE; then
    if $CURSOR_MODE; then
        USER_LEVEL_DIR="$CURSOR_HOME"
    else
        USER_LEVEL_DIR="$FACTORY_HOME"
    fi
    user_level_found=()
    # Check manifest for copy-installed plugins (Cursor)
    _user_manifest="$USER_LEVEL_DIR/.plugin-manifest.json"
    if [[ -f "$_user_manifest" ]] && \
       python3 "$SCRIPT_DIR/lib/plugin_manifest.py" is-installed "$_user_manifest" "$PLUGIN_NAME" 2>/dev/null; then
        user_level_found+=("(manifest: all components)")
    fi
    # Check symlinks (Droid and legacy Cursor installs)
    plugin_real="$(resolve_link "$PLUGIN_DIR")"
    for component_dir in skills commands "$AGENT_DIR_NAME" hooks; do
        user_component="$USER_LEVEL_DIR/$component_dir"
        [[ -d "$user_component" ]] || continue
        for entry in "$user_component"/*; do
            [[ -L "$entry" ]] || continue
            link_target="$(resolve_link "$entry")"
            if [[ "$link_target" == "$plugin_real"/* ]]; then
                user_level_found+=("$component_dir/$(basename -- "$entry")")
            fi
        done
    done
    if [[ ${#user_level_found[@]} -gt 0 ]]; then
        echo "Error: Plugin '$PLUGIN_NAME' is already installed at the user level ($USER_LEVEL_DIR)." >&2
        echo "  Conflicting components:" >&2
        for item in "${user_level_found[@]}"; do
            echo "    - $item" >&2
        done
        echo "" >&2
        uninstall_hint="$(basename "$0") $PLUGIN_NAME"
        $CURSOR_MODE && uninstall_hint+=" --cursor"
        uninstall_hint+=" --uninstall"
        echo "  Uninstall it first:  $uninstall_hint" >&2
        exit 1
    fi
fi

LINKED=0
SKIPPED=0
REMOVED=0
CLEANED=0
HOOKS_MERGED=0
HOOKS_REMOVED=0

# Log helper: suppresses stdout in --json mode (errors still go to stderr)
_log() { $JSON_OUTPUT || echo "$@"; }

# Remove stale entries in a target directory that belong to this plugin but
# are no longer present in the plugin source. Handles both symlink-based
# installs (Droid/Copilot) and file-copy installs (Cursor via manifest).
# Usage: cleanup_stale_entries <target_dir> <source_dir> <label> <exclude_prefix>
cleanup_stale_entries() {
    local target_dir="$1" source_dir="$2" label="$3" excl_prefix="$4"
    [[ -d "$target_dir" ]] || return 0

    local plugin_real
    plugin_real="$(resolve_link "$PLUGIN_DIR")"

    # Batch-load the set of names this plugin owns for $label in a single
    # Python invocation. Avoids forking python3 once per directory entry,
    # which dominated wall time on macOS (~1s/fork × ~50 entries = ~50s
    # wasted). Stored as a newline-bounded string so the per-entry check
    # is a substring match in pure bash (no subshells, bash 3.2 compatible).
    local _owned_set=""
    if $USE_COPY && [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]]; then
        local _raw
        _raw="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" owned-names \
            "$MANIFEST_FILE" "$PLUGIN_NAME" "$label" 2>/dev/null || true)"
        if [[ -n "$_raw" ]]; then
            _owned_set=$'\n'"$_raw"$'\n'
        fi
    fi

    for entry in "$target_dir"/*; do
        [[ -e "$entry" || -L "$entry" ]] || continue
        local entry_name
        entry_name="$(basename -- "$entry")"
        local belongs_to_plugin=false

        if [[ -L "$entry" ]]; then
            local link_target
            link_target="$(resolve_link "$entry")"
            if [[ "$link_target" == "$plugin_real"/* ]]; then
                belongs_to_plugin=true
            fi
        elif $USE_COPY && [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]]; then
            # Substring check against newline-bounded set: match
            # \n<entry_name>\n to avoid false positives on partial lines.
            if [[ -n "$_owned_set" && "$_owned_set" == *$'\n'"$entry_name"$'\n'* ]]; then
                belongs_to_plugin=true
            fi
        fi

        if $belongs_to_plugin; then
            local source_entry="$source_dir/$entry_name"
            if [[ ! -e "$source_entry" ]]; then
                if $DRY_RUN; then
                    _log "  [dry-run] Would clean up stale $label: $entry_name"
                else
                    rm -rf -- "$entry"
                    _log "  Cleaned up stale $label: $entry_name"
                    if $USE_COPY && [[ -n "$MANIFEST_FILE" ]]; then
                        python3 "$SCRIPT_DIR/lib/plugin_manifest.py" remove-entry \
                            "$MANIFEST_FILE" "$PLUGIN_NAME" "$label" "$entry_name" 2>/dev/null || true
                    fi
                fi
                remove_exclude_entry "$excl_prefix/$entry_name"
                CLEANED=$((CLEANED + 1))
            fi
        fi
    done
}

do_install() {
    local source="$1"
    local target="$2"
    local label="$3"

    if $UNINSTALL; then
        if [[ -L "$target" ]]; then
            if $DRY_RUN; then
                _log "  [dry-run] Would remove $label: $target"
            else
                rm "$target"
                _log "  Removed $label: $(basename -- "$target")"
            fi
            REMOVED=$((REMOVED + 1))
        elif $USE_COPY && [[ -e "$target" ]]; then
            local _owner
            _owner="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" owner \
                "$MANIFEST_FILE" "$label" "$(basename -- "$target")" 2>/dev/null)" || true
            if [[ -n "$_owner" && "$_owner" != "$PLUGIN_NAME" ]]; then
                _log "  Warning: $(basename -- "$target") owned by '$_owner', skipping removal"
                SKIPPED=$((SKIPPED + 1))
                return
            fi
            if $DRY_RUN; then
                _log "  [dry-run] Would remove $label: $target"
            else
                rm -rf -- "$target"
                _log "  Removed $label: $(basename -- "$target")"
            fi
            REMOVED=$((REMOVED + 1))
        fi
        return
    fi

    if [[ -L "$target" ]]; then
        if $USE_COPY; then
            # Replacing a legacy symlink with a file copy
            _log "  Replacing symlink with copy: $(basename -- "$target")"
            $DRY_RUN || rm "$target"
        else
            local existing source_resolved
            existing="$(resolve_link "$target")"
            source_resolved="$(resolve_link "$source")"
            if [[ "$existing" == "$source_resolved" ]]; then
                _log "  Already linked $label: $(basename -- "$target")"
                SKIPPED=$((SKIPPED + 1))
                return
            else
                echo "  Warning: $target points to $existing, replacing" >&2
            fi
        fi
    elif [[ -e "$target" ]]; then
        if $USE_COPY; then
            # In copy mode, check manifest to see if already installed by this plugin
            local _owner=""
            _owner="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" owner \
                "$MANIFEST_FILE" "$label" "$(basename -- "$target")" 2>/dev/null)" || true
            if [[ "$_owner" == "$PLUGIN_NAME" ]]; then
                _log "  Already installed $label: $(basename -- "$target")"
                SKIPPED=$((SKIPPED + 1))
                return
            fi
        fi
        if $FORCE; then
            echo "  Warning: $target exists, overwriting (--force)" >&2
            $DRY_RUN || rm -rf -- "$target"
        else
            echo "  Warning: $target exists and is not a symlink, skipping" >&2
            SKIPPED=$((SKIPPED + 1))
            return
        fi
    fi

    if $DRY_RUN; then
        if $USE_COPY; then
            _log "  [dry-run] Would copy $label: $(basename -- "$target")"
        else
            _log "  [dry-run] Would link $label: $(basename -- "$target") -> $source"
        fi
        LINKED=$((LINKED + 1))
    else
        if $USE_COPY; then
            if [[ -d "$source" ]]; then
                cp -R -- "$source" "$target"
            else
                cp -- "$source" "$target"
            fi
            _log "  Copied $label: $(basename -- "$target")"
            local _is_dir="false"
            [[ -d "$source" ]] && _is_dir="true"
            python3 "$SCRIPT_DIR/lib/plugin_manifest.py" add \
                "$MANIFEST_FILE" "$PLUGIN_NAME" "$PLUGIN_DIR" \
                "$label" "$(basename -- "$target")" "$_is_dir"
        else
            if ! ln -s -- "$source" "$target.tmp.$$"; then
                if $IS_WINDOWS_BASH; then
                    echo "  Error: Failed to create symlink for $target on Windows Bash." >&2
                    echo "  Hint: enable Windows Developer Mode or run with elevated symlink privileges." >&2
                fi
                exit 1
            fi
            mv -f "$target.tmp.$$" "$target"
            _log "  Linked $label: $(basename -- "$target")"
        fi
        LINKED=$((LINKED + 1))
    fi
}

# --- .git/info/exclude management for --project mode ---
# Uses .git/info/exclude instead of .gitignore so ignore rules are local-only
# and never accidentally committed.
GIT_EXCLUDE_FILE=""
EXCLUDE_PREFIX=""

init_git_exclude() {
    [[ $PROJECT_MODE == false ]] && return

    local git_root
    git_root="$(git -C "$PROJECT_DIR" rev-parse --show-toplevel 2>/dev/null)" || {
        echo "  Warning: Not a git repository at $PROJECT_DIR; skipping exclude management." >&2
        return
    }

    GIT_EXCLUDE_FILE="$git_root/.git/info/exclude"

    # Compute the relative path from repo root to the config dir
    local rel_config_dir
    rel_config_dir="$(python3 -c "import os,sys; print(os.path.relpath(sys.argv[1], sys.argv[2]))" "$TARGET_DIR" "$git_root")"
    EXCLUDE_PREFIX="$rel_config_dir"

    # Ensure the info directory exists (it should, but be safe)
    if [[ ! -d "$(dirname "$GIT_EXCLUDE_FILE")" ]]; then
        $DRY_RUN || mkdir -p "$(dirname "$GIT_EXCLUDE_FILE")"
    fi
}

add_exclude_entry() {
    local entry="$1"
    [[ $PROJECT_MODE == false ]] && return
    [[ -z "$GIT_EXCLUDE_FILE" ]] && return

    local full_entry="$EXCLUDE_PREFIX/$entry"

    if $DRY_RUN; then
        _log "  [dry-run] Would add to .git/info/exclude: $full_entry"
        return
    fi

    git_exclude_add "$full_entry" "$GIT_EXCLUDE_FILE"
}

remove_exclude_entry() {
    local entry="$1"
    [[ $PROJECT_MODE == false ]] && return
    [[ -z "$GIT_EXCLUDE_FILE" ]] && return

    local full_entry="$EXCLUDE_PREFIX/$entry"

    if $DRY_RUN; then
        _log "  [dry-run] Would remove from .git/info/exclude: $full_entry"
        return
    fi

    git_exclude_remove "$full_entry" "$GIT_EXCLUDE_FILE"
}

init_git_exclude
_INSTALL_STARTED=true

# --- Skills ---
if [[ -d "$PLUGIN_DIR/skills" ]]; then
    $UNINSTALL || mkdir -p -- "$TARGET_DIR/skills"
    for skill_dir in "$PLUGIN_DIR/skills"/*/; do
        [[ -d "$skill_dir" ]] || continue
        skill_name="$(basename -- "$skill_dir")"
        do_install "$skill_dir" "$TARGET_DIR/skills/$skill_name" "skill"
        if $UNINSTALL; then
            remove_exclude_entry "skills/$skill_name"
        else
            add_exclude_entry "skills/$skill_name"
            # Clean up legacy unprefixed copy if the canonical pdlc-* version was just installed
            if [[ "$skill_name" == pdlc-* ]]; then
                legacy_name="${skill_name#pdlc-}"
                legacy_dir="$TARGET_DIR/skills/$legacy_name"
                if [[ -d "$legacy_dir" ]]; then
                    if ! $DRY_RUN; then
                        rm -rf -- "$legacy_dir"
                        echo "  Cleaned up legacy skill: skills/$legacy_name (superseded by $skill_name)"
                        remove_exclude_entry "skills/$legacy_name"
                    fi
                fi
            fi
        fi
    done
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/skills" 2>/dev/null || true
    else
        cleanup_stale_entries "$TARGET_DIR/skills" "$PLUGIN_DIR/skills" "skill" "skills"
    fi
fi

# --- Commands (Copilot does not support slash commands) ---
if $COPILOT_MODE && [[ -d "$PLUGIN_DIR/commands" ]]; then
    echo "  Note: Copilot does not support slash commands. Skipping commands/."
fi
if ! $COPILOT_MODE && [[ -d "$PLUGIN_DIR/commands" ]]; then
    $UNINSTALL || mkdir -p -- "$TARGET_DIR/commands"
    for cmd_file in "$PLUGIN_DIR/commands"/*.md; do
        [[ -f "$cmd_file" ]] || continue
        cmd_name="$(basename -- "$cmd_file")"
        do_install "$cmd_file" "$TARGET_DIR/commands/$cmd_name" "command"
        if $UNINSTALL; then
            remove_exclude_entry "commands/$cmd_name"
        else
            add_exclude_entry "commands/$cmd_name"
        fi
    done
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/commands" 2>/dev/null || true
    else
        cleanup_stale_entries "$TARGET_DIR/commands" "$PLUGIN_DIR/commands" "command" "commands"
    fi
fi

# --- Droids / Agents ---
if $CURSOR_MODE && ! $PROJECT_MODE && ! $UNINSTALL && [[ -d "$PLUGIN_DIR/droids" ]]; then
    echo "  Warning: Cursor may not discover user-level agents. Consider --project for agent discoverability." >&2
fi
if [[ -d "$PLUGIN_DIR/droids" ]]; then
    $UNINSTALL || mkdir -p -- "$TARGET_DIR/$AGENT_DIR_NAME"
    for droid_file in "$PLUGIN_DIR/droids"/*.md; do
        [[ -f "$droid_file" ]] || continue
        droid_name="$(basename -- "$droid_file")"
        do_install "$droid_file" "$TARGET_DIR/$AGENT_DIR_NAME/$droid_name" "agent"
        if $UNINSTALL; then
            remove_exclude_entry "$AGENT_DIR_NAME/$droid_name"
        else
            add_exclude_entry "$AGENT_DIR_NAME/$droid_name"
        fi
    done
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/$AGENT_DIR_NAME" 2>/dev/null || true
    else
        cleanup_stale_entries "$TARGET_DIR/$AGENT_DIR_NAME" "$PLUGIN_DIR/droids" "agent" "$AGENT_DIR_NAME"
    fi
fi

# --- hooks config merge/unmerge via python3 ---
merge_hooks_json() {
    local plugin_name="$1"
    local plugin_dir="$2"
    local source_json="$3"
    local target_json="$4"
    local uninstall_flag="$5"
    local prefix_rewrite="${6:-}"

    if $JSON_OUTPUT; then
        python3 "$SCRIPT_DIR/lib/merge_hooks.py" "$plugin_name" "$plugin_dir" "$source_json" "$target_json" "$uninstall_flag" ${prefix_rewrite:+"$prefix_rewrite"} >/dev/null
    else
        python3 "$SCRIPT_DIR/lib/merge_hooks.py" "$plugin_name" "$plugin_dir" "$source_json" "$target_json" "$uninstall_flag" ${prefix_rewrite:+"$prefix_rewrite"}
    fi
}

# --- Hooks ---
# Copilot only supports hooks at project level
if $COPILOT_MODE && ! $PROJECT_MODE && [[ -d "$PLUGIN_DIR/hooks" ]]; then
    echo "  Note: Copilot only supports hooks at project level. Use --copilot --project to install hooks."
    echo "  Skipping hooks for user-level Copilot install."
fi

# Determine which hooks layout this plugin uses:
#   Per-harness:  hooks/<harness>/  (e.g. hooks/cursor/, hooks/factory/)
#   Legacy flat:  hooks/hooks.json  + hooks/*.sh
HOOKS_PER_HARNESS=false
HOOKS_LEGACY=false
if [[ -d "$PLUGIN_DIR/hooks/$HARNESS_NAME" ]]; then
    HOOKS_PER_HARNESS=true
elif [[ -d "$PLUGIN_DIR/hooks" && -f "$PLUGIN_DIR/hooks/hooks.json" ]]; then
    HOOKS_LEGACY=true
fi

# Gate: skip hooks for user-level installs on harnesses that only support project-level hooks
if $COPILOT_MODE && ! $PROJECT_MODE; then
    HOOKS_PER_HARNESS=false
    HOOKS_LEGACY=false
fi

# --- Per-harness hooks (new format) ---
# Helper: add/remove git exclude entries for hooks, handling the Copilot
# case where the hooks target dir (.github/hooks/) differs from the
# Copilot config dir (.github/copilot/).
add_hooks_exclude() {
    [[ $PROJECT_MODE == false ]] && return
    [[ -z "$GIT_EXCLUDE_FILE" ]] && return
    local rel="$1"
    local full
    if $COPILOT_MODE; then
        full=".github/hooks/$rel"
    else
        full="$EXCLUDE_PREFIX/$rel"
    fi
    if $DRY_RUN; then
        _log "  [dry-run] Would add to .git/info/exclude: $full"
        return
    fi
    git_exclude_add "$full" "$GIT_EXCLUDE_FILE"
}

remove_hooks_exclude() {
    [[ $PROJECT_MODE == false ]] && return
    [[ -z "$GIT_EXCLUDE_FILE" ]] && return
    local rel="$1"
    local full
    if $COPILOT_MODE; then
        full=".github/hooks/$rel"
    else
        full="$EXCLUDE_PREFIX/$rel"
    fi
    if $DRY_RUN; then
        _log "  [dry-run] Would remove from .git/info/exclude: $full"
        return
    fi
    git_exclude_remove "$full" "$GIT_EXCLUDE_FILE"
}

if $HOOKS_PER_HARNESS; then
    HOOKS_SOURCE="$PLUGIN_DIR/hooks/$HARNESS_NAME"

    if $UNINSTALL; then
        _pre_existing_empty=()
        while IFS= read -r -d '' d; do
            _pre_existing_empty+=("$d")
        done < <(find "$HOOKS_TARGET_DIR" -mindepth 1 -type d -empty -print0 2>/dev/null)

        while IFS= read -r -d '' src_file; do
            rel_path="${src_file#"$HOOKS_SOURCE"/}"
            target_file="$HOOKS_TARGET_DIR/$rel_path"

            case "$rel_path" in
                *.sh|*.py)
                    if [[ -L "$target_file" ]] || { $USE_COPY && [[ -f "$target_file" ]]; }; then
                        if $DRY_RUN; then
                            _log "  [dry-run] Would remove hook script: $rel_path"
                        else
                            rm -- "$target_file"
                            _log "  Removed hook script: $rel_path"
                        fi
                        REMOVED=$((REMOVED + 1))
                        remove_hooks_exclude "$rel_path"
                    fi
                    ;;
                *.json)
                    if $COPILOT_MODE; then
                        if [[ -L "$target_file" ]] || { $USE_COPY && [[ -f "$target_file" ]]; }; then
                            if $DRY_RUN; then
                                _log "  [dry-run] Would remove hook config: $rel_path"
                            else
                                rm -- "$target_file"
                                _log "  Removed hook config: $rel_path"
                            fi
                            REMOVED=$((REMOVED + 1))
                            remove_hooks_exclude "$rel_path"
                        fi
                    else
                        hooks_target="$HOOKS_TARGET_DIR/$HOOKS_CONFIG_NAME"
                        if [[ -f "$hooks_target" ]]; then
                            if $DRY_RUN; then
                                _log "  [dry-run] Would unmerge $PLUGIN_NAME hooks from $HOOKS_CONFIG_NAME"
                            else
                                merge_hooks_json "$PLUGIN_NAME" "$PLUGIN_DIR" "$src_file" "$hooks_target" "true"
                            fi
                            HOOKS_REMOVED=$((HOOKS_REMOVED + 1))
                            if [[ ! -f "$hooks_target" ]]; then
                                remove_hooks_exclude "$HOOKS_CONFIG_NAME"
                            fi
                        fi
                    fi
                    ;;
            esac
        done < <(find "$HOOKS_SOURCE" -type f -print0)

        while IFS= read -r -d '' d; do
            _is_pre_existing=false
            for pre in "${_pre_existing_empty[@]+"${_pre_existing_empty[@]}"}"; do
                [[ "$d" == "$pre" ]] && _is_pre_existing=true && break
            done
            if ! $_is_pre_existing; then
                rmdir "$d" 2>/dev/null || true
            fi
        done < <(find "$HOOKS_TARGET_DIR" -mindepth 1 -type d -empty -print0 2>/dev/null)
    else
        # Install: walk source tree, symlink scripts, merge configs
        while IFS= read -r -d '' src_file; do
            rel_path="${src_file#"$HOOKS_SOURCE"/}"
            target_file="$HOOKS_TARGET_DIR/$rel_path"
            target_parent="$(dirname "$target_file")"

            case "$rel_path" in
                *.sh|*.py)
                    $DRY_RUN || mkdir -p -- "$target_parent"
                    do_install "$src_file" "$target_file" "hook script"
                    if [[ ! -x "$src_file" ]]; then
                        echo "  Warning: $rel_path is not executable (chmod +x recommended)" >&2
                    fi
                    add_hooks_exclude "$rel_path"
                    ;;
                *.json)
                    if $COPILOT_MODE; then
                        $DRY_RUN || mkdir -p -- "$target_parent"
                        do_install "$src_file" "$target_file" "hook config"
                        add_hooks_exclude "$rel_path"
                    else
                        hooks_target="$HOOKS_TARGET_DIR/$HOOKS_CONFIG_NAME"
                        $DRY_RUN || mkdir -p -- "$HOOKS_TARGET_DIR"
                        if $DRY_RUN; then
                            _log "  [dry-run] Would merge $PLUGIN_NAME hooks into $HOOKS_CONFIG_NAME"
                        else
                            merge_hooks_json "$PLUGIN_NAME" "$PLUGIN_DIR" "$src_file" "$hooks_target" "false" "$HOOKS_PREFIX_REWRITE"
                        fi
                        HOOKS_MERGED=$((HOOKS_MERGED + 1))
                        add_hooks_exclude "$HOOKS_CONFIG_NAME"
                    fi
                    ;;
            esac
        done < <(find "$HOOKS_SOURCE" -type f -print0)
    fi
fi

# --- Legacy flat hooks (backward compat) ---
if $HOOKS_LEGACY; then
    $UNINSTALL || mkdir -p -- "$TARGET_DIR/hooks"

    if $UNINSTALL; then
        for hook_file in "$PLUGIN_DIR/hooks"/*; do
            [[ -f "$hook_file" ]] || continue
            hook_name="$(basename -- "$hook_file")"
            [[ "$hook_name" == "hooks.json" ]] && continue
            target="$TARGET_DIR/hooks/$hook_name"
            if [[ -L "$target" ]] || { $USE_COPY && [[ -f "$target" ]]; }; then
                if $DRY_RUN; then
                    _log "  [dry-run] Would remove hook script: $hook_name"
                else
                    rm -- "$target"
                    _log "  Removed hook script: $hook_name"
                fi
                REMOVED=$((REMOVED + 1))
                remove_exclude_entry "hooks/$hook_name"
            fi
        done
        hooks_target="$TARGET_DIR/hooks/hooks.json"
        if [[ -f "$hooks_target" ]]; then
            if $DRY_RUN; then
                _log "  [dry-run] Would remove $PLUGIN_NAME hooks from hooks.json"
            else
                merge_hooks_json "$PLUGIN_NAME" "$PLUGIN_DIR" "$PLUGIN_DIR/hooks/hooks.json" "$hooks_target" "true"
            fi
            HOOKS_REMOVED=$((HOOKS_REMOVED + 1))
            if [[ ! -f "$hooks_target" ]]; then
                remove_exclude_entry "hooks/hooks.json"
            fi
        fi
        rmdir "$TARGET_DIR/hooks" 2>/dev/null || true
    else
        for hook_file in "$PLUGIN_DIR/hooks"/*; do
            [[ -f "$hook_file" ]] || continue
            hook_name="$(basename -- "$hook_file")"
            [[ "$hook_name" == "hooks.json" ]] && continue
            do_install "$hook_file" "$TARGET_DIR/hooks/$hook_name" "hook script"
            if [[ ! -x "$hook_file" ]]; then
                echo "  Warning: $hook_name is not executable (chmod +x recommended)" >&2
            fi
            add_exclude_entry "hooks/$hook_name"
        done
        hooks_target="$TARGET_DIR/hooks/hooks.json"
        if $DRY_RUN; then
            _log "  [dry-run] Would merge $PLUGIN_NAME hooks into hooks.json"
        else
            merge_hooks_json "$PLUGIN_NAME" "$PLUGIN_DIR" "$PLUGIN_DIR/hooks/hooks.json" "$hooks_target" "false" "$HOOKS_PREFIX_REWRITE"
        fi
        HOOKS_MERGED=$((HOOKS_MERGED + 1))
        add_exclude_entry "hooks/hooks.json"
    fi
fi

# --- --with-deps: auto-install Python dependencies ---
PYTHON_DEPS_FOUND=()
if $WITH_DEPS && ! $UNINSTALL; then
    _scan_python_deps() {
        local base="$1"
        if [[ -f "$base/pyproject.toml" ]]; then
            PYTHON_DEPS_FOUND+=("pyproject.toml|$base")
        elif [[ -f "$base/requirements.txt" ]]; then
            PYTHON_DEPS_FOUND+=("requirements.txt|$base")
        fi
    }
    _scan_python_deps "$PLUGIN_DIR"
    for sub in skills droids commands; do
        sub_dir="$PLUGIN_DIR/$sub"
        [[ -d "$sub_dir" ]] || continue
        for child in "$sub_dir"/*/; do
            [[ -d "$child" ]] && _scan_python_deps "$child"
        done
    done

    for entry in ${PYTHON_DEPS_FOUND[@]+"${PYTHON_DEPS_FOUND[@]}"}; do
        IFS='|' read -r dep_type dep_path <<< "$entry"
        if $DRY_RUN; then
            if [[ "$dep_type" == "pyproject.toml" ]]; then
                _log "  [dry-run] Would run: cd $dep_path && uv sync"
            else
                _log "  [dry-run] Would run: pip install -r $dep_path/requirements.txt"
            fi
        else
            _log "  Installing Python dependencies ($dep_type in $dep_path)..."
            if [[ "$dep_type" == "pyproject.toml" ]]; then
                if command -v uv &>/dev/null; then
                    (cd "$dep_path" && uv sync) || echo "  Warning: uv sync failed in $dep_path" >&2
                else
                    (cd "$dep_path" && pip install -e .) || echo "  Warning: pip install failed in $dep_path" >&2
                fi
            else
                pip install -r "$dep_path/requirements.txt" || echo "  Warning: pip install failed for $dep_path/requirements.txt" >&2
            fi
        fi
    done
fi

# --- Manifest cleanup on uninstall ---
if $UNINSTALL && $USE_COPY && [[ -n "$MANIFEST_FILE" ]] && ! $DRY_RUN; then
    python3 "$SCRIPT_DIR/lib/plugin_manifest.py" remove "$MANIFEST_FILE" "$PLUGIN_NAME" >/dev/null 2>&1 || true
fi

# --- Manifest exclude entry for project-level installs ---
if $USE_COPY && [[ -n "$MANIFEST_FILE" ]]; then
    if $UNINSTALL; then
        remove_exclude_entry ".plugin-manifest.json"
    else
        add_exclude_entry ".plugin-manifest.json"
    fi
fi

# --- Summary ---
if [[ $LINKED -eq 0 && $SKIPPED -eq 0 && $REMOVED -eq 0 && $CLEANED -eq 0 && $HOOKS_MERGED -eq 0 && $HOOKS_REMOVED -eq 0 ]]; then
    echo "Warning: Plugin '$PLUGIN_NAME_DISPLAY' has no installable components for $TARGET_LABEL (skills, commands, ${AGENT_DIR_NAME}, hooks)." >&2
fi

if $JSON_OUTPUT; then
    _scope="user"
    $PROJECT_MODE && _scope="project"
    _method="symlink"
    $USE_COPY && _method="copy"
    python3 -c "
import json, sys
result = {
    'plugin': sys.argv[1],
    'target': sys.argv[2],
    'scope': sys.argv[3],
    'action': sys.argv[4],
    'install_method': sys.argv[5],
    'installed': int(sys.argv[6]),
    'hooks_merged': int(sys.argv[7]),
    'hooks_removed': int(sys.argv[8]),
    'skipped': int(sys.argv[9]),
    'removed': int(sys.argv[10]),
    'cleaned': int(sys.argv[11]),
    'python_deps': [{'type': e.split('|')[0], 'path': e.split('|')[1]} for e in sys.argv[12:] if e],
}
print(json.dumps(result, indent=2))
" "$PLUGIN_NAME_DISPLAY" "$TARGET_LABEL" "$_scope" \
  "$($UNINSTALL && echo uninstall || echo install)" \
  "$_method" \
  "$LINKED" "$HOOKS_MERGED" "$HOOKS_REMOVED" "$SKIPPED" "$REMOVED" "$CLEANED" \
  "${PYTHON_DEPS_FOUND[@]+"${PYTHON_DEPS_FOUND[@]}"}"
else
    echo ""
    if $UNINSTALL; then
        echo "[$TARGET_LABEL] Uninstall '$PLUGIN_NAME_DISPLAY': $REMOVED removed, $HOOKS_REMOVED hooks unmerged, $SKIPPED skipped"
        if $THIRD_PARTY; then
            echo "Note: Cloned repo remains at plugins/3rd-party/$PLUGIN_NAME/. Delete manually if no longer needed."
        fi
    else
        _verb="linked"
        $USE_COPY && _verb="copied"
        _summary="[$TARGET_LABEL] Install '$PLUGIN_NAME_DISPLAY': $LINKED $_verb, $HOOKS_MERGED hooks merged, $SKIPPED skipped"
        [[ $CLEANED -gt 0 ]] && _summary+=", $CLEANED stale cleaned"
        echo "$_summary"
        if [[ ${#PYTHON_DEPS_FOUND[@]} -gt 0 ]]; then
            echo "  Python dependencies installed: ${#PYTHON_DEPS_FOUND[@]} location(s)"
        fi
        if $CURSOR_MODE || $COPILOT_MODE; then
            echo "Reload the $TARGET_LABEL window (Cmd+Shift+P → 'Developer: Reload Window') to pick up changes."
            if [[ $HOOKS_MERGED -gt 0 ]]; then
                echo "  Hook scripts take effect immediately; the reload applies to hooks.json config changes."
            fi
        else
            echo "Restart $TARGET_LABEL to pick up changes."
        fi
    fi
fi
