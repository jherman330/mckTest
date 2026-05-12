# 8090 PDLC Artifacts — Agent Guardrails

## Plugin Purpose

This plugin provides 8090 artifact authoring workflows: skills for authoring
requirements, blueprints, and work orders, plus references (templates,
examples, syntax guide, traceability guides) that define artifact structure.

## Artifact Authoring Guardrails

### Draft Before Commit

All artifact authoring follows a draft-review-approve cycle:

1. Write draft to `.agents/work/YYYYMMDD_HHMM-<type>-<slug>.md`
2. Present draft to user for review
3. On approval, write to final destination (local file or push to 8090)

Never write directly to `docs/pdlc/` or push to 8090 without user approval.

### Requirements Are Implementation-Agnostic

Requirements (FRDs) define WHAT and WHY, never HOW. If you find yourself
writing class names, API endpoints, or database schemas in a requirement,
stop — that content belongs in a blueprint.

### Blueprints Are Code-Grounded

Blueprints must reference real components and types from the codebase.
`#ComponentName` mentions should correspond to actual runtime components.
`` `ElementName` `` mentions should correspond to actual schemas, types,
or models. Architecture fiction (components that sound good but don't exist
in code) is the primary failure mode.

### Work Orders Are Atomic

Each work order does ONE thing. Apply this test: "Can I describe this work
order in one sentence without using 'and' or 'also'?" If not, split it.

### Read Before Write

- Read upstream requirements before authoring a blueprint
- Read the blueprint before generating work orders
- Read existing 8090 content before pushing local changes
- Read existing local files before pulling from 8090

### Traceability for Reverse Engineering

When extracting documentation from existing code (brownfield), every
significant claim must link back to source code evidence. Use the
traceability guides in `references/traceability/` and mark entries with
validation status prefixes (TRACED / PARTIAL / UNTRACED).

### Skeptic Pass Is Mandatory

First-pass documentation is provisional. Perform a second reverse-engineering
pass in skeptic mode before relying on extracted docs. Challenge every major
claim against the codebase; fix or delete what does not hold.

## Testing

- All tests must pass before implementation work is considered complete.
  This includes pre-existing failures — if the suite is red when you
  start, fix it first.
- Use pytest fixtures, not unittest.
- Mock external dependencies — never make real calls in tests.
- Test both success and failure paths for any validation logic.

## Scope Discipline

When authoring PDLC artifacts:

- Implement ONLY what is explicitly requested
- Do not add "helpful" improvements to documents not in scope
- When you find improvements needed in adjacent documents, log them in
  `.agents/work/` — do not implement
- One vertical slice per authoring session

## Plugin Structure

```
8090-pdlc-artifacts/
  README.md                     # Human-facing overview
  AGENTS.md                     # This file — agent guardrails
  skills/                       # Agent skills
    pdlc-8090-pdlc/SKILL.md         # Pipeline overview + phase descriptions
    pdlc-8090-requirements/SKILL.md # Requirements authoring + push/pull
    pdlc-8090-blueprints/SKILL.md   # Blueprint authoring + push/pull
    pdlc-8090-work-orders/SKILL.md  # Work order decomposition + push/pull
    pdlc-8090-content-verification/SKILL.md # Generated content verification
  references/                   # Methodology reference material
    methodology.md              # Document taxonomy + conventions
    syntax-guide.md             # Mention syntax + ID conventions
    agent-roles/                # 8090 settings configuration content
    templates/                  # 7 document templates
    examples/                   # 4 worked e-commerce examples
    traceability/               # 2 traceability guides
    project-governance/         # ADR template and governance references
  docs/                         # Human-facing documentation
    getting-started.md          # End-to-end workflow guide
    prompt-recipes.md           # Copy-paste prompts for each stage
```

## When Things Go Wrong

### API Calls Fail
- 401/403 → credential issue. Direct user to re-run `pdlc-8090-sync`
  bootstrap. See error recovery in the `pdlc-8090-sync` skill.
- 404 → artifact doesn't exist. If listing returns empty, the project
  may be new (expected) or the project UUID may be wrong.
- 5xx → server issue. Retry once after 3 seconds. If still failing,
  inform the user.
- Empty results from list calls → may mean no artifacts exist yet
  (expected for new projects). Tell the user.

### Local Directories Don't Exist
- If `docs/pdlc/` or its subdirectories don't exist, create them.
- If `.agents/work/` doesn't exist, create it with a `.gitignore`
  containing `**/*`.

### User Rejects a Draft
- Ask what needs to change. Revise and re-present.
- Do not discard work unless the user explicitly asks.
- If the user rejects a push, the local file stays as-is.

### Unmatched Artifacts During Push/Pull
- 8090 artifacts with no local match: inform the user, list them,
  ask if they want to pull them down.
- Local files with no 8090 match: inform the user, offer to push
  as new artifacts or skip.

### Merge Conflicts
- When inference-based merge encounters a genuine contradiction,
  present both versions with context and let the user decide.
- Never silently pick one side.

## Relationship to Other Plugins

- **8090-extension-ui** *(optional companion, not a dependency)* —
  Provides the REST API client (`api_client_8090.py`), `ArtifactWriter`,
  search helpers, SSE parser, and session bootstrap. When installed, the
  `pdlc-8090-sync` skill from that plugin enables 8090 push/pull
  operations. Without it, all workflows operate on local PDLC files
  only — 8090 is a collaboration surface, not a requirement.
- **8090-software-factory-api** *(optional companion, not a dependency)* —
  Owns API-key authenticated sync against the documented external API.
- **8090-extension-mcp** *(optional companion, not a dependency)* —
  Owns MCP-backed work order execution.
- **pdlc-plugin-installer** — Use to install/uninstall this plugin across
  harness configurations.
