# Pull Protocol

This protocol handles read-only context pulls through the REST API client.
Shared artifact ordering, quality verdicts, blocking gap rules, and the
execution-state boundary are defined by:

- `plugins/8090-pdlc-artifacts/references/work-order-context-assembly.md`
- `plugins/8090-pdlc-artifacts/references/work-order-context-adapter-contract.md`
- `plugins/8090-pdlc-artifacts/references/work-order-context-quality-rules.md`
- `plugins/8090-extension-ui/references/context-assembly-rest-adapter.md`

`pull WO-<n>` loads and summarizes remote context. `implement/work on WO-<n>`
uses shared context assembly to write durable per-WO execution state before
planning and implementation.

## Steps

0. **Verify project context**: conversation must have an active `project_uuid`.
   If not established → run the [Project Initialization Protocol](8090-project-init.md) first.
   Follow the Out-of-Band Resolution Protocol (in SKILL.md) without a project UUID.
1. **Parse WO reference** from user input (e.g., "pull WO-42" → 42). Accepted
   reference forms are defined by the shared context assembly protocol.
2. **Preflight**: REST client must be GREEN. Playwright not required.
3. **Dispatch subagent** (if available: Task tool or equivalent subagent mechanism) — see Subagent Prompt below. If subagent dispatch is not available in the current harness, execute the pull steps inline in the current session.
4. **Inject platform constraints** (conditional) — see keyword scan below.
5. **Inject extended references** (conditional) — deeper context for specific subsystems.
6. **Present summary**: artifact list with type, title, line count, scaffolded warnings.
   When the pulled work order includes **parent/child** metadata or **dependency**
   fields (**Blocked by** / **Blocking** in the product, or API equivalents),
   surface **`parent_id`** (or equivalent) and dependency status in the summary
   and in any downstream context you attach to the session.

## Subagent Prompt

> **Role**: PDLC context fetcher for 8090 Software Factory.
>
> **Process**:
> 1. Resolve the Work Order through the REST adapter. Use
>    `list_work_orders_grouped()` for number/title matches, `get_work_order()`
>    for UUIDs, and `get_work_order_detail()` as the canonical detail read.
>    Extract blueprint links from `linked_contexts` where
>    `context_type == "blueprint"`. The legacy `blueprint_id` field
>    on the planner endpoint is deprecated (returns `null` as of v0.31.0).
>    Error if WO not found.
>    **v0.29.0+**: The work order payload may include **parent/child** metadata
>    and **dependency** fields. Carry these through in frontmatter or adjacent
>    notes when present (read-only — do not fabricate relationships).
> 2. **Blueprint**: Extract `context_entity_id` from `linked_contexts`
>    where `context_type == "blueprint"`. If found →
>    `get_blueprint(blueprint_id=<context_entity_id>)`.
>    Else → search `list_blueprints()` output by WO title keywords. Ambiguous
>    matches are blocking gaps for implementation.
>    Extract `feature_id` and `feature_name` from metadata.
>    **Sanitize**: When writing blueprint content to disk, apply
>    `sanitize_api_markdown(data["content_markdown"], doc_prosemirror=data.get("content_prosemirror"))`
>    *(v0.31.0+: GET blueprint responses use `content_markdown` / `content_prosemirror`. The `doc_prosemirror=` kwarg name on `sanitize_api_markdown` itself is unchanged — it accepts whichever ProseMirror dict you have.)*
>    to fix server-side serialization artifacts (escaped heading numbers, empty link URLs).
> 3. **Requirement**: Extract `context_entity_id` from `linked_contexts`
>    where `context_type == "requirement"` and call `get_requirement()`.
>    If links are missing, search by `feature_name` (NOT `feature_id` —
>    different entities) using `list_requirements_tree()` or existing search
>    helpers. Ambiguous matches are blocking gaps for implementation.
>    Note: filter uses lowercase ("feature") but response returns uppercase ("FEATURE").
> 4. **Artifacts** (optional): `list_artifacts(name=<keywords>)`,
>    `get_artifact()`, then `download_artifact()` for text-readable ones
>    (`supported_by_agent: true` or equivalent metadata).
> 5. **Overview docs** (optional): For cross-cutting WOs, also fetch "Business Problem"
>    and "Technical Requirements" overview docs.
>
> **Return format**: `ARTIFACTS_START` / `ARTIFACTS_END` wrapper. Each artifact has
> YAML frontmatter (`type`, `subtype`, `title`, `id`, `total_lines`, `quality`,
> `provenance`). Strict PDLC dependency order is the shared order:
> requirement -> blueprint -> work_order -> artifacts.
>
> **Quality**: Apply the shared quality rules from
> `work-order-context-quality-rules.md`. Do not use a UI-only scaffold threshold.
>
> **Errors**: Include `type: error` entry; continue fetching remaining artifacts.
> Return FULL raw content. No summarizing. READ-ONLY.

## Platform Constraints Injection (Step 4)

Keyword scan (case-insensitive) against blueprint + WO content:
```python
PLATFORM_KEYWORDS = re.compile(
    r"(?i)\b(lambda|step.?function|ecs|fargate|sqs|sns|dynamodb|s3"
    r"|workflow|orchestration|queue|event.?driven|pipeline|worker.?pool"
    r"|logging|telemetry|trac(?:e|ing)|audit|correlation"
    r"|intake|extraction|enrichment|validation.?gate|export|dead.?letter|dlq)\b"
)
```
If match and `references/8090-platform-constraints.md` exists in the plugin →
read and append to output. If the file does not exist → skip silently.

## Extended References Injection (Step 5)

If the project maintains extended reference mappings, keyword-scan blueprint
and work order content and inject matching references. Define mappings in a
project-level config (e.g., a `pdlc-references.json` or equivalent in the
project root). Default: skip silently if no mappings configured.

## Summary Format

```
Source: REST API → project {project_uuid}
Preflight: {GREEN/YELLOW/RED} | Liveness: {verified/unverified}

Loaded {N} artifacts for WO-{number}:
  1. [REQ] {title} ({lines} lines) [scaffolded if applicable]
  2. [BP]  {title} ({lines} lines)
  3. [WO]  WO-{N}: {title} ({lines} lines, impl plan: {file_count} files)
  4. [ART] {filename} ({lines} lines)
  5. [CTX] Platform Constraints (triggered by: {keywords})
  6. [EXT] {ref_name} (triggered by: {keywords})
Context is primed. Ready to implement.
```

Use "Context loaded with blocking gaps" instead of "Context is primed" when the
shared quality rules report missing, scaffolded, ambiguous, or provenance-less
sources that block implementation.

When boot has not been run or liveness is unverified:
```
Source: REST API — WARNING: project identity unverified
Boot: not run | Liveness: unchecked
```

Scaffolded warning: "Note: {title} contains only template boilerplate.
Consider populating in 8090 before relying on it."

**v0.29.0+ (work order line)**: When the API returns them, extend the WO summary
line (or add a sub-bullet) with **`parent_id`** / parent context and **dependency
status** (what blocks this WO and what it blocks). Omit if not present.

**v0.29.0+ (phases)**: Phase configuration for the project may include **start
and end dates** per phase. If you fetch phase configuration as part of pull
context, mention those date ranges when the API returns them.

## Error Handling

| Error | Response |
|-------|----------|
| WO not found | "Work Order {N} not found. Verify in 8090 Work Orders." |
| No WOs exist | "No Work Orders found. Create in Work Orders or use Blueprints extraction (legacy: Foundry's 'Extract Work Orders')." |
| Partial failure | Show loaded artifacts + list failures |
| REST auth failed | Trigger re-auth flow (Preflight Protocol) |
