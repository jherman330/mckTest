#!/usr/bin/env bash
# ============================================================================
# setup.sh — Check dependencies and bootstrap built-in skills for
# pdlc-8090-extensions. Supports macOS and WSL.
#
# Usage:
#   ./setup.sh                 # check deps + bootstrap skills
#   ./setup.sh --skip-deps     # skip all dep checks (skills only)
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
            echo "  --skip-deps  Skip dependency checks (only bootstrap skills)"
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
#                    (symlink resolution, manifest management, skill bootstrap).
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
    check_plugin_rt node  "node (required by: 8090-extension-ui editor sync)"
    check_plugin_rt uv    "uv (Python package manager — used by --with-deps and generated clients)"
    check_plugin_rt pass  "pass (required by: 8090-extension-ui)"
    check_plugin_rt gpg   "gpg (required by: 8090-extension-ui)"

    check_opt pre-commit "pre-commit (git hook framework — brew install pre-commit)"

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

# --- Bootstrap built-in skills ---
echo ""
echo "=== Bootstrapping built-in skills ==="

SKILLS=()
for _skill_dir in "$REPO_ROOT/.agents/skills"/*/; do
    [[ -d "$_skill_dir" ]] && SKILLS+=("$(basename "$_skill_dir")")
done
if [[ ${#SKILLS[@]} -eq 0 ]]; then
    echo "No built-in skills found in .agents/skills/" >&2
    exit 1
fi

TARGETS=(
    ".cursor/skills"
    ".factory/skills"
    ".github/copilot/skills"
)

# --- .git/info/exclude management ---
GIT_EXCLUDE_FILE=""
git_root="$(git -C "$REPO_ROOT" rev-parse --show-toplevel 2>/dev/null)" || true

if [[ -n "$git_root" ]]; then
    GIT_EXCLUDE_FILE="$git_root/.git/info/exclude"
    mkdir -p "$(dirname "$GIT_EXCLUDE_FILE")"
fi

# Pre-compute all relative paths in a single python3 invocation.
# Uses a temp file instead of declare -A for bash 3.2 compatibility.
_rel_input=""
for target_dir in "${TARGETS[@]}"; do
    for skill in "${SKILLS[@]}"; do
        _dest_dir="$REPO_ROOT/$target_dir/$skill"
        _source_abs="$REPO_ROOT/.agents/skills/$skill/SKILL.md"
        _rel_input+="${_source_abs}"$'\t'"${_dest_dir}"$'\n'
    done
done
_REL_PATHS_FILE="$(mktemp "${TMPDIR:-/tmp}/setup_relpaths.XXXXXX")"
trap 'rm -f "$_REL_PATHS_FILE"' EXIT
printf '%s' "$_rel_input" | python3 -c "
import os, sys
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    src, dst = line.split('\t')
    print(f'{src}|{dst}|{os.path.relpath(src, dst)}')
" > "$_REL_PATHS_FILE"

# Clean up stale skill symlinks from renamed or removed skills
for target_dir in "${TARGETS[@]}"; do
    _target_skills_dir="$REPO_ROOT/$target_dir"
    [[ -d "$_target_skills_dir" ]] || continue
    for _entry in "$_target_skills_dir"/*/; do
        [[ -d "$_entry" || -L "$_entry" ]] || continue
        _entry_name="$(basename -- "$_entry")"
        _is_current=false
        for skill in "${SKILLS[@]}"; do
            if [[ "$_entry_name" == "$skill" ]]; then
                _is_current=true
                break
            fi
        done
        if ! $_is_current; then
            _skill_md="$_entry/SKILL.md"
            if [[ -L "$_skill_md" && ! -e "$_skill_md" ]]; then
                rm "$_skill_md"
                rmdir "$_entry" 2>/dev/null || true
                echo "CLEAN $target_dir/$_entry_name (stale symlink from renamed/removed skill)"
                git_exclude_remove "$target_dir/$_entry_name" "$GIT_EXCLUDE_FILE"
            elif [[ -L "$_entry" && ! -e "$_entry" ]]; then
                rm "$_entry"
                echo "CLEAN $target_dir/$_entry_name (broken directory symlink)"
                git_exclude_remove "$target_dir/$_entry_name" "$GIT_EXCLUDE_FILE"
            fi
        fi
    done
done

for target_dir in "${TARGETS[@]}"; do
    for skill in "${SKILLS[@]}"; do
        dest_dir="$REPO_ROOT/$target_dir/$skill"
        dest="$dest_dir/SKILL.md"
        source_abs="$REPO_ROOT/.agents/skills/$skill/SKILL.md"
        source="$(grep -F "${source_abs}|${dest_dir}|" "$_REL_PATHS_FILE" | head -1)"
        source="${source##*|}"

        if [[ -L "$dest_dir" ]]; then
            echo "FIX  $target_dir/$skill/ (replacing directory symlink with real directory)"
            rm "$dest_dir"
        fi

        mkdir -p "$dest_dir"

        if [[ -L "$dest" ]]; then
            existing="$(readlink "$dest")"
            if [[ "$existing" = "$source" ]]; then
                echo "OK   $target_dir/$skill/SKILL.md (symlink exists)"
                git_exclude_add "$target_dir/$skill" "$GIT_EXCLUDE_FILE"
                continue
            fi
            echo "FIX  $target_dir/$skill/SKILL.md (updating symlink)"
            rm "$dest"
        elif [[ -e "$dest" ]]; then
            echo "FIX  $target_dir/$skill/SKILL.md (replacing file with symlink)"
            rm "$dest"
        fi

        ln -s "$source" "$dest"
        echo "NEW  $target_dir/$skill/SKILL.md -> $source"
        git_exclude_add "$target_dir/$skill" "$GIT_EXCLUDE_FILE"
    done
done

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
