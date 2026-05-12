#!/usr/bin/env bash
# ============================================================================
# plugins-update-check.sh — Check the pdlc-agent-plugins repo for upstream
# updates on main and prompt the user to pull.
#
# Usage:
#   ./plugins-update-check.sh              # interactive check + prompt
#   ./plugins-update-check.sh --quiet      # exit code only (0=up-to-date, 1=behind)
#   ./plugins-update-check.sh --pull       # pull automatically without prompting
#   ./plugins-update-check.sh --help
# ============================================================================
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$REPO_ROOT/lib/common.sh"

QUIET=false
AUTO_PULL=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --quiet|-q) QUIET=true ;;
        --pull)     AUTO_PULL=true ;;
        --help|-h)
            cat <<EOF
Usage: $(basename "$0") [--quiet] [--pull] [--help]

Check whether the local pdlc-agent-plugins repo is behind origin/main
and optionally pull the latest changes.

Options:
  --quiet, -q  Suppress output; exit 0 if up-to-date, 1 if behind
  --pull       Pull automatically without prompting
  -h, --help   Show this help
EOF
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
    shift
done

_STASHED=false
_ON_MAIN=false
_ORIGINAL_BRANCH=""

_cleanup() {
    if $_ON_MAIN && [[ -n "$_ORIGINAL_BRANCH" ]]; then
        git -C "$REPO_ROOT" checkout "$_ORIGINAL_BRANCH" --quiet 2>/dev/null || true
    fi
    if $_STASHED; then
        git -C "$REPO_ROOT" stash pop --quiet 2>/dev/null || true
    fi
}
trap _cleanup EXIT

_pull_main() {
    _ORIGINAL_BRANCH="$(git -C "$REPO_ROOT" symbolic-ref --short HEAD 2>/dev/null || echo "")"
    if [[ "$_ORIGINAL_BRANCH" == "main" ]]; then
        git -C "$REPO_ROOT" pull --ff-only origin main 2>/dev/null || {
            echo "Warning: fast-forward merge not possible; main has diverged." >&2
        }
    else
        echo "Not on main branch (currently on: ${_ORIGINAL_BRANCH:-detached HEAD})."
        echo "Switching to main, pulling, then switching back..."
        if [[ -n "$(git -C "$REPO_ROOT" status --porcelain 2>/dev/null)" ]]; then
            git -C "$REPO_ROOT" stash --quiet 2>/dev/null || true
            _STASHED=true
        fi
        git -C "$REPO_ROOT" checkout main --quiet
        _ON_MAIN=true
        git -C "$REPO_ROOT" pull --ff-only origin main 2>/dev/null || {
            echo "Warning: fast-forward merge not possible; main has diverged." >&2
        }
        if [[ -n "$_ORIGINAL_BRANCH" ]]; then
            git -C "$REPO_ROOT" checkout "$_ORIGINAL_BRANCH" --quiet
            _ON_MAIN=false
            if ! git -C "$REPO_ROOT" stash pop --quiet; then
                echo "⚠ Stash pop failed — you may have conflicts. Run 'git stash show' to inspect."
            fi
            _STASHED=false
        fi
    fi
}

# Verify we're in a git repo
if ! git -C "$REPO_ROOT" rev-parse --git-dir &>/dev/null; then
    $QUIET || echo "Error: $REPO_ROOT is not a git repository." >&2
    exit 2
fi

# Verify the remote exists
if ! git -C "$REPO_ROOT" remote get-url origin &>/dev/null; then
    $QUIET || echo "Error: No 'origin' remote configured." >&2
    exit 2
fi

# Fetch latest from origin (only the main branch, quietly)
if ! git -C "$REPO_ROOT" fetch origin main --quiet 2>/dev/null; then
    $QUIET || echo "Warning: Could not reach origin. Network may be unavailable." >&2
    exit 2
fi

LOCAL_SHA="$(git -C "$REPO_ROOT" rev-parse HEAD 2>/dev/null)"
REMOTE_SHA="$(git -C "$REPO_ROOT" rev-parse origin/main 2>/dev/null)"

if [[ "$LOCAL_SHA" == "$REMOTE_SHA" ]]; then
    $QUIET || echo "pdlc-agent-plugins is up to date."
    exit 0
fi

BEHIND_COUNT="$(git -C "$REPO_ROOT" rev-list HEAD..origin/main --count 2>/dev/null)"

if [[ "$BEHIND_COUNT" -eq 0 ]]; then
    # Local is ahead or diverged but not behind
    $QUIET || echo "pdlc-agent-plugins is up to date (local has unpushed commits)."
    exit 0
fi

if $QUIET; then
    exit 1
fi

echo ""
echo "=== pdlc-agent-plugins update available ==="
echo ""
echo "Your local repo is $BEHIND_COUNT commit(s) behind origin/main."
echo ""
echo "Recent upstream changes:"
git -C "$REPO_ROOT" log HEAD..origin/main --oneline --no-decorate -10
if [[ "$BEHIND_COUNT" -gt 10 ]]; then
    echo "  ... and $((BEHIND_COUNT - 10)) more"
fi
echo ""

if $AUTO_PULL; then
    echo "Pulling latest changes..."
    _pull_main
    echo ""
    echo "Update complete. Re-run setup.sh to refresh skills and dependencies."
    exit 0
fi

# Interactive prompt
if [[ -t 0 ]]; then
    echo -n "Pull latest changes now? [Y/n] "
    read -r reply
    case "$reply" in
        [Nn]*)
            echo ""
            echo "Skipped. Run later with:"
            echo "  cd $REPO_ROOT && git pull origin main"
            exit 1
            ;;
    esac

    _pull_main
    echo ""
    echo "Update complete. Re-run setup.sh to refresh skills and dependencies."
else
    echo "Non-interactive session. Run manually:"
    echo "  cd $REPO_ROOT && git pull origin main"
    exit 1
fi
