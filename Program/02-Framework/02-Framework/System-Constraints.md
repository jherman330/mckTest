# System Constraints: Global Rules for Every Work Order

**TL;DR**: Before any agent picks up a work order, these rules apply. They're not negotiable per feature — they're organizational standards that every change must meet, every time.

**Reading Time**: 15 minutes

---

## What System Constraints Are

System Constraints are the global non-functional requirements that apply to every work order, every blueprint, every commit.

A feature Blueprint defines what *this feature* must do.
System Constraints define what *all features* must always do.

**Without System Constraints**: Agents make locally sensible decisions that violate organizational standards. An agent might cache data efficiently without realizing the organization prohibits caching unauthenticated user input. An agent might call an external API without timeout configuration because the work order didn't mention it. Each decision is defensible in isolation. Together they degrade the system.

**With System Constraints**: Every agent session starts with a clear, explicit understanding of the rules that cannot be broken — regardless of what the work order says. Agents stop making judgment calls on things that aren't judgment calls.

---

## System Constraints vs. Guardrails

These two work together. They are not the same thing.

**System Constraints** = *What* the rules are. The explicit, versioned document that defines your organization's non-negotiable standards. Lives here in `02-Framework/System-Constraints.md`.

**Guardrails (Cap 0)** = *How* the rules are enforced. The automated gates — pre-commit hooks, CI pipeline checks — that verify every commit complies. Lives in your pipeline.

You need both. System Constraints without Guardrails are aspirations no one follows. Guardrails without System Constraints are arbitrary gates nobody can explain or maintain.

**Example**:
| System Constraint | Guardrail that enforces it |
|-------------------|--------------------------|
| All API endpoints must respond in <500ms at p99 | Performance test in CI that fails the build if p99 exceeds 500ms |
| SQL queries must use parameterized statements | SAST scan that detects unparameterized queries in pre-commit |
| External API credentials must not appear in source code | Secret scan in pre-commit hook |

---

## Authority Hierarchy

System Constraints sit at the top of the PDLC decision chain:

```
System Constraints   ← Global rules. Cannot be overridden per feature.
       ↓
Intent (PRD)         ← What this feature is for
       ↓
Blueprint            ← How this feature is built
       ↓
Work Order           ← What to build right now
       ↓
Implementation       ← The code (must satisfy everything above)
```

**If there's a conflict**: System Constraints win. A work order cannot authorize violating a System Constraint. If a Blueprint requires something that violates a System Constraint, the Blueprint is wrong — fix it before coding starts.

**This is not bureaucracy**. It's clarity. Agents don't have organizational context. Explicit constraints eliminate the ambiguity they'd otherwise fill with assumptions.

---

## The Five Constraint Categories

### 1. Security Constraints

Rules that apply to every feature touching user data, authentication, or external systems.

**Common examples**:
- All user input must be sanitized before use in database queries, HTML output, or external API calls
- Authentication tokens and secrets must not appear in logs
- Credentials must be stored in environment variables — never hardcoded
- SQL queries must use parameterized statements, not string concatenation
- File uploads must be validated for type, size, and content before processing
- All HTTPS; redirect HTTP to HTTPS

**How to write yours**: Start from your security review checklist or compliance requirements. Every finding that has recurred becomes a constraint.

---

### 2. Performance Constraints

Acceptable response times and resource limits that apply system-wide — regardless of which feature is being built.

**Common examples**:
- API endpoints must respond in <500ms at p99 under expected load
- Database queries must not perform full table scans on tables over 10,000 rows
- Background jobs must not consume >20% available CPU for more than 30 seconds
- Client-side bundle size must not increase by more than 50KB per work order without review

**How to write yours**: Use your current production SLAs and incident post-mortems. Every performance incident that was caused by "nobody thought to check this" becomes a constraint.

---

### 3. Reliability Constraints

How the system must behave when things go wrong.

**Common examples**:
- All calls to external services must have explicit timeout configuration
- Services with external dependencies must implement circuit breakers
- Critical operations must have retry logic with exponential backoff and jitter
- Database operations that must not be partially applied must use transactions
- Writes to external systems must be idempotent or tracked for deduplication

**How to write yours**: Walk through your dependency map. For every external dependency, ask: "What happens when this is slow? When it's down? When it returns partial data?" Each answer that requires a specific pattern becomes a constraint.

---

### 4. Observability Constraints

What every feature must expose so the system can be monitored, debugged, and operated.

**Common examples**:
- Every new API endpoint must have a corresponding health metric tracked in the monitoring dashboard
- Errors must be logged with structured JSON — not freeform strings
- Log entries must include: timestamp, service name, trace ID, severity level
- Significant state changes (user created, payment processed, file deleted) must emit structured audit events
- New background jobs must expose a health check endpoint

**How to write yours**: Ask: "If this feature breaks at 3am, what does the on-call engineer need to see?" Everything they'd need but won't have unless you specify it now is a constraint.

---

### 5. Organizational Constraints

Team agreements, compliance requirements, and delivery rules that apply across all features.

**Common examples**:
- No feature code ships without a work order reference in the commit message
- Third-party dependency licenses must be reviewed before the dependency is added
- EU user data must not be stored or processed outside EU regions (data residency)
- Breaking API changes require a deprecation period with a versioned migration path
- Changes to authentication or payment flows require a second reviewer

**How to write yours**: Start with your compliance requirements and past incidents caused by missing communication or review. Each one that could have been prevented by a standing rule becomes a constraint.

---

## How to Write Good Constraints

Three requirements for every constraint:

**1. Explicit** — Write what you mean. "Use secure patterns" is not a constraint. "All SQL queries must use parameterized statements" is. If two engineers would interpret your constraint differently, rewrite it.

**2. Testable** — Every constraint must have an automated check. If you can't verify it in the pipeline, it won't be enforced consistently. When writing a constraint, also write how to test it.

**3. Versioned** — System Constraints live in version control alongside code. Changes to constraints are reviewed like any other framework change. Add a "last reviewed" date.

**Template for each constraint**:
```
[Category]: [Rule statement — explicit and specific]
Automated check: [Pre-commit hook | CI gate | SAST rule | Performance test]
Why: [One sentence — what failure mode this prevents]
```

**Example**:
```
Security: All SQL queries must use parameterized statements — no string concatenation
Automated check: SAST rule in pre-commit hook detects unparameterized query patterns
Why: Prevents SQL injection regardless of how the data arrives
```

---

## Loading System Constraints in a Session

Every work order session should load the System Constraints relevant to the work being done. This is not a full read-through — it's a targeted load based on what the work order touches.

**Which constraints to load**:

| Work order touches... | Load these constraints |
|----------------------|----------------------|
| User input, authentication, external APIs | Security constraints |
| API endpoints, database queries | Performance constraints |
| External service calls, databases | Reliability constraints |
| New features, new services | Observability constraints |
| Any new dependency, any data handling | Organizational constraints |
| Not sure | Load all |

**How to load them at session start**:

1. Open the work order and identify which constraint categories apply
2. Paste the relevant constraints into the session context before the work order
3. State to the agent: "These constraints apply to this session and cannot be overridden by the work order."
4. During review, verify the implementation respects each loaded constraint

**When to skip**: You don't need to load performance constraints for a documentation update. Use judgment — the question is "what could this work order break that the pipeline won't catch?"

---

## Defining Your Team's System Constraints

This document is a template and starting point. Your team's actual constraints belong here, specific to your stack, compliance requirements, and hard-won lessons from incidents.

**How to build your constraint list**:

1. **Start from incidents**: Every production incident where the root cause was "we didn't have a rule for this" is a candidate constraint
2. **Start from compliance**: Map your regulatory requirements (SOC 2, GDPR, HIPAA, PCI) to specific technical rules
3. **Start from code review patterns**: Every comment your senior engineers make on every PR is a candidate constraint — if it's always true, encode it
4. **Keep it short**: 5–10 constraints per category is enough. A list of 50 constraints nobody reads is worse than a list of 10 everyone follows

**Maintaining constraints**:
- Review quarterly (see `03-Implementation/Agentic-Maintenance-Practices.md`)
- Update immediately when new incidents reveal gaps
- Remove constraints when the automated enforcement makes the explicit rule redundant

---

## Integration Points in the Playbook

| Capability | How System Constraints apply |
|-----------|------------------------------|
| **Cap 0: Guardrails** | Automated enforcement of System Constraints via pre-commit hooks and CI gates |
| **Cap 3: Blueprints** | Every Blueprint must reference which System Constraints apply to this feature |
| **Cap 4: Work Orders** | Work orders are scoped to a single scenario — but all System Constraints still apply |
| **Cap 5: Execution** | Agent Orchestrators load System Constraints at session start; verify compliance at review |
| **Cap 6: Sync** | Drift detection includes checking whether live code still respects System Constraints |

---

**Last Updated**: February 19, 2026
**Audience**: Agent Orchestrators, Intent Architects, Coaches
**See Also**: [Cap-0-Guardrails.md](Cap-0-Guardrails.md) | [Cap-5-Execution.md](Cap-5-Execution.md) | [05-Execution-Guide.md](../03-Implementation/05-Execution-Guide.md)
