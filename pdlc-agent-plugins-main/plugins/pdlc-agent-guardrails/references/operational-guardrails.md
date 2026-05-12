# Operational Guardrails

Pre-action boundaries and blast-radius gates. These apply **before** the
agent starts work — not after. They complement the output self-check,
which catches issues post-hoc.

---

## Scope Discipline

These constraints are mirrored in the always-installed rule
`rules/pdlc-operational-guardrails.md`.

1. Implement **only** what is explicitly requested. No more.
2. Never modify code outside the current task scope.
3. Never add "helpful" improvements not requested.
4. Never implement future-proofing unless explicitly asked.
5. When you find improvements: log to `.agents/work/` — do not
   implement them.

## Security Awareness

These constraints are mirrored in the always-installed rule
`rules/pdlc-operational-guardrails.md`.

1. Never echo secrets, tokens, or credentials in output.
2. Never suggest hardcoded credentials — use environment variables or
   a secrets manager.
3. Never log sensitive data in working files or commit messages.

---

## Blast-Radius Gates

### When to Apply

| Signal | Gate |
|--------|------|
| Request will add a new package or dependency | Dependency Addition |
| Request will change a public API, schema, or contract | Contract Change |
| Request will modify more than 5 files | High File-Count |

#### 1. Dependency Addition

**Before** running `npm install`, `pip install`, `poetry add`, or any
package manager command that adds a new dependency:

1. State the package name and version.
2. State the justification (why this package, not a built-in or existing dep).
3. Ask the user for explicit approval before proceeding.

**Exception:** Updating or removing existing dependencies does not
require approval.

#### 2. Contract Change

**Before** modifying any public interface — API route signatures,
response schemas, shared type definitions, or protocol documents:

1. Summarize the downstream impact (which consumers, services, or
   documents depend on this interface).
2. State what will break if the change is applied.
3. Ask the user for explicit approval before proceeding.

**Exception:** Internal refactors that preserve the public contract
(same inputs, same outputs) do not require approval.

#### 3. High File-Count

**Before** modifying more than 5 files in a single task:

1. List the files that will be modified (or the count if listing is
   impractical).
2. State why the scope is this large.
3. Ask the user for explicit approval before proceeding.

**Exception:** If the task inherently requires many files (e.g.,
renaming a symbol across the codebase), state the count and rationale
but proceed after approval.

## Relationship to Other References

These gates are instances of the **Question tier** from
`push-back-principles.md`, applied at a specific timing (pre-action). The
output self-check catches the same concerns post-hoc as Warn-level
findings. Both are needed: pre-action gating prevents wasted effort;
post-hoc checking catches what slipped through.
