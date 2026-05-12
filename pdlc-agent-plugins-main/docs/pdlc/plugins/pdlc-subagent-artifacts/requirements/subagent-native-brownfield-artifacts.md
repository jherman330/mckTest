# Subagent-Native Brownfield Artifacts Requirements

## Problem

The existing brownfield artifact workflow is trustworthy but heavy for agent
execution. A single coordinator often has to load broad methodology references,
inspect many source areas, synthesize artifacts, and review its own claims in
one long context. Teams need a lighter workflow that preserves code-grounded
PDLC discipline while allowing narrow evidence-gathering agents to run in
parallel.

## Users

- Repository maintainers documenting existing codebases.
- Engineers comparing single-agent and subagent-native brownfield workflows.
- AI coding agents that need compact, auditable evidence reports before
  synthesizing Product, Design, or Implementation artifacts.

## Scope

This feature introduces a standalone `pdlc-subagent-artifacts` plugin. It
works with local source roots and local documentation files. It does not
replace `pdlc-artifacts`; it provides a lighter coordinator-plus-workers
execution model that can be used alongside it.

## Functional Requirements

### REQ-SBA-001: Thin brownfield coordination

The plugin shall provide a coordinator skill that scopes a brownfield task,
selects narrow worker roles, merges worker reports, and synthesizes only the
requested artifacts.

Acceptance criteria:

- AC-SBA-001.1: The coordinator separates independent parallel workers from
  workers that require merged output from earlier tiers.
- AC-SBA-001.2: The coordinator bounds worker fan-out so worker suggestions
  cannot recursively spawn unbounded follow-up work.
- AC-SBA-001.3: The coordinator supports a sequential role-isolated fallback
  for harnesses without native subagent support.

### REQ-SBA-002: Narrow read-only workers

The plugin shall provide reusable worker contracts and installable worker
roles for focused evidence gathering.

Acceptance criteria:

- AC-SBA-002.1: Worker roles are read-only and do not create final artifacts.
- AC-SBA-002.2: Worker reports use a structured schema with role-prefixed
  claim IDs, source evidence, and explicit evidence status.
- AC-SBA-002.3: Worker reports distinguish supported, uncertain, missing, and
  contradicted evidence.

### REQ-SBA-003: Auditability and resumability

The plugin shall preserve worker reports and run progress outside conversation
history.

Acceptance criteria:

- AC-SBA-003.1: The coordinator persists each worker report before merging it.
- AC-SBA-003.2: The coordinator maintains a run checkpoint with completed
  tiers, worker reports, pending workers, and human decisions needed.
- AC-SBA-003.3: A skeptic worker can review both merged artifacts and the raw
  worker reports that produced them.

### REQ-SBA-004: Lightweight measurement

The plugin shall expose enough run metrics to evaluate whether subagent
coordination reduced context load.

Acceptance criteria:

- AC-SBA-004.1: Coordinator output includes workers spawned, reports persisted,
  report length, final artifact length, and compaction ratio.
- AC-SBA-004.2: Worker guidance discourages broad full-file reads and generated
  or vendored paths unless explicitly assigned.

## Non-Goals

- Replacing the full `pdlc-artifacts` methodology and templates.
- Adding runtime code or external SaaS dependencies.
- Giving worker agents write access to repository files.
- Generating traceability matrices or work items unless explicitly requested.

## Success Measures

- The plugin installs cleanly for Cursor and Droid project-level installs.
- A user can run a side-by-side brownfield comparison without reading the old
  generated docs until after new artifacts are produced.
- Worker reports remain auditable and resumable from local files.
