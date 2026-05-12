---
name: pdlc-8090-content-verification
description: |
  Verify 8090 artifact content before publishing, pushing, or relying on it.
  Triggers: "verify 8090 content", "content verification", "spot-check",
  "review before push", "validate agent content", "pre-push review",
  "verify sub-agent output".
disable-model-invocation: false
---

# 8090 Content Verification

Apply this protocol whenever generated 8090 artifact content or verdicts
will be published, pushed, or used as execution input (roll-up summaries,
WO evaluations, blueprint drafts, batch status updates), including content
produced by sub-agents.

## Required Reference

Before verifying content, read only
`plugins/8090-pdlc-artifacts/references/content-verification.md`.
It contains the sampling strategy, checks per item, decision gate, push summary
logging format, and work-order review-log integration.

## Integration Points

- Before `pdlc-sync.py execute` with sub-agent-generated content
- Before `wo_batch_status.py --batch` with sub-agent evaluation verdicts
- After any parallel sub-agent dispatch producing > 3 outputs
- During `pdlc-8090-execute` Phase 3 (Verification) when sub-agents
  produced any review or verification output for the WOs in flight

## Hard Requirements

- Use `ceil(sqrt(N))` sampling unless the reference says to review all outputs.
- Check relevance, factual grounding, copy-paste artifacts, and completeness.
- Escalate cross-contamination or hallucination before push.
- Preserve the exact review-log verdict strings documented in the reference.
