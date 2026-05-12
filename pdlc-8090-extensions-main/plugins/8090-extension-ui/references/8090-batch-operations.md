# 8090 Batch Operations

For multi-work-order operations, prefer single-session scripts over per-WO
subagent invocations. Each subagent independently bootstraps 8090, multiplying
auth overhead and token-expiry risk.

## Batch Scripts Vs Subagents

| Pattern | Use |
|---------|-----|
| Identical operation on N work orders | Script with one boot and a loop |
| Each work order requires codebase analysis or reasoning | Subagents |
| Status updates with comments | `scripts/wo_batch_status.py` |
| Split partially complete work orders | `scripts/wo_split.py` |

## Available Scripts

| Script | Purpose |
|--------|---------|
| `scripts/wo_split.py` | Split a WO into completed original plus backlog WO for remaining work |
| `scripts/wo_batch_status.py` | Batch status updates with optional `create_work_order_comment()` comments |

## Architectural Divergence Policy

When evaluating WO completion, the work-order description may specify an
implementation approach that differs from what was actually built. Judge intent
first.

| WO Architecture | Actual Implementation | Verdict | Comment |
|-----------------|----------------------|---------|---------|
| Matches actual | Code exists | Evaluate normally | None |
| Superseded | Alternative fulfills same intent | `completed` | Note alternate implementation |
| Superseded | Nothing exists | `backlog` | Scope needs revision |
| Matches actual | Nothing exists | `backlog` | None |
| Partially matches | Partial implementation | `in_progress` | Describe remaining work |

Key rules:

- Intent over form: if the WO goal is met by a different mechanism, it can be
  completed.
- Flag, do not penalize: when architecture diverges, add a comment but do not
  mark backlog if the intent is satisfied.
- Cluster review: when multiple WOs in one feature group diverge, review the
  group before assigning individual verdicts.

## Session Sharing For Subagents

When subagents must evaluate separate WOs:

1. Run `boot()` once in the parent agent.
2. Serialize `{project_id, org_id, token}` to a temp file.
3. Subagents read the temp file and construct `SoftwareFactoryClient`.
4. Check token expiry at import time; re-bootstrap if less than 5 minutes
   remain.
