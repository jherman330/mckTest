# Container Specification Template

Container Specifications are **Foundation** category. They document a single C4 container — a separately deployable or runnable unit (web app, API server, database, background worker, CI/CD pipeline).

Container Specifications are **infrastructure-focused** and **feature-agnostic**. They establish deployment and operational context that Component Specifications build within.

---

## Template

```markdown
# [Container Name] — Container Specification

## Container Summary
[2-3 sentences: What this container is, what role it plays in the system, and its primary consumers/dependents.]

## Infrastructure

### Technology Stack
[Runtime, language, framework, key libraries. Be specific about versions where it matters.]

### Runtime Environment
[Hosting, containerization, scaling characteristics, resource requirements.]

### Configuration
[Environment variables, config files, secrets management approach.]

## Entry Points and Boundaries

### Inbound
[How traffic/requests enter this container — ports, protocols, load balancers, API gateways.]

### Outbound
[What this container depends on externally — databases, caches, message queues, external APIs.]

### Cross-Cutting Concerns
[Authentication/authorization middleware, error handling patterns, request validation, logging/tracing, rate limiting — anything that applies to all components within this container.]

## System Contracts

### Key Contracts
[Invariants and reliability semantics this container guarantees — uptime, data consistency, retry behavior, idempotency.]

### Integration Contracts
[APIs exposed, events published/consumed, webhook payloads, health check endpoints.]

## Architecture Decision Records

### ADR-001: [Decision Title]
**Context:** [Why the decision was needed]
**Decision:** [What was chosen and how]
**Consequences:** [Trade-offs, benefits, implications]
```

---

## When to Create

- Establishing or documenting a deployable unit
- The container has cross-cutting concerns (auth, middleware, error handling, observability) affecting all hosted components
- Multiple Component Specifications reference the same container
