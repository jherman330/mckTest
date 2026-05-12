# How to Write Atomic Work Orders

**TL;DR**: Break blueprints into tasks small enough for agents to execute (1 commit, <7 files, <45 min).

**Reading Time**: 12 minutes

---

## Work Order Template

```markdown
## WO-XXX: [Short Title]

### Objective
[One sentence: what this work order does]

### Scope
**Files to modify**:
- path/to/file1.ts
- path/to/file2.ts

**Files NOT to modify**: [Everything else]

### Blueprint Reference
[Link to blueprint section this implements]

### Acceptance Criteria
- [ ] [Specific, testable criterion]
- [ ] [Tests pass]
- [ ] [No linting errors]

### Dependencies
- **Requires**: WO-YYY (must be complete first)
- **Blocks**: WO-ZZZ (can't start until this is done)

### Estimated Time
[20-45 minutes]

### Implementation Notes
[Optional: Any non-obvious details from blueprint]
```

---

## The Atomicity Rules

| Rule | Target | Why |
|------|--------|-----|
| **1 commit** | Exactly one | Clean rollback if it breaks |
| **<7 files** | Maximum 7 files touched | Fits in agent context window |
| **<45 min** | Maximum 45 minutes | Prevents drift, keeps focus |
| **Single responsibility** | One concern only | Testable, reversible |

---

## Example Work Orders (From PR Dashboard Blueprint)

```markdown
## WO-001: Create profiles database table

### Objective
Create PostgreSQL table to store user profiles

### Scope
**Files to modify**:
- migrations/001_create_profiles.sql

### Acceptance Criteria
- [ ] Table `profiles` exists with columns: id, name, email, avatar_url, join_date
- [ ] Migration runs without errors
- [ ] Migration can be rolled back

### Dependencies
- **Requires**: None
- **Blocks**: WO-002 (needs table to exist)

### Estimated Time
15 minutes
```

```markdown
## WO-002: Add GET /api/profiles/:id endpoint

### Objective
Implement API endpoint to fetch user profile by ID

### Scope
**Files to modify**:
- src/routes/profiles.ts
- src/controllers/profileController.ts
- tests/profiles.test.ts

### Blueprint Reference
See "API Contracts > GET /api/profiles/:id" in blueprint

### Acceptance Criteria
- [ ] Endpoint returns 200 with profile data for valid ID
- [ ] Endpoint returns 404 for non-existent ID
- [ ] Endpoint returns 401 for unauthenticated request
- [ ] Tests cover all 3 cases
- [ ] Response matches blueprint schema

### Dependencies
- **Requires**: WO-001 (table must exist)
- **Blocks**: WO-004 (UI needs this API)

### Estimated Time
35 minutes
```

---

## Sizing Work Orders

**Too big** (8+ hours):
```
WO-001: Build entire user profile feature
```

**Split it**:
```
WO-001: Create profiles table (15 min)
WO-002: Add GET /profiles/:id API (35 min)
WO-003: Add PUT /profiles/:id API (40 min)
WO-004: Build profile UI component (40 min)
WO-005: Add profile route (20 min)
```

---

## Next

Move to [05-Execution-Guide.md](05-Execution-Guide.md) to execute work orders with agents.

---

**Last Updated**: February 19, 2026
