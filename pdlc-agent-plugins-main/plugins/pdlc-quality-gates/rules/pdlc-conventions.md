# Code Conventions

> Project-wide coding standards. Match existing patterns before introducing new ones.

## Match Existing Style

**Applies to:** All code

**Rule:** Before writing new code, read 2-3 similar files in the project. Match:
- Naming conventions (camelCase, PascalCase, snake_case)
- Import ordering and grouping
- Error handling patterns
- File structure and exports

**Rationale:** Consistency reduces cognitive load and merge conflicts.

## Explicit Over Implicit

**Applies to:** All code

**Rule:** Prefer explicit types, explicit returns, explicit error handling.
Avoid `any`, implicit returns in non-trivial functions, and bare `catch` blocks.

## Composition Over Inheritance

**Applies to:** Architecture decisions

**Rule:** Use composition (functions, hooks, mixins) over class inheritance hierarchies.
Inheritance trees become rigid and hard to test.

## Single Responsibility

**Applies to:** Functions, classes, modules, files

**Rule:** Each unit should do one thing. If a function needs "and" in its description,
split it. If a file exceeds ~300 lines, consider splitting.

## No Magic Numbers or Strings

**Applies to:** All code

**Rule:** Extract constants with descriptive names. No inline numbers or strings
that carry domain meaning.

```typescript
// Avoid
if (attempts > 3) { ... }
if (role === "admin") { ... }

// Correct
const MAX_LOGIN_ATTEMPTS = 3;
if (attempts > MAX_LOGIN_ATTEMPTS) { ... }

const ROLE_ADMIN = "admin";
if (role === ROLE_ADMIN) { ... }
```

```python
# Avoid
if attempts > 3: ...
if role == "admin": ...

# Correct
MAX_LOGIN_ATTEMPTS = 3
if attempts > MAX_LOGIN_ATTEMPTS: ...

ROLE_ADMIN = "admin"
if role == ROLE_ADMIN: ...
```

## Documentation on Public APIs

**Applies to:** All exported functions, classes, types, and endpoints

**Rule:** Every public API must have documentation (JSDoc, docstrings, or equivalent)
explaining what it does, its parameters, return value, and any exceptions.
