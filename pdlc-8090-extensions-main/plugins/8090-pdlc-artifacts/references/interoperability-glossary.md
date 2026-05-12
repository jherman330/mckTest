# 8090 Interoperability Glossary

Use this glossary when 8090 plugins interact with generic PDLC plugins,
GitHub tooling, Atlassian/Jira tooling, or older 8090 instructions.

## Canonical 8090 Names

The canonical 8090 artifact names are:

| Canonical name | Legacy synonym | Generic PDLC term | Meaning |
| --- | --- | --- | --- |
| Requirements | Refinery | Product / Requirements / FRD | Product intent: what should be true and why it matters. |
| Blueprints | Foundry | Design / Specification | Technical design: how the system is structured to satisfy requirements. |
| Work Orders | Planner | Work Items | Atomic implementation units scoped for agent execution and review. |

Use `Requirements`, `Blueprints`, and `Work Orders` in new 8090-facing output.
Accept `Refinery`, `Foundry`, and `Planner` as input synonyms for backward
compatibility with older documentation, project settings, UI routes, prompts,
and skill triggers.

## Cross-Plugin Hand-Off Terms

Use neutral terms when a workflow crosses plugin or provider boundaries:

| Neutral term | 8090 projection | Use when |
| --- | --- | --- |
| Requirement artifact | Requirement / FRD | Passing product intent between local PDLC docs and 8090. |
| Design artifact | Blueprint | Passing architecture or implementation design between plugins. |
| Work item | Work Order | Linking implementation work across 8090, GitHub, Jira, or local docs. |
| Pull request reference | Native 8090 PR linkage | Connecting GitHub PRs to provider work items. |
| Drift evidence | Approved 8090 sync update | Separating detection from platform writes. |

## Output Rules

- Prefer canonical names in headings, summaries, and user-facing instructions:
  `Requirements`, `Blueprints`, `Work Orders`.
- Mention legacy synonyms only when clarifying old language:
  "Requirements (legacy: Refinery)".
- Keep API method names and existing platform field names unchanged:
  `get_refinery_settings()`, `get_foundry_settings()`,
  `get_planner_settings()`.
- Use provider-neutral GitHub terms for PR linkage:
  `WorkItemReference`, `PullRequestReference`, and `ProviderCrossLinkPlan`.
- Prefer native 8090 PR linkage for Work Orders. Use description updates only
  for explicit visible-text requests, and keep those updates bounded.

## Examples

Preferred:

```markdown
Push the approved Requirement to 8090.
Create Work Orders from the Blueprint.
Link PR #42 to Work Order WO-123.
```

Backward-compatible:

```markdown
Push to Refinery.
Create Planner work orders.
Read Foundry settings.
```

When responding to backward-compatible phrasing, acknowledge the canonical
object name in the result:

```markdown
I will push this Requirement to 8090. Refinery is the legacy name for this
Requirements surface.
```
