# ADR-004: Skill-Driven Agent Interaction over Direct Script Invocation

## Status

Accepted

## Context

Plugin management operations (install, uninstall, list) can be performed
by agents in two ways:

1. **Direct script invocation**: The agent calls the shell scripts directly,
   parsing flags and output ad-hoc
2. **Skill-mediated interaction**: A dedicated skill document defines
   structured flows, prompts, subagent dispatch, and error recovery

## Decision

Wrap all plugin management operations in the `pdlc-plugin-installer` skill.
Agents should use the skill rather than invoking scripts directly.

## Rationale

- **Structured user interaction**: The skill uses `AskUser` with predefined
  options for platform, scope, and dry-run choices. This prevents free-text
  ambiguity and ensures the agent collects all required parameters.
- **Prerequisite surfacing**: The skill reads the plugin's README for
  prerequisite sections before installation, a step that direct invocation
  would skip or implement inconsistently.
- **Python dependency detection**: Post-install dependency scanning is
  orthogonal to the install script itself. The skill orchestrates it as a
  parallel subagent, offering `uv sync` or `pip install` based on available
  tooling.
- **Error recovery**: The skill's error recovery table maps script output
  patterns to actionable responses, converting opaque exit codes into
  guided recovery flows.
- **Token efficiency**: Parallel subagent dispatch keeps scanning output
  out of the main conversation context, reducing token usage.

## Consequences

- **Skill maintenance**: The skill must be updated when the install script
  adds new flags or error conditions.
- **Harness dependency**: The skill requires the host agent to support the
  `Task` tool for parallel subagent dispatch. Agents without this
  capability would need a sequential fallback.
- **Direct invocation still works**: The shell scripts remain usable
  standalone for automation, CI, or users who prefer the command line.
