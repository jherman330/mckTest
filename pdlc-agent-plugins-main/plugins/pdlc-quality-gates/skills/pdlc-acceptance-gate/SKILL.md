---
name: pdlc-acceptance-gate
description: Run the full Cap 0 quality gate before committing a work order. Validates all guardrails pass. Use after implementation is complete, before committing.
disable-model-invocation: true
user-invocable: true
---

# Acceptance Gate (Cap 0 Guardrails)

Run all automated quality gates and report pass/fail. This is deterministic —
the agent cannot skip or override any gate.

## Gates (all must pass)

1. **Compilation / type-check**: Run the project's type-check command
2. **Linting**: Run the project's lint command
3. **Tests**: Run the project's test suite
4. **Build**: Run the project's build command (if applicable)
5. **Secret scan**: `git diff --cached` — scan for API keys, tokens, passwords, .env values
6. **Scope check**: Confirm modified files match the work order plan
7. **Blueprint alignment**: Does the implementation match the acceptance scenario?

## Output Format

Report results as a checklist:

```
## Acceptance Gate Report — WO-{id}

- [ ] Type-check: PASS / FAIL (error details)
- [ ] Lint: PASS / FAIL (error details)
- [ ] Tests: PASS / FAIL (X passed, Y failed)
- [ ] Build: PASS / FAIL (error details)
- [ ] Secret scan: CLEAN / FOUND (details)
- [ ] Scope: CLEAN / CREEP (unexpected files)
- [ ] Blueprint alignment: ALIGNED / DRIFTING (details)

**Verdict**: READY TO COMMIT / BLOCKED (reason)
```

## If blocked

- Fix the failing gate
- Re-run the full acceptance gate
- Do not commit until verdict is READY TO COMMIT

## Constraints

- This skill is user-invoked only (`disable-model-invocation: true`)
- The agent cannot self-certify — the human triggers the gate
- No partial passes — all seven gates must be green
