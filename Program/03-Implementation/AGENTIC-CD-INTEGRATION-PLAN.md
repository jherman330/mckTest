# PDLC Playbook v1.1 Update Plan: Strengthening AI-Native Development Practices

**TL;DR**: Add 10 targeted improvements to the playbook based on a full review of industry best practices for AI-assisted development. Covers global constraints, work order discipline, review hygiene, auditability, and sustainable agent usage.

**Scope**: 3 new files + 8 file updates
**Estimated effort**: ~3 hours total
**Execution Status**: ⏳ Ready to Execute

---

## What We're Adding and Why

Our existing playbook covers the full PDLC capability framework well. This update closes gaps in three areas:

1. **What agents need to know globally** — the rules that apply to every work order, regardless of feature
2. **How to run a work order session cleanly** — tighter execution discipline that prevents context drift and review bottlenecks
3. **How to sustain agent usage over time** — practices that keep the system honest as teams scale

These are not new concepts — they extend Cap 0 through Cap 6 with specifics that come from watching real teams hit predictable failure modes with AI agents.

---

## Priority 1: Must Fix (v1.1 Core)

### ITEM 1: NEW FILE — `02-Framework/System-Constraints.md`

**The gap**: The PDLC framework has Cap 0 (Guardrails) which enforces rules via automated gates. But we're missing the document that *defines* what the rules are. Agents can't infer organizational standards — they need an explicit, versioned reference.

**What to write**:

```markdown
# System Constraints: Global Rules for Every Work Order

**TL;DR**: Before any agent picks up a work order, these rules apply. They're not negotiable per feature — they're organizational standards that every change must meet.

## What System Constraints Are

System Constraints are global non-functional requirements that apply to every work order, every blueprint, every commit.

A feature Blueprint defines what *this feature* must do.
System Constraints define what *all features* must always do.

**Without System Constraints**: Agents make locally sensible decisions that violate organizational standards. An agent might cache data efficiently without realizing the org prohibits caching unauthenticated user input.

**With System Constraints**: Every agent session starts with a clear understanding of the rules that cannot be broken, regardless of what the work order says.

## The Constraint Categories

### Security Constraints
Rules that apply to every feature touching user data, authentication, or external systems.

*Examples*:
- All user input must be sanitized before use
- Authentication tokens must not be logged
- External API credentials must be stored in environment variables, never in code
- SQL queries must use parameterized statements

### Performance Constraints
Acceptable response times and resource limits that apply system-wide.

*Examples*:
- API endpoints must respond in <500ms at p99 under normal load
- Background jobs must not consume >20% of available CPU for >30 seconds
- Database queries must not perform table scans on tables over 10,000 rows

### Reliability Constraints
How the system must behave when things go wrong.

*Examples*:
- All calls to external services must have timeout configuration
- External dependencies must use circuit breakers
- Critical operations must have retry logic with exponential backoff

### Observability Constraints
What every feature must expose for monitoring and debugging.

*Examples*:
- Every new API endpoint must have a corresponding health metric
- Errors must be logged with structured JSON (not freeform strings)
- Significant state changes must emit audit events

### Organizational Constraints
Team agreements, compliance requirements, and delivery rules.

*Examples*:
- No feature code ships without an associated work order reference
- Dependency licenses must be approved before use
- Data residency rules (e.g., EU user data must not leave EU regions)

## Constraint Authority in PDLC

System Constraints sit at the top of the PDLC decision hierarchy:

```
System Constraints     ← Global rules. Cannot be overridden per feature.
       ↓
Intent (PRD)           ← What this feature is for
       ↓
Blueprint              ← How this feature is built
       ↓
Work Order             ← What to build right now
       ↓
Implementation         ← The code (must satisfy everything above)
```

**If there's a conflict**: System Constraints win. A work order cannot authorize violating a System Constraint. If a Blueprint requires something that violates a System Constraint, the Blueprint is wrong — fix it before coding starts.

## How to Define Your Team's System Constraints

**Three rules for writing good constraints**:

1. **Explicit** — Write what you mean. "Use secure patterns" is not a constraint. "All SQL queries must use parameterized statements" is.
2. **Testable** — Every constraint should have an automated check. If you can't test it, it won't be enforced.
3. **Versioned** — System Constraints live in version control alongside code. When they change, the change is reviewed like any other code change.

**Format for each constraint**:
```
[Category]: [Rule statement]
Test: [How to verify this is met]
Why: [One sentence — what failure mode this prevents]
```

*Example*:
```
Security: All user input must be sanitized before database storage
Test: SAST scan detects unsanitized input paths; pre-commit hook blocks commit
Why: Prevents SQL injection and XSS vulnerabilities
```

## Where System Constraints Live in PDLC

- **Cap 0 (Guardrails)**: Automated enforcement — the pre-commit hooks and CI gates that check constraints are met
- **Cap 3 (Blueprints)**: Every Blueprint must reference the applicable System Constraints for that feature area
- **Cap 5 (Execution)**: Agent Orchestrators load System Constraints at the start of every session — before the work order

## How to Load System Constraints in a Session

When starting a work order session in Cursor or Claude Code:

**Step 1**: Load System Constraints relevant to this work order
- Security constraints → if the work order touches user input, authentication, or external APIs
- Performance constraints → if the work order touches API endpoints or database queries
- All constraints → when in doubt, load all

**Step 2**: Confirm with the agent: "These are the global rules that apply to this session. They cannot be overridden by the work order."

**Step 3**: During review, check constraints were respected before approving.
```

**Effort**: ~45 minutes

---

### ITEM 2: NEW FILE — `03-Implementation/Agentic-Maintenance-Practices.md`

**The gap**: Teams focus heavily on the execution loop (intent → blueprint → work order → code) but neglect the practices that keep that loop healthy over time. Without deliberate maintenance, agent sessions accumulate context debt, work order templates drift from what actually works, and technical debt builds silently beneath passing tests.

**What to write**:

```markdown
# Keeping the Agent Loop Healthy: Maintenance Practices

**TL;DR**: Four practices that prevent slow decay as your team scales agent usage. Skip these and the system works great for 4 weeks, then starts grinding.

## Why Maintenance Matters

AI agents amplify whatever system they're applied to. A healthy PDLC loop + agents = fast, reliable delivery. A degraded loop + agents = fast accumulation of technical debt.

The four practices below are checkpoints that catch degradation before it compounds.

---

## Practice 1: Version-Control Your Work Order Templates and Agent Rules

**What**: Treat your Cursor rules file (`.cursorrules`), agent prompts, Foundry skill templates, and work order templates as code — in version control, reviewed like any other change.

**Why it matters**: These files shape every agent session. An unreviewed change to a `.cursorrules` file can subtly degrade all future sessions without anyone noticing until the damage is done.

**How to do it**:
- Store `.cursorrules`, agent configuration files, and work order templates in a `/team-config/` directory in your repository
- Changes to these files require the same review as framework changes
- Date-stamp each version: when it was updated and why
- Review on the same cadence as CI/CD pipeline changes

**Red flag**: Your `.cursorrules` file hasn't been updated in 2+ months but your tech stack has changed.

---

## Practice 2: Schedule Refactor Work Orders

**What**: Every 3–5 feature work orders, plan a dedicated cleanup work order with a single constraint: no behavior change.

**Why it matters**: Agents optimize for making tests pass. They don't optimize for long-term maintainability. If you never schedule cleanup, technical debt accumulates incrementally — too small to notice per work order, too large to ignore after a quarter.

**How to do it**:
- Create a refactor work order like any other: Intent + Blueprint + Work Order
- Intent: "Reduce complexity in [file/module] without changing behavior"
- Blueprint: List specific functions or patterns to clean up; acceptance test = all existing tests still pass
- Work Order: Scope to one file or module per work order
- Commit separately from feature work — never mix refactoring and feature changes in the same commit

**Refactor work order types**:
- **Complexity reduction**: Simplify overly nested logic
- **Naming clarity**: Rename variables, functions, or modules that no longer reflect their purpose
- **Test cleanup**: Remove duplicated or implementation-coupled tests
- **Dependency pruning**: Remove unused imports and dead code

**Red flag**: No refactor work orders in the last 20 feature work orders.

---

## Practice 3: Track and Update Work Order Templates

**What**: Monitor when your standard work order templates need significant correction by the agent — and update the template immediately when that happens.

**Why it matters**: Work order templates encode your team's understanding of what makes a good work order. If agents consistently misinterpret a section of your template, that's feedback the template is wrong — not the agent. Templates that drift from actual practice make every future session slightly worse.

**How to do it**:
- After each work order session, note if the agent required significant course-correction
- If the same correction happens twice, update the template
- Add a "last reviewed" date to each template
- Quarterly: audit all templates for staleness — templates referencing outdated tools, patterns, or constraints

**Questions to ask quarterly**:
- Do our work order size constraints (<7 files, <45 min) still match what we observe in practice?
- Are our Blueprint templates generating acceptance tests that agents can actually implement from?
- Are agents consistently misunderstanding any section of our standard templates?

**Red flag**: You're giving the same verbal correction to the agent at the start of every session.

---

## Practice 4: Quarterly Context Pruning

**What**: Every quarter, review the context documents agents load at the start of sessions. Archive what's no longer current. Update what's partially stale. Delete what's gone.

**Why it matters**: Context documents accumulate. Each one made sense when it was written. Over time, the codebase changes, the team changes, and the constraints change — but the context documents don't. Agents loading outdated context will make outdated decisions.

**What to review quarterly**:
- System Constraints: Are these still the actual rules? Have compliance requirements changed?
- Work order templates: Do they reflect current architecture and tooling?
- Blueprint templates: Are the acceptance test formats still used?
- `.cursorrules` and agent configuration: Do these reflect how the team actually works now?

**Process**:
1. Read each context document as if you're a new team member
2. Flag anything that's no longer true or no longer relevant
3. Update immediately — don't leave stale content with a note saying "this is outdated"
4. Archive completed work summaries rather than keeping them in active context

**Red flag**: Your System Constraints document references a framework or library the team stopped using.
```

**Effort**: ~30 minutes

---

### ITEM 3: UPDATE — `02-Framework/Cap-4-Work-Orders.md`

**The gap**: Cap 4 correctly establishes the atomicity rule (<7 files, <45 min, 1 commit). But it doesn't specify *what defines the atomic boundary* — which is the Blueprint acceptance test scenario. Adding this makes the connection to Cap 3 (Blueprints) explicit and gives teams a clear decomposition test.

**What to add** — new section after the existing atomicity content:

```markdown
## The Natural Boundary for a Work Order

**One work order = one acceptance test scenario from the Blueprint.**

This is how Cap 3 (Blueprints) and Cap 4 (Work Orders) connect. Your Blueprint defines all the acceptance test scenarios for a feature. Each scenario becomes one work order.

**Why scenarios make the right boundary**:
- A scenario is small enough to fit in an agent's working context
- A scenario produces one testable outcome — easy to verify
- Scenarios can be sequenced: each work order builds on the state left by the previous one
- A scenario is large enough to be meaningful — it delivers observable behavior, not just internal plumbing

**Sequencing matters**: Before starting the first work order in a feature, enumerate all scenarios in the Blueprint and decide their order. Scenario 3 often depends on data structures that Scenario 1 established. Get the order wrong and later work orders require rework.

**Example** — Rate limiting on an API:

Blueprint acceptance scenarios (in order):
1. Request within limit → 200 response with quota headers
2. Request exceeding limit → 429 with Retry-After header
3. Window resets after expiry → counter clears and quota header updates
4. Unauthenticated requests → bypass rate limiting entirely

Four scenarios = four work orders. Each is one commit. The next session only starts after the previous scenario's tests pass and the commit is clean.

## Between Work Orders: The Session Handoff

When a work order session completes, write a one-paragraph summary before resetting context. This replaces the full conversation history for the next session.

**What goes in the summary**:
- Which scenario was completed
- Files created or modified
- Tests added and what they verify
- Pipeline status (green or what's failing)

**What does NOT go in the summary**:
- The full conversation history
- Rationale for decisions (that belongs in commit messages)
- Unimplemented scenarios (those are already in the Blueprint)

**Example**:
```
Work Order 1 complete: Scenario 1 (request within limit returns 200 with quota headers).

Files created:
- src/redis.ts — Redis client with connection pooling
- src/middleware/rate-limit.ts — middleware that checks request count and adds X-RateLimit headers

Tests added:
- src/middleware/rate-limit.test.ts — covers Scenario 1 only

All pipeline checks pass. Next: Scenario 2 (429 response when limit exceeded).
```

The next session loads: Intent summary (2 sentences) + Blueprint + next scenario + relevant files + this handoff note. Nothing else.
```

**Effort**: ~20 minutes

---

### ITEM 4: UPDATE — `02-Framework/Cap-5-Execution.md`

**The gap**: Cap 5 covers how to direct agents effectively but is missing two explicit rules about human authority and pipeline discipline that prevent common failure modes.

**What to add** — two new sections:

```markdown
## Two Rules That Are Not Negotiable

### Rule 1: Agents Don't Ship Their Own Work

The Agent Orchestrator (you) reviews and approves every work order before it merges. Always.

This isn't about distrust — it's about the fundamental nature of the PDLC model. Agents implement. Humans decide. The moment an agent starts promoting its own changes, the intent-to-code chain loses its human checkpoint. Intent drift and architectural creep follow.

**In practice**:
- Every agent-generated work order requires a PR or review step before merge
- The Agent Orchestrator confirms: Does this match the Blueprint? Does this match the Intent?
- "Tests pass" is not approval — it's a necessary condition, not a sufficient one

### Rule 2: Red Pipeline = No New Work Orders

If the build is broken, the only valid work is restoring it.

When the pipeline is red:
- Stop starting new work orders
- Direct the agent to fix only the failing tests
- Do not add new features during a restore session
- Do not merge unrelated work orders while broken

**Why this matters**: A broken pipeline means your executable truth is broken. Adding new work orders on top of a broken foundation creates compounding failures — each new commit makes the root cause harder to find.

**In practice**: At the start of every work order session, check pipeline status. If red, the session objective is "restore green," not "implement Scenario 2."
```

**Effort**: ~15 minutes

---

### ITEM 5: UPDATE — `02-Framework/Cap-0-Guardrails.md`

**The gap**: Cap 0 defines automated enforcement but doesn't explain the relationship to System Constraints (which are now a separate document), and doesn't specify the recommended ordering of pre-commit checks.

**What to add**:

```markdown
## System Constraints vs Guardrails

These two work together — they're not the same thing.

**System Constraints** = *What* the rules are. The explicit, versioned document that defines your organization's non-negotiable standards. Lives in `02-Framework/System-Constraints.md`.

**Guardrails** = *How* the rules are enforced. The automated gates that check every commit against those standards. Lives in your CI/CD pipeline and pre-commit hooks.

**Example**:
- System Constraint: "API endpoints must respond in <500ms at p99"
- Guardrail: Performance test in CI that fails the build if p99 exceeds 500ms

You need both. System Constraints without Guardrails are aspirations. Guardrails without System Constraints are arbitrary gates nobody can explain.

## Recommended Pre-Commit Gate Order

Order matters. Fast, deterministic checks go first — they fail in seconds and don't cost tokens. AI-assisted review goes last — only on code that's already mechanically sound.

| Order | Gate | Blocks commit? |
|-------|------|----------------|
| 1 | Lint and format | Yes |
| 2 | Type check | Yes |
| 3 | Secret scan | Yes |
| 4 | Static security analysis (SAST) | Yes |
| 5 | Accessibility lint | Warns only |
| 6 | Agent-assisted review (when configured) | Yes |

**Why this order**: A security scan finding is cheap to catch in 5 seconds. Running AI-assisted review on code that has a type error wastes tokens and produces noise. Fix the mechanical issues first, then ask for judgment calls.
```

**Effort**: ~15 minutes

---

### ITEM 6: UPDATE — `02-Framework/Framework-Overview.md`

**What to add** — update the capability list to include System Constraints:

```markdown
## The Capability Foundation: System Constraints

Before the seven capabilities begins a prerequisite: defining your System Constraints.

System Constraints are the global rules that apply to every capability, every work order, every commit. They live in `02-Framework/System-Constraints.md` and are loaded at the start of every agent session.

Think of them as the rules of the factory floor — they don't change based on what product you're building today.

**Cap 0 (Guardrails) enforces System Constraints automatically.**
The rest of the capabilities build on that foundation.
```

**Effort**: ~10 minutes

---

### ITEM 7: UPDATE — `03-Implementation/05-Execution-Guide.md`

**What to add** — three new sections expanding the existing guide:

#### Section A: Managing the Review Queue (WIP Limits)

```markdown
## Managing the Review Queue

Agents generate work orders faster than humans can review them. Left unmanaged, the review queue fills up, reviewers feel pressure to approve quickly, and reviews stop being useful.

**The rule**: Maximum 3 work orders awaiting review at any time. When the queue hits 3, stop starting new work orders until reviews are complete.

**How to track it**:
- Use GitHub labels: `agent-generated` (purple) and `awaiting-review` (yellow)
- Before starting a new work order session, check: How many PRs are awaiting review?
- If ≥ 3 → review first, then start new work

**Why 3 is the right limit**: Below 3, reviewers can stay familiar with recent context. Above 3, reviews start compressing — reviewers lose the thread and start rubber-stamping.

**The rubber-stamp warning sign**: Reviews completing in under 5 minutes. A meaningful review of a work order takes at least 10–15 minutes — checking intent alignment, Blueprint compliance, and code quality. Consistently fast reviews mean the queue pressure is real.

**Scaling the limit**: Teams with faster review cycles can run at 4–5. Teams where reviews take longer should drop to 2. The number isn't sacred — the principle is: keep the queue drainable.
```

#### Section B: Work Order Provenance

```markdown
## Work Order Provenance: Tagging Agent-Generated Commits

Every commit from an agent session should carry enough information to answer these questions six months from now:
- Which work order drove this change?
- Which agent and tool generated it?
- What intent (PRD) authorized it?

Without this, when a deployment goes wrong, you're guessing at root causes. With it, you can trace failures back to specific work orders, agent versions, and prompts — and improve them.

**Standard commit footer for agent-generated work**:
```
feat: Add rate limiting middleware

Implement 429 responses for requests exceeding 100 requests/minute.

Work-Order: WO-123
Intent: PRD-45 (Search API Rate Limiting)
Agent: Claude Sonnet 4.5 (Cursor)
Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

**The minimum**: Work-Order reference + Agent identity. The rest is good to have.

**Monthly review**: Look at rollbacks in the past 30 days. Were they from specific work order types? Specific agents? Specific prompt patterns? Provenance data makes that analysis possible.
```

#### Section C: The Work Order Session Checklist

```markdown
## Work Order Session Checklist

Run through this at the start and end of every session.

### Before Starting
- [ ] Pipeline is green (if red, restore first)
- [ ] Review queue is < 3 unreviewed work orders
- [ ] System Constraints loaded for this work order's domain
- [ ] Blueprint open and the target scenario identified
- [ ] Session handoff note from prior work order loaded (if applicable)
- [ ] Context pruned: only what's needed for this scenario

### During the Session
- [ ] Agent is implementing exactly one scenario
- [ ] Agent writes acceptance tests before production code
- [ ] Agent flags missing context rather than inferring it
- [ ] Agent does not modify files outside the work order scope

### Before Committing
- [ ] All pre-commit gates pass (lint, type check, secret scan, SAST)
- [ ] Tests pass and cover the scenario
- [ ] Code reviewed against Blueprint (not just "tests pass")
- [ ] Code reviewed against System Constraints
- [ ] Commit message includes Work-Order reference and agent attribution

### After Committing
- [ ] Write session handoff note (which scenario, which files, pipeline status)
- [ ] Reset context before next session
- [ ] Check review queue — is it ≥ 3? If so, review before next session
```

**Effort**: ~30 minutes total for all three sections

---

### ITEM 8: UPDATE — `03-Implementation/Tool-Setup-Guide.md`

**What to add** — new setup step for provenance tracking:

```markdown
## Step 7: Configure Work Order Provenance (10 minutes)

### A. Git Commit Template

Create a commit message template so provenance fields don't get forgotten:

```bash
cat > ~/.gitmessage << 'EOF'
# Type: feat | fix | refactor | test | chore
# Title: <type>: <what changed> (50 chars max)

# Body: What and why (not what the diff shows)

# For agent-generated work orders, add:
# Work-Order: WO-XXX
# Intent: PRD-XX (Feature Name)
# Agent: [Model] ([Tool])
# Co-Authored-By: [Model] <noreply@anthropic.com>
EOF

git config --global commit.template ~/.gitmessage
```

### B. GitHub Labels for Queue Management

```bash
gh label create "agent-generated" --color "7B2FBE" --description "Generated by AI agent in work order session"
gh label create "awaiting-review" --color "FBCA04" --description "Pending Agent Orchestrator review"
```

Check your current queue depth before starting a session:
```bash
gh pr list --label "agent-generated,awaiting-review" --json number,title,createdAt
```

### C. Cursor Rules Update

Add to your `.cursorrules` file under commit guidance:

```markdown
## Commit Format for Agent-Generated Work Orders

Every commit you generate must include:
- Work-Order: reference to the work order ID
- Agent: your model name and the tool (e.g., "Claude Sonnet 4.5 (Cursor)")
- Co-Authored-By: your attribution line

Do not commit without these fields.
```
```

**Effort**: ~15 minutes

---

### ITEM 9: UPDATE — `03-Implementation/Common-Anti-Patterns.md`

**What to add** — three new anti-patterns:

```markdown
### ❌ Review Queue Pileup

**What it looks like**: Ten or more agent-generated PRs await review. Reviewers feel pressure to approve quickly. Reviews drop below 5 minutes each. Drift accumulates silently.

**Why it happens**: Agent velocity is not limited. Orchestrators keep starting new work orders while reviews pile up. Reviewers feel it's more important to "keep pace" with the agent than to review carefully.

**Why it fails**: The review step is the last human checkpoint before code ships. When reviews become rubber-stamps, intent drift, architectural violations, and correctness issues pass undetected. The pipeline catches mechanical errors — it cannot catch "this solves the wrong problem."

**Fix**: WIP limits. Maximum 3 work orders awaiting review. Agent stops. Reviews happen. Queue drains. Then continue.

See: [05-Execution-Guide.md — Managing the Review Queue](05-Execution-Guide.md)

---

### ❌ Ghost Commits (Missing Work Order Provenance)

**What it looks like**: Agent-generated commits are indistinguishable from human commits. No work order reference. No agent attribution. When something breaks in production, the trace-back requires reading code diffs to guess at context.

**Why it happens**: Provenance isn't set up in the commit template. It's treated as optional. Teams are in a hurry and skip the footer.

**Why it fails**: When a deployment fails at 2am, you want to know immediately which work order produced it, which agent generated it, and which PRD authorized it. Without provenance, each post-mortem starts with a detective exercise instead of a root cause.

**Fix**: Commit template with required fields. Work-Order reference + Agent identity is the minimum.

See: [05-Execution-Guide.md — Work Order Provenance](05-Execution-Guide.md)

---

### ❌ Green Tests, Wrong Solution (False Pipeline Confidence)

**What it looks like**: All tests pass. The pipeline is green. The work order is approved quickly because "it works." Three weeks later, the code is flagged in a review as unmaintainable, architecturally wrong, or solving the wrong problem.

**Why it happens**: Teams conflate "pipeline green" with "correct." Tests verify mechanical behavior — they cannot verify intent alignment, architectural fitness, or long-term maintainability. Agents are very good at making tests pass. They are not good at knowing whether the tests are asking the right questions.

**Why it fails**: The pipeline is a necessary gate, not a sufficient one. Passing tests prove the code does what the tests say. They do not prove the tests say the right thing, or that the solution fits the architecture, or that the team can maintain it in six months.

**Fix**: Human review is non-negotiable — even when tests pass. The review checks three things the pipeline cannot:
1. Does this match the Intent (PRD)?
2. Does this match the Blueprint architecture?
3. Can the team understand and modify this in six months?

See: [Cap-5-Execution.md — Rule 1: Agents Don't Ship Their Own Work](../02-Framework/Cap-5-Execution.md)
```

**Effort**: ~20 minutes

---

### ITEM 10: UPDATE — `00-Introduction/Glossary.md`

**What to add** — five new terms:

```markdown
### System Constraints
The global non-functional rules that apply to every work order, regardless of feature. Defined once, enforced everywhere.

**Examples**: "All SQL queries use parameterized statements." "API endpoints respond in <500ms p99." "External calls have timeout configuration."

**Authority**: System Constraints override per-feature decisions. If a Blueprint conflicts with a System Constraint, the Blueprint is wrong.

**See**: [02-Framework/System-Constraints.md](../02-Framework/System-Constraints.md)

---

### Work Order Provenance
The commit-level record of which work order, agent, and intent produced a code change.

**What to record**: Work order ID, Intent/PRD reference, agent identity (model + tool), timestamp.

**Why it matters**: Enables root cause analysis when deployments fail and pattern recognition for improving work order templates over time.

**See**: [03-Implementation/05-Execution-Guide.md](../03-Implementation/05-Execution-Guide.md)

---

### WIP Limit (Work-in-Progress Limit)
A cap on the number of agent-generated work orders awaiting review at any time.

**Recommended limit**: 3. When the queue hits 3, stop starting new work orders until reviews complete.

**Why it works**: Keeps review quality high. Prevents rubber-stamping. Ensures the Agent Orchestrator stays close to the work.

**See**: [03-Implementation/05-Execution-Guide.md](../03-Implementation/05-Execution-Guide.md)

---

### Session Handoff Note
A one-paragraph summary written at the end of a work order session, used to initialize the next session without loading full conversation history.

**What to include**: Which scenario completed, files created or modified, tests added, pipeline status, next scenario.

**Why it matters**: Prevents context accumulation across sessions. Keeps each work order session focused on exactly one scenario.

**See**: [02-Framework/Cap-4-Work-Orders.md](../02-Framework/Cap-4-Work-Orders.md)

---

### Refactor Work Order
A special work order type with a single constraint: no behavior change.

**Purpose**: Planned cleanup of technical debt accumulated during feature work orders. Scheduled every 3–5 feature work orders.

**Key rule**: Never mix refactoring and feature work in the same commit.

**See**: [03-Implementation/Agentic-Maintenance-Practices.md](../03-Implementation/Agentic-Maintenance-Practices.md)
```

**Effort**: ~15 minutes

---

## Summary Table

| # | File | Type | What Changes | Effort |
|---|------|------|-------------|--------|
| 1 | `02-Framework/System-Constraints.md` | **NEW** | Full document: global rules, categories, authority hierarchy, how to define and load | 45 min |
| 2 | `03-Implementation/Agentic-Maintenance-Practices.md` | **NEW** | Full document: version-control config, refactor work orders, template tracking, quarterly context pruning | 30 min |
| 3 | `02-Framework/Cap-4-Work-Orders.md` | Update | Add: BDD scenario as atomic boundary, scenario sequencing, session handoff note format | 20 min |
| 4 | `02-Framework/Cap-5-Execution.md` | Update | Add: two non-negotiable rules (agents don't ship own work; red pipeline = restore only) | 15 min |
| 5 | `02-Framework/Cap-0-Guardrails.md` | Update | Add: System Constraints vs Guardrails distinction; recommended pre-commit gate order | 15 min |
| 6 | `02-Framework/Framework-Overview.md` | Update | Add: System Constraints as capability foundation | 10 min |
| 7 | `03-Implementation/05-Execution-Guide.md` | Update | Add: WIP limits, work order provenance, session checklist | 30 min |
| 8 | `03-Implementation/Tool-Setup-Guide.md` | Update | Add: commit template, GitHub labels, Cursor rules for provenance | 15 min |
| 9 | `03-Implementation/Common-Anti-Patterns.md` | Update | Add: Review Queue Pileup, Ghost Commits, Green Tests False Confidence | 20 min |
| 10 | `00-Introduction/Glossary.md` | Update | Add: System Constraints, Provenance, WIP Limit, Session Handoff Note, Refactor Work Order | 15 min |
| | **TOTAL** | **2 new + 8 updates** | | **~3 hours** |

---

## Execution Order

Do these in order — later items depend on the new files created first.

### Phase 1: Foundation Documents (75 min)
1. Create `System-Constraints.md` — establishes the new artifact
2. Create `Agentic-Maintenance-Practices.md` — establishes the new practices
3. Update `Glossary.md` — adds all new terms

### Phase 2: Framework Updates (40 min)
4. Update `Cap-0-Guardrails.md` — adds System Constraints relationship + gate order
5. Update `Framework-Overview.md` — adds System Constraints to capability foundation
6. Update `Cap-4-Work-Orders.md` — adds scenario boundary + session handoff
7. Update `Cap-5-Execution.md` — adds two non-negotiable rules

### Phase 3: Implementation Guides (65 min)
8. Update `05-Execution-Guide.md` — adds WIP limits, provenance, session checklist
9. Update `Tool-Setup-Guide.md` — adds provenance setup
10. Update `Common-Anti-Patterns.md` — adds three new patterns

---

## Success Criteria

- [ ] System Constraints documented as a first-class PDLC artifact with clear authority hierarchy
- [ ] Work order session model updated: one scenario = one session = one commit
- [ ] Session handoff note pattern documented and exemplified
- [ ] Two non-negotiable rules added to Cap-5: agents don't ship own work; restore before new features
- [ ] WIP limits (max 3) documented with practical implementation guidance
- [ ] Work order provenance documented with commit format and monthly review process
- [ ] Agentic Maintenance Practices documented: 4 practices with quarterly cadence
- [ ] Pre-commit gate order documented in Cap-0
- [ ] 3 new anti-patterns added with concrete fixes
- [ ] 5 new glossary terms added
- [ ] All new cross-references work
- [ ] Both locations synced: Google Drive + Vault copy

---

## Future Enhancements (v1.2 — Do Not Start Yet)

Documented for completeness. These require more design before implementation.

**Expert Review Agents**: A path to automating parts of the review process. Five specialized agent types (test fidelity, implementation coupling, architectural conformance, intent alignment, constraint compliance). Not worth implementing until WIP limits and provenance are in place and the team has 2+ months of agent session data to calibrate against.

**Tokenomics Guide**: Context optimization strategies for teams running many agent sessions daily. Relevant when cost or context window limits become a practical constraint. Premature for most teams.

**Agent Configuration Reference**: Multi-tier agent architecture for teams building their own orchestration. Relevant for teams at Cap 5+ maturity who are automating orchestration itself. Not relevant for teams still learning the manual loop.

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| v1.0 | Feb 19, 2026 AM | Initial plan: System Constraints, WIP Limits, Provenance, Anti-Patterns (3 items) |
| v1.1 | Feb 19, 2026 PM | Full revision after reviewing all 8 ACD subpages: added Session Boundary model, Maintenance Practices, two non-negotiable execution rules, pre-commit gate order, Session Handoff Note, 5 glossary terms. Expanded from 7 to 10 items. |

**Last Updated**: February 19, 2026
**Execution Status**: ⏳ Ready to Execute
