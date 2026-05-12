---
name: pdlc-think-then-do
description: Separate analysis from implementation for any work order. Use before writing code to ensure the agent's understanding is aligned with the spec. Implements Cap 5 Think/Do separation from PDLC.
---

# Think Then Do (Cap 5)

Mixing analysis and implementation in one prompt produces shallow analysis
and unfocused code. This skill enforces the separation.

> Shared methodology owner: `pdlc-focus-model` (recommended companion plugin).
> This skill is the execution-phase adapter that operationalizes the
> think-vs-do methodology for work-order delivery. Install
> `pdlc-focus-model` for the broader methodology skills; this skill works
> standalone if you only need the execution gate.

## Step 1: Think (no code)

Read the work order and relevant blueprint section. Produce an analysis document:

1. **What I will implement** — list every file, function, schema change, and test
2. **Verification approach** — which tests will be written first (BDD/TDD mandate)
3. **Assumptions I am making** — anything not explicitly stated in the spec
4. **Gaps I see in the spec** — missing edge cases, undefined behavior, ambiguous requirements
5. **Dependencies** — what must already exist for this to work
6. **Coherence check** — does my understanding match the blueprint? Flag any drift.

Output this as a structured document. Do NOT write any code.

## Step 2: Human reviews analysis

Wait for human confirmation before proceeding. The human checks:
- Is the agent's understanding Aligned or Drifting? (Coherence Gradient)
- Are the assumptions acceptable?
- Are the gaps real? Should they be resolved before coding?

## Step 3: Do (implement from analysis)

Re-read the approved analysis. Implement exactly what was described:
- Follow the blueprint architecture
- Write failing test first (BDD/TDD)
- Make test pass with minimum code
- Refactor
- No additions not in the spec
- No design decisions — if a decision is needed, stop and ask

## Verification

After implementation, run ALL project quality gates defined in AGENTS.md.
The human may invoke the `pdlc-acceptance-gate` skill for formal sign-off.
For test quality validation, see `pdlc-mutation-testing` and `pdlc-test-review` skills.

## Constraints

- Never skip the Think step
- Never write code during the Think step
- Never add features not in the approved analysis
- If the agent says "I'll also add X because it seems useful" — reject it
