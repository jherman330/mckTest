# Capability 2: Decomposition

**TL;DR**: Break features into independent, bounded nodes. This is the hardest skill. Cross-node leakage is the most common failure mode.

**Reading Time**: 12 minutes

---

## What It Is

**Decomposition** = Breaking a big feature into small, independent pieces (nodes) that can be built in parallel.

**Not this** (leaky nodes):
```
Node 1: User authentication
Node 2: User profile (depends on knowing how Node 1 stores user data)
Node 3: Dashboard (depends on Node 1 auth AND Node 2 profile structure)
```

**This** (clean nodes):
```
Foundational Node: User authentication (exposes: getUserId())
Feature Node A: User profile (uses: getUserId())
Feature Node B: Dashboard (uses: getUserId())
```

**The difference**: Nodes A and B don't know each other's internals. They only know the foundational API.

---

## Why It Matters

**Leaky nodes = can't parallelize**:
- Node B depends on Node A's internals
- Node A changes → Node B breaks
- Can't build simultaneously

**Clean nodes = parallelization**:
- Nodes share only public APIs
- Nodes can be built by different people/agents
- Ship faster

**The ROI**: Clean decomposition enables 3-5x faster delivery (parallel work vs. sequential).

---

## The DDD Foundation

PDLC decomposition is Domain-Driven Design applied to AI-assisted delivery. The vocabulary differs; the principle is identical.

| PDLC Term | DDD Equivalent |
|---|---|
| Independent node | Bounded context |
| Independence test | Context boundary validation |
| Foundational node | Core domain / shared kernel |
| Feature node | Supporting subdomain |
| Public API contract | Explicit context map |
| Blueprint | Domain model |
| "Nodes communicate only through APIs" | Anticorruption layer |

Practitioners who know DDD already know how to decompose for PDLC. The discipline is the same: identify where one model ends and another begins, make the boundary explicit, and enforce that nothing crosses the boundary except through a defined interface.

### Why this matters specifically for agents

Agents fail when domain boundaries are absent — not because they're incapable, but because they have no map. Without a defined bounded context, an agent must guess which conventions, constraints, and invariants apply to the code it's writing. Those guesses are where inconsistency and drift originate.

Research on multi-agent AI systems confirms this directly: one documented architecture project expanded 47 high-level requirements into 367 atomic, domain-scoped specifications before agents could produce consistent output — a 7.8x increase driven entirely by the need to eliminate cross-domain ambiguity in what agents received.

The implication: **decomposition is not overhead. It is what determines whether agents function.** A well-bounded node gives an agent a complete, self-consistent domain to work within. A leaky node gives an agent a problem it cannot solve without guessing.

> "An agent without a domain is a tourist without a map." — Russ Miles, *Domain Driven Agent Design*

### Ubiquitous language

DDD requires that humans and systems share the same vocabulary within a bounded context — what Evans called *ubiquitous language*. In PDLC, this is Cap 1's job: machine-readable PRDs establish shared terms before decomposition begins. By the time you reach Cap 2, the language of each node's domain should already be locked. Decomposition then assigns that language to a boundary. The blueprint (Cap 3) encodes it as the node's domain model.

---

## The Independence Test

For each node, ask: **"Can this be built without knowing the internals of other nodes?"**

If no → There's leakage. Fix it.

---

## Foundational vs. Feature Nodes

| **Foundational** (Build First) | **Feature** (Can Parallelize) |
|---|---|
| Authentication | User Profile |
| Database Schema | Reporting Dashboard |
| API Gateway | Notifications |
| Shared Services | Feature-specific UI |

**Rule**: Foundational nodes establish the contract. Feature nodes consume the contract.

---

## Anti-Patterns

### ❌ **Nodes Reference Each Other's Internals**

**What it looks like**: "The profile page reads the `users` table directly (instead of calling `/api/users/:id`)"

**Fix**: Nodes communicate only through public APIs.

---

### ❌ **Shared State Without Clear Ownership**

**What it looks like**: "Both Node A and Node B write to the same global variable"

**Fix**: One node owns the state. Other nodes read via API.

---

### ❌ **Building Features Before Foundations**

**What it looks like**: "Start building the dashboard before authentication exists"

**Fix**: Build foundational nodes first. Features depend on them.

---

## Exit Criteria

- [ ] **Features decomposed into independent nodes**
- [ ] **Nodes pass independence test** (no cross-node dependencies on internals)
- [ ] **Foundational vs. feature work separated**
- [ ] **Teams can explain node boundaries**

**Test**: Can one node be built without knowing another's internals?

---

## Next

Move to [Cap-3-Blueprints.md](Cap-3-Blueprints.md) to create detailed specs per node.

**Also see**: [Implementation-Models.md](Implementation-Models.md) — how bounded contexts are established differently in Pipeline vs. Focus Model.

---

**Last Updated**: February 26, 2026
