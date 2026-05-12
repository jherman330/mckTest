# Content Verification Protocol

Use this before generated 8090 artifact content or verdicts are published,
pushed, or used as execution input, including subagent-produced roll-ups,
work-order evaluations, blueprint drafts, and batch status updates.

## Sampling Strategy

Spot-check `ceil(sqrt(N))` outputs selected to maximize coverage.

| Outputs | Sample Size | Selection |
|---------|-------------|-----------|
| 1-4 | all | Review every output |
| 5-9 | 3 | First, middle, last |
| 10-25 | 4-5 | One per feature group, rotate edge cases |
| 26+ | 6 | Stratified: 2 largest, 2 smallest, 2 random |

## Checks Per Item

1. Relevance: content is about the target entity; no cross-contamination.
2. Factual grounding: headings, paths, classes, and endpoints match real code
   or docs.
3. Copy-paste artifacts: no boilerplate, UUIDs, titles, or technical details
   from sibling outputs.
4. Completeness: required sections exist for the target type.

## Decision Gate

- All sampled items pass: proceed.
- Any relevance or copy-paste failure: review all outputs before proceeding.
- Any factual grounding failure: fix the item and re-sample another item from
  the same generation batch.
- Any completeness failure: accept only if the missing section is optional.

## Logging

Record verification in the push summary:

```markdown
## 8090 Content Verification

- **Outputs:** 9
- **Sampled:** 3 (items 1, 5, 9)
- **Result:** PASS
- **Notes:** Item 5 had a minor formatting issue, corrected before push.
```

## Work Order Review Log Integration

When this runs during `pdlc-8090-execute` Phase 3 and a scratch directory exists
at `.agents/work/wo-execution/WO-<n>/`, append a review round to `review-log.md`
using `plugins/8090-extension-mcp/skills/pdlc-8090-execute/templates/review-log-template.md`.

- Find the highest existing `## Round N`; append `## Round N+1`.
- If only the template exists, fill `## Round 1`.
- Never overwrite previous rounds.

Map checks to review-log sections:

| Check | Review Log Section |
|-------|--------------------|
| Relevance | Blueprint Alignment |
| Factual grounding | Blueprint Alignment |
| Copy-paste artifacts | Blueprint Alignment |
| Completeness | Architecture & Conventions |

Verdict mapping:

| Decision Gate Result | Review Log Verdict |
|----------------------|--------------------|
| All sampled items pass | `**Verdict:** REVIEW AGENT APPROVED ✅` |
| Failure on relevance, factual grounding, or copy-paste | `**Verdict:** REVIEW AGENT REQUESTED CHANGES ❌` |
| Required completeness failure | `**Verdict:** REVIEW AGENT REQUESTED CHANGES ❌` |
| Optional completeness gap only | `**Verdict:** REVIEW AGENT APPROVED ✅` |

The verdict line must be exactly one of those two strings, on its own line.

## Integration Points

- Before `pdlc-sync.py execute` with subagent-generated content.
- Before `wo_batch_status.py --batch` with subagent evaluation verdicts.
- After any parallel subagent dispatch producing more than 3 outputs.
- During `pdlc-8090-execute` Phase 3 when subagents produced review or
  verification output for work orders in flight.
