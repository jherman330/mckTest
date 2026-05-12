#!/usr/bin/env bash
# ============================================================================
# pdlc-hook-mode.sh — Query and set the PDLC hook enforcement mode.
#
# Usage:
#   pdlc-hook-mode.sh [get]                     Show effective mode
#   pdlc-hook-mode.sh set <mode>                Set user-level mode
#   pdlc-hook-mode.sh reset                     Remove user-level override
#   pdlc-hook-mode.sh set <mode> --project DIR  Set project-level mode
#   pdlc-hook-mode.sh reset --project DIR       Remove project-level override
#
# Modes: strict, advisory (default), permissive
# ============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "$SCRIPT_DIR/lib/common.sh"

VALID_MODES=("strict" "advisory" "permissive")

usage() {
    cat <<EOF
Usage: $(basename "$0") [get|set|reset] [MODE] [--project DIR]

Commands:
  get                Show the current effective hook mode (default if omitted)
  set <mode>         Set the hook mode (strict|advisory|permissive)
  reset              Remove the hook mode override, reverting to default

Options:
  --project DIR      Operate on project-level config (<DIR>/.pdlc/config.json)
                     instead of user-level (~/.pdlc/config.json)
  --help             Show this help message

Environment:
  PDLC_HOOK_MODE     Overrides all config files when set

Examples:
  $(basename "$0")                               # show effective mode
  $(basename "$0") set advisory                  # set user-level to advisory
  $(basename "$0") set permissive --project .    # set project-level to permissive
  $(basename "$0") reset                         # clear user-level override
  $(basename "$0") reset --project .             # clear project-level override
EOF
}

is_valid_mode() {
    local mode="$1"
    for m in "${VALID_MODES[@]}"; do
        [[ "$m" == "$mode" ]] && return 0
    done
    return 1
}

# Parse arguments
COMMAND="get"
MODE=""
PROJECT_MODE=false
PROJECT_DIR=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        get|set|reset)
            COMMAND="$1"
            if [[ "$COMMAND" == "set" ]]; then
                if [[ ${2:-} && ! "$2" =~ ^-- ]]; then
                    MODE="$2"
                    shift
                else
                    echo "Error: 'set' requires a mode argument (strict|advisory|permissive)." >&2
                    exit 1
                fi
            fi
            ;;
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
        --help|-h)
            usage
            exit 0
            ;;
        *)
            echo "Error: Unknown argument '$1'. See --help." >&2
            exit 1
            ;;
    esac
    shift
done

# Resolve project directory
if $PROJECT_MODE; then
    if [[ "$PROJECT_DIR" == "." ]]; then
        PROJECT_DIR="$(pwd)"
    elif [[ "$PROJECT_DIR" != /* ]]; then
        PROJECT_DIR="$(cd "$PROJECT_DIR" 2>/dev/null && pwd)" || {
            echo "Error: Cannot resolve project directory '$PROJECT_DIR'." >&2
            exit 1
        }
    fi
fi

# Determine config file path
if $PROJECT_MODE; then
    CONFIG_FILE="$PROJECT_DIR/.pdlc/config.json"
else
    CONFIG_FILE="$HOME/.pdlc/config.json"
fi

# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

cmd_get() {
    # 1. Check env var
    local env_mode="${PDLC_HOOK_MODE:-}"
    if [[ -n "$env_mode" ]]; then
        env_mode="$(echo "$env_mode" | tr '[:upper:]' '[:lower:]' | xargs)"
        if is_valid_mode "$env_mode"; then
            echo "$env_mode (from PDLC_HOOK_MODE)"
            return
        fi
    fi

    # 2. Check project-level config (if --project given or we check cwd)
    if $PROJECT_MODE; then
        local proj_config="$PROJECT_DIR/.pdlc/config.json"
        if [[ -f "$proj_config" ]]; then
            local proj_mode
            proj_mode="$(python3 -c "
import json, sys
try:
    with open(sys.argv[1]) as f:
        m = json.load(f).get('hook_mode', '')
    if m in ('strict', 'advisory', 'permissive'):
        print(m)
except Exception:
    pass
" "$proj_config" 2>/dev/null)"
            if [[ -n "$proj_mode" ]]; then
                echo "$proj_mode (from $proj_config)"
                return
            fi
        fi
    fi

    # 3. Check user-level config
    local user_config="$HOME/.pdlc/config.json"
    if [[ -f "$user_config" ]]; then
        local user_mode
        user_mode="$(python3 -c "
import json, sys
try:
    with open(sys.argv[1]) as f:
        m = json.load(f).get('hook_mode', '')
    if m in ('strict', 'advisory', 'permissive'):
        print(m)
except Exception:
    pass
" "$user_config" 2>/dev/null)"
        if [[ -n "$user_mode" ]]; then
            echo "$user_mode (from $user_config)"
            return
        fi
    fi

    echo "advisory (default)"
}

cmd_set() {
    local mode="$1"
    if ! is_valid_mode "$mode"; then
        echo "Error: Invalid mode '$mode'. Must be one of: strict, advisory, permissive." >&2
        exit 1
    fi

    local config_dir
    config_dir="$(dirname "$CONFIG_FILE")"
    mkdir -p "$config_dir"

    # Read existing config or start fresh
    local existing="{}"
    if [[ -f "$CONFIG_FILE" ]]; then
        existing="$(python3 -c "
import json, sys
try:
    with open(sys.argv[1]) as f:
        d = json.load(f)
    if isinstance(d, dict):
        print(json.dumps(d))
    else:
        print('{}')
except Exception:
    print('{}')
" "$CONFIG_FILE" 2>/dev/null)"
    fi

    # Set the mode
    python3 -c "
import json, sys
d = json.loads(sys.argv[1])
d['hook_mode'] = sys.argv[2]
with open(sys.argv[3], 'w') as f:
    json.dump(d, f, indent=2)
    f.write('\n')
" "$existing" "$mode" "$CONFIG_FILE"

    echo "Set hook mode to '$mode' in $CONFIG_FILE"
}

cmd_reset() {
    if [[ ! -f "$CONFIG_FILE" ]]; then
        echo "No config file found at $CONFIG_FILE — already at default (advisory)."
        return
    fi

    python3 -c "
import json, sys
try:
    with open(sys.argv[1]) as f:
        d = json.load(f)
    if not isinstance(d, dict):
        sys.exit(0)
    d.pop('hook_mode', None)
    if d:
        with open(sys.argv[1], 'w') as f:
            json.dump(d, f, indent=2)
            f.write('\n')
    else:
        import os
        os.remove(sys.argv[1])
except Exception:
    pass
" "$CONFIG_FILE"

    if [[ -f "$CONFIG_FILE" ]]; then
        echo "Removed hook_mode from $CONFIG_FILE"
    else
        echo "Removed $CONFIG_FILE (was empty after reset)"
    fi
}

# Dispatch
case "$COMMAND" in
    get)   cmd_get ;;
    set)   cmd_set "$MODE" ;;
    reset) cmd_reset ;;
esac
