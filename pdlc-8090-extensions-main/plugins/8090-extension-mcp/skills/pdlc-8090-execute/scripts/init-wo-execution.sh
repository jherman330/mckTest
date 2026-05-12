#!/usr/bin/env bash
# Compatibility wrapper. The canonical initializer now lives in
# `8090-pdlc-artifacts/skills/pdlc-8090-context-assembly/scripts/`.

set -euo pipefail

SCRIPT_PATH="${BASH_SOURCE[0]}"
if command -v realpath >/dev/null 2>&1; then
  SCRIPT_PATH="$(realpath "$SCRIPT_PATH")"
fi
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"

INSTALLED_SKILLS_TARGET="$SCRIPT_DIR/../../pdlc-8090-context-assembly/scripts/init-wo-execution.sh"
REPO_SOURCE_TARGET="$SCRIPT_DIR/../../../../8090-pdlc-artifacts/skills/pdlc-8090-context-assembly/scripts/init-wo-execution.sh"

if [[ -f "$INSTALLED_SKILLS_TARGET" ]]; then
  exec bash "$INSTALLED_SKILLS_TARGET" "$@"
fi

if [[ -f "$REPO_SOURCE_TARGET" ]]; then
  exec bash "$REPO_SOURCE_TARGET" "$@"
fi

echo "Error: shared pdlc-8090-context-assembly initializer not found." >&2
echo "Install or reinstall the 8090-pdlc-artifacts plugin, then retry." >&2
exit 1
