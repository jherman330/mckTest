#!/usr/bin/env bash
# ============================================================================
# lib/common.sh — Shared shell functions for pdlc-agent-plugins scripts.
# Source this file from any top-level script:
#   source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib/common.sh"
# ============================================================================

# Portable readlink — resolves symlinks to absolute path on macOS and Linux.
#
# Fast path: if $path is a symlink whose target is already absolute, return
# the target directly via `readlink`. This is the case for every install
# created by plugins-install.sh (symlinks are always created with absolute
# source paths), and avoids the ~1s python3 cold-start cost on macOS that
# dominates wall time when iterating over dozens of installed components.
#
# Slow path: for non-symlinks, relative-target symlinks, or symlink chains,
# fall back to python3's os.path.realpath (cached in a temp file). Uses a
# flat file instead of declare -A for bash 3.2 compatibility.
_RESOLVE_CACHE_FILE=""
resolve_link() {
    local path="$1"

    if [[ -L "$path" ]]; then
        local target
        target="$(readlink -- "$path")"
        if [[ "$target" == /* && ! -L "$target" ]]; then
            # Strip trailing slash so equality/prefix comparisons match
            # the canonical form returned by the python3 realpath path.
            [[ "$target" != "/" && "$target" == */ ]] && target="${target%/}"
            echo "$target"
            return
        fi
    fi

    if [[ -n "$_RESOLVE_CACHE_FILE" && -f "$_RESOLVE_CACHE_FILE" ]]; then
        local cached
        cached="$(grep -F "|${path}|" "$_RESOLVE_CACHE_FILE" 2>/dev/null | head -1)"
        if [[ -n "$cached" ]]; then
            echo "${cached##*|}"
            return
        fi
    fi
    local resolved
    resolved="$(python3 -c "import os,sys; print(os.path.realpath(sys.argv[1]))" "$path")"
    if [[ -z "$_RESOLVE_CACHE_FILE" ]]; then
        _RESOLVE_CACHE_FILE="$(mktemp "${TMPDIR:-/tmp}/resolve_cache.XXXXXX")"
    fi
    printf '%s\n' "|${path}|${resolved}" >> "$_RESOLVE_CACHE_FILE"
    echo "$resolved"
}

# Verify python3 is available; exit with error if not.
require_python3() {
    if ! command -v python3 &>/dev/null; then
        echo "Error: python3 is required but not found on PATH." >&2
        exit 1
    fi
}

# Detect OS platform, WSL status, and Windows Bash (MINGW/MSYS/CYGWIN).
# Sets globals: _COMMON_OS, _COMMON_IS_WSL, _COMMON_IS_WINDOWS_BASH
detect_os() {
    _COMMON_OS="${PDLC_INSTALL_OS_OVERRIDE:-$(uname -s)}"
    _COMMON_IS_WSL=false
    _COMMON_IS_WINDOWS_BASH=false
    if [[ "$_COMMON_OS" == "Linux" ]] && grep -qi microsoft /proc/version 2>/dev/null; then
        _COMMON_IS_WSL=true
    fi
    case "$_COMMON_OS" in
        MINGW*|MSYS*|CYGWIN*) _COMMON_IS_WINDOWS_BASH=true ;;
    esac
}

# Validate OS is supported; prompt interactively on unknown platforms.
# Calls detect_os() first if _COMMON_OS is not already set.
require_supported_os() {
    [[ -z "${_COMMON_OS:-}" ]] && detect_os
    case "$_COMMON_OS" in
        Darwin|Linux|MINGW*|MSYS*|CYGWIN*) return 0 ;;
        *)
            echo "Warning: This script is tested on macOS and Linux only (detected: $_COMMON_OS)." >&2
            if [[ -t 0 ]]; then
                echo -n "Continue anyway? [y/N] " >&2
                read -r reply
                case "$reply" in
                    [Yy]*) return 0 ;;
                    *)     echo "Aborted." >&2; exit 1 ;;
                esac
            else
                echo "Non-interactive environment detected. Aborting." >&2
                exit 1
            fi
            ;;
    esac
}

# Validate a plugin name: must start with alphanumeric, followed by
# alphanumeric, dots, dashes, or underscores.
validate_plugin_name() {
    local name="$1"
    if [[ ! "$name" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]]; then
        echo "Error: invalid plugin name '$name'. Must start with alphanumeric, followed by alphanumeric, dots, dashes, or underscores." >&2
        return 1
    fi
    return 0
}

# Guard: ensure at most one harness selector is set.
require_single_harness() {
    local selected=0
    local mode
    for mode in "$@"; do
        if $mode; then
            selected=$((selected + 1))
        fi
    done
    if [[ $selected -gt 1 ]]; then
        echo "Error: select only one harness flag (--cursor, --copilot, or --claude)." >&2
        exit 1
    fi
}

# --- .git/info/exclude management ---

# Add an entry to .git/info/exclude (idempotent).
# Usage: git_exclude_add <entry> [exclude_file]
git_exclude_add() {
    local entry="$1"
    local exclude_file="${2:-${_GIT_EXCLUDE_FILE:-}}"
    if [[ -z "$exclude_file" ]]; then
        echo "Warning: git_exclude_add called without exclude_file argument and \$_GIT_EXCLUDE_FILE is unset." >&2
        return
    fi
    if [[ -f "$exclude_file" ]] && grep -qxF "$entry" "$exclude_file" 2>/dev/null; then
        return
    fi
    echo "$entry" >> "$exclude_file"
}

# Remove an entry from .git/info/exclude (atomic).
# Usage: git_exclude_remove <entry> [exclude_file]
git_exclude_remove() {
    local entry="$1"
    local exclude_file="${2:-${_GIT_EXCLUDE_FILE:-}}"
    if [[ -z "$exclude_file" ]]; then
        echo "Warning: git_exclude_remove called without exclude_file argument and \$_GIT_EXCLUDE_FILE is unset." >&2
        return
    fi
    [[ ! -f "$exclude_file" ]] && return
    if grep -qxF "$entry" "$exclude_file" 2>/dev/null; then
        local tmp
        tmp="$(mktemp "${exclude_file}.XXXXXX")"
        grep -vxF "$entry" "$exclude_file" > "$tmp" || true
        mv "$tmp" "$exclude_file"
    fi
}

# Resolve harness-specific configuration variables.
# Usage: resolve_harness_config <harness_name> [project_dir]
#   harness_name — factory|cursor|copilot|claude
#   project_dir  — absolute path for project-level installs (optional)
#
# Sets the following shell variables:
#   CONFIG_DIR_NAME     — relative config directory (e.g. .factory, .cursor, .github/copilot, .claude)
#   AGENT_DIR_NAME      — agent subdirectory name (droids or agents)
#   HARNESS_NAME        — canonical harness identifier (factory, cursor, copilot, claude)
#   HOOKS_HARNESS       — harness subdirectory name for per-harness hooks
#   HOOKS_CONFIG_NAME   — target hooks config filename (settings.json, hooks.json, or "")
#   SUPPORTS_RULES      — true/false
#   SUPPORTS_SETTINGS   — true/false
#   SUPPORTS_COMMANDS   — true/false
#   USE_COPY            — true for Cursor default (file-copy), false otherwise
#   INSTALL_HOOKS_JSON  — true if hooks config is merged into a JSON file
#
# When project_dir is supplied, also sets:
#   CONFIG_DIR          — absolute path to the config directory
#   HOOKS_TARGET_DIR    — absolute path to the hooks target directory
# shellcheck disable=SC2034  # variables are consumed by callers
resolve_harness_config() {
    local harness_name="$1"
    local project_dir="${2:-}"

    case "$harness_name" in
        factory)
            CONFIG_DIR_NAME=".factory"
            AGENT_DIR_NAME="droids"
            HARNESS_NAME="factory"
            HOOKS_HARNESS="factory"
            HOOKS_CONFIG_NAME="settings.json"
            SUPPORTS_RULES=true
            SUPPORTS_SETTINGS=true
            SUPPORTS_COMMANDS=true
            USE_COPY=false
            INSTALL_HOOKS_JSON=true
            ;;
        cursor)
            CONFIG_DIR_NAME=".cursor"
            AGENT_DIR_NAME="agents"
            HARNESS_NAME="cursor"
            HOOKS_HARNESS="cursor"
            HOOKS_CONFIG_NAME="hooks.json"
            SUPPORTS_RULES=true
            SUPPORTS_SETTINGS=false
            SUPPORTS_COMMANDS=true
            USE_COPY=true
            INSTALL_HOOKS_JSON=true
            ;;
        copilot)
            CONFIG_DIR_NAME=".github/copilot"
            AGENT_DIR_NAME="agents"
            HARNESS_NAME="copilot"
            HOOKS_HARNESS="copilot"
            HOOKS_CONFIG_NAME=""
            SUPPORTS_RULES=true
            SUPPORTS_SETTINGS=false
            SUPPORTS_COMMANDS=false
            USE_COPY=false
            INSTALL_HOOKS_JSON=false
            ;;
        claude)
            CONFIG_DIR_NAME=".claude"
            AGENT_DIR_NAME="agents"
            HARNESS_NAME="claude"
            HOOKS_HARNESS="claude"
            HOOKS_CONFIG_NAME="settings.json"
            SUPPORTS_RULES=true
            SUPPORTS_SETTINGS=true
            SUPPORTS_COMMANDS=true
            USE_COPY=false
            INSTALL_HOOKS_JSON=true
            ;;
        *)
            echo "Error: Unknown harness '$harness_name'. Expected factory, cursor, copilot, or claude." >&2
            return 1
            ;;
    esac

    if [[ -n "$project_dir" ]]; then
        CONFIG_DIR="$project_dir/$CONFIG_DIR_NAME"
        if [[ "$harness_name" == "copilot" ]]; then
            HOOKS_TARGET_DIR="$project_dir/.github/hooks"
        else
            HOOKS_TARGET_DIR="$CONFIG_DIR"
        fi
    fi
}

# Check for upstream updates on origin/main.
# Prints a notice if behind and returns 1; returns 0 if up-to-date.
# Silently returns 0 on network errors or missing remote.
# Usage: check_for_repo_updates <repo_root>
check_for_repo_updates() {
    local repo_root="$1"

    git -C "$repo_root" rev-parse --git-dir &>/dev/null || return 0
    git -C "$repo_root" remote get-url origin &>/dev/null || return 0
    git -C "$repo_root" fetch origin main --quiet 2>/dev/null || return 0

    local local_sha remote_sha behind
    local_sha="$(git -C "$repo_root" rev-parse HEAD 2>/dev/null)"
    remote_sha="$(git -C "$repo_root" rev-parse origin/main 2>/dev/null)"

    [[ "$local_sha" == "$remote_sha" ]] && return 0

    behind="$(git -C "$repo_root" rev-list HEAD..origin/main --count 2>/dev/null)"
    [[ "$behind" -eq 0 ]] && return 0

    echo ""
    echo "*** pdlc-agent-plugins is $behind commit(s) behind origin/main. ***"
    echo "    Run ./plugins-update-check.sh to review and pull updates."
    echo ""
    return 1
}
