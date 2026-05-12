# Work Order Context Quality Rules

These rules classify Work Order context sources before an agent relies on them
for implementation. They intentionally apply across MCP and REST transports so
quality decisions do not drift between plugins.

## Quality Verdicts

| Verdict | Meaning |
|---------|---------|
| `populated` | Source has enough specific content to support implementation decisions. |
| `scaffolded` | Source appears to be a template, placeholder, or near-empty draft. |
| `partial` | Source has useful content but misses required sections or traceability. |
| `unreadable` | Source exists but cannot be normalized to text by the adapter. |
| `missing` | Required linked source could not be fetched or resolved. |

## Scaffold Detection

Mark a source `scaffolded` when any of these are true:

- normalized markdown has fewer than 10 non-empty lines
- content contains template ids such as `REQ-XXX-001`
- content contains placeholder tokens such as `[role]`, `[perform action]`,
  `[system]`, `[entity]`, `[TBD]`, or `[TODO]`
- required acceptance criteria are empty or only prompt text
- headings exist but their body sections are empty
- the document says "write document content here" or equivalent boilerplate

## Partial Detection

Mark a source `partial` when it has real content but misses information needed
for execution:

- Requirement has behavior but no acceptance criteria
- Blueprint has a solution narrative but no contracts, data model, or ADRs
  where the Work Order scope depends on them
- traceability sections do not reference the target Requirement or Work Order
- Work Order has a title but no meaningful description
- relationship or dependency metadata is referenced but absent from the fetched
  detail payload

## Missing Detection

Mark a source `missing` when:

- a linked context id exists but the read operation fails
- a required linked context has no id
- a `@BlueprintName` mention cannot be resolved
- the adapter cannot prove which source produced the content

## Unreadable Detection

Mark a source `unreadable` when the source exists but the adapter cannot safely
convert it to text, for example a binary artifact without text extraction
support. Unreadable artifacts are not automatically blocking unless the Work
Order or Blueprint explicitly depends on them.

## Blocking Policy

These quality results block implementation:

- `missing` Requirement
- `missing` Blueprint
- `scaffolded` Requirement linked to the target Work Order
- `scaffolded` Blueprint linked to the target Work Order
- unresolved or ambiguous `@BlueprintName` mention
- provenance missing for any source that drives implementation decisions

These results should be surfaced but may not block read-only pull summaries:

- `partial` supporting artifact
- `unreadable` artifact not referenced by implementation scope
- platform constraints unavailable when no platform keyword was detected

## Required Reporting

Every pull or execution context summary must report:

- total sources loaded by type
- quality verdict by source
- blocking gaps
- unresolved `@BlueprintName` mentions
- relationship, dependency, and pull request metadata when available

Do not state "Context is ready" when blocking gaps remain. Use "Context loaded
with blocking gaps" and list the gaps.
