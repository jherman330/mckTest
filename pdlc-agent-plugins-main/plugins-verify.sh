#!/usr/bin/env bash
# ============================================================================
# plugins-verify.sh — Health-check all plugin installs (symlinks + copies)
# and hook configs.
#
# Usage:
#   ./plugins-verify.sh                     # verify default (Droid user-level)
#   ./plugins-verify.sh --cursor            # verify Cursor user-level
#   ./plugins-verify.sh --copilot --project .  # verify Copilot project-level
#   ./plugins-verify.sh --claude            # verify Claude Code user-level
#   ./plugins-verify.sh --project /path      # verify Droid project-level
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"
PLUGINS_REAL="$(cd "$SCRIPT_DIR/plugins" && pwd)"
readonly PLUGINS_REAL

readonly FACTORY_HOME="${FACTORY_HOME:-$HOME/.factory}"
readonly CURSOR_HOME="${CURSOR_HOME:-$HOME/.cursor}"
readonly CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"

require_python3

CURSOR_MODE=false
COPILOT_MODE=false
CLAUDE_MODE=false
PROJECT_MODE=false
ALL_SOURCES=false
PROJECT_DIR=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --cursor)  CURSOR_MODE=true ;;
        --copilot) COPILOT_MODE=true ;;
        --claude)  CLAUDE_MODE=true ;;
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
            echo "Usage: $(basename "$0") [--cursor|--copilot|--claude] [--project DIR] [--all-sources|--global]"
            echo ""
            echo "Verify that all plugin installs are valid and hook configs parse as JSON."
            echo "Cursor installs use file copies tracked by .plugin-manifest.json."
            echo "Droid, Claude, and Copilot installs use symlinks."
            echo ""
            echo "  --cursor       Check Cursor config (~/.cursor/ or project .cursor/)"
            echo "  --copilot      Check Copilot config (.github/copilot/ + .github/hooks/)"
            echo "  --claude       Check Claude Code config (~/.claude/ or project .claude/)"
            echo "  --project DIR  Check project-level install at DIR"
            echo "  --all-sources  Validate all Cursor manifest/symlink sources, not only this repo"
            echo "  --global       Alias for --all-sources"
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
    shift
done

require_single_harness "$CURSOR_MODE" "$COPILOT_MODE" "$CLAUDE_MODE"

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
elif $CLAUDE_MODE; then
    if $PROJECT_MODE; then
        resolve_harness_config claude "$PROJECT_DIR"
        _scan_dirs+=("$CONFIG_DIR")
    else
        resolve_harness_config claude
        _scan_dirs+=("$CLAUDE_HOME")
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

_realpath() {
    python3 -c "import os,sys; print(os.path.realpath(sys.argv[1]))" "$1"
}

_is_current_repo_source() {
    local _source="${1:-}"
    [[ -n "$_source" ]] || return 1
    local _resolved
    _resolved="$(_realpath "$_source")"
    [[ "$_resolved" == "$PLUGINS_REAL"/* ]]
}

_is_any_plugin_source() {
    local _source="${1:-}"
    [[ -n "$_source" ]] || return 1
    local _resolved
    _resolved="$(_realpath "$_source")"
    [[ "$_resolved" == *"/plugins/"* ]]
}

_resolve_link_target_from_entry() {
    local _entry="$1" _link_target="$2"
    if [[ "$_link_target" = /* ]]; then
        _realpath "$_link_target"
    else
        _realpath "$(dirname "$_entry")/$_link_target"
    fi
}

_manifest_component_target() {
    local _scan_dir="$1" _type="$2" _name="$3"
    case "$_type" in
        skill)         echo "$_scan_dir/skills/$_name" ;;
        agent)         echo "$_scan_dir/agents/$_name" ;;
        command)       echo "$_scan_dir/commands/$_name" ;;
        rule)          echo "$_scan_dir/rules/$_name" ;;
        reference)     echo "$_scan_dir/skills/_references/$_name" ;;
        "hook script") echo "$_scan_dir/hooks/$_name" ;;
        "hook config") echo "$_scan_dir/hooks/$_name" ;;
        *)             echo "$_scan_dir/$_name" ;;
    esac
}

_report_staleness_for_manifest_plugin() {
    local _manifest="$1" _scan_dir="$2" _plugin="$3"
    local _staleness_output _staleness_status _parsed_output

    set +e
    _staleness_output="$(python3 "$SCRIPT_DIR/lib/plugin_manifest.py" check-staleness \
        "$_manifest" "$_plugin" "$_scan_dir" 2>/dev/null)"
    _staleness_status=$?
    set -e

    if [[ $_staleness_status -gt 1 ]]; then
        echo "  [WARN] $_plugin staleness check failed"
        _verify_warn=$((_verify_warn + 1))
        return 1
    fi

    if ! _parsed_output="$(python3 -c '
import json
import sys

issues = json.loads(sys.argv[1])
if not isinstance(issues, list):
    raise SystemExit(2)
for issue in issues:
    if not isinstance(issue, dict):
        raise SystemExit(2)
    print("|".join([
        str(issue.get("status", "")),
        str(issue.get("type", "")),
        str(issue.get("name", "")),
        str(issue.get("plugin", "")),
    ]))
' "$_staleness_output" 2>/dev/null)"; then
        echo "  [WARN] $_plugin staleness check failed"
        _verify_warn=$((_verify_warn + 1))
        return 1
    fi

    while IFS='|' read -r _st_status _st_type _st_name _st_plugin; do
        [[ -n "$_st_status" ]] || continue
        case "$_st_status" in
            stale)
                echo "  [STALE] $_st_type/$_st_name (copy differs from source, plugin: $_st_plugin)"
                _verify_warn=$((_verify_warn + 1))
                ;;
            missing_source)
                echo "  [MISSING_SOURCE] $_st_type/$_st_name (source missing for plugin: $_st_plugin)"
                _verify_errors=$((_verify_errors + 1))
                ;;
            missing_installed)
                echo "  [MISSING] $_st_type/$_st_name (expected by plugin: $_st_plugin)"
                _verify_errors=$((_verify_errors + 1))
                ;;
            *)
                echo "  [WARN] $_plugin staleness check failed"
                _verify_warn=$((_verify_warn + 1))
                return 1
                ;;
        esac
    done <<< "$_parsed_output"
    return 0
}

for _scan_dir in "${_scan_dirs[@]}"; do
    [[ -d "$_scan_dir" ]] || continue
    echo "Scanning: $_scan_dir"

    # --- Manifest-based verification (Cursor copy installs) ---
    _manifest="$_scan_dir/.plugin-manifest.json"
    if [[ -f "$_manifest" ]]; then
        echo "  Manifest: $_manifest"
        if ! python3 -c "import json,sys; data=json.load(open(sys.argv[1])); assert isinstance(data, dict); plugins=data.get('plugins', {}); assert isinstance(plugins, dict); assert all(isinstance(pdata, dict) and isinstance(pdata.get('components', []), list) and all(isinstance(c, dict) and isinstance(c.get('type'), str) and isinstance(c.get('name'), str) for c in pdata.get('components', [])) for pdata in plugins.values())" "$_manifest" 2>/dev/null; then
            echo "  [ERROR] .plugin-manifest.json (invalid JSON or schema)"
            _verify_errors=$((_verify_errors + 1))
        else
            while IFS='|' read -r _m_plugin _m_source_dir; do
                [[ -z "$_m_plugin" ]] && continue
                if ! $ALL_SOURCES && ! _is_current_repo_source "$_m_source_dir"; then
                    echo "  [SKIP] $_m_plugin (source outside this repo)"
                    continue
                fi

                _staleness_ok=true
                if ! _report_staleness_for_manifest_plugin "$_manifest" "$_scan_dir" "$_m_plugin"; then
                    _staleness_ok=false
                fi

                while IFS='|' read -r _m_type _m_name _m_is_dir; do
                    [[ -z "$_m_type" ]] && continue
                    _m_target="$(_manifest_component_target "$_scan_dir" "$_m_type" "$_m_name")"
                    if [[ "$_m_is_dir" == "True" ]]; then
                        if [[ -d "$_m_target" ]]; then
                            echo "  [OK] $_m_type/$_m_name (copy, plugin: $_m_plugin)"
                            _verify_ok=$((_verify_ok + 1))
                        elif ! $_staleness_ok; then
                            echo "  [MISSING] $_m_type/$_m_name (expected by plugin: $_m_plugin)"
                            _verify_errors=$((_verify_errors + 1))
                        fi
                    else
                        if [[ -f "$_m_target" ]]; then
                            echo "  [OK] $_m_type/$_m_name (copy, plugin: $_m_plugin)"
                            _verify_ok=$((_verify_ok + 1))
                        elif ! $_staleness_ok; then
                            echo "  [MISSING] $_m_type/$_m_name (expected by plugin: $_m_plugin)"
                            _verify_errors=$((_verify_errors + 1))
                        fi
                    fi
                done < <(python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
pdata = data.get('plugins', {}).get(sys.argv[2], {})
for c in pdata.get('components', []):
    print(f\"{c['type']}|{c['name']}|{c.get('is_dir', False)}\")
" "$_manifest" "$_m_plugin")
            done < <(python3 -c "
import json, sys
data = json.load(open(sys.argv[1]))
for pname, pdata in data.get('plugins', {}).items():
    print(f\"{pname}|{pdata.get('source_dir', '')}\")
" "$_manifest")
        fi
    fi

    # --- Symlink-based verification (Droid, Copilot, legacy Cursor) ---
    _components="skills $AGENT_DIR_NAME hooks"
    if [[ "$SUPPORTS_RULES" == "true" ]]; then
        _components="$_components rules"
    fi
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
                    _resolved_target="$(_resolve_link_target_from_entry "$_entry" "$_link_target")"
                    if ! $ALL_SOURCES && ! _is_current_repo_source "$_resolved_target"; then
                        echo "  [SKIP] $_component/$(basename "$_entry") (source outside this repo)"
                    else
                        echo "  [BROKEN] $_component/$(basename "$_entry") -> $_link_target"
                        _verify_errors=$((_verify_errors + 1))
                    fi
                else
                    _resolved="$(resolve_link "$_entry")"
                    if [[ "$_resolved" == "$PLUGINS_REAL"/* ]]; then
                        echo "  [OK] $_component/$(basename "$_entry")"
                        _verify_ok=$((_verify_ok + 1))
                    elif ! $ALL_SOURCES; then
                        echo "  [SKIP] $_component/$(basename "$_entry") (source outside this repo)"
                    elif _is_any_plugin_source "$_resolved"; then
                        echo "  [OK] $_component/$(basename "$_entry")"
                        _verify_ok=$((_verify_ok + 1))
                    else
                        echo "  [WARN] $_component/$(basename "$_entry") -> $_resolved (not from this repo's plugins/)"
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
            if ! python3 - "$_hc" "$SCRIPT_DIR/plugins" <<'PY' 2>/dev/null; then
import json
import pathlib
import sys

config = pathlib.Path(sys.argv[1])
plugins_dir = pathlib.Path(sys.argv[2])
data = json.load(config.open())
plugins = set()

def visit(value):
    if isinstance(value, dict):
        plugin = value.get("__plugin")
        if isinstance(plugin, str):
            plugins.add(plugin)
        for child in value.values():
            visit(child)
    elif isinstance(value, list):
        for child in value:
            visit(child)

visit(data)
missing = [p for p in sorted(plugins) if not (plugins_dir / p).exists() and not (plugins_dir / "3rd-party" / p).exists()]
if missing:
    print("\n".join(missing))
    sys.exit(1)
PY
                echo "  [WARN] $(basename "$_hc") references plugin tags not present in this repo"
                _verify_warn=$((_verify_warn + 1))
            fi
        else
            echo "  [ERROR] $(basename "$_hc") (invalid JSON)"
            _verify_errors=$((_verify_errors + 1))
        fi
    done
done

echo ""
if _context_manifest_output="$(PYTHONPATH="$SCRIPT_DIR/lib" python3 - "$SCRIPT_DIR/plugins" <<'PY'
from pathlib import Path
import sys

import context_manifest

result = context_manifest.validate_context_manifests(Path(sys.argv[1]))
print(context_manifest.format_context_manifest_report(result))
print(f"__CONTEXT_MANIFEST_WARNINGS__={result.issue_count}")
PY
)"; then
    _context_manifest_warnings="${_context_manifest_output##*$'\n'__CONTEXT_MANIFEST_WARNINGS__=}"
    _context_manifest_output="${_context_manifest_output%$'\n'__CONTEXT_MANIFEST_WARNINGS__=*}"
    echo "$_context_manifest_output"
    _verify_warn=$((_verify_warn + _context_manifest_warnings))
else
    echo "Context Manifest Report:"
    echo "  [WARN] context manifest validation failed"
    _verify_warn=$((_verify_warn + 1))
fi

_project_context_root="$SCRIPT_DIR"
if $PROJECT_MODE; then
    _project_context_root="$PROJECT_DIR"
fi

echo ""
if _project_context_output="$(PYTHONPATH="$SCRIPT_DIR/lib" python3 - "$_project_context_root" <<'PY'
from pathlib import Path
import sys

import project_context

result = project_context.validate_project_context(Path(sys.argv[1]))
print(project_context.format_project_context_report(result))
print(f"__PROJECT_CONTEXT_WARNINGS__={result.issue_count}")
PY
)"; then
    _project_context_warnings="${_project_context_output##*$'\n'__PROJECT_CONTEXT_WARNINGS__=}"
    _project_context_output="${_project_context_output%$'\n'__PROJECT_CONTEXT_WARNINGS__=*}"
    echo "$_project_context_output"
    _verify_warn=$((_verify_warn + _project_context_warnings))
else
    echo "Project Context Report:"
    echo "  [WARN] project context validation failed"
    _verify_warn=$((_verify_warn + 1))
fi

echo ""
if _prompt_budget_output="$(PYTHONPATH="$SCRIPT_DIR/lib" python3 - "$SCRIPT_DIR/plugins" <<'PY'
from pathlib import Path
import sys

import prompt_budget

report = prompt_budget.scan_prompt_budgets(Path(sys.argv[1]))
print(prompt_budget.format_prompt_budget_report(report))
print(f"__PROMPT_BUDGET_WARNINGS__={report.warning_count}")
PY
)"; then
    _prompt_budget_warnings="${_prompt_budget_output##*$'\n'__PROMPT_BUDGET_WARNINGS__=}"
    _prompt_budget_output="${_prompt_budget_output%$'\n'__PROMPT_BUDGET_WARNINGS__=*}"
    echo "$_prompt_budget_output"
    _verify_warn=$((_verify_warn + _prompt_budget_warnings))
else
    echo "Prompt Budget Report:"
    echo "  [WARN] prompt budget scan failed"
    _verify_warn=$((_verify_warn + 1))
fi

echo ""
echo "Verify Summary: $_verify_ok OK, $_verify_warn warnings, $_verify_errors errors"
if [[ $_verify_errors -gt 0 ]]; then
    echo "Run plugins-install.sh <plugin> --reinstall to fix broken installs."
    exit 1
fi
