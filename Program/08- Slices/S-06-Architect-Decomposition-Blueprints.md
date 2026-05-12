# S-06 — Architect / Tech Lead: Decomposition + Blueprints

**Persona**: Architect / Tech Lead (Software Architect, Principal Engineer, Tech Lead)
**Topic**: Caps 2-3 — Breaking a locked PRD into independent nodes and writing executable specifications
**Use When**: First coaching session with an Architect or Tech Lead; after an agent produces wrong output despite a good PRD; when teams report that agents keep asking design questions during execution
**Reading Time**: 8 minutes
**Presentation Time**: 30-35 minutes

---

## Who This Is For

For a Software Architect, Principal Engineer, or Tech Lead who receives a locked PRD from the Intent Architect and needs to turn it into specifications precise enough that agents execute without making design decisions.

---

## The One Thing They Need to Leave With

Your blueprint quality is the single strongest predictor of agent output quality — and a blueprint isn't complete until an agent could implement the work order with zero design questions.

---

## Content

### Your Input and Your Output

You receive a locked PRD. Your job is not to start building. Your job is to produce two things:

1. **A decomposition** — the feature broken into independent, bounded nodes
2. **A blueprint per node** — a specification so complete that the agent's only remaining job is writing code

The standard for a complete blueprint: if an agent would need to make a design decision while implementing — which HTTP status code, which table to index, what the error message says, whether to use a transaction — the blueprint isn't done yet.

This feels like over-documentation. It's not. Every question the blueprint doesn't answer becomes a choice the agent makes. Agents choose reasonably. They don't choose correctly.

---

### Decomposition: Clean Nodes vs. Leaky Nodes

Before blueprints, you need clean decomposition. A node is an independently buildable piece of the feature — one that can be implemented without knowledge of another node's internals.

**The independence test**: Can this node be built knowing only the public APIs of the nodes it depends on? If it requires knowledge of another node's database tables, internal state, or implementation details, there is leakage. Fix it before writing blueprints.

**Leaky decomposition** (what to avoid):
```
Node 1: User authentication
Node 2: User profile (reads from auth's users table directly)
Node 3: Dashboard (calls profile's internal functions)
```
Node 2 breaks when Node 1 changes its schema. Node 3 breaks when Node 2 refactors. Nothing can be built in parallel. One agent's work blocks another's.

**Clean decomposition** (what to build):
```
Foundational Node: User authentication
  Exposes: getUserId(token) → userId | null

Feature Node A: User profile
  Consumes: getUserId() — nothing else from auth
  Exposes: getProfile(userId) → profile

Feature Node B: Dashboard
  Consumes: getUserId(), getProfile() — nothing else
```
Nodes A and B don't know each other's internals. They share only public contracts. Both can be built in parallel by different agents.

**Build order**: Foundational nodes always first. They establish the contracts feature nodes consume. Never begin feature node blueprints before foundational contracts are locked.

**The ROI**: Clean decomposition enables parallel execution. Leaky decomposition creates sequential dependencies. Clean decomp = 3-5x faster delivery on features with multiple agents.

---

### Decomposition Anti-Patterns

**Cross-node database access**: A node reads or writes to a table owned by another node. Fix: expose an API endpoint instead.

**Shared mutable state**: Two nodes write to the same global variable, cache key, or in-memory store without clear ownership. Fix: assign ownership to one node; the other reads through the owner's API.

**Implicit ordering**: "Node B can start after Node A is done, sort of." This is leakage masquerading as a dependency. Fix: make the API contract explicit. Node B shouldn't care when Node A is "done" — it cares that `getUserId()` returns what the contract says it returns.

**Feature nodes that are too big**: If a feature node produces more than 7 files or takes more than 45 minutes to implement, it's not a node — it's a mini-feature. Break it down.

---

### Blueprint Structure: Five Required Sections

A blueprint is a complete technical specification for one node. All five sections are required.

**1. Architecture**
How the node's components connect. What pattern. What boundaries. Where data flows. What calls what. Not a diagram — prose and pseudocode. Specific enough that an agent makes no architectural choices.

```
The profile API is a REST service. Frontend calls /api/profiles/:id.
API validates the Bearer token by calling auth service's /validate endpoint.
On valid token: reads from PostgreSQL profiles table, returns profile JSON.
On invalid token: returns 401 immediately, does not query the database.
```

**2. API Contracts**
Every endpoint. Every HTTP method. Every request shape. Every response shape. Every status code with its exact body. No omissions. If a 409 is possible, document it. If a 422 is possible, document it. Agents will implement only what is specified.

```
GET /api/profiles/:id
  Request headers: Authorization: Bearer {token}
  Response 200: { id: UUID, name: string, email: string, avatar_url: string|null, join_date: ISO8601 }
  Response 401: { error: "Unauthorized" }
  Response 404: { error: "Profile not found" }

PUT /api/profiles/:id
  Request body: { name?: string, email?: string }
  Constraints: At least one field required; user can only update their own profile
  Response 200: { id, name, email, avatar_url, join_date }
  Response 400: { error: "Invalid email format" }
  Response 401: { error: "Unauthorized" }
  Response 403: { error: "Cannot update another user's profile" }
```

**3. Database Schema**
Every table the node owns. Every column with type, nullable/not-null, default, and constraint. Every index. Every foreign key. Agents write migrations — give them everything they need.

```
Table: profiles
  id:         UUID, primary key, default gen_random_uuid()
  user_id:    UUID, not null, unique, foreign key → users.id
  name:       VARCHAR(255), not null
  email:      VARCHAR(255), not null, unique
  avatar_url: TEXT, nullable
  join_date:  TIMESTAMP WITH TIME ZONE, not null, default NOW()

Indexes:
  idx_profiles_user_id ON profiles(user_id)
  idx_profiles_email ON profiles(email)
```

**4. Acceptance Tests (Gherkin)**
Specific Given/When/Then scenarios. One for the happy path, one for each failure mode. These are the tests the agent must make pass. If you can't write a Gherkin scenario for a behavior, you haven't specified it clearly enough.

```gherkin
Scenario: Retrieve profile with valid auth
  Given I have a valid auth token for user "alice"
  When I GET /api/profiles/alice-uuid
  Then I receive status 200
  And response contains { id, name, email, avatar_url, join_date }

Scenario: Retrieve profile without auth token
  Given I have no auth token
  When I GET /api/profiles/alice-uuid
  Then I receive status 401
  And response body is { "error": "Unauthorized" }

Scenario: Update another user's profile
  Given I have a valid auth token for user "alice"
  When I PUT /api/profiles/bob-uuid with { "name": "Bob Modified" }
  Then I receive status 403
  And response body is { "error": "Cannot update another user's profile" }
```

**5. Failure Modes**
What happens when each external dependency fails. What the node does when the auth service is down, when the database times out, when the upstream API returns unexpected data. Agents will not invent fallback behavior — they'll throw an unhandled exception. Document the intended behavior.

```
Auth service unavailable: Return 503 { "error": "Service temporarily unavailable" }. Do not cache the failure.
Database timeout (>3s): Return 503. Log the timeout with request ID.
Profile not found (valid token): Return 404. Do not reveal whether user_id exists in users table.
```

---

### Blueprint Storage: Where Agents Must Find It

A blueprint stored somewhere the agent cannot read is not a blueprint.

- **8090 stacks**: Blueprints live in 8090 Blueprints — agents access natively via MCP
- **Factory.ai stacks**: `.factory/docs/blueprints/<node-name>.md` — Factory indexes this automatically
- **Claude Code + GitHub stacks**: `docs/blueprints/<node-name>.md` in-repo — agents read via GitHub MCP or direct file access

If your blueprints are in Confluence or a shared drive the agent can't access, agents will work from memory or context — which means they'll invent design decisions. Move blueprints to a location your execution agent can read without a context switch.

---

### The Completeness Test

After writing a blueprint, ask: **"If I handed this to an agent with no other context, would it have any design questions?"**

Common answers that mean the blueprint isn't done:
- "It would probably ask about error handling for..." → add the failure mode
- "It would need to decide between option A and option B for..." → make the decision, document it
- "It might not know the format of..." → add the schema or contract
- "It would assume the happy path and skip..." → add the edge case scenario

Do not move to work order creation until the completeness test passes.

---

## Presentation Outline

**Format**: Technical coaching session — slides + live blueprint exercise
**Delivery Time**: 30-35 minutes + live exercise
**Slide Count**: 9 slides

---

**Slide 1: Your Blueprint Quality Determines Agent Output Quality**
- Headline: "If an agent would ask a design question, the blueprint isn't done."
- Visual: Input → Output chain: Locked PRD → Decomposition → Blueprint → Work Orders → Agent Execution
- Speaker note: "Your deliverable is not design notes. It's a specification complete enough that the agent has no remaining decisions."

---

**Slide 2: Your Job in the PDLC Loop**
- Visual: Diagram showing architect's position — receives locked PRD, hands blueprints to Agent Orchestrator
- Key point: You are the link between intent and execution. Blueprint quality is the primary predictor of agent output quality.
- Speaker note: "Everything the agent gets wrong can be traced back to either the PRD or the blueprint. Your job is to make sure it's neither."

---

**Slide 3: Decomposition First — Clean vs. Leaky Nodes**
- Visual: Two side-by-side diagrams — leaky nodes (arrows crossing) vs. clean nodes (arrows only to contracts)
- Key line: "Clean nodes share only public contracts. Leaky nodes share internals."
- Key point: Leaky = sequential. Clean = parallel. Parallel = 3-5x faster.
- Speaker note: "The most common decomposition failure is database cross-access. Node B reads directly from Node A's table instead of calling Node A's API."

---

**Slide 4: The Independence Test**
- Visual: Decision tree — "Can this be built knowing only the public APIs of its dependencies?" → Yes: proceed / No: find and fix the leakage
- Anti-patterns: cross-node DB access, shared mutable state, implicit ordering
- Build order rule: Foundational nodes → Feature nodes. Never reverse.
- Speaker note: "Apply this test to your current feature decomposition now. Most teams find 1-2 violations immediately."

---

**Slide 5: Blueprint = Five Required Sections**
- Visual: Five-section structure (numbered, each with a one-line description)
  1. Architecture — how components connect
  2. API Contracts — every endpoint, method, status code, body
  3. Database Schema — every table, column, type, constraint, index
  4. Acceptance Tests — Gherkin scenarios for happy path and every failure
  5. Failure Modes — what happens when each dependency fails
- Speaker note: "All five required. A blueprint missing failure modes will produce an agent that throws unhandled exceptions in production."

---

**Slide 6: Bad Blueprint vs. Good Blueprint**
- Visual: Two columns
  - Bad: "Build a user profile API — GET /profile returns user data, PUT /profile updates user data"
  - Good: Abridged version of the full spec above (architecture + one API contract + one Gherkin scenario)
- Callout: "Bad blueprint → agent makes ~12 design decisions. Good blueprint → 0 design decisions."
- Speaker note: "The bad example is closer to what most teams write than they'd like to admit."

---

**Slide 7: Blueprint Storage**
- Visual: Three-row table — Stack / Blueprint Location / How Agent Reads It
  - 8090: 8090 Blueprints / MCP native
  - Factory.ai: `.factory/docs/blueprints/` / Factory auto-indexes
  - Claude Code + GitHub: `docs/blueprints/` in-repo / GitHub MCP or direct file read
- Warning: "If the agent can't read the blueprint without a context switch, it will improvise."
- Speaker note: "Decide your blueprint storage location before Wave 1. It needs to be in the CLAUDE.md or .cursorrules so agents know where to look."

---

**Slide 8: The Completeness Test**
- Visual: Decision gate — "Would the agent have any design questions?" → Yes: keep writing / No: locked
- Common signals you're not done: "It would probably ask about error handling..." / "It might assume..." / "I haven't specified what happens if..."
- Speaker note: "The completeness test is not a formality. Run it after every blueprint. Run it again after you think it's done."

---

**Slide 9: Start Today**
- Exercise:
  - Pick a current backlog feature
  - Apply the independence test to its decomposition — find and fix leakage
  - Take the smallest node, write a blueprint to completeness — all 5 sections
  - Run the completeness test: would the agent have design questions?
  - Confirm blueprint storage location in your toolchain
- Speaker note: "The exercise reveals more than the slides. Work on actual features, not examples."

---

## Related Playbook Docs

- [Cap-2-Decomposition.md](../07-Playbook/02-Framework/Cap-2-Decomposition.md) — Full decomposition guide with anti-patterns and independence test
- [Cap-3-Blueprints.md](../07-Playbook/02-Framework/Cap-3-Blueprints.md) — Full blueprint guide with complete templates
- [02-Decomposition-Guide.md](../07-Playbook/03-Implementation/02-Decomposition-Guide.md) — Step-by-step implementation guide
- [03-Blueprint-Guide.md](../07-Playbook/03-Implementation/03-Blueprint-Guide.md) — Step-by-step blueprint authoring with Gherkin templates
- [Toolchain-Options.md](../07-Playbook/05-Reference/Toolchain-Options.md) — Blueprint storage by stack

---

**Slice ID**: S-06
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-05 (Intent Architect × PRD Writing) — the locked PRD this slice starts from
**Next in sequence**: S-07 (Agent Orchestrator × Work Orders + Execution) — what happens after blueprints are locked

**Gamma Presentation**: https://gamma.app/docs/hzaxx36k5lwbiw8
