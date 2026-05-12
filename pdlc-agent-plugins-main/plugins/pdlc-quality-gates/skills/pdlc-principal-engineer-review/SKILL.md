---
name: pdlc-principal-engineer-review
description: Run a Principal Engineer quality-bar review using a 58-check rubric across six gates plus a MinimumCD 14-gate baseline audit, then disposition the project at Level 2-4.
---

# Principal Engineer Review Skill

Perform a rigorous solution-quality audit before cataloging, client delivery, or phase completion.

## Outputs

1. 58-check scorecard (pass/fail evidence per check)
2. MinimumCD 14-gate baseline result
3. Level disposition (2-4)
4. Prioritized remediation plan

## Scoring Rules

- Each check is `PASS`, `PARTIAL`, or `FAIL`.
- Any critical `FAIL` blocks Level 4.
- Evidence is mandatory for each disposition.
- Overall disposition uses the same vocabulary as other review skills:
  `PASS` (Level 4), `CONDITIONAL` (Level 3), `FAIL` (Level 2).

## 58-Check Quality Bar (6 Gates)

Load `../_references/pdlc-quality-gates/principal-engineer-rubric.md`
before scoring. Do not invent or reorder PE IDs.

## MinimumCD 14-Gate Baseline Audit

Load `../_references/pdlc-quality-gates/principal-engineer-rubric.md`.
Each baseline gate requires objective evidence. Any missing gate is a
baseline `FAIL`.

## Level Disposition (2–4)

- **Level 2 — Click-Through**
  - Baseline partially present
  - Significant manual operations and quality gaps
  - Not yet reusable as a robust delivery asset

- **Level 3 — Starter Kit**
  - MinimumCD baseline passes
  - Most critical checks pass; limited known gaps with remediation plan
  - Reusable with guided engineering support

- **Level 4 — Solution Accelerator**
  - MinimumCD baseline passes
  - ≥ 90% of 58 checks pass, no critical fails
  - Strong evidence of reliability, operational maturity, and extensibility

## Review Workflow

1. Gather evidence artifacts (code, pipeline config, docs, dashboards, runbooks).
2. Score all 58 checks with proof links.
3. Run 14-gate MinimumCD baseline.
3.5. **Socratic interrogation if CONDITIONAL** — when the rubric resolves to CONDITIONAL, run the interrogation pass below before assigning level disposition. PASS and FAIL outcomes proceed directly to step 4.
4. Assign level disposition.
5. Produce prioritized remediation backlog (P1/P2/P3).

## Socratic Interrogation Pass (CONDITIONAL outcomes)

When the rubric scoring resolves to CONDITIONAL (Level 3), the
Socratic overlay auto-activates per `../../rules/pdlc-socratic-mode.md`. Run
an interrogation pass before assigning the level disposition.

### Procedure

1. Identify all PARTIAL checks from the 58-check scorecard.
2. For each PARTIAL check, select a gambit from
   `../_references/pdlc-agent-guardrails/socratic-gambits.md`:
   - **Counter-Example** for testing checks (PE-33–PE-42)
   - **Consequence** for resilience and ops checks (PE-30, PE-43–PE-52)
   - **Alternative** for architecture checks (PE-19–PE-32)
3. Apply gambits across PARTIAL checks within the **PE-review
   per-surface budget** defined in `../../rules/pdlc-socratic-mode.md` (Recursive
   Cap section, per-surface budget table), not 7 rounds per check.
   Allocate rounds to the checks with the largest gap between current
   score and the target level.

   The project owner may extend the budget by saying **"extend
   Socratic"** (adds the surface's budget again per
   `../../rules/pdlc-socratic-mode.md`, up to one extension), or collapse it by
   saying any deactivation phrase per the same rule (yields
   immediately). "go deeper" is not an extension trigger; see the
   recursive-cap section in `../../rules/pdlc-socratic-mode.md`.
4. Re-score the affected checks based on interrogation evidence.
5. Recompute disposition. The Socratic pass may move the project
   from CONDITIONAL to PASS (Level 4) or FAIL (Level 2).

### Output

Append a `socratic_interrogation` section to the Output Template:

```markdown
### Socratic Interrogation
- Checks interrogated: <list of PE-IDs>
- Rounds per check: <PE-ID: N rounds>
- Re-scored: <PE-ID: PARTIAL → PASS | FAIL>
- Disposition delta: CONDITIONAL → <PASS | CONDITIONAL | FAIL>
```

PASS and FAIL outcomes are not subject to interrogation — the rubric
result is treated as final. Only CONDITIONAL triggers the overlay.

When the overlay does not engage (e.g., rule-disabled environments
or when `socratic_mode_active` is otherwise false), this pass is
skipped and the workflow proceeds from step 3 directly to step 4
under default-mode behavior.

## Output Template

```markdown
## Principal Engineer Review Report

- Scope: <system/repo/version>
- MinimumCD Baseline: PASS | FAIL (<passed>/14)
- Quality Bar Score: <passed>/58
- Level Disposition: Level 2 | Level 3 | Level 4

### Critical Findings (P1)
1. <finding + impact + evidence>

### Priority Findings (P2)
1. <finding + impact + evidence>

### Remediation Plan
1. <owner + action + due window>
```
