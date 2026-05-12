---
name: pdlc-ci-prompt-generator
description: |
  Generate a project-specific AI PR review prompt for Olympus ACP by
  inspecting installed plugins, active rules, and tech stack.
  Triggers: "generate ci prompt", "create review prompt", "customize
  ai review", "pdlc prompt for olympus", "generate initial.md",
  "generate pr review prompt", "customize olympus prompt".
---

# CI Prompt Generator

Generate a tailored `initial.md` prompt override for Olympus ACP's AI PR
Review workflow based on the project's PDLC configuration.

## When to Activate

- User wants to customize AI PR review behavior for their project
- User has installed the `olympus-acp` pattern and wants project-specific prompts
- User asks to "generate a review prompt" or "customize ai review"

## Process

### Step 1 — Detect Project Configuration

Inspect the target project to determine:

1. **Installed plugins**: Run `plugins-status.sh` or check `.plugin-manifest.json`
   for installed plugins. Each plugin implies specific quality concerns:

   | Plugin | Adds to Prompt |
   |--------|---------------|
   | `pdlc-quality-gates` | Security rules, testing discipline, drift awareness, conventions |
   | `pdlc-agent-quality` | Prompt safety checks, guardrail testing, RAG evaluation |
   | `pdlc-data-quality` | Data contract validation, PII classification, schema evolution |
   | `pdlc-agent-guardrails` | Behavioral guardrails, governance rules |
   | `pdlc-focus-model` | Think/Do separation, checkpoint discipline |

2. **Active rules**: Check the harness config directory for rule files
   (`.cursor/rules/`, `.factory/rules/`, `.github/copilot/rules/`).
   Each rule file adds specific review criteria.

3. **Tech stack**: Detect from package files:
   - `package.json` → Node.js/TypeScript (check for framework: React, Next.js, Express, etc.)
   - `pyproject.toml` / `requirements.txt` → Python (check for framework: FastAPI, Django, Flask, etc.)
   - `go.mod` → Go
   - `Cargo.toml` → Rust
   - `pom.xml` / `build.gradle` → Java

4. **Existing prompt overrides**: Check if `.github/workflows/agents/ai-pr-review/initial.md`
   already exists. If so, offer to enhance rather than replace.

### Step 2 — Generate the Prompt

Build the `initial.md` prompt following the Olympus ACP structure:

```
# PDLC Code Review — Initial

## Objective
[Standard objective — same for all projects]

## Context
[Project-specific: stack, frameworks, installed plugins, quality standards]

## Instructions
[Priority framework with plugin-specific additions]

## Constraints
[Standard constraints — same for all projects]
```

**Context section generation rules:**

- Always include the base PDLC standards (security, testing, drift, conventions)
- If `pdlc-agent-quality` is installed, add:
  ```
  - **Prompt Safety**: Check for prompt injection vulnerabilities in any
    LLM-facing code. Validate that user input is sanitized before inclusion
    in prompts. Flag missing guardrails on agent tool access.
  ```
- If `pdlc-data-quality` is installed, add:
  ```
  - **Data Quality**: Verify data contracts are honored. Check for PII
    handling compliance. Validate schema changes are backward-compatible.
    Flag missing data quality assertions in pipeline code.
  ```
- If `pdlc-agent-guardrails` is installed, add:
  ```
  - **Agent Guardrails**: Verify behavioral boundaries are respected.
    Check for unauthorized tool access patterns. Validate that agent
    outputs are constrained to declared scopes.
  ```
- Add detected tech stack:
  ```
  - **Stack**: [detected stack and frameworks]
  ```

**Instructions section generation rules:**

- Always include P0 (Correctness/Safety) and P1 (Testing Discipline)
- Add plugin-specific priority items:
  - `pdlc-agent-quality` → P1.5: "Prompt Safety and Guardrails"
  - `pdlc-data-quality` → P1.5: "Data Contract Compliance"
- Always include P2 (Drift, Conventions) and P3 (Right-Sized Effort)

### Step 3 — Write the File

Write the generated prompt to `.github/workflows/agents/ai-pr-review/initial.md`.

If the file already exists:
- Show a diff of what would change
- Ask the user whether to overwrite or merge

### Step 4 — Optionally Generate Incremental Prompt

Ask the user:

```
The initial.md prompt is generated. Would you also like me to generate
a matching incremental.md for follow-up reviews?
```

If yes, generate `incremental.md` with the same project-specific context
but scoped to delta review behavior.

## Output

The generated prompt file at `.github/workflows/agents/ai-pr-review/initial.md`.
Report what was detected and what was included:

```
Generated initial.md for AI PR Review:
  Stack: Python 3.12 + FastAPI
  Plugins: pdlc-quality-gates, pdlc-agent-quality
  Rules: 7 active (security, testing, conventions, drift, ...)
  Added: Prompt safety checks, guardrail testing criteria
  Written to: .github/workflows/agents/ai-pr-review/initial.md
```

## Scope Boundaries

**In scope**: Generating prompt overrides for Olympus ACP AI PR Review.

**Out of scope**:
- Installing the olympus-acp pattern — direct to `pdlc-template-installer` skill
- Setting up the copilot environment — direct to the target project's
  `docs/AI-WORKFLOWS.md`; in this source checkout, the same guidance lives at
  `templates/project-boilerplate/patterns/olympus-acp/docs/AI-WORKFLOWS.md`
- Generating prompts for other workflows (security, drift, freshness) — those
  are pre-authored in the pattern overlay and rarely need customization
