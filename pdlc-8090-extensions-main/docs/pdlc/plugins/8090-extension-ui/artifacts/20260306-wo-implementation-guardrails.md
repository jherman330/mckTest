# Work Order Implementation Guardrails

**Date**: 2026-03-06
**Source**: WO-3 session retrospective (AGENTS.md phantom reference validation)
**Status**: Active

---

## Purpose

Lessons learned from implementing work orders via the 8090 Software Factory
skill. These guardrails prevent recurring mistakes observed during WO execution.

---

## Guardrails

### 1. Language/Tool Choice Confirmation

**When a work order offers multiple implementation options** (e.g., "create
`validate-references.sh` or `validate_references.py`"), **confirm the choice
with the user before proceeding**.

- Do not unilaterally pick a language based on personal preference.
- State the trade-offs briefly: "WO-3 offers bash or Python. Python gives
  better regex handling and testability. Proceed with Python?"

### 2. Regex Anchors in Substring Patterns

**Never use `^` (start-of-string) or `$` (end-of-string) anchors in patterns
intended for `re.search()` or `re.compile()` substring matching.**

Bad:
```python
SKIP = re.compile(r"^\[session\]")  # Only matches at string start
```

Good:
```python
SKIP = re.compile(r"\[session\]")   # Matches anywhere in string
```

**Test patterns against full realistic inputs**, not just the isolated
substring you're targeting. Example: the token `.agents/work/[session]-improvements.md`
contains `[session]` in the middle, not at the start.

### 3. Test-Per-Script Rule

**Every script committed must have a corresponding test file in the same PR.**

- Inline `python3 -c` tests are ephemeral -- they vanish when the chat ends.
- Tests go in the skill's `tests/` directory with pytest conventions.
- At minimum, test: happy path, error detection, edge cases (templates, optional refs).

### 4. Scope Validation for Ambiguous Targets

**When a work order references a file by name (e.g., "AGENTS.md"), verify
how many instances exist in the repo and confirm scope with the user.**

In this repo, there are two AGENTS.md files:
- `.factory/AGENTS.md` (project-level, loaded by Factory.ai)
- `AGENTS.md` (root-level, general coding guidelines)

The correct default is to validate both. Do not assume the user means only one.

### 5. Implicit Convention Documentation

**When embedding policy decisions in code, make them explicit and configurable.**

Examples of implicit conventions that should be documented:
- `IMPLICIT_SEARCH_DIRS`: bare filenames resolve to `.agents/reference/`
- `OPTIONAL_REFS`: `.agents/handoff.md` is optional per AGENTS.md doc
- `DEFAULT_TARGETS`: which files to scan when no args given

These constants should have docstring-level comments explaining *why* they
exist and *where* the convention is defined.

---

## Assumptions Checklist (pre-implementation)

Before starting a WO implementation, verify:

| Check | Question | Action if Uncertain |
|-------|----------|-------------------|
| Language | Does the WO specify one language or offer choices? | Ask user |
| Scope | How many files match the target name? | `rg -l <filename>` |
| Conventions | Am I embedding an undocumented policy? | Add comment or make configurable |
| Tests | Do I have a test plan before writing code? | Draft test cases first |
| Regex | Do my patterns handle full-path inputs? | Test with realistic strings |
