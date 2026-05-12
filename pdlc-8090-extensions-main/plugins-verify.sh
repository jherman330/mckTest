#!/usr/bin/env bash
# ============================================================================
# plugins-verify.sh — Health-check all plugin installs (symlinks + copies)
# and hook configs.
#
# Usage:
#   ./plugins-verify.sh                     # verify default (Droid user-level)
#   ./plugins-verify.sh --cursor            # verify Cursor user-level
#   ./plugins-verify.sh --copilot --project .  # verify Copilot project-level
#   ./plugins-verify.sh --project /path      # verify Droid project-level
#   ./plugins-verify.sh --cursor --all-sources # verify every Cursor source
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"

readonly FACTORY_HOME="${FACTORY_HOME:-$HOME/.factory}"
readonly CURSOR_HOME="${CURSOR_HOME:-$HOME/.cursor}"
readonly REPO_PLUGINS_PREFIX="$SCRIPT_DIR/plugins/"

require_python3

CURSOR_MODE=false
COPILOT_MODE=false
PROJECT_MODE=false
ALL_SOURCES=false
PROJECT_DIR=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --cursor)  CURSOR_MODE=true ;;
        --copilot) COPILOT_MODE=true ;;
        --all-sources|--global) ALL_SOURCES=true ;;
        --project)
            PROJECT_MODE=true
            if [[ ${2:-} && ! "$2" =~ ^-- ]]; then
                PROJECT_DIR="$2"
                shift
            else
                echo "Error: --project requires a path argument." >&2
                exit 1
            fi
            ;;
        -h|--help)
            echo "Usage: $(basename "$0") [--cursor|--copilot] [--project DIR]"
            echo ""
            echo "Verify that all plugin installs are valid and hook configs parse as JSON."
            echo "Cursor installs use file copies tracked by .plugin-manifest.json."
            echo "Droid and Copilot installs use symlinks."
            echo "By default, only plugins sourced from this checkout are verified."
            echo ""
            echo "  --cursor       Check Cursor config (~/.cursor/ or project .cursor/)"
            echo "  --copilot      Check Copilot config (.github/copilot/ + .github/hooks/)"
            echo "  --project DIR  Check project-level install at DIR"
            echo "  --all-sources  Check every source in the target manifest/symlink tree"
            echo "  --global       Alias for --all-sources"
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
    shift
done

require_single_harness "$CURSOR_MODE" "$COPILOT_MODE"

if $PROJECT_MODE && [[ -n "$PROJECT_DIR" ]]; then
    if [[ ! -d "$PROJECT_DIR" ]]; then
        echo "Error: Directory '$PROJECT_DIR' not found." >&2
        exit 1
    fi
    PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
fi

# Determine scan directories
_scan_dirs=()
if $COPILOT_MODE; then
    if ! $PROJECT_MODE; then
        echo "Error: --copilot requires --project (Copilot is project-level only)." >&2
        exit 1
    fi
    resolve_harness_config copilot "$PROJECT_DIR"
    _scan_dirs+=("$CONFIG_DIR" "$HOOKS_TARGET_DIR")
elif $CURSOR_MODE; then
    if $PROJECT_MODE; then
        resolve_harness_config cursor "$PROJECT_DIR"
        _scan_dirs+=("$CONFIG_DIR")
    else
        resolve_harness_config cursor
        _scan_dirs+=("$CURSOR_HOME")
    fi
else
    if $PROJECT_MODE; then
        resolve_harness_config factory "$PROJECT_DIR"
        _scan_dirs+=("$CONFIG_DIR")
    else
        resolve_harness_config factory
        _scan_dirs+=("$FACTORY_HOME")
    fi
fi

echo "Verifying plugin install health..."
echo ""

_verify_errors=0
_verify_ok=0
_verify_warn=0

is_current_repo_source() {
    local source_path="$1"
    [[ "$source_path" == "$REPO_PLUGINS_PREFIX"* ]]
}

check_component_staleness() {
    local component_label="$1"
    local target_path="$2"
    local checker=""

    if [[ -d "$target_path" && -x "$target_path/check-staleness" ]]; then
        checker="$target_path/check-staleness"
    fi
    [[ -n "$checker" ]] || return 0

    local staleness_output staleness_rc parsed_statuses
    set +e
    staleness_output="$("$checker" "$target_path" 2>&1)"
    staleness_rc=$?
    set -e

    if ! parsed_statuses="$(STALENESS_OUTPUT="$staleness_output" python3 - "$component_label" <<'PY'
import json
import os
import sys

DEFAULT_LABEL = sys.argv[1]
FLAGS = ("stale", "missing_source", "missing_installed")


def label_for(value):
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        if value.get("component"):
            return str(value["component"])
        component_type = value.get("type") or value.get("component_type")
        component_name = value.get("name") or value.get("component_name")
        if component_type and component_name:
            return f"{component_type}/{component_name}"
    return DEFAULT_LABEL


def emit(flag, label):
    print(f"{flag}|{label}")


def parse_record(record):
    if not isinstance(record, dict):
        return
    default_label = label_for(record)
    for flag in FLAGS:
        value = record.get(flag)
        if value is True:
            emit(flag, default_label)
        elif isinstance(value, list):
            for item in value:
                emit(flag, label_for(item))
        elif isinstance(value, dict):
            emit(flag, label_for(value))


try:
    data = json.loads(os.environ.get("STALENESS_OUTPUT", ""))
except json.JSONDecodeError:
    sys.exit(1)

if isinstance(data, list):
    for item in data:
        parse_record(item)
elif isinstance(data, dict):
    parse_record(data)
else:
    sys.exit(1)
PY
)"; then
        echo "  [ERROR] $component_label staleness check failed (malformed output)"
        _verify_errors=$((_verify_errors + 1))
        return 0
    fi

    local saw_status=false
    local status label
    while IFS='|' read -r status label; do
        [[ -n "$status" ]] || continue
        saw_status=true
        case "$status" in
            stale)
                echo "  [STALE] $label"
                _verify_errors=$((_verify_errors + 1))
                ;;
            missing_source)
                echo "  [MISSING_SOURCE] $label"
                _verify_errors=$((_verify_errors + 1))
                ;;
            missing_installed)
                echo "  [MISSING_INSTALLED] $label"
                _verify_errors=$((_verify_errors + 1))
                ;;
        esac
    done <<< "$parsed_statuses"

    if [[ "$staleness_rc" -ne 0 && "$saw_status" != "true" ]]; then
        echo "  [ERROR] $component_label staleness check failed"
        _verify_errors=$((_verify_errors + 1))
    fi
}

for _scan_dir in "${_scan_dirs[@]}"; do
    [[ -d "$_scan_dir" ]] || continue
    echo "Scanning: $_scan_dir"

    # --- Manifest-based verification (Cursor copy installs) ---
    _manifest="$_scan_dir/.plugin-manifest.json"
    if [[ -f "$_manifest" ]]; then
        echo "  Manifest: $_manifest"
        if ! python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$_manifest" 2>/dev/null; then
            echo "  [ERROR] .plugin-manifest.json (invalid JSON)"
            _verify_errors=$((_verify_errors + 1))
        else
            _skipped_manifest_plugins="|"
            while IFS='|' read -r _m_plugin _m_source_dir _m_type _m_name _m_is_dir; do
                [[ -z "$_m_plugin" ]] && continue
                if ! $ALL_SOURCES && ! is_current_repo_source "$_m_source_dir"; then
                    if [[ "$_skipped_manifest_plugins" != *"|$_m_plugin|"* ]]; then
                        echo "  [SKIP] $_m_plugin (source outside this repo)"
                        _skipped_manifest_plugins="${_skipped_manifest_plugins}${_m_plugin}|"
                    fi
                    continue
                fi
                if [[ "$_m_is_dir" == "True" ]]; then
                    _m_target="$_scan_dir/$_m_type/$_m_name"
                    # Skill dirs live under a component-type subdirectory
                    # but the manifest stores just the basename
                    case "$_m_type" in
                        skill)  _m_target="$_scan_dir/skills/$_m_name" ;;
                        agent)  _m_target="$_scan_dir/agents/$_m_name" ;;
                        command) _m_target="$_scan_dir/commands/$_m_name" ;;
                        *)      _m_target="$_scan_dir/$_m_type/$_m_name" ;;
                    esac
                    if [[ -d "$_m_target" ]]; then
                        echo "  [OK] $_m_type/$_m_name (copy, plugin: $_m_plugin)"
                        _verify_ok=$((_verify_ok + 1))
                        check_component_staleness "$_m_type/$_m_name" "$_m_target"
                    else
                        echo "  [MISSING] $_m_type/$_m_name (expected by plugin: $_m_plugin)"
                        _verify_errors=$((_verify_errors + 1))
                    fi
                else
                    case "$_m_type" in
                        skill)       _m_target="$_scan_dir/skills/$_m_name" ;;
                        agent)       _m_target="$_scan_dir/agents/$_m_name" ;;
                        command)     _m_target="$_scan_dir/commands/$_m_name" ;;
                        "hook script") _m_target="$_scan_dir/hooks/$_m_name" ;;
                        "hook config") _m_target="$_scan_dir/hooks/$_m_name" ;;
                        *)           _m_target="$_scan_dir/$_m_name" ;;
                    esac
                    if [[ -f "$_m_target" ]]; then
                        echo "  [OK] $_m_type/$_m_name (copy, plugin: $_m_plugin)"
                        _verify_ok=$((_verify_ok + 1))
                        check_component_staleness "$_m_type/$_m_name" "$_m_target"
                    else
                        echo "  [MISSING] $_m_type/$_m_name (expected by plugin: $_m_plugin)"
                        _verify_errors=$((_verify_errors + 1))
                    fi
                fi
            done < <(python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
for pname, pdata in data.get('plugins', {}).items():
    source_dir = pdata.get('source_dir', '')
    for c in pdata.get('components', []):
        print(f\"{pname}|{source_dir}|{c['type']}|{c['name']}|{c.get('is_dir', False)}\")
" "$_manifest")
        fi
    fi

    # --- Symlink-based verification (Droid, Copilot, legacy Cursor) ---
    _components="skills $AGENT_DIR_NAME hooks"
    if [[ "$SUPPORTS_COMMANDS" == "true" ]]; then
        _components="$_components commands"
    fi
    for _component in $_components; do
        _comp_dir="$_scan_dir/$_component"
        [[ -d "$_comp_dir" ]] || continue

        for _entry in "$_comp_dir"/*; do
            [[ -e "$_entry" ]] || [[ -L "$_entry" ]] || continue

            if [[ -L "$_entry" ]]; then
                _link_target="$(readlink "$_entry" 2>/dev/null || true)"
                if [[ ! -e "$_entry" ]]; then
                    echo "  [BROKEN] $_component/$(basename "$_entry") -> $_link_target"
                    _verify_errors=$((_verify_errors + 1))
                else
                    _resolved="$(resolve_link "$_entry")"
                    if ! $ALL_SOURCES && ! is_current_repo_source "$_resolved"; then
                        echo "  [SKIP] $_component/$(basename "$_entry") (source outside this repo)"
                    elif [[ "$_resolved" == *"/plugins/"* ]]; then
                        echo "  [OK] $_component/$(basename "$_entry")"
                        _verify_ok=$((_verify_ok + 1))
                    else
                        echo "  [WARN] $_component/$(basename "$_entry") -> $_resolved (not from plugins/)"
                        _verify_warn=$((_verify_warn + 1))
                    fi
                fi
            fi
        done
    done

    # Check hook configs
    for _hc in "$_scan_dir/hooks.json" "$_scan_dir/hooks/hooks.json" "$_scan_dir/settings.json"; do
        [[ -f "$_hc" ]] || continue
        if python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$_hc" 2>/dev/null; then
            echo "  [OK] $(basename "$_hc") (valid JSON)"
            _verify_ok=$((_verify_ok + 1))
        else
            echo "  [ERROR] $(basename "$_hc") (invalid JSON)"
            _verify_errors=$((_verify_errors + 1))
        fi
    done
done

echo ""
echo "Verify Summary: $_verify_ok OK, $_verify_warn warnings, $_verify_errors errors"
if [[ $_verify_errors -gt 0 ]]; then
    echo "Run plugins-install.sh <plugin> --reinstall to fix broken installs."
    exit 1
fi
