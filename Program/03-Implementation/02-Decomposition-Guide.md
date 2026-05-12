# How to Decompose Features into Independent Nodes

**TL;DR**: Break big features into small, independent pieces. This is the hardest skill—practice until cross-node leakage disappears.

**Reading Time**: 18 minutes

---

## The Goal

**Take a locked PRD → Break into independent nodes → Nodes can be built in parallel.**

**Independent nodes**:
- Don't know each other's internals
- Communicate only via public APIs
- Can be built by different people/agents simultaneously

---

## The 4-Step Process

### **Step 1: Identify Foundational vs. Feature Work (10 minutes)**

**Foundational nodes** = Infrastructure other nodes depend on.
**Feature nodes** = User-facing functionality that uses the infrastructure.

**Template**:
```markdown
## Decomposition: [Feature Name]

### Foundational Nodes (Build First)
1. [Node name]: [What it provides]
2. [Node name]: [What it provides]

### Feature Nodes (Can Parallelize)
1. [Node name]: [What it does, what it uses from foundational]
2. [Node name]: [What it does, what it uses from foundational]
```

**Example** (PR Dashboard):
```markdown
## Decomposition: PR Dashboard

### Foundational Nodes (Build First)
1. **Authentication**: Provides getUserId(), verifyManager()
2. **PR Data Service**: Provides API to fetch PRs from GitHub
   - GET /api/prs/:teamId → Returns list of PRs
   - Handles GitHub API integration

### Feature Nodes (Can Parallelize)
1. **PR List UI**: Displays PRs in table, uses GET /api/prs/:teamId
2. **PR Filter**: Filters PRs by status, uses GET /api/prs/:teamId
3. **PR Notifications**: Email alerts for stale PRs, uses GET /api/prs/:teamId
```

**Why**: Foundational nodes define the contract. Feature nodes consume it.

---

### **Step 2: Define Public APIs for Each Node (15 minutes)**

**Each node exposes a public API.** Other nodes use only the public API (never internals).

**Template**:
```markdown
### Node: [Name]

**Public API**:
- [Method/Endpoint]: [What it does, inputs, outputs]
- [Method/Endpoint]: [What it does, inputs, outputs]

**Internals** (NOT exposed):
- [Implementation detail]
- [Implementation detail]
```

**Example**:
```markdown
### Node: PR Data Service

**Public API**:
- `GET /api/prs/:teamId` → Returns list of PRs
  - Input: teamId (UUID), filter (optional: status)
  - Output: Array of PR objects { id, title, author, status, age_days, github_url }

**Internals** (NOT exposed):
- How data is fetched from GitHub (agents, caching, rate limiting)
- Database schema for storing PRs
- GitHub API authentication details
```

**Why**: Other nodes call `GET /api/prs/:teamId`. They don't know (or care) how data is fetched.

---

### **Step 3: Pass the Independence Test (5 minutes per node)**

For each node, ask: **"Can this node be built without knowing the internals of other nodes?"**

**Test questions**:
| Question | Good Answer | Bad Answer |
|----------|------------|------------|
| Does this node depend on other nodes' internal database schemas? | No, uses public APIs only | Yes, reads from other node's tables |
| Does this node depend on other nodes' implementation details? | No, uses defined contracts | Yes, assumes how other node is built |
| If another node's internals change, does this node break? | No, public API is stable | Yes, this node depends on internals |

**If any answer is "Bad"**: Refactor. The node has leakage.

---

### **Step 4: Document Dependencies (10 minutes)**

**Make dependencies explicit.**

**Template**:
```markdown
## Node Dependencies

### [Node Name]

**Depends on** (must be built first):
- [Foundational node]: Uses [specific API]
- [Another node]: Uses [specific API]

**Blocks** (can't start until this is done):
- [Feature node]: Needs this node's [API]
```

**Example**:
```markdown
## Node Dependencies

### PR List UI

**Depends on**:
- Authentication: Uses getUserId() to identify user
- PR Data Service: Uses GET /api/prs/:teamId to fetch PRs

**Blocks**:
- PR Filter: Needs PR List UI's table component
```

**Why**: Team knows what to build first (foundational), what can be parallel (features).

---

## Common Decomposition Patterns

### **Pattern 1: Data + UI Separation**

**Foundational**: API endpoint (GET /data)
**Feature**: UI component (uses GET /data)

**Why**: UI can be redesigned without touching API.

---

### **Pattern 2: Core + Extensions**

**Foundational**: Core functionality (authentication, database)
**Feature**: Extensions (notifications, reporting, exports)

**Why**: Core is stable. Extensions can be added/removed without affecting core.

---

### **Pattern 3: Layers (Backend → API → Frontend)**

**Foundational**:
1. Database schema
2. API layer

**Feature**:
1. Frontend UI

**Why**: Each layer has a clear contract. Changes in one layer don't break others.

---

## Anti-Patterns

### ❌ **Nodes Share Database Tables (Leakage)**

**What it looks like**:
- Node A writes to `prs` table
- Node B reads from `prs` table directly

**Fix**: Node A exposes API. Node B calls API (not direct database access).

---

### ❌ **Nodes Know Each Other's Internals**

**What it looks like**:
- Node B assumes Node A uses Redis for caching
- Node B's code depends on Node A's caching strategy

**Fix**: Node B uses Node A's public API. Caching is Node A's internal detail.

---

### ❌ **Building Features Before Foundations**

**What it looks like**:
- Start building PR List UI before PR Data Service exists
- UI makes assumptions about API shape

**Fix**: Build PR Data Service first. Lock the API contract. Then build UI.

---

## Validation Checklist

Before moving to blueprints:

- [ ] **Foundational nodes identified**: Clear list of what's foundational
- [ ] **Feature nodes identified**: Clear list of what's feature work
- [ ] **Public APIs defined**: Each node has clear contract
- [ ] **Independence test passed**: No cross-node internal dependencies
- [ ] **Dependencies documented**: Build order is clear

---

## Example: Complete Decomposition

**See**: [05-Reference/Work-Order-Examples.md](../../05-Reference/Work-Order-Examples.md) for full decomposition examples.

---

## Tools

### **Planner (8090 Software Factory) - Recommended**

**What it is**: AI-assisted decomposition tool.

**How to use**:
1. Load locked PRD
2. Agent suggests decomposition
3. Review proposed nodes
4. Pass independence test
5. Lock decomposition

### **Alternative: Whiteboard**

Draw boxes (nodes) and arrows (dependencies). Validate that arrows only point to public APIs.

---

## Next Steps

Once decomposition is locked:
1. Move to [03-Blueprint-Guide.md](03-Blueprint-Guide.md) to create detailed specs per node
2. Use nodes as scope for blueprints

---

**Last Updated**: February 19, 2026
**Source**: PDLC Capability Framework, production decompositions
