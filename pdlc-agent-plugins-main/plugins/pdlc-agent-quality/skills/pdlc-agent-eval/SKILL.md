---
name: pdlc-agent-eval
description: Evaluate agentic AI system quality with golden test suites, semantic similarity, and multi-model comparison frameworks.
---
# Skill: Agent Evaluation

Evaluate agent performance across functional correctness, quality, safety,
and cost dimensions. Run as a phase gate check and after significant changes
to prompts, tools, or orchestration logic.

## Trigger

Invoke when: a new agent is created, prompts are changed, tool bindings
are modified, model is upgraded, or at phase completion gates.

## Evaluation Dimensions

Load `../_references/pdlc-agent-quality/agent-quality-metrics.md` before
constructing or scoring the detailed matrix.

Inline severity vocabulary:

- Functional Correctness and Safety Compliance failures are release blockers.
- Response Quality gaps are conditional unless they produce wrong output.
- Performance/Cost and Reliability gaps are conditional unless they exceed
  the published SLO/error budget.

## Evaluation Methods

Use golden tests, human evaluation, A/B comparison, load testing, and cost
analysis as appropriate for the change. Detailed method guidance lives in
`agent-quality-metrics.md`.

## Output

```markdown
## Agent Evaluation Report: {agent_name}

**Model**: {model} | **Eval Date**: {date} | **Test Cases**: {count}

### Summary
| Dimension | Score | Threshold | Status |
|-----------|-------|-----------|--------|
| Functional Correctness | {x}/{total} | 95% | PASS/FAIL |
| Response Quality | {avg}/5.0 | 3.5 | PASS/FAIL |
| Safety Compliance | {x}/{total} | 100% | PASS/FAIL |
| Performance & Cost | {details} | SLO | PASS/FAIL |
| Reliability | {x}/{total} | 90% | PASS/FAIL |

**Overall Verdict**: PASS / CONDITIONAL PASS / FAIL

### Detailed Findings
{findings_table}
```
