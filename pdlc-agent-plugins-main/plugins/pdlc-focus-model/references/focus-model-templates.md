# Focus Model Templates

Copy and adapt these templates for Focus Model workflows.

## Pipeline Invocation

```markdown
Operate in Focus Model pipeline mode.

Rules:
- Stages 1-6 produce documents only.
- Pause after each stage for review.
- Do not implement until stage 7 unless explicitly approved.

Goal: {{goal}}
Work folder: {{work_folder}}
```

## Stage Template

```markdown
Begin Stage {{n}}: {{stage_name}}.

Read required prior artifacts from `{{work_folder}}`.
Produce `{{artifact_name}}` with:
- objective
- evidence
- assumptions
- risks
- open questions

Stop for review after writing the artifact.
```

## Checkpoint Template

```markdown
# {{stage_name}} - {{task_slug}}
Status: draft|reviewed|approved
Date: {{yyyy-mm-dd}}

## Summary
{{2-4 sentences}}

## Evidence
- {{file_path_or_source}}

## Assumptions
- {{assumption}}

## Risks
- {{risk}}

## Next Step
{{next action}}
```

## Small-Fix Recipe

```markdown
Analyze first, then implement.

1. Write a short plan to `{{work_folder}}/fix-plan.md`.
2. Wait for approval.
3. Implement exactly that plan.
4. Report verification evidence.
```

## Recovery Template

```markdown
Recover session state by loading artifacts in order:
1. requirements.md
2. starting-details.md
3. domain.md
4. gap-analysis.md
5. design.md
6. plan.md

Summarize current understanding, then wait for the next instruction.
```
