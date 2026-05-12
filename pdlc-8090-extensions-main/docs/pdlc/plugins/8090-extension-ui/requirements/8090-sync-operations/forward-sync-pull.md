# Feature: Forward Sync (Pull)

## Summary

Fetch a work order and its full upstream PDLC knowledge chain (requirement
→ blueprint → work order → artifacts) from 8090 Software Factory into the
agent's conversation context, preserving dependency order and injecting
platform constraints when relevant.

## Problem

Agents implement work orders from compressed summaries without the full PDLC
knowledge chain. This causes implementation drift that is only discovered
during review. Manual copy-paste from the 8090 browser UI burns time and
loses structural relationships between artifacts.

## Functional Requirements

### FR-1: Work Order Fetch

Given a work order number (e.g., "pull WO-42"), the skill shall:

1. Parse the WO number from user input
2. Call `read_work_order` via REST API with `include_implementation_plan=true`
3. Extract `blueprint_id` and `feature_id` from the response

### FR-2: Upstream Chain Resolution

Starting from the work order, the skill shall resolve the full chain:

1. **Blueprint** — Read by `blueprint_id` if present; otherwise search by
   WO title keywords and select the best match
2. **Requirement** — Search by `feature_name` (not `feature_id`) via
   `list_requirements`, then `read_requirement`
3. **Artifacts** — Optional: `list_artifacts` by keyword, read text-readable
   ones
4. **Overview docs** — Optional: fetch "Business Problem" and "Technical
   Requirements" for cross-cutting WOs

### FR-3: Dependency Order

Artifacts shall be returned in strict PDLC dependency order:
requirement → blueprint → work_order → artifacts → platform constraints →
extended references.

### FR-4: Quality Assessment

Each artifact shall be tagged with a quality indicator:

- `scaffolded` — fewer than 10 lines or contains template placeholders
  (`REQ-XXX-001`, `[role]`, `[perform action]`)
- `populated` — substantive content

Scaffolded artifacts shall emit a warning: "Contains only template
boilerplate. Consider populating in 8090 before relying on it."

### FR-5: Platform Constraints Injection

A keyword scan (case-insensitive) shall be applied to blueprint and WO
content. If platform-relevant terms are detected (lambda, step function,
ECS, SQS, DynamoDB, etc.), `references/8090-platform-constraints.md` is
appended to the output. No match → skip silently.

### FR-6: Extended References Injection

Pattern-matched references for observability, event workflows, and
framework selection shall be injected when blueprint content matches
specific keyword patterns.

### FR-7: Subagent Dispatch

The pull operation shall be dispatched as a subagent to keep API call output
out of the main conversation context. The subagent returns full raw
content — no summarizing.

### FR-8: Summary Format

After loading, the skill shall present a structured summary:

```
Source: REST API → project {uuid}
Boot: resolved | Preflight: GREEN | Liveness: verified

Loaded {N} artifacts for WO-{number}:
  1. [REQ] {title} ({lines} lines) [scaffolded if applicable]
  2. [BP]  {title} ({lines} lines)
  3. [WO]  WO-{N}: {title} ({lines} lines, impl plan: {file_count} files)
Context is primed. Ready to implement.
```

### FR-9: Error Handling

| Error | Response |
|-------|----------|
| WO not found | "Work order {N} not found. Verify in 8090 Planner." |
| No WOs exist | "No work orders found. Create in Planner." |
| Partial failure | Show loaded artifacts + list failures |
| REST auth failed | Trigger re-auth flow |

## Acceptance Criteria

- [x] Pull fetches WO + blueprint + requirement in dependency order
- [ ] Scaffolded artifacts are tagged and warned
- [ ] Platform constraints inject when keywords match
- [x] Partial failures show loaded artifacts alongside error details
- [x] Summary includes boot status, preflight, and liveness
