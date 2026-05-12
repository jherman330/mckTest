# Subagent Contracts

## Worker Roster

| Worker | Use When | Owns |
|---|---|---|
| `code-inventory` | Starting a slice or refreshing scope | Entry points, modules, tests, config, external systems |
| `behavior-extraction` | Deriving requirements from existing code | Observable behavior, REQ/AC candidates, edge cases |
| `architecture-extraction` | Deriving specifications from existing code | Containers, components, contracts, data shapes |
| `traceability` | Checking artifact claims against source evidence | Evidence links and traced/partial/unverified/refuted status |
| `skeptic` | Reviewing provisional docs or worker reports | Contradictions, invented claims, missing evidence |
| `hygiene` | Before finalizing docs | IDs, links, naming, duplicate or orphaned references |
| `work-item-planning` | Planning a brownfield change | Atomic work items from approved current-state docs and change delta |

## Worker Prompt Contract

### Set once per droid

Every worker droid system prompt must include these stable constraints:

- Read-only: no file edits, shell commands, commits, branches, or final
  artifact creation.
- Do not invent claims.
- Prefer concise evidence over broad summaries.
- Use Worker Report v1 exactly.

### Set per invocation

The coordinator sends only variable task context:

```markdown
Role: <worker-name>
ID prefix: <role-prefix>
Goal: <specific investigation>
Docs root: <docs-root or "none">
Source roots: <paths>
Slice: <slice name/path or "proposed">
Code anchors: <paths/globs>
Inputs: <artifact paths, change intent, or prior worker reports>
```

## Worker Report v1

Workers return Markdown using this exact top-level shape:

```markdown
<!-- schema: worker-report/v1 -->
## Summary
<3-6 bullets, only high-signal findings>

## Claims
| ID | Claim | Evidence | Status |
|---|---|---|---|
| <role-prefix>-001 | <claim> | `<path>` lines <start>-<end> | <traced|partial|unverified|refuted> |

## Risks
- <risk or "None">

## Open Questions
- <question or "None">

## Suggested Next Workers
| Worker | Slice / Scope | Reason | Priority |
|---|---|---|---|
| <worker-name or "None"> | <paths/globs or "None"> | <one-sentence reason> | high|medium|low |
```

## Status Rules

- `traced`: direct file/line evidence supports the claim.
- `partial`: some evidence exists, but a human or follow-up worker must confirm.
- `unverified`: no evidence was found in the searched anchors.
- `refuted`: source evidence contradicts the claim.

Use `partial` instead of broad speculation. Do not synthesize `unverified`
claims as current-state fact. Never synthesize `refuted` claims.

## Claim IDs

Workers use role-prefixed IDs so reports can be merged without renumbering:

| Worker | ID prefix |
|---|---|
| `code-inventory` | `CI` |
| `behavior-extraction` | `BE` |
| `architecture-extraction` | `AE` |
| `traceability` | `TR` |
| `skeptic` | `SK` |
| `hygiene` | `HY` |
| `work-item-planning` | `WI` |

## Merge Rules

The coordinator merges worker reports using these rules:

1. Prefer claims with direct source evidence over narrative summaries.
2. If two workers conflict, keep both claims and send the conflict to the
   `skeptic` worker. Do not spawn additional extractor workers to break the
   tie; that creates more conflicts to merge.
3. Do not synthesize `partial` claims as fact. Mark them explicitly.
4. Drop `unverified` claims from current-state artifacts unless they explain a
   known gap. Block `refuted` claims from synthesis.
5. Keep final artifacts smaller than the worker reports that produced them.

## Persistence

Worker reports are an audit trail. Before merging, the coordinator must
persist each report to:

```text
<docs-root>/_workers/<YYYYMMDD_HHMM>-<slice>-<role>.md
```

The `skeptic` worker reads these reports alongside merged claims or draft
artifacts. A resumed session reads the most recent `<docs-root>/_workers/RUN.md`
and the persisted reports before continuing.

After each tier, update `<docs-root>/_workers/RUN.md` with:

- `tier_completed`
- `workers_run`
- `pending_workers`
- `human_decisions_needed`
- `report_paths`
