#!/usr/bin/env bash
# init-wo-execution.sh - initialize or resume a per-WO context assembly directory.
#
# Usage:
#   bash init-wo-execution.sh \
#     --work-order-number <number> --work-order-title "<title>" \
#     [--root <dir>] [--templates-dir <dir>]
#
# Defaults:
#   --root           .agents/work/wo-execution
#   --templates-dir  <script_dir>/../templates
#
# Creates missing files in <root>/WO-<number>/ and leaves existing files intact.

set -euo pipefail

print_usage() {
  cat <<'USAGE'
Usage:
  bash init-wo-execution.sh \
    --work-order-number <number> --work-order-title "<title>" \
    [--root <dir>] [--templates-dir <dir>]

Defaults:
  --root           .agents/work/wo-execution
  --templates-dir  <script_dir>/../templates

Creates:
  <root>/WO-<number>/
    - checklist.md
    - context.md
    - implementation-plan.md
    - review-log.md

Safety:
  Existing files are treated as resume state and are not overwritten.
USAGE
}

escape_sed_replacement() {
  printf '%s' "$1" | sed -e 's/[\\/&]/\\&/g'
}

WORK_ORDER_NUMBER=""
WORK_ORDER_TITLE=""
ROOT_DIR=""
TEMPLATES_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --work-order-number)
      WORK_ORDER_NUMBER="${2:-}"
      shift 2
      ;;
    --work-order-title)
      WORK_ORDER_TITLE="${2:-}"
      shift 2
      ;;
    --root)
      ROOT_DIR="${2:-}"
      shift 2
      ;;
    --templates-dir)
      TEMPLATES_DIR="${2:-}"
      shift 2
      ;;
    -h|--help)
      print_usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      print_usage >&2
      exit 1
      ;;
  esac
done

if [[ -z "$WORK_ORDER_NUMBER" || -z "$WORK_ORDER_TITLE" ]]; then
  echo "Error: --work-order-number and --work-order-title are required." >&2
  print_usage >&2
  exit 1
fi

SCRIPT_PATH="${BASH_SOURCE[0]}"
if command -v realpath >/dev/null 2>&1; then
  SCRIPT_PATH="$(realpath "$SCRIPT_PATH")"
fi
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"

if [[ -z "$TEMPLATES_DIR" ]]; then
  TEMPLATES_DIR="$SCRIPT_DIR/../templates"
fi

if [[ -z "$ROOT_DIR" ]]; then
  ROOT_DIR=".agents/work/wo-execution"
fi

TEMPLATES=(
  "checklist-template.md:checklist.md"
  "context-template.md:context.md"
  "implementation-plan-template.md:implementation-plan.md"
  "review-log-template.md:review-log.md"
)

for entry in "${TEMPLATES[@]}"; do
  src_name="${entry%%:*}"
  if [[ ! -f "$TEMPLATES_DIR/$src_name" ]]; then
    echo "Error: template not found: $TEMPLATES_DIR/$src_name" >&2
    exit 1
  fi
done

OUTPUT_DIR="$ROOT_DIR/WO-${WORK_ORDER_NUMBER}"
mkdir -p "$OUTPUT_DIR"

INITIALIZED_AT="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

NUMBER_ESCAPED="$(escape_sed_replacement "$WORK_ORDER_NUMBER")"
TITLE_ESCAPED="$(escape_sed_replacement "$WORK_ORDER_TITLE")"
TIMESTAMP_ESCAPED="$(escape_sed_replacement "$INITIALIZED_AT")"

apply_substitutions() {
  sed \
    -e "s/__WORK_ORDER_NUMBER__/${NUMBER_ESCAPED}/g" \
    -e "s/__WORK_ORDER_TITLE__/${TITLE_ESCAPED}/g" \
    -e "s/__INITIALIZED_AT__/${TIMESTAMP_ESCAPED}/g" \
    "$1" > "$2"
}

echo "Work order directory ready: $OUTPUT_DIR/"
for entry in "${TEMPLATES[@]}"; do
  src_name="${entry%%:*}"
  output_name="${entry##*:}"
  output_path="$OUTPUT_DIR/$output_name"
  if [[ -e "$output_path" ]]; then
    echo "  - $output_name (exists, preserved)"
    continue
  fi
  apply_substitutions "$TEMPLATES_DIR/$src_name" "$output_path"
  echo "  - $output_name (created)"
done
