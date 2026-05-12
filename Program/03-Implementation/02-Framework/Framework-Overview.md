# PDLC Capability Framework Overview

**TL;DR**: Seven capabilities your team must master (in order) to use AI agents safely and productively. From Guardrails (non-negotiable safety) to Sync (reality matches specs).

**Reading Time**: 25 minutes

---

## What This Framework Is

The **PDLC Capability Framework** defines what teams need to learn to build software with AI agents—not just Copilot-assisted coding, but AI-native development where agents execute from locked specifications.

**Not a process**. Not a methodology. **A progression of capabilities** your team develops over ~8-10 weeks.

**Each capability builds on the previous**:
- Cap 0 → Guardrails (safety foundation)
- Cap 1 → Intent (clear specs)
- Cap 2 → Decomposition (independent features)
- Cap 3 → Blueprints (detailed designs)
- Cap 4 → Work Orders (atomic tasks)
- Cap 5 → Execution (agents build code)
- Cap 6 → Sync (detect drift)

**You can't skip ahead.** Cap 3 (Blueprints) requires Cap 1 (Intent). Cap 5 (Execution) requires Cap 4 (Work Orders).

Before any capability begins, there is a prerequisite: **System Constraints**.

System Constraints are the global rules that apply to every capability, every work order, every commit. They define your organization's non-negotiable standards — security, performance, reliability, observability, organizational rules — that agents must respect regardless of what any individual work order says. Cap 0 (Guardrails) enforces them automatically. The rest of the capabilities build on that foundation.

**See**: [System-Constraints.md](System-Constraints.md)

---

## The Seven Capabilities (Quick Reference)

```
┌─────────────────────────────────────────────────────────────┐
│  Cap 0: Guardrails                                          │
│  Non-negotiable safety gates (CI/CD, testing, security)    │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Cap 1: Intent                                              │
│  Machine-digestible PRDs (no ambiguity, no hallucination)  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Cap 2: Decomposition                                       │
│  Break features into independent, bounded nodes             │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Cap 3: Blueprints                                          │
│  Executable specs (architecture, APIs, schema, tests)       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Cap 4: Work Orders                                         │
│  Atomic tasks (1 commit, <7 files, <45 min)                │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Cap 5: Execution                                           │
│  Agents build from locked specs (Cursor, Claude Code)       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  Cap 6: Sync                                                │
│  Reality matches specs (detect and fix drift)               │
└─────────────────────────────────────────────────────────────┘
```

---

## Why Capabilities (Not Just Tools)

**Tool-only approach fails**:
- "We bought Cursor, so we're AI-native" ❌
- Agents hallucinate without clear specs
- Code drifts from intent
- No one knows what "done" means

**Capability approach succeeds**:
- Teams **learn** how to write specs that prevent hallucination (Cap 1)
- Teams **learn** how to decompose features so agents don't get confused (Cap 2)
- Teams **learn** how to detect when code doesn't match specs (Cap 6)

**Tools enable capabilities. Capabilities deliver value.**

---

## Two Layers: Disciplines vs. Technology

PDLC has two distinct layers. Understanding this prevents the most common adoption mistake: buying a tool and skipping the discipline.

### Layer 1 — Three Human Disciplines (what PDLC coaches)

These are craft skills developed by people. No tool teaches them. No tool replaces them.

**Product Management Discipline** (Cap 1: Intent)
- Writing machine-readable requirements that leave no room for AI interpretation
- Locking intent before any downstream work begins
- Owning the "what" so engineers and agents own only the "how"

**Architecture Discipline** (Caps 2–3: Decomposition + Blueprints)
- Breaking features into independently executable nodes
- Writing executable specs (architecture, APIs, schema, tests, failure modes)
- Making design decisions explicit so agents can't make them implicitly

**Engineering Discipline** (Caps 0, 4–6: Guardrails, Work Orders, Execution, Sync)
- Encoding quality gates that agents can't bypass
- Generating atomic work orders agents can execute without clarifying questions
- Detecting and reconciling drift between specs and code

These three disciplines are what PDLC coaching develops. They work regardless of which technology stack the team uses.

### Layer 2 — Technology (what clients choose)

The toolchain executes against the disciplines above. It is client-chosen, not methodology-prescribed.

- **Reference implementation**: 8090 Software Factory + Cursor + GitHub Actions + Claude
- **Alternative stacks**: Factory.ai + Linear, Notion + GitHub, or any combination that covers the capabilities

See [Toolchain-Options.md](../05-Reference/Toolchain-Options.md) for the full comparison.

**The critical distinction**: A team with strong Product Management and Architecture discipline will succeed with any reasonable toolchain. A team with the best toolchain but weak discipline will produce hallucinated code faster. The disciplines come first. The technology serves them.

**When tools change** (and they will), the disciplines stay constant. Tool-dependent teams retrain from scratch. Discipline-mature teams adopt new tools in days.

---

## Two Implementation Models

The same seven capabilities can be implemented in two architecturally distinct ways. This is a structural decision that precedes toolchain selection.

**Pipeline Model** — Specialized planning tools (Refinery, Planner) produce locked artifacts. The execution agent is a terminal consumer: it receives finished specs and builds to them. Artifacts are inter-system contracts — complete because the agent was never present during planning. Optimizes for scale, parallel execution, and governance. Best fit: 20+ engineers, multiple teams, audit requirements.

**Focus Model** — The same human-agent pair collaborates from requirements through implementation. The agent is an active reasoning partner, not just an executor: it clarifies intent, identifies gaps, proposes designs. Artifacts are coherence checkpoints — complete enough that a fresh session can restore alignment. Optimizes for individual and small-team effectiveness with minimum ceremony. Best fit: 1–5 engineers, greenfield, technically sophisticated teams.

Both models apply all seven capabilities. The disciplines don't change. What changes is who does what, what artifacts are for, and what "complete" means.

**See**: [Implementation-Models.md](Implementation-Models.md) for the full comparison, capability-by-capability differences, and how to choose.

---

## Right-Sizing PDLC to Task Complexity

Not every task needs the full pipeline. Structure is opt-in — scale it to the complexity and risk of what you're building.

| Task Size | What It Looks Like | PDLC Assembly |
|---|---|---|
| **Small fix** | Bug, config change, <7 files, obvious scope | Work Order → Execution → Done |
| **Medium feature** | 1-2 nodes, clear intent, no new architecture | Intent → Work Orders → Execution → Sync check |
| **Large feature / epic** | Multiple nodes, new architecture, cross-team | Full loop: all 7 Caps in order |
| **New product / system** | Greenfield, high uncertainty, many stakeholders | Full loop + extended Intent and Decomposition phases |

**The test**: How much would a wrong assumption cost?
- Small fix → Low cost → lighter process
- New system → High cost → heavier process

Teams that apply full PDLC to every small bug create overhead that drives shortcuts. Teams that skip PDLC on complex features create drift that derails delivery. Match the process to the risk.

---

## Capability Progression (8-10 Week Timeline)

### **Week 1: Cap 0 (Guardrails)**
- Set up CI/CD pipelines
- Configure pre-commit hooks (tests, linting, security)
- Establish testing discipline
- **Outcome**: Agents can't bypass quality gates

---

### **Weeks 2-3: Cap 1 (Intent)**
- Write machine-digestible PRDs
- Collaborate with agents in Refinery
- Lock specs before downstream work
- **Outcome**: PRDs are unambiguous; agents don't hallucinate

---

### **Weeks 3-4: Cap 2 (Decomposition)**
- Break features into independent nodes
- Identify foundational vs. feature work
- Pass the independence test (no cross-node leakage)
- **Outcome**: Features can be built in parallel

---

### **Weeks 4-5: Cap 3 (Blueprints)**
- Create executable specs (architecture, APIs, schema, tests)
- Document failure modes and assumptions
- Lock blueprints when complete
- **Outcome**: Blueprints are so detailed that agents can code without clarifying questions

---

### **Weeks 5-6: Cap 4 (Work Orders)**
- Generate atomic work orders (1 commit, <7 files, <45 min)
- Define clear acceptance criteria
- Manage dependencies
- **Outcome**: Work orders fit in agent context windows

---

### **Weeks 6-8: Cap 5 (Execution)**
- Use Cursor/Claude Code to execute work orders
- Validate agent output against specs
- Manage context windows (fresh sessions per work order)
- **Outcome**: Agents generate passing code 80%+ of the time

---

### **Weeks 8-10: Cap 6 (Sync)**
- Detect drift between specs and code
- Reconcile drift (update code or spec, re-lock)
- Maintain single source of truth
- **Outcome**: Artifacts always match reality

---

## How Capabilities Connect (The Full Loop)

```
   ┌──────────────┐
   │ Customer     │
   │ Problem      │
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Cap 1:       │  Intent Architect writes PRD
   │ Intent (PRD) │  (What to build, not how)
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Cap 2:       │  Break into independent nodes
   │ Decomposition│  (Foundational + Feature)
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Cap 3:       │  Detailed specs per node
   │ Blueprints   │  (Architecture, APIs, schema, tests)
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Cap 4:       │  Atomic tasks per blueprint
   │ Work Orders  │  (1 commit, <7 files, <45 min)
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Cap 5:       │  Agent Orchestrator executes
   │ Execution    │  (Cursor/Claude builds code)
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Cap 6:       │  Detect drift, reconcile
   │ Sync         │  (Code ↔ Spec alignment)
   └──────┬───────┘
          │
          ↓
   ┌──────────────┐
   │ Production   │  Deployed, monitored
   │ (Shipped!)   │
   └──────────────┘
```

**The loop repeats**: Each new feature goes through Intent → Decomposition → Blueprints → Work Orders → Execution → Sync.

**The loop begins at Customer Problem — but identifying the right customer problem requires a discovery phase that precedes Cap 1.** Before writing a PRD, Intent Architects validate that the problem is real, the segment is defined, and a hypothesis exists about what success looks like. A spec written on an unvalidated assumption executes faithfully and still delivers the wrong thing.

See [01-Foundations/Discovery-Practices.md](../01-Foundations/Discovery-Practices.md) for what discovery is and why it matters, and [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md) for the step-by-step process.

---

## Capability Assessments (How You Know You're Ready)

Each capability has **exit criteria**. Teams must demonstrate mastery before progressing.

### **Cap 0 Exit Criteria**
- [ ] CI/CD pipeline runs on every commit
- [ ] Pre-commit hooks enforce quality (tests, linting, security)
- [ ] Broken tests block commits
- [ ] Teams understand why guardrails exist

**Test**: Try to commit untested code. It should be rejected automatically.

---

### **Cap 1 Exit Criteria**
- [ ] PRDs are unambiguous (no "TBD" sections)
- [ ] Agents don't hallucinate when reading PRDs
- [ ] Specs are locked before decomposition begins
- [ ] Teams can explain every assumption in the PRD

**Test**: Give the PRD to a new team member. Can they execute without clarifying questions?

---

### **Cap 2 Exit Criteria**
- [ ] Features are decomposed into independent nodes
- [ ] Nodes pass the independence test (no cross-node dependencies)
- [ ] Foundational vs. feature work is clearly separated
- [ ] Teams can explain why nodes are bounded this way

**Test**: Can one node be built without knowing the internals of another?

---

### **Cap 3 Exit Criteria**
- [ ] Blueprints include architecture, APIs, schema, tests
- [ ] Blueprints document failure modes and assumptions
- [ ] Blueprints are complete (no "TBD" fields)
- [ ] Teams can code from blueprints without clarifying questions

**Test**: Hand the blueprint to an agent. Can it generate code without asking for missing details?

---

### **Cap 4 Exit Criteria**
- [ ] Work orders are atomic (1 commit, <7 files, <45 min)
- [ ] Acceptance criteria are clear and testable
- [ ] Dependencies are explicit
- [ ] Work orders can be regenerated safely

**Test**: Delete the work order and regenerate it. Does it produce the same result?

---

### **Cap 5 Exit Criteria**
- [ ] Agents execute work orders from locked specs
- [ ] Teams validate agent output against blueprints
- [ ] Context windows are managed (fresh sessions per work order)
- [ ] Agents generate passing code 80%+ of the time

**Test**: Execute 5 work orders. At least 4 should pass tests on first try.

---

### **Cap 6 Exit Criteria**
- [ ] Drift is detected automatically (code ≠ spec)
- [ ] Teams reconcile drift (update code or spec, re-lock)
- [ ] Single source of truth is maintained
- [ ] No orphaned assumptions

**Test**: Introduce intentional drift. Does the team detect and fix it within 1 day?

---

## Graduation: When Is Your Team "Capable"?

**Your team graduates when**:
1. They can run the full loop (Cap 0 → Cap 6) independently
2. They ship a feature end-to-end without coach intervention
3. They pass capability assessments at >80%
4. They demonstrate internalized process (not mechanical following)

**Proof of graduation**: Build a second feature with less friction than the first.

---

## Common Mistakes (And How to Avoid Them)

### ❌ **Skipping Cap 0 (Guardrails)**
**What happens**: Agents write untested code fast. Quality collapses.

**Fix**: Cap 0 is non-negotiable. Set up CI/CD first.

---

### ❌ **Rushing Through Cap 1 (Intent)**
**What happens**: Vague specs → Agents hallucinate → Rework.

**Fix**: Spend time on intent. Lock specs before moving forward.

---

### ❌ **Cross-Node Leakage (Cap 2)**
**What happens**: Nodes depend on each other's internals → Can't parallelize.

**Fix**: Pass the independence test. Rewrite nodes if they leak.

---

### ❌ **"TBD" in Blueprints (Cap 3)**
**What happens**: Agents guess. Guesses are wrong. Rework.

**Fix**: Blueprints must be complete before work orders are created.

---

### ❌ **Work Orders Too Big (Cap 4)**
**What happens**: Agents lose track. Code doesn't match spec.

**Fix**: Keep work orders <7 files, <45 min. Break big tasks into smaller ones.

---

### ❌ **Agents Make Design Decisions (Cap 5)**
**What happens**: Drift. Code doesn't match blueprints.

**Fix**: Agents execute specs, not create them. Humans design; agents build.

---

### ❌ **Skipping Sync (Cap 6)**
**What happens**: Code drifts from specs. No one notices until QA.

**Fix**: Sync after every work order batch. Reconcile drift immediately.

---

## How Long Does It Take to Master?

| Capability | Time to Learn | Time to Master |
|------------|--------------|----------------|
| **Cap 0: Guardrails** | 1 week | 2 weeks |
| **Cap 1: Intent** | 1-2 weeks | 3-4 weeks |
| **Cap 2: Decomposition** | 1-2 weeks | 4-6 weeks |
| **Cap 3: Blueprints** | 1-2 weeks | 3-4 weeks |
| **Cap 4: Work Orders** | 1 week | 2-3 weeks |
| **Cap 5: Execution** | 2-3 weeks | 4-6 weeks |
| **Cap 6: Sync** | 1-2 weeks | 3-4 weeks |

**Total**: 8-10 weeks to learn all capabilities. 12-16 weeks to master.

**Mastery** = Internalized. Teams execute without thinking about the steps.

---

## Visual Roadmap

![PDLC Capability Progression](../images/pdlc-maturity-adapted.png)

**Visual shows**:
- Progression from Cap 0 (foundation) to Cap 6 (advanced)
- How capabilities build on each other
- Approximate timeline for team development

---

## For Coaches: How to Teach Capabilities

### **Week 1 (Cap 0)**
- Demo: Show what happens when tests are skipped (breakage)
- Practice: Set up pre-commit hooks as a team
- Validate: Try to commit untested code (should be blocked)

### **Weeks 2-3 (Cap 1)**
- Demo: Show what happens when PRD is vague (agent hallucinates)
- Practice: Write PRD collaboratively in Refinery
- Validate: Give PRD to agent; does it ask clarifying questions?

### **Weeks 3-4 (Cap 2)**
- Demo: Show cross-node leakage (dependencies break parallelization)
- Practice: Decompose a feature into independent nodes
- Validate: Pass the independence test

### **Weeks 4-5 (Cap 3)**
- Demo: Show what happens with incomplete blueprints (agent guesses)
- Practice: Write complete blueprints (architecture, APIs, schema, tests)
- Validate: Agent can code from blueprint without asking questions

### **Weeks 5-6 (Cap 4)**
- Demo: Show what happens when work orders are too big (agent loses track)
- Practice: Create atomic work orders (1 commit, <7 files, <45 min)
- Validate: Work orders fit in agent context windows

### **Weeks 6-8 (Cap 5)**
- Demo: Show agents executing from locked specs
- Practice: Use Cursor/Claude to build 5-10 work orders
- Validate: 80%+ of work orders pass tests first try

### **Weeks 8-10 (Cap 6)**
- Demo: Show drift (code ≠ spec)
- Practice: Detect and reconcile drift
- Validate: Drift is caught and fixed within 1 day

---

## Next Steps

Now that you understand the framework, dive into individual capabilities:

1. **[Cap-0-Guardrails.md](Cap-0-Guardrails.md)** - Non-negotiable safety foundation
2. **[Cap-1-Intent.md](Cap-1-Intent.md)** - Machine-digestible PRDs
3. **[Cap-2-Decomposition.md](Cap-2-Decomposition.md)** - Independent feature nodes
4. **[Cap-3-Blueprints.md](Cap-3-Blueprints.md)** - Executable specifications
5. **[Cap-4-Work-Orders.md](Cap-4-Work-Orders.md)** - Atomic tasks
6. **[Cap-5-Execution.md](Cap-5-Execution.md)** - Agent orchestration
7. **[Cap-6-Sync.md](Cap-6-Sync.md)** - Drift detection and reconciliation

**Or jump to implementation guides**: [03-Implementation/](../03-Implementation/) for step-by-step how-tos.

---

## The Bottom Line

**PDLC is a capability progression, not a certification.**

You don't "complete" PDLC. You continuously improve.

**The goal**: Teams ship features in hours (not weeks), with quality (not technical debt), and confidence (not hope).

**The outcome**: 10-15x productivity gains within 10 weeks.

**Start here**: [Cap-0-Guardrails.md](Cap-0-Guardrails.md) - Build the safety foundation first.

---

**Last Updated**: February 26, 2026
**Audience**: Teams, coaches, architects
**Source**: PDLC Capability Framework, cohort learnings, production deployments
