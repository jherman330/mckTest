# Capability 3: Blueprints

**TL;DR**: Executable specifications—detailed enough that agents can code without asking questions. If someone has to "figure it out later," it failed here.

**Reading Time**: 12 minutes

---

## What It Is

**Blueprints** = Complete technical specs before coding begins.

**Includes**:
- Architecture (how components connect)
- API contracts (all endpoints, request/response)
- Database schema (tables, columns, types, constraints)
- Acceptance tests (how you verify "done")
- Failure modes (what happens when things go wrong)

**Not this** (incomplete):
```
Build a user profile API
- GET /profile → Returns user data
- PUT /profile → Updates user data
```

**This** (complete):
```
User Profile API Blueprint

## Architecture
- Frontend calls API at /api/profiles/:id
- API validates auth token (JWT)
- API reads/writes to PostgreSQL `profiles` table

## API Contract

### GET /api/profiles/:id
Request: Authorization: Bearer {token}
Response 200: { id, name, email, avatar_url, join_date }
Response 401: { error: "Unauthorized" }
Response 404: { error: "Profile not found" }

### PUT /api/profiles/:id
Request: { name, email }
Response 200: { id, name, email, avatar_url, join_date }
Response 400: { error: "Invalid email format" }
Response 401: { error: "Unauthorized" }

## Database Schema
Table: profiles
- id: UUID, primary key
- name: VARCHAR(255), not null
- email: VARCHAR(255), unique, not null
- avatar_url: TEXT, nullable
- join_date: TIMESTAMP, default NOW()

## Acceptance Tests (Gherkin)
```gherkin
Feature: User Profile API

  Scenario: Get profile with valid auth
    Given I have a valid auth token
    When I GET /api/profiles/:id
    Then I receive status 200
    And response includes: id, name, email, avatar_url, join_date

  Scenario: Get profile without auth
    Given I do not have an auth token
    When I GET /api/profiles/:id
    Then I receive status 401
    And response is { error: "Unauthorized" }

  Scenario: Update profile with valid data
    Given I have a valid auth token
    When I PUT /api/profiles/:id with { name: "Jane", email: "jane@co.com" }
    Then I receive status 200
    And the profile is updated

  Scenario: Update profile with invalid email
    Given I have a valid auth token
    When I PUT /api/profiles/:id with { email: "invalid" }
    Then I receive status 400
    And response is { error: "Invalid email format" }
```

**See**: [05-Reference/Gherkin-for-PDLC.md](../../05-Reference/Gherkin-for-PDLC.md)

## Failure Modes
- Database down → Return 503 "Service unavailable"
- Invalid ID format → Return 400 "Invalid ID"
- User not authorized → Return 401 "Unauthorized"
```

---

## Why It Matters

**Incomplete blueprints → Agents guess → Guesses are wrong → Rework.**

**Complete blueprints → Agents build exactly what you want → Ship confidently.**

---

## The Completeness Test

Ask: **"Could a developer build this from the blueprint alone, with no clarifying questions?"**

If no → Blueprint isn't ready.

---

## Anti-Patterns

### ❌ **Blueprints with "TBD" Fields**

**Fix**: Resolve all TBDs before locking the blueprint.

### ❌ **Missing Failure Mode Documentation**

**Fix**: Document what happens when database is down, API call fails, invalid input, etc.

### ❌ **No Explicit Data Source**

**Fix**: Specify where data comes from (user input, database, API, calculated).

---

## Exit Criteria

- [ ] **Blueprints include architecture, APIs, schema, tests**
- [ ] **No "TBD" fields**
- [ ] **Failure modes documented**
- [ ] **Agents can code without clarifying questions**

**Test**: Give blueprint to agent. Does it generate code without asking for missing details?

---

## Next

Move to [Cap-4-Work-Orders.md](Cap-4-Work-Orders.md) to break blueprints into atomic tasks.

---

**Last Updated**: February 19, 2026
