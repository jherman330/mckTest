# pdlc-subagent-artifacts — Development Guardrails

## Plugin Purpose

This plugin is a lightweight, subagent-native companion to `pdlc-artifacts`.
It keeps the brownfield principle that code is ground truth, but changes the
execution shape from one heavy sequential skill chain to a coordinator plus
narrow read-only workers.

## Authoring Principles

- Keep coordinator instructions short. The coordinator decides scope, fans out
  workers, merges reports, and asks the human before writing final artifacts.
- Keep workers read-only by default. Workers gather evidence and return
  structured reports; they do not edit repository files.
- Prefer change-level or slice-level work over whole-repo passes.
- Require source evidence for every claim that will be synthesized into an
  artifact.
- Run a skeptic worker before treating generated documentation as trustworthy.
- Add new worker roles only when they remove real coordinator complexity.

## Relationship to pdlc-artifacts

This plugin may reference `pdlc-artifacts` templates and conventions when
installed together, but it must remain useful without loading the full
`pdlc-artifacts` methodology into every worker context.

## Testing

This plugin is currently instruction-only. If validators or scripts are added,
place code under `lib/` and tests under `lib/tests/` using pytest fixtures.
