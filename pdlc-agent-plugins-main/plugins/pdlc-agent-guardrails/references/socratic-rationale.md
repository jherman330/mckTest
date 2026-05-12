# Socratic Rationale

Optional design rationale for maintainers of the Socratic overlay. Do
not load this during ordinary runtime use.

## Why The Overlay Exists

Default push-back caps at two clarifying questions. That is correct for
routine work and wrong for high-stakes surfaces where shallow agreement
can ship ambiguity: ADRs, external dependencies, inter-service contracts,
auth/authz/secrets changes, and conditional quality reviews.

The overlay catches failures that checklists miss:

- Definitions that sound concrete but dissolve under examples.
- Trade-offs declared without rejected alternatives.
- Acceptance criteria without observable signals.
- "We should" prose with no named failure scenario.

## Anti-Patterns

| Anti-pattern | Failure | Correction |
|---|---|---|
| Performative questioning | Ask once, then proceed regardless | Let the user's answer change the next step |
| Sycophantic agreement | Accept a vague answer after one push-back | Recurse with a new gambit |
| Self-grading | Agent answers its own question | Address gambits to `user` and wait |
| Infinite recursion | Continue after deactivation or cap | Honor exit rules in `pdlc-socratic-mode.md` |

## Composition Rationale

Socratic mode only lifts the two-question cap. It does not weaken
operational guardrails, work evidence, output self-check, or artifact
persistence. It operates before output by testing reasoning; evidence
guardrails operate after work by verifying claims.

## Canonical Worked Shape

BDD expand mode is the reference shape:

1. Surface the story as a claim.
2. Extract rules with restatement.
3. Generate examples with counter-examples.
4. Ask follow-up gambits on vague rules.
5. Stop for user confirmation instead of self-grading.
