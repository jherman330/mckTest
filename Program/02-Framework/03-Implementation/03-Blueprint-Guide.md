# How to Create Executable Blueprints

**TL;DR**: Write complete technical specs before coding. If someone has to "figure it out later," the blueprint failed.

**Reading Time**: 15 minutes

---

## Blueprint Template

```markdown
# Blueprint: [Node Name]

## Architecture
[How components connect, tech stack, deployment]

## API Contracts
### [Endpoint/Method]
- Input: [Parameters, types, validation]
- Output: [Response format, status codes]
- Errors: [Error codes, messages]

## Database Schema
### Table: [name]
| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|

## State Transitions
[What states exist, how they change]

## Failure Modes
- If [condition] → [What happens]

## Acceptance Tests (Gherkin)
```gherkin
Feature: [Node capability]

  Scenario: [Specific behavior to test]
    Given [precondition]
    When [action]
    Then [expected outcome]
```

**See**: [05-Reference/Gherkin-for-PDLC.md](../../05-Reference/Gherkin-for-PDLC.md) for BDD guidance

## Security
- Authentication: [How]
- Authorization: [Who can access]
- Audit: [What's logged]

## Performance
- Expected load: [Requests/sec]
- Response time: [SLA]
```

---

## The Completeness Test

**Before locking**: Can a developer build this without asking questions?

**Check**:
- [ ] No "TBD" fields
- [ ] All failure modes documented
- [ ] All API endpoints specified
- [ ] All database tables/columns defined
- [ ] Acceptance tests written as Gherkin scenarios
- [ ] Each scenario is specific and testable

---

## Example Blueprint

**See**: [05-Reference/Blueprint-Examples.md](../../05-Reference/Blueprint-Examples.md)

---

## Next

Move to [04-Work-Order-Guide.md](04-Work-Order-Guide.md) to break blueprint into atomic tasks.

---

**Last Updated**: February 19, 2026
