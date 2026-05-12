#!/usr/bin/env bash
# ============================================================================
# plugins-status.sh — Show installed and available plugins across all
# harness layers (Droid, Cursor, Copilot) without burning agent tokens.
#
# Usage:
#   ./plugins-status.sh              # full report
#   ./plugins-status.sh --installed  # installed only
#   ./plugins-status.sh --available  # available (not installed) only
#   ./plugins-status.sh --json       # machine-readable JSON output
#   ./plugins-status.sh --verbose    # include component types per plugin
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"
readonly PLUGINS_DIR="$SCRIPT_DIR/plugins"
readonly FACTORY_HOME="${FACTORY_HOME:-$HOME/.factory}"
readonly CURSOR_HOME="${CURSOR_HOME:-$HOME/.cursor}"

require_python3

SHOW_INSTALLED=true
SHOW_AVAILABLE=true
JSON_OUTPUT=false
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --installed) SHOW_INSTALLED=true; SHOW_AVAILABLE=false; shift ;;
        --available) SHOW_INSTALLED=false; SHOW_AVAILABLE=true; shift ;;
        --json)      JSON_OUTPUT=true; shift ;;
        --verbose)   VERBOSE=true; shift ;;
        -h|--help)
            cat <<EOF
Usage: $(basename "$0") [--installed] [--available] [--json] [--verbose]

Show installed and available plugins for Droid, Cursor, and Copilot.

Options:
  --installed   Show only installed plugins
  --available   Show only plugins not installed anywhere
  --json        Output as JSON (for programmatic use)
  --verbose     Include component types (skills, commands, droids, hooks) per plugin
  -h, --help    Show this help
EOF
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
done

_args=()
_args+=(--plugins-dir "$PLUGINS_DIR")
_args+=(--factory-home "$FACTORY_HOME")
_args+=(--cursor-home "$CURSOR_HOME")
_args+=(--repo-root "$SCRIPT_DIR")
$SHOW_INSTALLED && _args+=(--show-installed)
$SHOW_AVAILABLE && _args+=(--show-available)
$JSON_OUTPUT && _args+=(--json)
$VERBOSE && _args+=(--verbose)

python3 "$SCRIPT_DIR/lib/plugins_status.py" "${_args[@]}"
