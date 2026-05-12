# Artifact Persistence Protocol

When an agent performs non-trivial analysis, planning, investigation, or
reporting, the results **must** be persisted to `.agents/work/` before
presenting them in the conversation.

## When to Persist

| User Verb | Required Artifact |
|-----------|-------------------|
| review | Review notes with findings and recommendations |
| analyze | Analysis document with observations and conclusions |
| plan | Plan document with steps, dependencies, and estimates |
| investigate | Investigation log with findings and evidence |
| propose | Proposal document with options and trade-offs |
| report | Report with structured summary and data |
| audit | Audit log with pass/fail results per item |
| compare | Comparison matrix with criteria and outcomes |

If the user's request matches one of these verbs (or a close synonym),
create an artifact before responding.

## Filename Format

```
YYYYMMDD_HHMM-<slug>.md
```

- Use the current date and time (24-hour format).
- The slug should be a short, descriptive kebab-case label.
- Examples: `20260323_1430-api-gap-analysis.md`,
  `20260323_0900-migration-plan.md`.

## Rules

1. **Persist before presenting.** Write the artifact to disk first, then
   reference it in the conversation response.
2. **Never accumulate analysis only in conversation context.** Long-form
   reasoning that took multiple steps to produce is too valuable to exist
   only in a chat transcript.
3. **Artifacts are ephemeral.** The `.agents/work/` directory is
   git-ignored. If results are worth keeping permanently, move them to
   the appropriate project documentation location.
4. **Link back.** When presenting results, mention the artifact path so
   the user can find and re-read it later.

## Exception

Trivial or single-line answers do not require persistence. If the full
response fits in one or two sentences and required no multi-step analysis,
skip the artifact.
