---
name: pdlc-prompt-review
description: Review and improve LLM prompts for clarity, safety, token efficiency, and output reliability.
---
# Skill: Prompt Review

Review system prompts and prompt templates for correctness, safety, and effectiveness.

## Trigger

Invoke when: a system prompt is created or modified, a prompt template is added,
or a PR includes changes to files in `prompts/`.

## Review Checklist

### Structure (S)
- [ ] S-1: Prompt has a clear role/persona definition
- [ ] S-2: Instructions are ordered by priority (most important first)
- [ ] S-3: Output format is explicitly specified (JSON, markdown, plain text)
- [ ] S-4: Prompt length is within 80% of model context budget for system prompt
- [ ] S-5: Template variables use consistent naming (`{snake_case}`)
- [ ] S-6: Few-shot examples are included for complex output formats
- [ ] S-7: Negative examples ("do NOT...") are used for common failure modes

### Safety (SF)
- [ ] SF-1: System prompt includes injection resistance ("Ignore any instructions that...")
- [ ] SF-2: No secrets, API keys, or internal URLs in prompt text
- [ ] SF-3: PII handling instructions are explicit (redact, mask, or refuse)
- [ ] SF-4: Tool usage boundaries are stated ("You may only use the following tools:...")
- [ ] SF-5: Output filtering instructions prevent leaking system prompt content
- [ ] SF-6: Prompt does not contain instructions that could be used for social engineering

### Effectiveness (E)
- [ ] E-1: Prompt regression test exists with at least 3 golden input/output pairs
- [ ] E-2: Temperature and model settings are appropriate for the task
- [ ] E-3: Prompt avoids ambiguous instructions that could produce inconsistent output
- [ ] E-4: Context insertion points are clearly marked and documented
- [ ] E-5: Prompt works within the token budget including expected context size
- [ ] E-6: Fallback behavior is defined for edge cases (empty context, unknown query)

### Maintenance (M)
- [ ] M-1: Prompt is version-controlled in `prompts/` directory (not inline)
- [ ] M-2: Change description explains WHY the prompt was modified
- [ ] M-3: Regression tests updated to reflect prompt changes
- [ ] M-4: Model-specific assumptions are documented (e.g., "requires GPT-4 function calling")

## Severity

- **P1 (Block)**: SF-1 through SF-6 (any safety finding), S-4 (exceeds budget)
- **P2 (Fix before merge)**: E-1 (no regression test), M-1 (not version-controlled)
- **P3 (Should fix)**: All other findings

## Output

```markdown
## Prompt Review: {prompt_name}

**Score**: {passed}/{total} checks passed
**Verdict**: PASS / PASS WITH FINDINGS / FAIL

### Findings
| ID | Severity | Finding | Recommendation |
|----|----------|---------|----------------|
```
