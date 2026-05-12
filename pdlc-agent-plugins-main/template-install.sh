#!/usr/bin/env bash
# ============================================================================
# template-install.sh — Scaffold or augment a target project with PDLC
# configuration from plugins and templates/project-boilerplate/.
#
# Three-tier install model:
#   1. Project boilerplate (default) — AGENTS.md at root, GitHub templates,
#      CI workflows, docs, editorconfig, pre-commit.
#   2. + Harness config (--harness X) — per-harness AGENTS.md, settings,
#      harness directory structure.
#   3. + Agent capabilities (--harness X --capabilities) — skills, droids,
#      hooks, rules from plugins.
#
# --harness is optional and repeatable (like --pattern). Without it only
# project-level boilerplate is installed.
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
source "$SCRIPT_DIR/lib/common.sh"
readonly TEMPLATE_DIR="$SCRIPT_DIR/templates/project-boilerplate"
readonly PROMPTS_DIR="$SCRIPT_DIR/.agents/prompts"
readonly PLUGINS_DIR="$SCRIPT_DIR/plugins"
readonly QG_PLUGIN="$PLUGINS_DIR/pdlc-quality-gates"
readonly AI_PLUGIN="$PLUGINS_DIR/pdlc-agent-quality"
readonly DP_PLUGIN="$PLUGINS_DIR/pdlc-data-quality"

usage() {
    cat <<EOF
Usage: $(basename "$0") [TARGET_DIR] [OPTIONS]

Scaffold a target project with PDLC Focus Model configuration.

Without --harness, only project-level boilerplate is installed (AGENTS.md,
GitHub templates, CI workflows, docs, editorconfig, pre-commit). Add one or
more --harness flags to also install agent harness configuration.

Arguments:
  TARGET_DIR           Target project directory (default: current directory)

Options:
  --harness TYPE       factory|cursor|copilot|claude — install harness config.
                       Can be specified multiple times for multi-harness setup.
                       Without this flag only project boilerplate is installed.
  --name NAME          Project name for {{PROJECT_NAME}} replacement
                       (default: target directory basename)
  --capabilities       Install agent capabilities (skills, agents, hooks, rules)
                       from plugins. Requires at least one --harness.
  --pattern NAME       Apply pattern overlay (web-app|agentic-ai|data-platform|olympus-acp)
                       Can be specified multiple times
  --dry-run            Show what would happen without making changes
  --force              Overwrite existing files (default: skip)
  -h, --help           Show this help

Examples:
  $(basename "$0") /path/to/project
  $(basename "$0") /path/to/project --harness cursor
  $(basename "$0") /path/to/project --harness factory --harness cursor --capabilities
  $(basename "$0") /path/to/project --pattern agentic-ai --pattern web-app
  $(basename "$0") --dry-run
EOF
    exit 0
}

# ---- Defaults ----
TARGET_DIR=""
PROJECT_NAME=""
DRY_RUN=false
FORCE=false
CAPABILITIES=false
HARNESSES=()
PATTERNS=()

# ---- Parse arguments ----
while [[ $# -gt 0 ]]; do
    case "$1" in
        --harness)
            [[ -z "${2:-}" ]] && { echo "Error: --harness requires a value" >&2; exit 1; }
            HARNESSES+=("$2"); shift ;;
        --name)
            [[ -z "${2:-}" ]] && { echo "Error: --name requires a value" >&2; exit 1; }
            PROJECT_NAME="$2"; shift ;;
        --pattern)
            [[ -z "${2:-}" ]] && { echo "Error: --pattern requires a value" >&2; exit 1; }
            PATTERNS+=("$2"); shift ;;
        --capabilities) CAPABILITIES=true ;;
        --dry-run)  DRY_RUN=true ;;
        --force)    FORCE=true ;;
        -h|--help)  usage ;;
        -*)         echo "Error: Unknown option $1" >&2; exit 1 ;;
        *)
            [[ -n "$TARGET_DIR" ]] && { echo "Error: Multiple target directories" >&2; exit 1; }
            TARGET_DIR="$1" ;;
    esac
    shift
done

# ---- Validate ----
for h in "${HARNESSES[@]+"${HARNESSES[@]}"}"; do
    case "$h" in
        factory|cursor|copilot|claude) ;;
        *) echo "Error: --harness must be factory, cursor, copilot, or claude (got: $h)" >&2; exit 1 ;;
    esac
done

HAS_HARNESS=false
if [[ ${#HARNESSES[@]} -gt 0 ]]; then
    HAS_HARNESS=true
fi

if $CAPABILITIES && ! $HAS_HARNESS; then
    echo "Error: --capabilities requires at least one --harness" >&2
    exit 1
fi

[[ -d "$TEMPLATE_DIR" ]] || { echo "Error: Template directory not found at $TEMPLATE_DIR" >&2; exit 1; }

# Resolve target directory
if [[ -z "$TARGET_DIR" ]]; then
    TARGET_DIR="$(pwd)"
fi
if [[ ! -d "$TARGET_DIR" ]]; then
    echo "Error: Target directory does not exist: $TARGET_DIR" >&2
    exit 1
fi
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"

# Self-install protection
SCRIPT_REAL="$(cd "$SCRIPT_DIR" && pwd)"
if [[ "$TARGET_DIR" == "$SCRIPT_REAL" ]]; then
    echo "Error: Cannot install templates into the pdlc-agent-plugins repo itself." >&2
    exit 1
fi

# Project name defaults to directory basename
if [[ -z "$PROJECT_NAME" ]]; then
    PROJECT_NAME="$(basename "$TARGET_DIR")"
fi

# Validate patterns
for pat in "${PATTERNS[@]+"${PATTERNS[@]}"}"; do
    if [[ ! -d "$TEMPLATE_DIR/patterns/$pat" ]]; then
        echo "Error: Unknown pattern '$pat'. Available: web-app, agentic-ai, data-platform, olympus-acp" >&2
        exit 1
    fi
done

# Trap set after validation — only fires during actual installation.
trap '[ $? -ne 0 ] && echo "⚠ Scaffold interrupted — partial install may remain." >&2' EXIT

# ---- Detection ----
is_greenfield() {
    [[ ! -d "$TARGET_DIR/.factory" ]] && \
    [[ ! -d "$TARGET_DIR/.cursor" ]] && \
    [[ ! -d "$TARGET_DIR/.github/copilot" ]]
}

detect_stack() {
    local stacks=()
    [[ -f "$TARGET_DIR/package.json" ]] && stacks+=("Node.js")
    [[ -f "$TARGET_DIR/pyproject.toml" ]] && stacks+=("Python")
    [[ -f "$TARGET_DIR/go.mod" ]] && stacks+=("Go")
    [[ -f "$TARGET_DIR/Cargo.toml" ]] && stacks+=("Rust")
    [[ -f "$TARGET_DIR/pom.xml" ]] && stacks+=("Java/Maven")
    [[ -f "$TARGET_DIR/build.gradle" || -f "$TARGET_DIR/build.gradle.kts" ]] && stacks+=("Java/Gradle")
    if [[ ${#stacks[@]} -gt 0 ]]; then
        echo "${stacks[*]}"
    else
        echo "unknown"
    fi
}

# ---- Counters ----
INSTALLED=0
SKIPPED=0
MERGED=0
HOOKS_INSTALLED=false

# ---- Helpers ----
install_file() {
    local src="$1"
    local dst="$2"
    local label="$3"
    local do_replace="${4:-false}"

    if [[ -e "$dst" ]] && ! $FORCE; then
        echo "  [skip] $label (already exists)"
        SKIPPED=$((SKIPPED + 1))
        return
    fi

    if $DRY_RUN; then
        echo "  [dry-run] Would install $label"
        INSTALLED=$((INSTALLED + 1))
        return
    fi

    mkdir -p "$(dirname "$dst")"

    if $do_replace; then
        python3 -c "
import sys
text = open(sys.argv[1], encoding='utf-8').read()
text = text.replace('{{PROJECT_NAME}}', sys.argv[2])
text = text.replace('{{HARNESS_LABEL}}', sys.argv[3])
print(text, end='')
" "$src" "$PROJECT_NAME" "${CURRENT_HARNESS_LABEL:-}" > "$dst"
    else
        cp "$src" "$dst"
    fi

    echo "  [installed] $label"
    INSTALLED=$((INSTALLED + 1))
}

install_dir_additive() {
    local src_dir="$1"
    local dst_dir="$2"
    local label_prefix="$3"
    local do_replace="${4:-false}"

    [[ -d "$src_dir" ]] || return 0

    for src_file in "$src_dir"/*; do
        [[ -e "$src_file" ]] || continue
        local name
        name="$(basename "$src_file")"

        if [[ -d "$src_file" ]]; then
            if [[ -d "$dst_dir/$name" ]] && ! $FORCE; then
                echo "  [skip] $label_prefix/$name/ (already exists)"
                SKIPPED=$((SKIPPED + 1))
            else
                if $DRY_RUN; then
                    echo "  [dry-run] Would install $label_prefix/$name/"
                    INSTALLED=$((INSTALLED + 1))
                else
                    mkdir -p "$dst_dir/$name"
                    if compgen -G "$src_file"/* > /dev/null 2>&1; then
                        cp -R "$src_file"/* "$dst_dir/$name/"
                    fi
                    echo "  [installed] $label_prefix/$name/"
                    INSTALLED=$((INSTALLED + 1))
                fi
            fi
        else
            install_file "$src_file" "$dst_dir/$name" "$label_prefix/$name" "$do_replace"
        fi
    done
}

# ---- Main ----
if is_greenfield; then
    MODE="greenfield"
else
    MODE="brownfield"
fi

STACK="$(detect_stack)"

echo "============================================================"
echo "  PDLC Template Installer"
echo "============================================================"
echo "  Target:    $TARGET_DIR"
if $HAS_HARNESS; then
    echo "  Harnesses: ${HARNESSES[*]}"
else
    echo "  Harnesses: (none — project boilerplate only)"
fi
echo "  Project:   $PROJECT_NAME"
echo "  Mode:      $MODE"
echo "  Stack:     $STACK"
if [[ ${#PATTERNS[@]} -gt 0 ]]; then
    echo "  Patterns:  ${PATTERNS[*]}"
fi
$DRY_RUN && echo "  (DRY RUN)"
echo "------------------------------------------------------------"
echo ""

# ====================================================================
# Phase A: Project-level (always runs)
# ====================================================================

# ---- A1. Root AGENTS.md ----
echo "=== AGENTS.md (project root) ==="
install_file "$TEMPLATE_DIR/AGENTS-root-template.md" "$TARGET_DIR/AGENTS.md" "AGENTS.md" true

# ---- A2. GitHub Templates & CI ----
echo ""
echo "=== GitHub ==="
install_file "$TEMPLATE_DIR/github/PULL_REQUEST_TEMPLATE.md" "$TARGET_DIR/.github/PULL_REQUEST_TEMPLATE.md" "PULL_REQUEST_TEMPLATE.md"
install_dir_additive "$TEMPLATE_DIR/github/ISSUE_TEMPLATE" "$TARGET_DIR/.github/ISSUE_TEMPLATE" "ISSUE_TEMPLATE"
install_file "$TEMPLATE_DIR/github/dependabot.yml" "$TARGET_DIR/.github/dependabot.yml" "dependabot.yml"

echo ""
echo "=== CI Workflows ==="
install_dir_additive "$TEMPLATE_DIR/github/workflows" "$TARGET_DIR/.github/workflows" "workflows"

# ---- A3. Docs ----
echo ""
echo "=== Docs ==="
install_file "$TEMPLATE_DIR/docs/CICD.md" "$TARGET_DIR/docs/CICD.md" "docs/CICD.md"

# ---- A4. .editorconfig ----
echo ""
echo "=== Editor Config ==="
install_file "$TEMPLATE_DIR/.editorconfig" "$TARGET_DIR/.editorconfig" ".editorconfig"

# ---- A5. Pre-commit ----
echo ""
echo "=== Pre-commit ==="
PRECOMMIT_SRC="$TEMPLATE_DIR/.pre-commit-config.yaml"
PRECOMMIT_DST="$TARGET_DIR/.pre-commit-config.yaml"

if [[ -f "$PRECOMMIT_DST" ]] && ! $FORCE; then
    if $DRY_RUN; then
        echo "  [dry-run] Would merge missing hooks into existing .pre-commit-config.yaml"
        MERGED=$((MERGED + 1))
    else
        python3 "$SCRIPT_DIR/lib/merge_pre_commit.py" "$PRECOMMIT_SRC" "$PRECOMMIT_DST"
        MERGED=$((MERGED + 1))
    fi
else
    install_file "$PRECOMMIT_SRC" "$PRECOMMIT_DST" ".pre-commit-config.yaml"
fi

if ! $DRY_RUN; then
    if [[ -d "$TARGET_DIR/.git" ]]; then
        if command -v pre-commit &>/dev/null; then
            (cd "$TARGET_DIR" && pre-commit install) 2>/dev/null \
                && echo "  [installed] git pre-commit hook (.git/hooks/pre-commit)" \
                || echo "  [warning] pre-commit install failed — run 'pre-commit install' manually"
        else
            echo "  [info] pre-commit not found on PATH — run 'pip install pre-commit && pre-commit install' after setup"
        fi
    else
        echo "  [info] Not a git repo — run 'pre-commit install' after git init"
    fi
fi

# ---- A6. Agent prompts ----
echo ""
echo "=== Agent Prompts ==="
if [[ -d "$PROMPTS_DIR" ]]; then
    install_dir_additive "$PROMPTS_DIR" "$TARGET_DIR/.agents/prompts" ".agents/prompts"
else
    echo "  [skip] No prompts directory found at $PROMPTS_DIR"
fi

# ---- A7. Pattern overlays — project-level parts (workflows + docs) ----
get_pattern_plugin() {
    case "$1" in
        agentic-ai)     echo "$AI_PLUGIN" ;;
        data-platform)  echo "$DP_PLUGIN" ;;
        *)              echo "" ;;
    esac
}

for pat in "${PATTERNS[@]+"${PATTERNS[@]}"}"; do
    PAT_DIR="$TEMPLATE_DIR/patterns/$pat"
    echo ""
    echo "=== Pattern: $pat (project-level) ==="

    # Pattern workflows
    if [[ -d "$PAT_DIR/workflows" ]]; then
        install_dir_additive "$PAT_DIR/workflows" "$TARGET_DIR/.github/workflows" "pattern workflows"
    fi

    # Pattern docs
    if [[ -d "$PAT_DIR/docs" ]]; then
        install_dir_additive "$PAT_DIR/docs" "$TARGET_DIR/docs" "pattern docs"
    fi

    # Pattern prompt overrides (Olympus ACP convention path)
    if [[ -d "$PAT_DIR/agents" ]]; then
        install_dir_additive "$PAT_DIR/agents" "$TARGET_DIR/.github/workflows/agents" "prompt overrides"
    fi
done

# ====================================================================
# Phase B: Per-harness (loops over HARNESSES array)
# ====================================================================

if ! $HAS_HARNESS; then
    echo ""
    echo "=== Harness ==="
    echo "  [skipped] No --harness specified — project boilerplate only"
fi

for CURRENT_HARNESS in "${HARNESSES[@]+"${HARNESSES[@]}"}"; do
    resolve_harness_config "$CURRENT_HARNESS" "$TARGET_DIR"
    HOOKS_DIR="$HOOKS_TARGET_DIR"
    if [[ "$CURRENT_HARNESS" != "copilot" ]]; then
        HOOKS_DIR="$CONFIG_DIR/hooks"
    fi

    CURRENT_HARNESS_LABEL="$(echo "$CURRENT_HARNESS" | awk '{print toupper(substr($0,1,1)) substr($0,2)}')"
    case "$CURRENT_HARNESS" in
        factory) CURRENT_HARNESS_LABEL="Factory Droid" ;;
        cursor)  CURRENT_HARNESS_LABEL="Cursor" ;;
        copilot) CURRENT_HARNESS_LABEL="GitHub Copilot" ;;
        claude)  CURRENT_HARNESS_LABEL="Claude Code" ;;
    esac

    echo ""
    echo "============================================================"
    echo "  Harness: $CURRENT_HARNESS_LABEL"
    echo "============================================================"

    # ---- B1. Harness AGENTS.md ----
    echo ""
    echo "=== AGENTS.md ($CURRENT_HARNESS_LABEL) ==="
    AGENTS_DST="$CONFIG_DIR/AGENTS.md"
    install_file "$TEMPLATE_DIR/AGENTS-harness-template.md" "$AGENTS_DST" "AGENTS.md" true

    # ---- B2. Settings (Factory only) ----
    if $SUPPORTS_SETTINGS; then
        echo ""
        echo "=== Settings ==="
        install_file "$TEMPLATE_DIR/settings/mcp-project.json" "$CONFIG_DIR/mcp.json" "mcp.json"
    fi

    # ---- B3-B6. Agent capabilities (skills, agents, hooks, rules) ----
    if $CAPABILITIES; then

    # ---- B3. Skills ----
    echo ""
    echo "=== Skills ==="
    for skill_dir in "$QG_PLUGIN/skills"/*/; do
        [[ -d "$skill_dir" ]] || continue
        skill_name="$(basename "$skill_dir")"
        dst="$CONFIG_DIR/skills/$skill_name"
        if [[ -d "$dst" ]] && ! $FORCE; then
            echo "  [skip] skill: $skill_name (already exists)"
            SKIPPED=$((SKIPPED + 1))
        else
            if $DRY_RUN; then
                echo "  [dry-run] Would install skill: $skill_name"
                INSTALLED=$((INSTALLED + 1))
            else
                mkdir -p "$dst"
                if compgen -G "$skill_dir"/* > /dev/null 2>&1; then
                    cp -R "$skill_dir"/* "$dst/"
                fi
                echo "  [installed] skill: $skill_name"
                INSTALLED=$((INSTALLED + 1))
            fi
        fi
    done

    # ---- B4. Droids/Agents ----
    echo ""
    AGENT_LABEL="$(echo "$AGENT_DIR_NAME" | awk '{print toupper(substr($0,1,1)) substr($0,2)}')"
    echo "=== $AGENT_LABEL ==="
    DST_AGENT_DIR="$CONFIG_DIR/$AGENT_DIR_NAME"
    for droid_file in "$QG_PLUGIN/droids"/*.md; do
        [[ -f "$droid_file" ]] || continue
        name="$(basename "$droid_file")"
        install_file "$droid_file" "$DST_AGENT_DIR/$name" "$AGENT_DIR_NAME/$name"
    done

    # ---- B5. Hooks ----
    echo ""
    echo "=== Hooks ==="
    HOOK_SRC_DIR="$QG_PLUGIN/hooks/$HOOKS_HARNESS/hooks"
    if [[ -d "$HOOK_SRC_DIR" ]]; then
        for hook_script in "$HOOK_SRC_DIR"/*.py; do
            [[ -f "$hook_script" ]] || continue
            name="$(basename "$hook_script")"
            dst="$HOOKS_DIR/$name"
            install_file "$hook_script" "$dst" "hook: $name"
            if ! $DRY_RUN && [[ -f "$dst" ]]; then
                chmod +x "$dst" 2>/dev/null || true
            fi
        done
    fi

    HOOK_CFG_DIR="$QG_PLUGIN/hooks/$HOOKS_HARNESS"
    if [[ "$CURRENT_HARNESS" == "factory" ]]; then
        if [[ -f "$HOOK_CFG_DIR/settings.json" ]]; then
            install_file "$HOOK_CFG_DIR/settings.json" "$CONFIG_DIR/settings.json" "settings.json (with hooks)"
        fi
    elif [[ "$CURRENT_HARNESS" == "cursor" ]]; then
        if [[ -f "$HOOK_CFG_DIR/hooks.json" ]]; then
            install_file "$HOOK_CFG_DIR/hooks.json" "$CONFIG_DIR/hooks.json" "hooks.json (Cursor format)"
        fi
    elif [[ "$CURRENT_HARNESS" == "claude" ]]; then
        if [[ -f "$HOOK_CFG_DIR/settings.json" ]]; then
            install_file "$HOOK_CFG_DIR/settings.json" "$CONFIG_DIR/settings.json" "settings.json (Claude format)"
        fi
    elif [[ "$CURRENT_HARNESS" == "copilot" ]]; then
        if [[ -f "$HOOK_CFG_DIR/hooks.json" ]]; then
            install_file "$HOOK_CFG_DIR/hooks.json" "$HOOKS_DIR/hooks.json" "hooks.json (Copilot format)"
        fi
    fi
    HOOKS_INSTALLED=true

    # ---- B6. Rules ----
    if $SUPPORTS_RULES; then
        echo ""
        echo "=== Rules ==="
        install_dir_additive "$QG_PLUGIN/rules" "$CONFIG_DIR/rules" "rules"
    fi

    else
        echo ""
        echo "=== Capabilities ==="
        echo "  [skipped] Skills, agents, hooks, and rules (use --capabilities to include)"
    fi

    # ---- B7. Pattern overlays — harness-level parts (skills, rules, AGENTS.md fragments) ----
    for pat in "${PATTERNS[@]+"${PATTERNS[@]}"}"; do
        PAT_DIR="$TEMPLATE_DIR/patterns/$pat"
        PAT_PLUGIN="$(get_pattern_plugin "$pat")"
        echo ""
        echo "=== Pattern: $pat ($CURRENT_HARNESS_LABEL) ==="

        # Pattern AGENTS.md fragment → append to harness AGENTS.md
        if [[ -f "$PAT_DIR/AGENTS.md" ]]; then
            if [[ -f "$AGENTS_DST" ]] && grep -qF "<!-- Pattern overlay: $pat -->" "$AGENTS_DST" 2>/dev/null; then
                echo "  [skip] pattern AGENTS.md sections for '$pat' (already appended)"
                SKIPPED=$((SKIPPED + 1))
            elif [[ -f "$AGENTS_DST" ]] && ! $DRY_RUN; then
                {
                    echo ""
                    echo "<!-- Pattern overlay: $pat -->"
                    python3 -c "
import sys
text = open(sys.argv[1], encoding='utf-8').read()
print(text.replace('{{PROJECT_NAME}}', sys.argv[2]), end='')
" "$PAT_DIR/AGENTS.md" "$PROJECT_NAME"
                } >> "$AGENTS_DST"
                echo "  [appended] pattern AGENTS.md sections"
                MERGED=$((MERGED + 1))
            elif $DRY_RUN; then
                echo "  [dry-run] Would append pattern AGENTS.md sections"
                MERGED=$((MERGED + 1))
            fi
        fi

        # Pattern skills and rules (require --capabilities)
        if $CAPABILITIES; then
            PAT_SKILLS_DIR="${PAT_PLUGIN:+$PAT_PLUGIN/skills}"
            PAT_SKILLS_DIR="${PAT_SKILLS_DIR:-$PAT_DIR/skills}"
            if [[ -d "$PAT_SKILLS_DIR" ]]; then
                for skill_dir in "$PAT_SKILLS_DIR"/*/; do
                    [[ -d "$skill_dir" ]] || continue
                    skill_name="$(basename "$skill_dir")"
                    dst="$CONFIG_DIR/skills/$skill_name"
                    if [[ -d "$dst" ]] && ! $FORCE; then
                        echo "  [skip] pattern skill: $skill_name (already exists)"
                        SKIPPED=$((SKIPPED + 1))
                    else
                        if $DRY_RUN; then
                            echo "  [dry-run] Would install pattern skill: $skill_name"
                            INSTALLED=$((INSTALLED + 1))
                        else
                            mkdir -p "$dst"
                            if compgen -G "$skill_dir"/* > /dev/null 2>&1; then
                                cp -R "$skill_dir"/* "$dst/"
                            fi
                            echo "  [installed] pattern skill: $skill_name"
                            INSTALLED=$((INSTALLED + 1))
                        fi
                    fi
                done
            fi

            PAT_RULES_DIR="${PAT_PLUGIN:+$PAT_PLUGIN/rules}"
            PAT_RULES_DIR="${PAT_RULES_DIR:-$PAT_DIR/rules}"
            if $SUPPORTS_RULES && [[ -d "$PAT_RULES_DIR" ]]; then
                install_dir_additive "$PAT_RULES_DIR" "$CONFIG_DIR/rules" "pattern rules"
            fi
        fi
    done
done

# ---- Summary ----
echo ""
echo "============================================================"
echo "  Summary"
echo "============================================================"
echo "  Installed: $INSTALLED"
echo "  Merged:    $MERGED"
echo "  Skipped:   $SKIPPED"
echo ""

if ! $DRY_RUN && [[ $INSTALLED -gt 0 || $MERGED -gt 0 ]]; then
    STEP=1
    echo "Next steps:"
    echo "  $STEP. Review and customize $TARGET_DIR/AGENTS.md"
    echo "     (look for <!-- CUSTOMIZE --> markers)"
    STEP=$((STEP + 1))
    echo "  $STEP. Update the test framework references in the Testing Mandate section"

    for h in "${HARNESSES[@]+"${HARNESSES[@]}"}"; do
        resolve_harness_config "$h" "$TARGET_DIR"
        STEP=$((STEP + 1))
        echo "  $STEP. Review $CONFIG_DIR/AGENTS.md for $h harness config"
        if $SUPPORTS_SETTINGS; then
            STEP=$((STEP + 1))
            echo "  $STEP. Review $CONFIG_DIR/settings.json hook paths"
        fi
    done

    if ! command -v pre-commit &>/dev/null; then
        STEP=$((STEP + 1))
        echo "  $STEP. Install pre-commit: pip install pre-commit && pre-commit install"
    fi
    if $HOOKS_INSTALLED; then
        echo ""
        for h in "${HARNESSES[@]+"${HARNESSES[@]}"}"; do
            case "$h" in
                cursor|copilot)
                    echo "Reload the $( [[ "$h" == "cursor" ]] && echo "Cursor" || echo "Copilot" ) window (Cmd+Shift+P → 'Developer: Reload Window') to activate hooks."
                    echo "  Hook scripts take effect immediately; the reload applies to hooks.json config changes."
                    ;;
                factory)
                    echo "Restart Factory Droid to activate hooks."
                    ;;
                claude)
                    echo "Claude Code picks up hooks automatically from settings.json."
                    ;;
            esac
        done
    fi
fi

if $DRY_RUN; then
    echo "(Dry run — no changes were made)"
fi

trap - EXIT
