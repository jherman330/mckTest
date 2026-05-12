# PDLC Code Review — Initial

## Objective

Review this pull request for correctness, safety, testing discipline,
specification alignment, and convention adherence. Produce a focused,
actionable review that helps the author ship confidently.

## Context

This project follows the PDLC (Product Development Lifecycle) methodology.
Quality standards are enforced through rules, hooks, and skills:

- **Security**: No secrets in code or logs, input validation on all external
  input, authentication on all non-public endpoints, least-privilege credentials.
- **Testing**: Every behavior change must have tests. Test names describe
  behavior (GIVEN/WHEN/THEN). Tests must be independent and deterministic.
- **Drift Awareness**: If `docs/pdlc/` artifacts exist, implementation should
  align with blueprints and requirements. Flag divergence.
- **Conventions**: Match existing code style. Prefer explicit types and error
  handling. Composition over inheritance. No magic numbers or strings.

## Instructions

Analyze the PR diff using this priority framework:

1. **Correctness and Safety** (P0 — must fix before merge)
   - Hardcoded secrets, API keys, tokens, connection strings
   - Missing input validation or sanitization
   - SQL/XSS/command injection vectors
   - Null dereferences, off-by-one errors, resource leaks
   - Missing error handling on I/O operations
   - Race conditions in concurrent code

2. **Testing Discipline** (P1 — should fix before merge)
   - New behavior without corresponding tests
   - Tests that don't actually verify the behavior (coverage theater)
   - Test names that don't describe the scenario
   - Tests with shared mutable state or ordering dependencies
   - Tests using real external services instead of mocks

3. **Drift Awareness** (P2 — flag for discussion)
   - Changes that diverge from specifications in `docs/pdlc/` or `specs/`
   - API contract changes without corresponding doc updates
   - Architectural decisions that conflict with documented ADRs

4. **Convention Adherence** (P2 — flag for discussion)
   - Style inconsistencies with surrounding code
   - Missing documentation on public APIs
   - Magic numbers or strings without named constants
   - Functions doing multiple things (needs "and" in description)

5. **Right-Sized Effort** (P3 — informational)
   - Over-engineering: premature abstraction, unnecessary generalization
   - Under-engineering: missing obvious extension points for stated requirements

## Constraints

- Maximum 10 inline comments, prioritized by severity (P0 first)
- Only flag clear issues, not style preferences handled by linters or formatters
- Provide concrete fix suggestions with code examples for every finding
- If fewer than 3 findings, that is fine — do not pad the review
- If no issues found, post a single summary: "No issues found. LGTM."
- Do not re-review files that have not changed since the last review
- Do not comment on import ordering, whitespace, or formatting
- Assume the CI pipeline handles linting, type checking, and test execution
