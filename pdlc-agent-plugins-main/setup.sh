#!/usr/bin/env bash
# ============================================================================
# setup.sh — Check dependencies and prepare the pdlc-agent-plugins repo.
# Supports macOS and WSL.
#
# Usage:
#   ./setup.sh                 # check deps + migrate legacy installs
#   ./setup.sh --skip-deps     # skip dep checks
#   ./setup.sh --help
# ============================================================================
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$REPO_ROOT/lib/common.sh"

SKIP_DEPS=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --skip-deps) SKIP_DEPS=true ;;
        --help|-h)
            echo "Usage: $(basename "$0") [--skip-deps] [--help]"
            echo ""
            echo "  --skip-deps  Skip dependency checks"
            echo "  --help       Show this message"
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
    shift
done

# --- Dependency check ---
# Dependencies are split into two tiers:
#   Infrastructure — tools the repo scripts themselves need to function
#                    (symlink resolution, manifest management, migration).
#                    Missing infrastructure deps are a hard failure.
#   Plugin-runtime — tools only specific plugins need. Missing plugin-runtime
#                    deps produce a warning here; plugins-install.sh enforces
#                    per-plugin prereqs at install time via prereqs.json.
if ! $SKIP_DEPS; then
    missing_infra=()
    missing_plugin_rt=()
    missing_optional=()

    check_infra() {
        local name="$1" label="${2:-$1}"
        command -v "$name" &>/dev/null || missing_infra+=("$label")
    }

    check_plugin_rt() {
        local name="$1" label="${2:-$1}"
        command -v "$name" &>/dev/null || missing_plugin_rt+=("$label")
    }

    check_opt() {
        local name="$1" label="${2:-$1}"
        command -v "$name" &>/dev/null || missing_optional+=("$label")
    }

    # Infrastructure: needed by setup.sh, plugins-install.sh, and lib/ scripts
    check_infra python3
    check_infra git

    # Plugin-runtime: needed by specific plugins (enforced at install time)
    check_plugin_rt gh    "gh (GitHub CLI — used by various plugins)"
    check_plugin_rt jq    "jq (JSON processor — used by various plugins)"
    check_plugin_rt uv    "uv (Python package manager — used by --with-deps)"

    check_opt pre-commit "pre-commit (git hook framework — brew install pre-commit)"
    check_opt prettier   "prettier (for pdlc-quality-gates pdlc-format-on-save hook)"

    if [[ ${#missing_infra[@]} -gt 0 ]]; then
        echo "Missing infrastructure dependencies (required by repo scripts):"
        for dep in "${missing_infra[@]}"; do
            echo "  - $dep"
        done
        echo ""
        IS_MAC=false
        [[ "$(uname -s)" == "Darwin" ]] && IS_MAC=true
        if $IS_MAC; then
            brew_names=()
            for dep in "${missing_infra[@]}"; do
                brew_names+=("${dep%% *}")
            done
            echo "macOS:   brew install ${brew_names[*]}"
        else
            echo "Linux:   see SETUP.md for per-tool instructions"
        fi
        echo ""
        echo "Re-run after installing, or use --skip-deps to bootstrap skills only."
        exit 1
    fi

    if [[ ${#missing_plugin_rt[@]} -gt 0 ]]; then
        echo "Plugin-runtime tools not found (plugins that need these will block at install time):"
        for dep in "${missing_plugin_rt[@]}"; do
            echo "  - $dep"
        done
        echo ""
        IS_MAC=false
        [[ "$(uname -s)" == "Darwin" ]] && IS_MAC=true
        if $IS_MAC; then
            brew_names=()
            for dep in "${missing_plugin_rt[@]}"; do
                brew_names+=("${dep%% *}")
            done
            echo "  Install when needed:  brew install ${brew_names[*]}"
        else
            echo "  See SETUP.md for per-tool instructions."
        fi
        echo ""
    fi

    if [[ ${#missing_optional[@]} -gt 0 ]]; then
        echo "Optional tools not found (some features may be limited):"
        for dep in "${missing_optional[@]}"; do
            echo "  - $dep"
        done
        echo ""
    fi

    echo "All infrastructure dependencies found."
else
    require_python3
fi

# --- Check for upstream updates ---
check_for_repo_updates "$REPO_ROOT" || true

# --- Migrate: remove legacy skill symlinks ---
# All three harnesses (Cursor, Droid, Copilot) natively discover
# .agents/skills/, so the old symlink bootstrap is no longer needed.
# This block cleans up symlinks left by previous setup.sh runs.
echo ""
echo "=== Checking for legacy skill symlinks ==="

_LEGACY_TARGETS=(
    ".cursor/skills"
    ".factory/skills"
    ".github/copilot/skills"
)

GIT_EXCLUDE_FILE=""
git_root="$(git -C "$REPO_ROOT" rev-parse --show-toplevel 2>/dev/null)" || true
if [[ -n "$git_root" ]]; then
    GIT_EXCLUDE_FILE="$git_root/.git/info/exclude"
fi

_migrated=0
for target_dir in "${_LEGACY_TARGETS[@]}"; do
    _target_skills_dir="$REPO_ROOT/$target_dir"
    [[ -d "$_target_skills_dir" ]] || continue
    for _entry in "$_target_skills_dir"/*/; do
        [[ -d "$_entry" || -L "$_entry" ]] || continue
        _entry_name="$(basename -- "$_entry")"
        _skill_md="$_entry/SKILL.md"

        _is_legacy_symlink=false
        if [[ -L "$_skill_md" ]]; then
            _link_target="$(readlink "$_skill_md")"
            if [[ "$_link_target" == *".agents/skills/"* ]]; then
                _is_legacy_symlink=true
            fi
        elif [[ -L "$_entry" ]]; then
            _link_target="$(readlink "$_entry")"
            if [[ "$_link_target" == *".agents/skills/"* ]]; then
                _is_legacy_symlink=true
            fi
        fi

        if $_is_legacy_symlink; then
            if [[ -L "$_skill_md" ]]; then
                rm "$_skill_md"
                rmdir "$_entry" 2>/dev/null || true
            elif [[ -L "$_entry" ]]; then
                rm "$_entry"
            fi
            git_exclude_remove "$target_dir/$_entry_name" "$GIT_EXCLUDE_FILE"
            echo "CLEAN $target_dir/$_entry_name (legacy symlink removed — harness reads .agents/skills/ natively)"
            _migrated=$((_migrated + 1))
        fi
    done

    # Remove the target skills dir itself if empty
    if [[ -d "$_target_skills_dir" ]]; then
        rmdir "$_target_skills_dir" 2>/dev/null || true
    fi
done

if [[ $_migrated -eq 0 ]]; then
    echo "No legacy skill symlinks found."
else
    echo "Cleaned $_migrated legacy skill symlink(s)."
fi

# --- Ensure plugin scripts are executable ---
for _script in "$REPO_ROOT"/plugins/*/scripts/*.py "$REPO_ROOT"/plugins/*/lib/boot.py; do
    [[ -f "$_script" ]] || continue
    if [[ ! -x "$_script" ]]; then
        chmod +x "$_script"
        echo "FIX  ${_script#"$REPO_ROOT/"} (added execute permission)"
    fi
done

# --- Install pre-commit hooks ---
if command -v pre-commit &>/dev/null; then
    if [[ -d "$REPO_ROOT/.git" && -f "$REPO_ROOT/.pre-commit-config.yaml" ]]; then
        echo ""
        echo "=== Installing pre-commit hooks ==="
        pre-commit install
        echo "pre-commit hooks installed."
    fi
else
    echo ""
    echo "pre-commit not found — skipping git hook install."
    echo "  Install: brew install pre-commit"
fi

echo ""
echo "Setup complete. Install plugins with:"
echo "  ./plugins-install.sh <plugin-name> [--cursor|--copilot]"
echo ""
echo "Run ./plugins-status.sh to see available plugins."
