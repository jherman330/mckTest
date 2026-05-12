# 8090-extension-mcp

Work order execution pipeline powered by the 8090 MCP server. This plugin
provides progressive-disclosure orchestration for implementing work orders
end-to-end — from context gathering through implementation to lessons
learned.

## What This Plugin Does

When an engineer says "implement WO-109 and WO-110", this plugin:

1. Resolves work order references via the 8090 MCP server
2. Delegates upstream context ordering, quality checks, and state templates to
   `pdlc-8090-context-assembly`
3. Gathers and de-duplicates requirements and blueprints through the MCP adapter
4. Analyzes the local codebase against each work order's scope
5. Produces a file-level action plan
6. Pauses for human approval (coherence gate)
7. Hands the locked plan to the local PDCA / quality-gate execution protocol
8. Generates a structured lessons-learned report

The pipeline applies the Focus Model's progressive disclosure principle —
each stage builds on verified understanding from the previous stage.

## How It Differs from 8090-extension-ui

| Concern | `8090-extension-ui` | `8090-extension-mcp` |
|---------|------------------------|----------------------|
| Transport | REST API client + Cognito auth | 8090 MCP server (no bootstrap needed) |
| Direction | Bidirectional sync (pull + push) | Read context → implement locally |
| Scope | All 82 API operations | Work order execution workflow only |
| Output | PDLC artifacts in 8090 | Implemented code + lessons learned |
| Dependency | Standalone primary transport | Standalone primary transport; may hand off to `8090-extension-ui` only when the user explicitly accepts dual-transport sync |

## Relationship to Generic Quality Gates

`8090-extension-mcp` owns the 8090-specific parts of execution: resolving Work
Orders, gathering upstream Requirements and Blueprints, maintaining per-WO
execution state, and updating 8090 status when appropriate.

Generic PDLC quality plugins own the local implementation discipline: PDCA,
tests, acceptance gates, drift checks, review rounds, and git safety. Once the
8090 context and implementation plan are locked, implementation should follow
the installed generic quality-gate protocol rather than duplicating it here.

## Installation

```bash
./plugins-install.sh 8090-extension-mcp [--cursor|--copilot]
```

## Prerequisites

- The 8090 MCP server must be configured and available in the agent's
  tool context
- `8090-pdlc-artifacts` must be installed. This plugin uses its artifact
  methodology, shared Work Order context assembly protocol, durable state
  templates, and `pdlc-8090-content-verification` review gate during normal
  work order execution.
- Exactly one primary 8090 integration transport should be active for normal
  use. If post-implementation sync requires the REST client from
  `8090-extension-ui`, ask the user to accept that dual-transport workflow
  before writing back to 8090.

## Skills

| Skill | Purpose |
|-------|---------|
| `pdlc-8090-execute` | End-to-end work order execution pipeline with progressive disclosure |

## Integration Policy

This plugin is one of three primary 8090 integration levels:

- `8090-extension-mcp` for MCP-backed work order execution
- `8090-software-factory-api` for the official OpenAPI-described external API
- `8090-extension-ui` for the deepest UI backend API integration

Install only one primary integration plugin in a consuming project unless the
user explicitly accepts the coupling. The `8090-pdlc-artifacts` plugin is a
required methodology/artifact companion for this MCP execution workflow and may
be installed alongside one primary transport plugin.

## Trigger Phrases

| Say This | What Happens |
|----------|-------------|
| "implement WO-109" | Execute the full pipeline for one work order |
| "work on WO-109 and WO-110" | Multi-WO pipeline with parallel context gathering |
| "start work order 42" | Same as above |
| "execute these work orders" | Resolve from context and execute |
| "let's work on the session hooks" | Description-based resolution with confirmation |

## PDLC Documentation

| Stage | Path |
|-------|------|
| Requirements | `docs/pdlc/plugins/8090-extension-mcp/requirements/` |
| Blueprints | `docs/pdlc/plugins/8090-extension-mcp/blueprints/` |
