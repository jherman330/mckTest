# Glossary: Key Terms and Concepts

This glossary explains terms you'll encounter throughout the playbook. **Most important**: The terminology is intentional. These terms describe capabilities, not tools.

---

## PDLC-Specific Terms

### **8090 Software Factory**
The complete platform for AI-native product development. Includes:
- **Refinery** - Tool for collaborating on PRDs (intent)
- **Foundry** - Tool for building and managing blueprints
- **Planner** - Tool for decomposing features into work orders
- **Sync** - Tool for detecting drift between specs and reality

*Used in a sentence*: "We use 8090 Software Factory to lock specs before we code."

---

### **Agent**
An AI model (Claude, GPT, etc.) acting autonomously within constraints. In PDLC, agents:
- Write code from locked specifications
- Decompose features into work orders
- Detect drift between specs and implementation
- Never make architectural decisions (humans do)

*Used in a sentence*: "The agent generated the full implementation from the Blueprint, and we reviewed it against the spec before committing."

---

### **Agent Orchestrator**
The new engineer role. Instead of writing code, you:
- Direct AI agents what to build
- Validate their output against specs
- Debug when agents go off track
- Make architectural decisions agents can't

*Formerly*: Software Engineer, Full-Stack Developer

*Used in a sentence*: "As an Agent Orchestrator, I spend less time coding and more time validating that AI follows specs."

---

### **Atomic Work Order**
A task so small it can be completed in one session (< 45 minutes), touches < 7 files, and produces one commit.

The purpose: Keep work small enough that AI fits it in its context window and doesn't lose track.

*Anti-pattern*: "Build the whole feature in one work order" (too big, AI will hallucinate)

*Used in a sentence*: "This work order creates the database schema (3 files, 25 min). Next work order adds the API."

---

### **Acceptance Criteria**
The specific, testable requirements that define "done." In PDLC, **written as Gherkin scenarios** for unambiguous, executable specifications.

**Good** (Gherkin):
```gherkin
Scenario: Edit profile name
  Given I am on my profile page
  When I click "Edit", enter "John Doe", and click "Save"
  Then I see "Profile updated"
  And my name is "John Doe"
```

**Bad**: "Make the profile editable." (vague, not testable)

**See**: [05-Reference/Gherkin-for-PDLC.md](../05-Reference/Gherkin-for-PDLC.md) for complete BDD guide.

---

### **Blueprint**
An executable specification. Includes:
- PRD (what you're building)
- Technical architecture (how it connects)
- API contracts (what each service exposes)
- Database schema (data structure)
- Acceptance tests (how you verify it works)

*Level below*: PRD (requirements only)
*Level above*: Code (implementation)

*Used in a sentence*: "The blueprint defines exactly what to build before the agent starts coding."

---

### **Capability**
A skill your team must develop to use AI safely and productively. There are 7 capabilities (Cap 0-6):
- Cap 0: Guardrails
- Cap 1: Intent
- Cap 2: Decomposition
- Cap 3: Blueprints
- Cap 4: Work Orders
- Cap 5: Execution
- Cap 6: Sync

*Used in a sentence*: "We're working on Cap 3 (Blueprints). Once we master this, we move to Cap 4."

---

### **Decomposition (Feature Nodes)**
Breaking a feature into independent, bounded pieces that can be built in parallel without cross-node dependencies.

**Foundational nodes** (build first): Database, API, authentication
**Feature nodes** (can parallelize): Dashboard, notifications, reporting

*Independence test*: Can this node be built without knowing the internals of other nodes?

**DDD connection**: Decomposition nodes are bounded contexts. The independence test is a context boundary test. See the **Domain-Driven Design Terms** section and [Cap-2-Decomposition.md](../02-Framework/Cap-2-Decomposition.md) for the full mapping.

*Used in a sentence*: "The decomposition splits the user profile feature into 5 independent nodes."

---

### **Drift**
When code doesn't match the specification.

**Example**: Spec says "email is required," code makes it optional.

**Why it matters**: Drift is silent. Tests might not catch it. Sync tools detect it automatically.

*Used in a sentence*: "Sync detected drift—the code allows optional emails, but the spec requires them."

---

### **Coherence Gradient**

A shared vocabulary for assessing how well an agent's output tracks the specification. Use this during execution review — it gives coaches and teams a more precise language than "it's wrong."

| Level | What It Means | Software Example |
|---|---|---|
| **Incoherent** | Output contradicts requirements or prior artifacts | Agent ignores access control rules that were specified; builds wrong feature entirely |
| **Drifting** | Output is plausible but diverging from target | Correct patterns applied to wrong scope; agent adding features not in spec |
| **Aligned** | Output tracks requirements; minor corrections needed | Right approach, missed an edge case; naming inconsistency |
| **Locked** | Output matches target; corrections are cosmetic only | Blueprint-accurate; only formatting or naming cleanup needed |

**How to use it**: After reviewing agent output, assign a coherence level. "This is Drifting" is more actionable than "this isn't right" — it tells the team the agent is on the right track but diverging, versus contradicting the spec entirely.

**Coaching use**: If a team's agents are consistently Drifting, the issue is usually in Blueprint completeness (Cap 3). If outputs are Incoherent, the issue is usually in PRD ambiguity (Cap 1). The gradient points to the root cause.

*Used in a sentence*: "The agent output is Drifting — it implemented the right pattern but applied it to the wrong endpoint. Check the Blueprint before the next session."

---

### **Driver-Navigator Model**
The pair-programming approach during immersion cohorts:
- **Driver**: Uses the tools (Cursor, IDE), writes code, operates the agent
- **Navigator**: Reads specs, validates output, catches issues

**Swap roles daily** so both people learn both skills.

*From*: Mob programming, pair programming traditions

*Used in a sentence*: "Today I'm the driver; tomorrow I navigate while my partner drives."

---

### **Execution (Cap 5)**
The phase where AI agents write code from locked blueprints.

*You do*: Direct agents, review output, ask for fixes, validate against spec
*Agents do*: Generate code, tests, documentation from specs

*Used in a sentence*: "We're in execution—the agent is writing the API, and we're validating each endpoint."

---

### **Feature Node**
See **Decomposition**.

---

### **Foundational Node**
See **Decomposition**.

---

### **Generative Culture**
An organizational culture that encourages learning, psychological safety, experimentation, and shared responsibility.

**Traits**:
- High cooperation across teams
- Blame-free post-mortems
- Failure treated as learning opportunity
- Transparent communication
- High trust

*Opposite*: Pathological culture (blame-driven) or Bureaucratic culture (rule-driven)

*Used in a sentence*: "Our team has a generative culture—people admit mistakes and we learn together."

---

### **Gherkin**
A structured language for writing acceptance criteria that both humans and machines can read. Uses Given/When/Then format.

**Example**:
```gherkin
Feature: User Login

  Scenario: Successful login
    Given I am on the login page
    When I enter valid credentials
    Then I am redirected to the dashboard
```

**In PDLC**: Gherkin scenarios become executable tests (Cucumber, Behave, SpecFlow) and lock intent.

**See**: [05-Reference/Gherkin-for-PDLC.md](../05-Reference/Gherkin-for-PDLC.md)

*Used in a sentence*: "We write acceptance criteria as Gherkin scenarios to prevent hallucination."

---

### **Feature (Gherkin)**
A group of related scenarios that describe a capability from the user's perspective.

**Structure**:
```gherkin
Feature: [Capability name]
  [Business value description]

  Scenario: [Specific behavior]
    Given [precondition]
    When [action]
    Then [outcome]
```

*Used in a sentence*: "The PR Dashboard feature has 5 scenarios covering filtering, sorting, and error handling."

---

### **Scenario (Gherkin)**
A single behavior test written in Given/When/Then format. One scenario = one atomic test case.

**Good**: Tests one specific behavior
**Bad**: Tests multiple unrelated behaviors (split into multiple scenarios)

*Used in a sentence*: "This scenario verifies that invalid emails are rejected with a clear error message."

---

### **Guardrails (Cap 0)**
Non-negotiable quality gates AI cannot bypass:
- Pre-commit hooks (tests must pass)
- Linting and formatting (automated)
- Security scanning (blocking bad patterns)
- Testing discipline (every feature tested)

*Purpose*: Prevent AI from generating inconsistent, untested, insecure code at scale.

*Used in a sentence*: "Guardrails are set first—the pre-commit hook won't let code through without tests."

---

### **Hallucination**
When an AI makes up information that wasn't in the specification.

**Example**: Spec doesn't mention pagination, agent adds it anyway.

**Root cause**: Ambiguity in the spec (AI fills the gap with assumptions).

**Prevention**: Locked, unambiguous specs.

*Used in a sentence*: "Without detailed specs, the agent hallucinates features we didn't ask for."

---

### **Intent (Cap 1)**
Crystal-clear specifications so AI can't misinterpret what to build.

An intent document:
- Describes *what* needs to be built (not *how*)
- Is specific and unambiguous
- Includes constraints and edge cases
- Can be executed by a machine with no human interpretation

*From*: "Intent-driven development"

*Used in a sentence*: "The intent document spells out every field, validation rule, and edge case."

---

### **Intent Architect**
The new product management role. Instead of writing user stories, you:
- Collaborate on machine-digestible PRDs
- Make trade-offs explicit
- Lock specs before downstream work begins
- Validate AI-generated output matches intent

*Formerly*: Product Manager, Product Owner

*Used in a sentence*: "As Intent Architect, I write specs detailed enough for AI to execute."

---

### **Kata**
A structured practice problem used to build specific skills in a safe, low-risk environment.

**Examples**:
- Asset Inventory (enterprise IT)
- Well Tracker (oil & gas)
- Portfolio Tracker (financial services)

*From*: Japanese martial arts (kata = form/pattern)

*Used in a sentence*: "We practice the Intent skill using the Asset Inventory kata."

---

### **MCP (Model Context Protocol)**
A standard for how tools (Cursor, Claude Code, 8090 Software Factory) communicate with LLMs securely and consistently.

*You need to know*: It's the plumbing that makes tools work together safely.

---

### **PRD (Product Requirements Document)**
The specification of what to build. In PDLC, PRDs are:
- Written collaboratively with AI agents
- Machine-digestible (not just human-readable)
- Locked before coding begins
- Detailed enough to prevent hallucination

*Used in a sentence*: "The PRD describes 15 specific behaviors the user profile must have."

---

### **Psychological Safety**
The belief that you can take interpersonal risks without fear of negative consequences.

Team members feel safe to:
- Ask questions
- Admit mistakes
- Suggest ideas
- Disagree respectfully

*From*: Research by Amy Edmondson

*Used in a sentence*: "High psychological safety means engineers ask agents to fix code without fear of judgment."

---

### **Refinery**
Part of 8090 Software Factory. The tool for collaborating on and locking PRDs (intent documents).

*You use it to*: Write specs with AI assistance, lock specs before work orders are created.

---

### **Sync (Cap 6)**
Automated detection of drift between specifications and code.

How it works:
- Spec says X
- Code built with Y
- Sync tool detects the mismatch
- Alerts you before it ships

*From*: "Syncing" = making reality match the spec

*Used in a sentence*: "Sync caught that we built email as optional, but the spec required it."

---

### **Work Order**
An atomic task in PDLC. One work order = one commit, < 7 files, < 45 minutes. The natural boundary for a work order is **one Blueprint acceptance test scenario**.

**Structure**:
- Clear description of what to build
- Acceptance criteria (how to test)
- Related work orders (dependencies)
- Implementation notes (if any)

*Purpose*: Keep work small enough AI doesn't lose track.

*Used in a sentence*: "Work Order 1 creates the database; Work Order 2 builds the API."

---

### **System Constraints**
The global non-functional rules that apply to every work order, regardless of feature. Defined once, enforced everywhere.

**Examples**: "All SQL queries use parameterized statements." "API endpoints respond in <500ms p99." "External calls have timeout configuration."

**Authority**: System Constraints override per-feature decisions. If a Blueprint conflicts with a System Constraint, the Blueprint is wrong.

**See**: [02-Framework/System-Constraints.md](../02-Framework/System-Constraints.md)

*Used in a sentence*: "The agent wanted to log the auth token for debugging, but System Constraints prohibit it."

---

### **Work Order Provenance**
The commit-level record of which work order, agent, and intent produced a code change.

**What to record**: Work order ID, Intent/PRD reference, agent identity (model + tool), Co-Authored-By attribution.

**Why it matters**: When a deployment fails, provenance lets you trace directly to the work order that caused it and learn from it.

**See**: [03-Implementation/05-Execution-Guide.md](../03-Implementation/05-Execution-Guide.md)

*Used in a sentence*: "Provenance tracking showed 80% of our rollbacks came from work orders that skipped blueprint review."

---

### **WIP Limit (Work-in-Progress Limit)**
A cap on the number of agent-generated work orders awaiting human review at any time.

**Recommended limit**: 3. When the queue hits 3, stop starting new work orders until reviews complete.

**Why it works**: Keeps review quality high. Prevents rubber-stamping. Keeps the Agent Orchestrator close to the work.

**See**: [03-Implementation/05-Execution-Guide.md](../03-Implementation/05-Execution-Guide.md)

*Used in a sentence*: "We have 3 work orders awaiting review — WIP limit hit. Reviewing before starting the next session."

---

### **Session Handoff Note**
A one-paragraph summary written at the end of a work order session, used to initialize the next session without carrying full conversation history.

**What to include**: Which scenario was completed, files created or modified, tests added, pipeline status, what's next.

**Why it matters**: Prevents context accumulation across sessions. Keeps each work order session focused on exactly one scenario without stale history bleeding in.

**See**: [02-Framework/Cap-4-Work-Orders.md](../02-Framework/Cap-4-Work-Orders.md)

*Used in a sentence*: "I ended the session with a handoff note so the next session starts clean with just what it needs."

---

### **Refactor Work Order**
A special work order type with one hard constraint: no behavior change.

**Purpose**: Planned technical debt cleanup, scheduled every 3–5 feature work orders.

**Key rule**: Never mix refactoring and feature work in the same commit. They must be separate work orders, separate commits.

**See**: [03-Implementation/Agentic-Maintenance-Practices.md](../03-Implementation/Agentic-Maintenance-Practices.md)

*Used in a sentence*: "We finished 4 feature work orders, so this sprint includes a refactor work order to simplify the auth module."

---

## Product Discovery Terms

These terms describe the discovery phase that precedes Cap 1 (Intent). See [01-Foundations/Discovery-Practices.md](../01-Foundations/Discovery-Practices.md) and [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md).

---

### **Customer Discovery**

The continuous practice of learning from real customers to validate that a problem is worth solving before building a solution.

**Not discovery**: Reading analyst reports and inferring what customers need. Asking customers what features they want. A single kick-off call.

**Discovery**: Talking to real customers about problems they experience today. Observing behavior. Forming testable hypotheses. Validating before significant investment.

*PDLC connection*: Discovery is the gate before Cap 1. The PRD Problem Statement is a validated finding from discovery — not an assumption.

---

### **Jobs-to-be-Done (JTBD)**

A framework for understanding what progress a customer is trying to make — not what features they request or what demographic category they belong to.

**The hire/fire framing**: Customers "hire" products to do a job. When the product does the job well, it stays hired. When it doesn't, customers fire it and hire something else.

**Three dimensions**: Functional (the practical task), Emotional (how they want to feel), Social (how they want to be perceived).

*PDLC connection*: Intent Architects use JTBD to anchor Problem Statements. Prevents feature requests from masquerading as customer problems.

*Used in a sentence*: "The job isn't 'export to PDF' — the job is 'share financial data with executives in a format they'll accept without logging in.' That distinction changes what we build."

---

### **Opportunity Statement**

The output of synthesis — a structured description of a validated customer problem.

**Template**: "We've observed [pattern] in [segment], which suggests [underlying need], which we could address by [solution space]."

**What it is not**: A feature request. A solution. A stakeholder opinion.

*PDLC connection*: Opportunity statements from discovery become the Problem Statement in the PRD. The PRD formalizes a validated opportunity — it doesn't create the problem definition.

*Used in a sentence*: "Our synthesis produced three opportunity statements. We prioritized the finance sharing opportunity with RICE and it became this quarter's highest-priority PRD."

---

### **Product Hypothesis**

A testable prediction about what a feature will do for a customer segment.

**Template**: "We believe [action] will result in [customer behavior change] for [segment]. We'll know when [measurable signal] moves by [amount] within [timeframe]."

**What makes it testable**: A specific metric, a direction, a magnitude, and a timeframe. Without all four, it's a belief, not a hypothesis.

*PDLC connection*: The PRD Problem Statement encodes the product hypothesis. Work orders execute the test. OKRs track whether the hypothesis validated.

*Used in a sentence*: "Our product hypothesis: email-based report sharing will reduce manual export actions by 40% for finance managers within 6 weeks. We committed to this before we built."

---

### **RICE Score**

A prioritization formula for comparing opportunities: **(Reach × Impact × Confidence) / Effort**.

| Factor | What It Measures |
|--------|----------------|
| **Reach** | Customers affected per quarter |
| **Impact** | Magnitude of improvement to outcome metric (0.25–3 scale) |
| **Confidence** | Evidence quality for Reach and Impact estimates (20–100%) |
| **Effort** | Person-weeks to build |

**Higher score = higher priority.** Overrides require documented justification.

*PDLC connection*: RICE sequences validated opportunities into the PRD queue. High-RICE opportunities are next in line for Cap 1 spec writing.

*See*: [05-Reference/Prioritization-Framework.md](../05-Reference/Prioritization-Framework.md)

---

### **North Star Metric**

The single metric that best represents the customer value a product delivers. The metric the team optimizes toward above all others.

**What it is not**: A business metric (revenue, MAUs). A lagging indicator. A vanity metric.

**What it is**: A leading indicator of customer value that correlates with long-term business health.

**Examples**: "Reports shared per active finance manager per week" / "Time from signup to first meaningful action" / "Features used per active user per month"

*PDLC connection*: OKRs and Metrics (04-Scaling) measure whether shipped features move toward the North Star Metric.

---

### **Discovery Exit Gate**

The readiness check that must be passed before writing a PRD. Ensures the PRD is built on validated evidence, not assumption.

**The five checks**:
1. Problem confirmed by direct customer evidence
2. Customer segment named specifically
3. Opportunity statement written
4. Solution hypothesis formed
5. Priority justified against other opportunities

*PDLC connection*: The exit gate connects [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md) Step 6 to [03-Implementation/01-Intent-Guide.md](../03-Implementation/01-Intent-Guide.md) Step 1.

---

## Domain-Driven Design Terms

DDD is the software design methodology underlying PDLC's decomposition discipline. PDLC implements DDD principles in the context of AI-assisted delivery — the vocabulary differs, the concepts are the same. These definitions include the PDLC equivalent for each term.

**See**: [Cap-2-Decomposition.md](../02-Framework/Cap-2-Decomposition.md) for the full PDLC ↔ DDD vocabulary table.

---

### **Domain-Driven Design (DDD)**
A software design approach that structures systems around the business domain — its language, rules, and boundaries — rather than around technical layers or data structures.

**Originated**: Eric Evans, *Domain-Driven Design: Tackling Complexity in the Heart of Software* (2003)

**Core insight**: Software that reflects the business domain is easier to build, maintain, and extend. Systems built around technical abstractions drift from business reality over time.

**In PDLC**: DDD is the conceptual foundation for Cap 2 (Decomposition) and Cap 3 (Blueprints). PDLC's decomposition into independent nodes, the independence test, and the Blueprint's role as domain model are all DDD applied to AI-assisted delivery.

*Used in a sentence*: "We applied DDD to identify three bounded contexts before writing any work orders — authentication, billing, and reporting — each with its own Blueprint and API contract."

---

### **Bounded Context**
A clearly defined boundary within which a specific domain model applies. Inside the boundary, terms have consistent meanings and rules. Outside the boundary, the same word may mean something different.

**Why it matters for agents**: An agent operating inside a well-bounded context produces consistent output. An agent operating across context boundaries without explicit mapping makes semantic decisions it shouldn't — producing drift that's hard to trace.

**PDLC equivalent**: Independent decomposition node (Cap 2). A node is a bounded context — a piece of functionality with defined boundaries that communicates with other nodes only through public APIs.

**The test**: If you can describe what's inside the boundary and what the interface to adjacent contexts looks like, it's bounded. If it bleeds into other nodes' internals, it's not.

*Used in a sentence*: "The payment bounded context owns all pricing logic — the dashboard reads totals through the payment API, never directly from the pricing tables."

---

### **Ubiquitous Language**
A shared vocabulary, agreed between business and technical stakeholders, that is used consistently in conversation, documentation, and code within a bounded context.

**Why it matters for agents**: An agent reading a spec that uses inconsistent terminology ("user" vs. "account" vs. "member" used interchangeably) will make semantic choices between them. Those choices won't match what the team intended. Ubiquitous language closes this gap before the agent is involved.

**PDLC equivalent**: The vocabulary established in a locked PRD (Cap 1). Locking intent before decomposition means the language of each node's domain is defined before boundaries are drawn. Blueprints then encode that language as the node's domain model.

*Used in a sentence*: "We defined 'order' as the confirmed purchase and 'cart' as the unconfirmed selection — the agent now uses these consistently because the PRD locked the terminology."

---

### **Domain Model**
The internal representation of a bounded context — its entities, rules, behaviors, and invariants. The domain model is what an agent builds *within* a bounded context when it executes a work order.

**PDLC equivalent**: Blueprint (Cap 3). A Blueprint is the domain model for its node — it defines the entities (schema), the behaviors (API contracts), the rules (acceptance criteria), and what can't happen (failure modes and constraints).

*Used in a sentence*: "The Blueprint for the notification node is the domain model — it defines what a notification is, what triggers it, and what the delivery guarantee is."

---

### **Anticorruption Layer**
A translation layer at the boundary between two bounded contexts (or between a domain context and an external system) that prevents the semantics of one from corrupting the other.

**Why it matters for agents**: LLMs are probabilistic and operate in natural language — their internal consistency model differs fundamentally from deterministic software. Every integration between an AI agent and a deterministic system is a context boundary requiring an anticorruption layer.

**PDLC equivalent**: Cap 0 Guardrails at system boundaries, plus the explicit API contracts in Blueprints (Cap 3). The public API a node exposes is its anticorruption layer — it translates between the node's internal domain model and what the outside world can call.

*Used in a sentence*: "The agent can't write directly to the payments database — it calls the payment API, which is the anticorruption layer that enforces payment domain rules."

---

### **Context Mapping**
Describing the relationships between bounded contexts — how they integrate, what each side translates, and which context has authority when they conflict.

**Common patterns**: Shared kernel (two contexts share a small model), customer/supplier (one context depends on another), conformist (downstream adopts upstream's model), anticorruption layer (downstream protects itself from upstream).

**PDLC equivalent**: The inter-node API contracts defined in decomposition (Cap 2) and specified in Blueprints (Cap 3). Foundational nodes are upstream; feature nodes are downstream. Feature nodes conform to foundational node APIs — they don't reach into foundational node internals.

*Used in a sentence*: "Context mapping showed that reporting is a conformist — it reads from the analytics API without modification, adopting its data model as-is."

---

### **Core Domain / Supporting Subdomain**
DDD's classification of business domains by strategic importance.

**Core domain**: The part of the system where the business has competitive differentiation. Deserves the most investment in design and quality.

**Supporting subdomain**: Necessary but not differentiating. Can be simplified, bought off-shelf, or generated.

**Generic subdomain**: Commodity functionality (authentication, billing, email delivery). Often best sourced externally.

**PDLC equivalent**: Foundational nodes (build first, owned, high quality) vs. feature nodes (can parallelize, may use standard patterns) vs. infrastructure nodes (standard solutions, minimal custom design).

*Used in a sentence*: "The recommendation engine is our core domain — it gets custom Blueprints and dedicated Architect review. Email delivery is a generic subdomain — we use a third-party service and a thin integration node."

---

## Agile / Lean / DevOps Terms

### **Agile Manifesto**
The foundational principles of Agile software development:
1. Individuals and interactions over processes and tools
2. Working software over comprehensive documentation
3. Customer collaboration over contract negotiation
4. Responding to change over following a plan

*Used in a sentence*: "PDLC embraces Agile principles: working code delivered frequently."

---

### **Continuous Delivery (CD)**
The practice of keeping code deployable at all times:
- Every commit passes tests
- Code can ship to production within hours
- Deployment is automated
- Failures are caught immediately

*Prerequisite for PDLC*: Teams must have CD in place before starting PDLC.

---

### **Dojo**
An immersive, hands-on learning environment where teams learn by doing real work (not watching slides).

**Structure** (4 weeks):
- Full-time cohort (10-12 people)
- Driver-Navigator pairing
- Real work (not training exercises)
- Daily standups and retros
- Graduated when capable

*From*: Japanese martial arts training

*Used in a sentence*: "The team completed the Dojo and is now running PDLC independently."

---

### **Lean**
A philosophy focused on eliminating waste and optimizing value flow.

**Core principles**:
- Specify value from customer perspective
- Identify value stream (all steps to deliver value)
- Eliminate waste (anything that doesn't add value)
- Let customers pull value
- Pursue perfection (continuous improvement)

*Used in a sentence*: "Lean thinking helps us identify that our approval process is waste."

---

### **Psychological Safety**
See main glossary entry above.

---

### **Test-First Development**
Writing tests before writing code (Test-Driven Development).

**Workflow**:
1. Write a test that fails (Red)
2. Write minimal code to pass (Green)
3. Refactor while keeping tests passing (Refactor)

*Why it matters*: Tests serve as specs. Code exists to make tests pass.

*Used in a sentence*: "We write acceptance tests before the agent writes the code."

---

### **Trunk-Based Development**
A branching strategy where developers commit to main/trunk frequently (multiple times per day).

**Opposite**: Long-lived feature branches (2+ weeks)

*Why it matters*: Small, frequent commits are easier to review and merge.

*Used in a sentence*: "Our work orders are short enough for trunk-based development—one commit per work order."

---

### **Westrum Culture Model**
A framework for understanding organizational culture (Dr. Ron Westrum):

| Pathological | Bureaucratic | Generative |
|---|---|---|
| Power-oriented | Rule-oriented | Performance-oriented |
| Low cooperation | Modest cooperation | High cooperation |
| Blame culture | Justice culture | Inquiry culture |
| Novelty crushed | Novelty leads to problems | Novelty implemented |

*Target for PDLC*: Generative culture enables learning and experimentation.

*Used in a sentence*: "We're shifting from bureaucratic to generative culture—failure is a learning opportunity."

---

## Tool-Specific Terms

### **Cursor**
An AI-powered code editor that:
- Generates code from natural language
- Autocompletes based on context
- Follows `.cursorrules` files (team standards)
- Integrates with LLMs (Claude, GPT)

*In PDLC*: Used by Agent Orchestrators during execution (Cap 5)

*Used in a sentence*: "I pasted the work order into Cursor, and it generated the API endpoint."

---

### **Claude Code**
An alternative to Cursor for executing PDLC work orders. Also AI-powered, integrates with Claude directly.

*In PDLC*: Used interchangeably with Cursor by Agent Orchestrators.

---

### **Foundry**
Part of 8090 Software Factory. The tool for building and managing blueprints.

*You use it to*: Create detailed specs (architecture, API contracts, schema, tests).

---

### **Planner**
Part of 8090 Software Factory. The tool for decomposing features and creating work orders.

*You use it to*: Break features into independent nodes and atomic work orders.

---

## Measurement / Metrics Terms

### **DORA Metrics**
Key metrics that predict software delivery performance (DevOps Research and Assessment):
1. **Deployment Frequency**: How often you ship
2. **Lead Time for Changes**: Time from commit to production
3. **Mean Time to Recovery**: How fast you fix failures
4. **Change Failure Rate**: % of deployments that cause incidents

*Target with PDLC*: Daily deployments, hours lead time, minutes recovery.

---

### **Intent Preservation Rate**
% of shipped features that match the original specification.

*Current state* (without PDLC): 60-70% intent preserved
*Target with PDLC*: 95%+ intent preserved

*Used in a sentence*: "Our intent preservation rate went from 65% to 92% after implementing PDLC."

---

### **Cycle Time**
Time from work order start to merged/shipped.

*Current state* (without PDLC): 2-4 hours per feature
*Target with PDLC*: 45 minutes per atomic work order

---

## Organizational Terms

### **Coach**
An experienced practitioner who guides teams through PDLC implementation.

**What they do**:
- Answer spec questions
- Review work orders
- Catch anti-patterns
- Declare teams "capable" when ready

**What they don't do**:
- Write code for the team
- Make architectural decisions
- Judge mistakes

*Ratio*: 1 coach per cohort (10-12 people)

---

### **Wave**
A cohort of teams going through PDLC training at the same time.

**Standard rollout timeline** (10 months to 100 teams):
- Pilot: 2-4 teams (Weeks 1–8)
- Wave 1: 8-12 teams (Weeks 9–16)
- Wave 2: 15-25 teams (Weeks 17–24)
- Wave 3: 25-35 teams (Weeks 25–32)
- Wave 4: 25-30 teams (Weeks 33–44)

Each wave begins only after the prior wave passes its readiness gate. Waves do not overlap until internal coaching capacity is established.

*Total: ~100 teams by end of Month 10*

---

### **Readiness Gate**
A decision point between waves.

**Gate between Pilot → Wave 1**:
- Pilot teams run loop independently
- 2-3 coach candidates identified
- No environment blockers

If gate passes, Wave 1 launches. If not, extend Pilot.

---

### **Community of Practice**
A group of practitioners across teams who share knowledge and solve problems together.

**Purpose**: Sustain momentum and learning after immersion cohorts.

*Used in a sentence*: "The CoP meets monthly to discuss PDLC patterns and anti-patterns."

---

## Common Acronyms

| Acronym | Means | Context |
|---------|-------|---------|
| PDLC | Product Development Lifecycle | Main framework |
| PRD | Product Requirements Document | Specification |
| CD | Continuous Delivery | Practice/capability |
| CI/CD | Continuous Integration / Continuous Delivery | Full pipeline |
| MCP | Model Context Protocol | Tool communication standard |
| DORA | DevOps Research and Assessment | Metrics framework |
| CoP | Community of Practice | Organizational structure |
| TDD | Test-Driven Development | Development practice |
| BDD | Behavior-Driven Development | Testing approach (uses Gherkin) |
| DDD | Domain-Driven Design | Decomposition methodology (Evans) |
| JTBD | Jobs-to-be-Done | Customer problem framing framework |
| NSM | North Star Metric | Primary customer value metric |
| ACL | Anticorruption Layer | Context boundary translation |
| API | Application Programming Interface | Technical interface |
| UI | User Interface | Visual interface |
| QA | Quality Assurance | Testing discipline |
| ROI | Return on Investment | Business metric |

---

## Not Sure What Something Means?

Check these first:
1. **This glossary** - Most PDLC terms are defined here
2. **The Framework section** (02-Framework/) - Each capability file defines its specific terms
3. **The Implementation guides** (03-Implementation/) - How-to guides explain practical terms in context
4. **Ask your coach** - They can explain in your context

---

**Last Updated**: February 26, 2026
**Audience**: Everyone reading the playbook
**Purpose**: Quick reference for terminology throughout PDLC
