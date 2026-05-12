#!/usr/bin/env bash
# ============================================================================
# plugins-install.sh — Install plugin components into ~/.factory/,
# ~/.cursor/, .github/copilot/, or ~/.claude/ for local development, bypassing the
# Enterprise Plugin Registry.
#
# Droid, Copilot, and Claude use symlinks.  Cursor uses file copies (symlinks are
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
#   Claude   | .claude          | agents    | YES        | YES           | CLAUDE_HOME
#   Copilot  | .github/copilot  | agents    | NO         | YES           | (project-only)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"

readonly PLUGINS_DIR="$SCRIPT_DIR/plugins"
readonly FACTORY_HOME="${FACTORY_HOME:-$HOME/.factory}"
readonly CURSOR_HOME="${CURSOR_HOME:-$HOME/.cursor}"
readonly CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"

require_python3

usage() {
    cat <<EOF
Usage: $(basename "$0") <plugin-name> [--cursor|--copilot|--claude] [--uninstall] [--dry-run] [--project DIR]
       $(basename "$0") --all [--cursor|--copilot|--claude] [--uninstall] [--project DIR] [--with-deps] [--dry-run]
       $(basename "$0") --3rd-party [<name>] [--cursor|--copilot|--claude] [--project DIR] [--update] [--dry-run]
       $(basename "$0") --purge [--cursor|--copilot|--claude] [--project DIR] [--dry-run]

Install plugin components into ~/.factory/ (Droid), ~/.cursor/ (Cursor),
~/.claude/ (Claude Code), or .github/copilot/ (GitHub Copilot) for local
development, bypassing the Enterprise Plugin Registry.

Cursor installs use file copies by default (tracked by .plugin-manifest.json)
because Cursor does not reliably follow symlinks. Use --symlink to force
symlink-based installation for Cursor. Droid, Claude, and Copilot always use
symlinks.

Targets:
  (default)     Install to ~/.factory/ for Droid
  --cursor      Install to ~/.cursor/ for Cursor IDE
  --claude      Install to ~/.claude/ for Claude Code
  --copilot     Install to .github/copilot/ for GitHub Copilot (project-level only)
  --project DIR Install to .factory/, .cursor/, or .claude/ in the specified project
                directory. DIR is required:
                  --project .                (current directory)
                  --project /path/to/repo    (absolute path)
                  --project ./relative/path  (relative to cwd)
                  --project my-service       (sibling project -- resolves to ../my-service)

Options:
  --uninstall   Remove installed components for the given plugin
  --reinstall   Uninstall then reinstall (refresh to current state)
  --purge       Sweep target directory for orphaned artifacts: dangling symlinks,
                broken hook config entries, empty directories, and manifest orphans.
                Runs standalone or automatically after --uninstall / --all --uninstall.
  --dry-run     Show what would be done without making changes
  --force       Overwrite existing files at target paths
  --symlink     Force symlink mode for Cursor (overrides default file-copy)
  --all         Install all available plugins (dependency-order aware).
                Combine with --uninstall to bulk-uninstall in reverse dependency order.
  --with-deps   Auto-install Python dependencies (pyproject.toml / requirements.txt)
  --json        Machine-readable JSON summary output
  --verify      (Moved to plugins-verify.sh)
  --3rd-party   Install from 3rd-party index (plugins/3rd-party/index.md).
                Clones the external repo and symlinks its components.
  --update      (with --3rd-party) Pull latest changes and re-symlink

Component mapping:
  skills/      -> skills/                          (same SKILL.md format)
  references/  -> skills/_references/<plugin>/     (methodology templates and examples)
  agents/<harness>/ -> agents/ or droids/          (harness-specific agent definitions)
  droids/      -> droids/ for Factory; legacy fallback for Cursor/Claude/Copilot agents/
  commands/    -> commands/                        (same .md format; Copilot: not supported)
  rules/       -> rules/                           (same .md format)
  hooks/       -> hooks/                           (Copilot: project-level only)
                  Per-harness hooks: hooks/<harness>/ with harness-specific
                  config and scripts (cursor/, factory/, claude/, copilot/).
                  Copilot hooks install to .github/hooks/ (not .github/copilot/).
                  Claude hooks merge into settings.json (same key structure as factory).

Project-level installs add entries to .git/info/exclude (local-only,
never committed) to keep symlinked plugin content out of version control.

Examples:
  $(basename "$0") pdlc-quality-gates
  $(basename "$0") pdlc-quality-gates --cursor
  $(basename "$0") pdlc-quality-gates --copilot --project .
  $(basename "$0") pdlc-quality-gates --claude
  $(basename "$0") pdlc-quality-gates --copilot --project my-service
  $(basename "$0") pdlc-quality-gates --project .
  $(basename "$0") pdlc-quality-gates --project my-service
  $(basename "$0") pdlc-quality-gates --cursor --project /path/to/repo
  $(basename "$0") pdlc-quality-gates --claude --project .
  $(basename "$0") pdlc-quality-gates --uninstall
  $(basename "$0") pdlc-quality-gates --reinstall --cursor
  $(basename "$0") --all --cursor
  $(basename "$0") --all --cursor --uninstall
  $(basename "$0") --all --cursor --with-deps --dry-run
  $(basename "$0") --purge --cursor
  $(basename "$0") --purge --cursor --project .
  $(basename "$0") --3rd-party gstack
  $(basename "$0") --3rd-party gstack --update
  $(basename "$0") --3rd-party gstack --uninstall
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
CLAUDE_MODE=false
PROJECT_MODE=false
PROJECT_DIR=""
THIRD_PARTY=false
UPDATE_3P=false
ALL_MODE=false
WITH_DEPS=false
REINSTALL=false
JSON_OUTPUT=false
FORCE_SYMLINK=false
PURGE_MODE=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --uninstall) UNINSTALL=true ;;
        --reinstall) REINSTALL=true ;;
        --dry-run)   DRY_RUN=true ;;
        --force)     FORCE=true ;;
        --cursor)    CURSOR_MODE=true ;;
        --copilot)   COPILOT_MODE=true ;;
        --claude)    CLAUDE_MODE=true ;;
        --symlink)   FORCE_SYMLINK=true ;;
        --all)       ALL_MODE=true ;;
        --purge)     PURGE_MODE=true ;;
        --with-deps) WITH_DEPS=true ;;
        --json)      JSON_OUTPUT=true ;;
        --verify)
            echo "Note: --verify has moved to plugins-verify.sh" >&2
            echo "  Run: ./plugins-verify.sh [--cursor|--copilot|--claude] [--project DIR]" >&2
            exit 0
            ;;
        --3rd-party)
            THIRD_PARTY=true
            if [[ ${2:-} && ! "$2" =~ ^-- ]]; then
                PLUGIN_NAME="$2"
                shift
            fi
            ;;
        --update)    UPDATE_3P=true ;;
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

if $PURGE_MODE && $THIRD_PARTY; then
    echo "Error: --purge cannot be combined with --3rd-party." >&2
    exit 1
fi

if $PURGE_MODE && $ALL_MODE; then
    echo "Error: --purge cannot be combined with --all." >&2
    exit 1
fi

if $PURGE_MODE && [[ -n "$PLUGIN_NAME" ]]; then
    echo "Error: --purge sweeps the entire target directory. Do not specify a plugin name." >&2
    exit 1
fi

if $ALL_MODE && [[ -n "$PLUGIN_NAME" ]]; then
    echo "Error: --all installs every plugin. Do not specify a plugin name." >&2
    exit 1
fi

require_single_harness "$CURSOR_MODE" "$COPILOT_MODE" "$CLAUDE_MODE"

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

if ! $THIRD_PARTY && ! $ALL_MODE && ! $PURGE_MODE; then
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
        echo "Error: Cannot install plugins into the pdlc-agent-plugins repo itself." >&2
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
elif $CLAUDE_MODE; then
    if $PROJECT_MODE; then
        resolve_harness_config claude "$PROJECT_DIR"
        TARGET_DIR="$CONFIG_DIR"
    else
        resolve_harness_config claude
        TARGET_DIR="$CLAUDE_HOME"
        HOOKS_TARGET_DIR="$TARGET_DIR"
    fi
    TARGET_LABEL="Claude Code"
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
elif $CLAUDE_MODE; then
    if $PROJECT_MODE; then
        resolve_harness_config claude "$PROJECT_DIR"
        TARGET_DIR="$CONFIG_DIR"
    else
        resolve_harness_config claude
        TARGET_DIR="$CLAUDE_HOME"
        HOOKS_TARGET_DIR="$TARGET_DIR"
    fi
    TARGET_LABEL="Claude"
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

# Log helper: suppresses stdout in --json mode (errors still go to stderr)
_log() { $JSON_OUTPUT || echo "$@"; }

warn_wsl "$TARGET_DIR"

# --- --purge mode: sweep target directory for orphaned artifacts ---
purge_orphans() {
    local target="$1"
    local purged=0

    _log "Scanning $target for orphaned artifacts..."

    # 1. Dangling symlinks in component directories
    local component_dirs=("skills" "commands" "$AGENT_DIR_NAME" "rules" "hooks" "skills/_references")
    for cdir in "${component_dirs[@]}"; do
        local scan_dir="$target/$cdir"
        [[ -d "$scan_dir" ]] || continue
        while IFS= read -r -d '' entry; do
            if [[ -L "$entry" ]] && [[ ! -e "$entry" ]]; then
                if $DRY_RUN; then
                    _log "  [dry-run] Would remove dangling symlink: ${entry#"$target"/}"
                else
                    rm -- "$entry"
                    _log "  Removed dangling symlink: ${entry#"$target"/}"
                fi
                purged=$((purged + 1))
            fi
        done < <(find "$scan_dir" -maxdepth 1 \( -type l -o -type f -o -type d \) -print0 2>/dev/null)
    done

    # 2. Manifest orphans — entries whose files no longer exist on disk
    local manifest="$target/.plugin-manifest.json"
    if [[ -f "$manifest" ]]; then
        local _orphan_lines
        _orphan_lines="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" find-orphans \
            "$manifest" "$target" 2>/dev/null)" || true
        if [[ -n "$_orphan_lines" ]]; then
            while IFS=$'\t' read -r _plugin _ctype _cname; do
                [[ -n "$_cname" ]] || continue
                if $DRY_RUN; then
                    _log "  [dry-run] Would remove manifest orphan ($_plugin $_ctype): $_cname"
                else
                    python3 "$SCRIPT_DIR/lib/plugin_manifest.py" remove-entry \
                        "$manifest" "$_plugin" "$_ctype" "$_cname" 2>/dev/null || true
                    _log "  Removed manifest orphan ($_plugin $_ctype): $_cname"
                fi
                purged=$((purged + 1))
            done <<< "$_orphan_lines"
        fi
    fi

    # 3. Broken hook config entries — scripts referenced but missing
    local hooks_config="$HOOKS_TARGET_DIR/$HOOKS_CONFIG_NAME"
    if [[ -f "$hooks_config" ]]; then
        local _pruned
        _pruned="$(python3 "$SCRIPT_DIR/lib/merge_hooks.py" --prune-missing \
            "$hooks_config" "$HOOKS_TARGET_DIR" ${DRY_RUN:+--dry-run} 2>&1)" || true
        if [[ -n "$_pruned" ]]; then
            _log "$_pruned"
            purged=$((purged + 1))
        fi
    fi

    # 4. Empty directories
    for cdir in "${component_dirs[@]}"; do
        local scan_dir="$target/$cdir"
        [[ -d "$scan_dir" ]] || continue
        while IFS= read -r -d '' d; do
            if $DRY_RUN; then
                _log "  [dry-run] Would remove empty directory: ${d#"$target"/}"
            else
                if rmdir "$d" 2>/dev/null; then
                    _log "  Removed empty directory: ${d#"$target"/}"
                fi
            fi
            purged=$((purged + 1))
        done < <(find "$scan_dir" -mindepth 1 -type d -empty -print0 2>/dev/null)
        # Remove the component dir itself if empty
        if [[ -d "$scan_dir" ]]; then
            if rmdir "$scan_dir" 2>/dev/null; then
                _log "  Removed empty directory: $cdir"
            fi
        fi
    done

    _log ""
    _log "Purge complete: $purged artifact(s) cleaned up."
}

if $PURGE_MODE; then
    purge_orphans "$TARGET_DIR"
    exit 0
fi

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
import pathlib, sys

script_dir = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(script_dir / 'lib'))

from plugin_manifest import sort_plugins_by_prereqs

try:
    print('\n'.join(sort_plugins_by_prereqs(sys.argv[2], sys.argv[3:])))
except ValueError as exc:
    print(f'ERROR: {exc}', file=sys.stderr)
    sys.exit(1)
" "$SCRIPT_DIR" "$PLUGINS_DIR" "${all_plugins[@]}")

    pass_through=()
    $CURSOR_MODE && pass_through+=(--cursor)
    $COPILOT_MODE && pass_through+=(--copilot)
    $CLAUDE_MODE && pass_through+=(--claude)
    $PROJECT_MODE && pass_through+=(--project "$PROJECT_DIR")
    $DRY_RUN && pass_through+=(--dry-run)
    $FORCE && pass_through+=(--force)
    $FORCE_SYMLINK && pass_through+=(--symlink)
    $WITH_DEPS && pass_through+=(--with-deps)
    $REINSTALL && pass_through+=(--reinstall)
    $UNINSTALL && pass_through+=(--uninstall)

    # Uninstall in reverse dependency order (dependents first, then deps)
    if $UNINSTALL; then
        _reversed=()
        for (( _i=${#sorted_plugins[@]}-1; _i>=0; _i-- )); do
            _reversed+=("${sorted_plugins[$_i]}")
        done
        sorted_plugins=("${_reversed[@]}")
    fi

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
    _batch_action="Install"
    $UNINSTALL && _batch_action="Uninstall"
    echo "Batch $_batch_action Complete: $succeeded/$total succeeded, $failed failed"
    if [[ $failed -gt 0 ]]; then
        echo "  Failed: ${failed_names[*]}"
    fi
    # Auto-purge after bulk uninstall to catch dangling artifacts
    if $UNINSTALL; then
        echo ""
        purge_orphans "$TARGET_DIR"
    fi
    if ! $DRY_RUN; then
        if $CURSOR_MODE || $COPILOT_MODE; then
            echo "Reload the $TARGET_LABEL window (Cmd+Shift+P → 'Developer: Reload Window') to pick up changes."
        elif $CLAUDE_MODE; then
            echo "Claude Code picks up changes automatically from ~/.claude/ and .claude/."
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
    $CLAUDE_MODE && reinstall_flags+=(--claude)
    $PROJECT_MODE && reinstall_flags+=(--project "$PROJECT_DIR")
    $DRY_RUN && reinstall_flags+=(--dry-run)
    $THIRD_PARTY && reinstall_flags+=(--3rd-party)
    $FORCE_SYMLINK && reinstall_flags+=(--symlink)
    if ! "$0" "${reinstall_flags[@]}" --uninstall; then
        echo "Error: reinstall aborted because uninstall did not complete cleanly." >&2
        echo "Resolve the uninstall warnings/errors, then rerun --reinstall." >&2
        exit 1
    fi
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

    # --- Guard: check inter-plugin relationships (depends_on / recommends) ---
    if [[ -f "$_prereqs_file" ]]; then
        # Detect whether a sibling plugin is installed in the active target.
        # Checks the plugin-manifest (copy-mode), symlinks (link-mode), and
        # hooks config (for hooks-only plugins).
        _is_plugin_installed() {
            local _dep_plugin="$1"
            if [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]] && \
               python3 "$SCRIPT_DIR/lib/plugin_manifest.py" is-installed "$MANIFEST_FILE" "$_dep_plugin" 2>/dev/null; then
                return 0
            fi
            local component_dir _scan_dir entry _link_target
            for component_dir in skills commands "$AGENT_DIR_NAME" rules; do
                _scan_dir="$TARGET_DIR/$component_dir"
                [[ -d "$_scan_dir" ]] || continue
                for entry in "$_scan_dir"/*; do
                    [[ -L "$entry" ]] || continue
                    _link_target="$(resolve_link "$entry")"
                    if [[ "$_link_target" == */plugins/"$_dep_plugin"/* ]]; then
                        return 0
                    fi
                done
            done
            local _hc
            for _hc in "$TARGET_DIR/hooks.json" "$TARGET_DIR/hooks/hooks.json" "$TARGET_DIR/settings.json"; do
                if [[ -f "$_hc" ]] && python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
hooks = data.get('hooks', data)
items = hooks if isinstance(hooks, list) else [v for vs in hooks.values() if isinstance(vs, list) for v in vs]
sys.exit(0 if any(i.get('__plugin') == sys.argv[2] for i in items if isinstance(i, dict)) else 1)
" "$_hc" "$_dep_plugin" 2>/dev/null; then
                    return 0
                fi
            done
            return 1
        }

        _build_install_hint() {
            local _hint _escaped_project_dir
            _hint="$(basename "$0") $1"
            $CURSOR_MODE && _hint+=" --cursor"
            $COPILOT_MODE && _hint+=" --copilot"
            $CLAUDE_MODE && _hint+=" --claude"
            if $PROJECT_MODE; then
                printf -v _escaped_project_dir '%q' "$PROJECT_DIR"
                _hint+=" --project $_escaped_project_dir"
            fi
            printf '%s' "$_hint"
        }

        # Hard dependencies: block install when missing.
        _missing_plugins=()
        while IFS= read -r dep_plugin; do
            [[ -z "$dep_plugin" ]] && continue
            if ! _is_plugin_installed "$dep_plugin"; then
                _missing_plugins+=("$dep_plugin")
            fi
        done < <(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" prereqs "$_prereqs_file" depends_on)

        if [[ ${#_missing_plugins[@]} -gt 0 ]]; then
            echo "" >&2
            echo "Error: Plugin '$PLUGIN_NAME' depends on plugins that are not installed:" >&2
            for mp in "${_missing_plugins[@]}"; do
                echo "  - $mp  (install: $(_build_install_hint "$mp"))" >&2
            done
            echo "" >&2
            echo "Install the required plugin(s) first, or use --all to install everything in dependency order." >&2
            exit 1
        fi

        # Soft recommendations: emit an informational notice, never block.
        _missing_recommends=()
        while IFS= read -r rec_plugin; do
            [[ -z "$rec_plugin" ]] && continue
            if ! _is_plugin_installed "$rec_plugin"; then
                _missing_recommends+=("$rec_plugin")
            fi
        done < <(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" prereqs "$_prereqs_file" recommends)

        if [[ ${#_missing_recommends[@]} -gt 0 ]]; then
            echo "" >&2
            echo "Note: '$PLUGIN_NAME' recommends additional plugins (not required):" >&2
            for rp in "${_missing_recommends[@]}"; do
                echo "  - $rp  (install: $(_build_install_hint "$rp"))" >&2
            done
            echo "Continuing without them." >&2
            echo "" >&2
        fi
    fi
fi

# --- Guard: reject project-level install if already installed at user level ---
# Copilot is project-only so there's never a user-level conflict.
if $PROJECT_MODE && ! $UNINSTALL && ! $COPILOT_MODE; then
    if $CURSOR_MODE; then
        USER_LEVEL_DIR="$CURSOR_HOME"
    elif $CLAUDE_MODE; then
        USER_LEVEL_DIR="$CLAUDE_HOME"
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
    for component_dir in skills commands "$AGENT_DIR_NAME" rules hooks; do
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
        $CLAUDE_MODE && uninstall_hint+=" --claude"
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
FAILED=0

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

# cleanup_stale_hooks <hooks_target_dir> <hooks_source_dir> <exclude_func>
#
# Scan hooks_target_dir for script files (*.sh, *.py) that belong to this
# plugin but no longer exist in hooks_source_dir.  Handles both symlink
# installs (resolves link target) and copy installs (manifest ownership).
# Does NOT touch JSON config files — those are handled by merge_hooks.py
# unmerge which is tag-based and already version-agnostic.
cleanup_stale_hooks() {
    local hooks_target="$1" hooks_source="$2" exclude_func="$3"
    [[ -d "$hooks_target" ]] || return 0

    local plugin_real
    plugin_real="$(resolve_link "$PLUGIN_DIR")"

    local _hook_owned_set=""
    if $USE_COPY && [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]]; then
        local _raw
        _raw="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" owned-names \
            "$MANIFEST_FILE" "$PLUGIN_NAME" "hook script" 2>/dev/null || true)"
        if [[ -n "$_raw" ]]; then
            _hook_owned_set=$'\n'"$_raw"$'\n'
        fi
    fi

    while IFS= read -r -d '' entry; do
        [[ -e "$entry" || -L "$entry" ]] || continue

        local entry_name rel_path
        entry_name="$(basename -- "$entry")"
        rel_path="${entry#"$hooks_target"/}"

        case "$entry_name" in
            *.sh|*.py) ;;
            *)         continue ;;
        esac

        local belongs=false
        if [[ -L "$entry" ]]; then
            local link_target
            link_target="$(resolve_link "$entry")"
            if [[ "$link_target" == "$plugin_real"/* ]]; then
                belongs=true
            fi
        elif $USE_COPY && [[ -n "$_hook_owned_set" ]]; then
            if [[ "$_hook_owned_set" == *$'\n'"$entry_name"$'\n'* ]]; then
                belongs=true
            fi
        fi

        if $belongs; then
            local source_entry="$hooks_source/$rel_path"
            if [[ ! -e "$source_entry" ]]; then
                if $DRY_RUN; then
                    _log "  [dry-run] Would clean up stale hook script: $rel_path"
                else
                    rm -f -- "$entry"
                    _log "  Cleaned up stale hook script: $rel_path"
                    if $USE_COPY && [[ -n "$MANIFEST_FILE" ]]; then
                        python3 "$SCRIPT_DIR/lib/plugin_manifest.py" remove-entry \
                            "$MANIFEST_FILE" "$PLUGIN_NAME" "hook script" "$entry_name" 2>/dev/null || true
                    fi
                fi
                "$exclude_func" "$rel_path"
                CLEANED=$((CLEANED + 1))
            fi
        fi
    done < <(find "$hooks_target" -type f \( -name '*.sh' -o -name '*.py' \) -print0 2>/dev/null; \
             find "$hooks_target" -type l \( -name '*.sh' -o -name '*.py' \) -print0 2>/dev/null)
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
            if [[ "$_owner" != "$PLUGIN_NAME" ]]; then
                if [[ -n "$_owner" ]]; then
                    _log "  Warning: $(basename -- "$target") owned by '$_owner', skipping removal"
                else
                    _log "  Warning: $(basename -- "$target") has no manifest ownership for '$PLUGIN_NAME'; skipping removal"
                    $DRY_RUN || FAILED=$((FAILED + 1))
                fi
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
    cleanup_stale_entries "$TARGET_DIR/skills" "$PLUGIN_DIR/skills" "skill" "skills"
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/skills" 2>/dev/null || true
    fi
fi

# --- References (installed alongside skills so they are resolvable) ---
# Plugins with a references/ directory get it installed as
# skills/_references/<plugin-name>/ so that skills can resolve reference
# material via a stable relative path (../_references/<plugin-name>/).
if [[ -d "$PLUGIN_DIR/references" ]]; then
    _ref_target="$TARGET_DIR/skills/_references/$PLUGIN_NAME"
    if $UNINSTALL; then
        if [[ -L "$_ref_target" ]]; then
            if $DRY_RUN; then
                _log "  [dry-run] Would remove references: $_ref_target"
            else
                rm "$_ref_target"
                _log "  Removed references: _references/$PLUGIN_NAME"
            fi
            REMOVED=$((REMOVED + 1))
        elif $USE_COPY && [[ -d "$_ref_target" ]]; then
            _ref_owner=""
            _ref_owner="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" owner \
                "$MANIFEST_FILE" "reference" "$PLUGIN_NAME" 2>/dev/null)" || true
            if [[ "$_ref_owner" != "$PLUGIN_NAME" ]]; then
                if [[ -n "$_ref_owner" ]]; then
                    _log "  Warning: _references/$PLUGIN_NAME owned by '$_ref_owner', skipping removal"
                else
                    _log "  Warning: _references/$PLUGIN_NAME has no manifest ownership for '$PLUGIN_NAME'; skipping removal"
                    $DRY_RUN || FAILED=$((FAILED + 1))
                fi
                SKIPPED=$((SKIPPED + 1))
            else
                if $DRY_RUN; then
                    _log "  [dry-run] Would remove references: $_ref_target"
                else
                    rm -rf -- "$_ref_target"
                    _log "  Removed references: _references/$PLUGIN_NAME"
                fi
                REMOVED=$((REMOVED + 1))
            fi
        fi
        remove_exclude_entry "skills/_references/$PLUGIN_NAME"
        rmdir "$TARGET_DIR/skills/_references" 2>/dev/null || true
    else
        mkdir -p -- "$TARGET_DIR/skills/_references"
        do_install "$PLUGIN_DIR/references" "$_ref_target" "reference"
        add_exclude_entry "skills/_references/$PLUGIN_NAME"
    fi
fi

# --- Commands (Copilot and Claude do not support this slash-command format) ---
if $COPILOT_MODE && [[ -d "$PLUGIN_DIR/commands" ]]; then
    echo "  Note: Copilot does not support slash commands. Skipping commands/."
fi
if $CLAUDE_MODE && [[ -d "$PLUGIN_DIR/commands" ]]; then
    echo "  Note: Claude Code does not support this command format. Skipping commands/."
fi
if ! $COPILOT_MODE && ! $CLAUDE_MODE && [[ -d "$PLUGIN_DIR/commands" ]]; then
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
    cleanup_stale_entries "$TARGET_DIR/commands" "$PLUGIN_DIR/commands" "command" "commands"
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/commands" 2>/dev/null || true
    fi
fi

# --- Rules ---
if [[ "$SUPPORTS_RULES" == "true" && -d "$PLUGIN_DIR/rules" ]]; then
    $UNINSTALL || mkdir -p -- "$TARGET_DIR/rules"
    for rule_file in "$PLUGIN_DIR/rules"/*.md; do
        [[ -f "$rule_file" ]] || continue
        rule_name="$(basename -- "$rule_file")"
        do_install "$rule_file" "$TARGET_DIR/rules/$rule_name" "rule"
        if $UNINSTALL; then
            remove_exclude_entry "rules/$rule_name"
        else
            add_exclude_entry "rules/$rule_name"
        fi
    done
    cleanup_stale_entries "$TARGET_DIR/rules" "$PLUGIN_DIR/rules" "rule" "rules"
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/rules" 2>/dev/null || true
    fi
fi

# --- Droids / Agents ---
agent_source_dir=""
if [[ -d "$PLUGIN_DIR/agents/$HARNESS_NAME" ]]; then
    agent_source_dir="$PLUGIN_DIR/agents/$HARNESS_NAME"
elif [[ "$HARNESS_NAME" != "claude" && -d "$PLUGIN_DIR/droids" ]]; then
    agent_source_dir="$PLUGIN_DIR/droids"
fi
if $CURSOR_MODE && ! $PROJECT_MODE && ! $UNINSTALL && [[ -n "$agent_source_dir" ]]; then
    echo "  Warning: Cursor may not discover user-level agents. Consider --project for agent discoverability." >&2
fi
if [[ -n "$agent_source_dir" ]]; then
    $UNINSTALL || mkdir -p -- "$TARGET_DIR/$AGENT_DIR_NAME"
    for agent_file in "$agent_source_dir"/*; do
        [[ -f "$agent_file" ]] || continue
        agent_name="$(basename -- "$agent_file")"
        do_install "$agent_file" "$TARGET_DIR/$AGENT_DIR_NAME/$agent_name" "agent"
        if $UNINSTALL; then
            remove_exclude_entry "$AGENT_DIR_NAME/$agent_name"
        else
            add_exclude_entry "$AGENT_DIR_NAME/$agent_name"
        fi
    done
    cleanup_stale_entries "$TARGET_DIR/$AGENT_DIR_NAME" "$agent_source_dir" "agent" "$AGENT_DIR_NAME"
    if $UNINSTALL; then
        rmdir "$TARGET_DIR/$AGENT_DIR_NAME" 2>/dev/null || true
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

remove_hook_file_if_owned() {
    local target_file="$1"
    local rel_path="$2"
    local label="$3"
    local exclude_func="$4"

    if [[ -L "$target_file" ]]; then
        if $DRY_RUN; then
            _log "  [dry-run] Would remove $label: $rel_path"
        else
            rm -- "$target_file"
            _log "  Removed $label: $rel_path"
        fi
        REMOVED=$((REMOVED + 1))
        "$exclude_func" "$rel_path"
        return
    fi

    if $USE_COPY && [[ -f "$target_file" ]]; then
        local _owner=""
        _owner="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" owner \
            "$MANIFEST_FILE" "$label" "$(basename -- "$target_file")" 2>/dev/null)" || true
        if [[ "$_owner" != "$PLUGIN_NAME" ]]; then
            if [[ -n "$_owner" ]]; then
                _log "  Warning: $rel_path owned by '$_owner', skipping removal"
            else
                _log "  Warning: $rel_path has no manifest ownership for '$PLUGIN_NAME'; skipping removal"
                $DRY_RUN || FAILED=$((FAILED + 1))
            fi
            SKIPPED=$((SKIPPED + 1))
            return
        fi
        if $DRY_RUN; then
            _log "  [dry-run] Would remove $label: $rel_path"
        else
            rm -- "$target_file"
            _log "  Removed $label: $rel_path"
        fi
        REMOVED=$((REMOVED + 1))
        "$exclude_func" "$rel_path"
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
                    remove_hook_file_if_owned "$target_file" "$rel_path" "hook script" remove_hooks_exclude
                    ;;
                *.json)
                    if $COPILOT_MODE; then
                        remove_hook_file_if_owned "$target_file" "$rel_path" "hook config" remove_hooks_exclude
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

        cleanup_stale_hooks "$HOOKS_TARGET_DIR" "$HOOKS_SOURCE" remove_hooks_exclude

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
            remove_hook_file_if_owned "$target" "hooks/$hook_name" "hook script" remove_exclude_entry
        done
        cleanup_stale_hooks "$TARGET_DIR/hooks" "$PLUGIN_DIR/hooks" remove_exclude_entry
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
PYTHON_DEPS_FAILED=()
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
    for sub in skills droids agents commands; do
        sub_dir="$PLUGIN_DIR/$sub"
        [[ -d "$sub_dir" ]] || continue
        for child in "$sub_dir"/*/; do
            [[ -d "$child" ]] && _scan_python_deps "$child"
            if [[ "$sub" == "agents" ]]; then
                for harness_child in "$child"/*/; do
                    [[ -d "$harness_child" ]] && _scan_python_deps "$harness_child"
                done
            fi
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
                    if ! (cd "$dep_path" && uv sync); then
                        echo "  Error: uv sync failed in $dep_path" >&2
                        PYTHON_DEPS_FAILED+=("$entry")
                        FAILED=$((FAILED + 1))
                    fi
                else
                    if ! (cd "$dep_path" && pip install -e .); then
                        echo "  Error: pip install failed in $dep_path" >&2
                        PYTHON_DEPS_FAILED+=("$entry")
                        FAILED=$((FAILED + 1))
                    fi
                fi
            else
                if ! pip install -r "$dep_path/requirements.txt"; then
                    echo "  Error: pip install failed for $dep_path/requirements.txt" >&2
                    PYTHON_DEPS_FAILED+=("$entry")
                    FAILED=$((FAILED + 1))
                fi
            fi
        fi
    done
fi

# --- Manifest catchall: remove orphaned files the source-walk missed ---
if $UNINSTALL && $USE_COPY && [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]] && [[ $FAILED -eq 0 ]]; then
    _manifest_lines=""
    if ! $DRY_RUN; then
        _manifest_lines="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" remove \
            "$MANIFEST_FILE" "$PLUGIN_NAME" 2>/dev/null)" || true
    else
        _manifest_lines="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" list-components \
            "$MANIFEST_FILE" "$PLUGIN_NAME" 2>/dev/null)" || true
    fi
    if [[ -n "$_manifest_lines" ]]; then
        _parsed="$(echo "$_manifest_lines" | python3 -c "
import sys, json
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    c = json.loads(line)
    print(f\"{c.get('type','')}\t{c.get('name','')}\")
" 2>/dev/null)" || true
        while IFS=$'\t' read -r _ctype _cname; do
            [[ -n "$_cname" ]] || continue

            _orphan=""
            case "$_ctype" in
                skill)         _orphan="$TARGET_DIR/skills/$_cname" ;;
                command)       _orphan="$TARGET_DIR/commands/$_cname" ;;
                agent)         _orphan="$TARGET_DIR/$AGENT_DIR_NAME/$_cname" ;;
                reference)     _orphan="$TARGET_DIR/skills/_references/$_cname" ;;
                "hook script") _orphan="$TARGET_DIR/hooks/$_cname" ;;
                "hook config") _orphan="$TARGET_DIR/hooks/$_cname" ;;
            esac
            [[ -n "$_orphan" ]] || continue
            [[ -e "$_orphan" || -L "$_orphan" ]] || continue

            if $DRY_RUN; then
                _log "  [dry-run] Would clean up manifest-tracked orphan $_ctype: $_cname"
            else
                rm -rf -- "$_orphan"
                _log "  Cleaned up manifest-tracked orphan $_ctype: $_cname"
            fi
            CLEANED=$((CLEANED + 1))
        done <<< "$_parsed"
    fi
elif $UNINSTALL && $USE_COPY && [[ -n "$MANIFEST_FILE" && -f "$MANIFEST_FILE" ]] && ! $DRY_RUN; then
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

# --- Post-uninstall hook health check ---
if $UNINSTALL && ! $DRY_RUN; then
    _hooks_config="$HOOKS_TARGET_DIR/$HOOKS_CONFIG_NAME"
    if [[ -f "$_hooks_config" ]]; then
        _prune_out="$(python3 "$SCRIPT_DIR/lib/merge_hooks.py" --prune-missing \
            "$_hooks_config" "$HOOKS_TARGET_DIR" 2>&1)" || true
        if [[ -n "$_prune_out" ]]; then
            _log "$_prune_out"
        fi
    fi
fi

# --- Summary ---
if [[ $LINKED -eq 0 && $SKIPPED -eq 0 && $REMOVED -eq 0 && $CLEANED -eq 0 && $HOOKS_MERGED -eq 0 && $HOOKS_REMOVED -eq 0 ]]; then
    echo "Warning: Plugin '$PLUGIN_NAME_DISPLAY' has no installable components for $TARGET_LABEL (skills, references, commands, rules, ${AGENT_DIR_NAME}, hooks)." >&2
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
    'failed': int(sys.argv[12]),
    'python_deps': [{'type': e.split('|')[0], 'path': e.split('|')[1]} for e in sys.argv[13:] if e],
}
print(json.dumps(result, indent=2))
" "$PLUGIN_NAME_DISPLAY" "$TARGET_LABEL" "$_scope" \
  "$($UNINSTALL && echo uninstall || echo install)" \
  "$_method" \
  "$LINKED" "$HOOKS_MERGED" "$HOOKS_REMOVED" "$SKIPPED" "$REMOVED" "$CLEANED" "$FAILED" \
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
            _dep_success=$((${#PYTHON_DEPS_FOUND[@]} - ${#PYTHON_DEPS_FAILED[@]}))
            echo "  Python dependencies installed: $_dep_success/${#PYTHON_DEPS_FOUND[@]} location(s)"
            if [[ ${#PYTHON_DEPS_FAILED[@]} -gt 0 ]]; then
                echo "  Python dependency failures: ${#PYTHON_DEPS_FAILED[@]} location(s)" >&2
            fi
        fi
        if $CURSOR_MODE || $COPILOT_MODE; then
            echo "Reload the $TARGET_LABEL window (Cmd+Shift+P → 'Developer: Reload Window') to pick up changes."
            if [[ $HOOKS_MERGED -gt 0 ]]; then
                echo "  Hook scripts take effect immediately; the reload applies to hooks.json config changes."
            fi
        elif $CLAUDE_MODE; then
            echo "Claude Code picks up changes automatically from ~/.claude/ and .claude/."
        else
            echo "Restart $TARGET_LABEL to pick up changes."
        fi
    fi
fi

if [[ $FAILED -gt 0 ]]; then
    exit 1
fi
