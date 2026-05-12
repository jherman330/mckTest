# Feature: Agent-Driven Plugin Installer Skill

## Summary

The plugin installer skill (`.agents/skills/pdlc-plugin-installer/SKILL.md`)
maps natural-language requests directly to `plugins-install.sh` and
`plugins-status.sh` flags. It uses intent inference first, asks only when
inputs are ambiguous, and relies on script-level validation for prerequisites,
dependency ordering, and conflict handling.

## Problem

Without a skill wrapper, users must remember platform/scope flag combinations
and error-recovery patterns for install, uninstall, and refresh operations.
The feature standardizes this interaction so common requests execute with 0-1
clarifications.

## Personas

- **Agent Operator** — Uses conversational requests to manage plugin lifecycle
- **Platform Administrator** — Uses dry-run and verification commands to audit state

## Functional Requirements

### FR-1: Intent Inference to CLI Mapping

The skill shall infer the operation and flags directly from user language
without requiring a fixed wizard sequence.

- "install X for cursor" -> `X --cursor`
- "install X for this project" -> `X --project .`
- "update X" -> `X --reinstall`
- "uninstall X" -> `X --uninstall`
- "install all" -> `--all`

### FR-2: Ambiguity-Only Clarification

When harness, scope, or project path are ambiguous, the skill shall ask one
targeted clarification before executing. If intent is clear, it shall execute
immediately.

### FR-3: Script-Delegated Validation

The skill shall rely on `plugins-install.sh` for prerequisite checks,
dependency ordering, and conflict detection instead of duplicating that logic
inside the skill.

### FR-4: Platform Defaults and Rules

- Default harness is Droid user-level.
- Cursor installs default to file-copy mode unless `--symlink` is requested.
- Copilot installs are project-level; when `--copilot` is inferred without a
  project, the skill shall add `--project .`.

### FR-5: Error Recovery Table

The skill shall map known script error patterns to corrective next actions.

| Error Condition | Response |
|----------------|----------|
| Plugin not found | Show available plugins and re-ask |
| User-level conflict | Offer uninstall-first flow |
| Non-symlink/file conflict | Offer `--force` or `--reinstall` |
| Missing prerequisites | Point to `setup.sh` and unmet tools |
| Missing plugin dependency | Suggest installing dependency or `--all` |

### FR-6: Out-of-Scope Redirects

The skill shall redirect unsupported flows with explicit messaging.

- Marketplace installs -> not yet available
- Plugin creation -> redirect to `plugin-builder` skill
- Arbitrary URL installs -> register via 3rd-party flow (planned)

### FR-7: Post-Action Guidance

After install/uninstall, the skill shall provide harness-specific reload/restart
guidance and note hook behavior differences (script effects vs. config reload).

## Non-Functional Requirements

- **Efficiency**: Common intents should execute with minimal turns.
- **Determinism**: Identical intents should map to identical flag combinations.
- **Maintainability**: Business logic remains in shell/Python install scripts.

## Acceptance Criteria

- [ ] Clear install/uninstall/update/list requests execute without wizard prompts
- [ ] Ambiguous requests trigger targeted clarification
- [ ] Copilot requests auto-apply project scope when missing
- [ ] Script validation errors are mapped to actionable responses
- [ ] Cursor default install behavior is documented as file-copy with symlink opt-in
