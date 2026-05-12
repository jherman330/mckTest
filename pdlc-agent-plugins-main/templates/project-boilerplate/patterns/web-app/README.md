# Web application pattern

Overlay for a typical three-tier web application: frontend, API, and database. It layers architecture-oriented guidance on top of the [base template](../../README.md); it does not add execution skills, Cursor rules, or extra CI workflows beyond what the base template already provides.

## Contents

| Component | Path | Role |
|-----------|------|------|
| Agent guardrails | `AGENTS.md` | Conventions for API design, database usage, frontend structure, state management, and error handling |
| Architecture | `docs/ARCHITECTURE.md` | Stack-level architecture reference for agents and humans |

## Skills, rules, workflows

| Type | Count | Notes |
|------|-------|--------|
| Skills | 0 | Use base template skills only |
| Rules | 0 | Use base template rules only |
| CI workflows | 0 | Use base template GitHub workflows only |

## How to apply

1. Finish [base template](../../README.md) setup for your harness.
2. Merge this overlay into the project: copy `AGENTS.md` content into your project `AGENTS.md` (or merge sections), and add `docs/ARCHITECTURE.md` (or merge with an existing architecture doc).
3. Adjust names, boundaries, and technology choices in `AGENTS.md` and `docs/ARCHITECTURE.md` to match your repository.

See the [patterns index](../README.md) for how patterns relate to the base template.
