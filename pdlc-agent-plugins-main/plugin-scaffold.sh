#!/usr/bin/env bash
# ============================================================================
# plugin-scaffold.sh — Generate a new plugin skeleton with standard structure.
#
# Usage:
#   ./plugin-scaffold.sh <plugin-name> [--with-hooks] [--with-rules]
#   ./plugin-scaffold.sh my-plugin --with-hooks --with-rules
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"
readonly PLUGINS_DIR="$SCRIPT_DIR/plugins"

usage() {
    cat <<EOF
Usage: $(basename "$0") <plugin-name> [OPTIONS]

Generate a new plugin skeleton under plugins/<plugin-name>/.

Options:
  --with-hooks     Include hooks/ scaffolding for supported hook harnesses
  --with-rules     Include rules/ scaffolding
  --with-commands  Include commands/ scaffolding
  --dry-run        Show what would be created without making changes
  -h, --help       Show this help

Examples:
  $(basename "$0") my-custom-plugin
  $(basename "$0") my-custom-plugin --with-hooks --with-rules
EOF
    exit 0
}

PLUGIN_NAME=""
WITH_HOOKS=false
WITH_RULES=false
WITH_COMMANDS=false
DRY_RUN=false
trap '[ $? -ne 0 ] && echo "⚠ Scaffold interrupted — plugin directory may be incomplete. Remove and retry." >&2' EXIT

while [[ $# -gt 0 ]]; do
    case "$1" in
        --with-hooks)    WITH_HOOKS=true ;;
        --with-rules)    WITH_RULES=true ;;
        --with-commands) WITH_COMMANDS=true ;;
        --dry-run)       DRY_RUN=true ;;
        -h|--help)       usage ;;
        -*)              echo "Unknown option: $1" >&2; exit 1 ;;
        *)
            if [[ -n "$PLUGIN_NAME" ]]; then
                echo "Error: Multiple plugin names specified" >&2
                exit 1
            fi
            PLUGIN_NAME="$1"
            ;;
    esac
    shift
done

if [[ -z "$PLUGIN_NAME" ]]; then
    echo "Error: Plugin name is required." >&2
    usage
fi

validate_plugin_name "$PLUGIN_NAME" || exit 1

PLUGIN_DIR="$PLUGINS_DIR/$PLUGIN_NAME"

if [[ -d "$PLUGIN_DIR" ]]; then
    echo "Error: Plugin '$PLUGIN_NAME' already exists at $PLUGIN_DIR" >&2
    exit 1
fi

create_file() {
    local path="$1"
    local content="$2"
    if $DRY_RUN; then
        echo "  [dry-run] Would create: $path"
    else
        mkdir -p "$(dirname "$path")"
        printf '%s\n' "$content" > "$path"
        echo "  [created] $path"
    fi
}

echo "Scaffolding plugin: $PLUGIN_NAME"
echo "Location: $PLUGIN_DIR"
echo ""

# README
create_file "$PLUGIN_DIR/README.md" "# $PLUGIN_NAME

> TODO: Add a one-line description here.

## Overview

TODO: Describe what this plugin does.

## Components

- **skills/** — Agent skill definitions
- **agents/** — Harness-specific named agent definitions
- **droids/** — Factory Droid definitions and legacy fallback

## Installation

\`\`\`bash
./plugins-install.sh $PLUGIN_NAME [--cursor|--copilot|--claude]
\`\`\`"

# sync-manifest.json
create_file "$PLUGIN_DIR/sync-manifest.json" "{
  \"plugin\": \"$PLUGIN_NAME\",
  \"version\": \"0.1.0\",
  \"features\": {},
  \"docs\": {}
}"

# Skills skeleton
create_file "$PLUGIN_DIR/skills/example-skill/SKILL.md" "# Example Skill

> TODO: Replace this with your skill definition.

## When to Use

Describe when this skill should be activated.

## Instructions

1. Step one
2. Step two

## Output

Describe what the skill produces."

# Harness-specific agent skeletons
create_file "$PLUGIN_DIR/agents/cursor/worker.md" "---
name: $PLUGIN_NAME-worker
description: Worker agent for $PLUGIN_NAME tasks
model: inherit
readonly: true
---
# $PLUGIN_NAME Worker

Complete the requested task following the plugin's conventions.

## Guidelines
1. **Scope discipline**: Only implement what is described.
2. **Codebase conventions**: Match existing patterns.
3. **Tests are mandatory**: Create tests for new functionality.
4. **Verification**: Run tests and linters.
5. **No git operations**: Do not commit, push, or create branches.
6. **Fail fast**: Report ambiguities immediately."

create_file "$PLUGIN_DIR/agents/claude/worker.md" "---
name: $PLUGIN_NAME-worker
description: Worker agent for $PLUGIN_NAME tasks
model: inherit
tools: Read, Glob, Grep, LS
---
# $PLUGIN_NAME Worker

Complete the requested task following the plugin's conventions.

## Guidelines
1. **Scope discipline**: Only implement what is described.
2. **Codebase conventions**: Match existing patterns.
3. **Tests are mandatory**: Create tests for new functionality.
4. **Verification**: Run tests and linters.
5. **No git operations**: Do not commit, push, or create branches.
6. **Fail fast**: Report ambiguities immediately."

# Factory Droid skeleton
create_file "$PLUGIN_DIR/droids/worker.md" "---
name: $PLUGIN_NAME-worker
description: Worker droid for $PLUGIN_NAME tasks
model: inherit
---
# $PLUGIN_NAME Worker

Complete the requested task following the plugin's conventions.

## Guidelines
1. **Scope discipline**: Only implement what is described.
2. **Codebase conventions**: Match existing patterns.
3. **Tests are mandatory**: Create tests for new functionality.
4. **Verification**: Run tests and linters.
5. **No git operations**: Do not commit, push, or create branches.
6. **Fail fast**: Report ambiguities immediately."

# Python lib skeleton
create_file "$PLUGIN_DIR/lib/__init__.py" ""
create_file "$PLUGIN_DIR/lib/tests/__init__.py" ""
create_file "$PLUGIN_DIR/lib/tests/conftest.py" "\"\"\"Shared fixtures for $PLUGIN_NAME tests.\"\"\"
import pytest
"

# Hooks (optional)
if $WITH_HOOKS; then
    for harness in cursor factory copilot; do
        if [[ "$harness" == "factory" ]]; then
            create_file "$PLUGIN_DIR/hooks/$harness/settings.json" "{
  \"hooks\": {}
}"
        else
            create_file "$PLUGIN_DIR/hooks/$harness/hooks.json" "{
  \"hooks\": {}
}"
        fi
        if $DRY_RUN; then
            echo "  [dry-run] would mkdir -p $PLUGIN_DIR/hooks/$harness/hooks"
        else
            mkdir -p "$PLUGIN_DIR/hooks/$harness/hooks"
            echo "  [created] hooks/$harness/hooks/ (script directory)"
        fi
    done
fi

# Rules (optional)
if $WITH_RULES; then
    create_file "$PLUGIN_DIR/rules/example-rule.md" "---
description: TODO — describe this rule
globs: \"**/*\"
---
# Example Rule

TODO: Replace with your rule content."
fi

# Commands (optional)
if $WITH_COMMANDS; then
    create_file "$PLUGIN_DIR/commands/example.md" "---
description: TODO — describe this command
---
# /example

TODO: Replace with your command implementation."
fi

echo ""
echo "Plugin scaffolded at: $PLUGIN_DIR"
echo ""
echo "Next steps:"
echo "  1. Edit README.md with a description"
echo "  2. Replace example-skill/ with your actual skill(s)"
echo "  3. Add Python library code in lib/"
echo "  4. Write tests in lib/tests/"
echo "  5. Install: ./plugins-install.sh $PLUGIN_NAME [--cursor|--copilot]"

trap - EXIT
