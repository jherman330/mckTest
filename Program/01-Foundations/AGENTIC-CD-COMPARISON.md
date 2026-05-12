# Agentic CD vs PDLC Playbook: Gap Analysis

**TL;DR**: High alignment on philosophy (85%+). Key gaps: System Constraints artifact, multi-tier agent architecture, small-batch session model, expert validation agents, tokenomics, and maintenance practices.

**Analysis Date**: February 19, 2026 (updated — all 8 ACD subpages reviewed)
**Sources**: minimumcd.org/agentic-cd/ + all 8 subpages at migration.minimumcd.org/docs/agentic-cd/

---

## Executive Summary

### Alignment Score: 82% ✅ (revised down from 85% after subpage review)

**Strong Alignment** (no changes needed):
- Core philosophy: human-owned intent, agent execution
- Artifact-based approach: intent → spec → code
- Pipeline enforcement and guardrails (Cap 0)
- BDD/Gherkin for behavior specification
- Human authority over specification stages
- Atomic work and small batches (Cap 4)

**Key Gaps in PDLC Playbook** (ordered by priority):

| # | Gap | Impact | Priority |
|---|-----|--------|----------|
| 1 | System Constraints as first-class artifact | High | **NOW** |
| 2 | Small-batch session model ("One BDD scenario. One agent session. One commit.") | High | **NOW** |
| 3 | WIP limits for agent-generated changes | High | **NOW** |
| 4 | Provenance tracking for agent code | High | **NOW** |
| 5 | Multi-tier agent architecture (Orchestrator + Implementation + Review) | Medium | v1.1 |
| 6 | Expert validation agents (5 types) with adoption framework | Medium | v1.1 |
| 7 | Maintenance practices (version-control prompts, scheduled refactoring, skill tracking) | Medium | v1.1 |
| 8 | Tokenomics and context optimization | Low-Medium | v1.1 |
| 9 | 9 mandatory pipeline quality gates (specific list) | Low | v1.1 |
| 10 | Agent-Assisted Specification patterns | Low | v1.2 |
| 11 | Metrics dashboard (4 specific metrics with targets) | Low | v1.2 |

**Disagreements**: None fundamental. Only emphasis differences.

---

## The 8 ACD Core Constraints

ACD extends MinimumCD with 8 specific constraints. PDLC coverage mapped:

| ACD Constraint | PDLC Coverage | Gap? |
|----------------|--------------|------|
| 1. Explicit human-owned intent for every change | ✅ Cap 1: Intent (PRDs) | None |
| 2. Intent and architecture are first-class artifacts | ✅ Cap 1-3: Intent/Decomposition/Blueprints | None |
| 3. All first-class artifacts versioned and delivered together | ⚠️ Implied in Blueprint guide, not explicit | Minor |
| 4. Intended behavior represented independently of implementation | ✅ BDD/Gherkin (just added) | None |
| 5. Consistency enforced between intent, tests, implementation, architecture | ✅ Cap 6: Sync | None |
| 6. Agent changes must comply with all documented constraints | ⚠️ Partial — no System Constraints document | **GAP** |
| 7. **Agents cannot promote their own changes to production** | ❌ Not stated explicitly | **GAP** |
| 8. **While pipeline is red, agents may only fix the pipeline** | ❌ Not stated explicitly | **GAP** |

**New gaps found (constraints 7 & 8)**: PDLC needs to explicitly state these rules in Cap-5-Execution.md and Guardrails.

---

## Detailed Comparison by Subpage

### 1. The Six First-Class Artifacts

| ACD Artifact | PDLC Equivalent | Coverage |
|-------------|----------------|----------|
| Intent Description | Cap 1: PRD/Intent | ✅ Comprehensive |
| User-Facing Behavior | Gherkin BDD scenarios | ✅ Comprehensive |
| Feature Description | Cap 2: Decomposition + Cap 3: Blueprints | ✅ Comprehensive |
| Executable Truth | Cap 3: Blueprints (acceptance tests) | ✅ Comprehensive |
| Implementation | Cap 5: Execution (agent-generated code) | ✅ Comprehensive |
| **System Constraints** | ❌ Not covered as artifact | **MAJOR GAP** |

**System Constraints** = global invariants that transcend individual features (security rules, perf SLAs, org constraints). ACD states these as a first-class delivery artifact that agents reference on every change. PDLC's Cap 0 (Guardrails) covers enforcement, but has no explicit System Constraints document that agents can load.

---

### 2. Small-Batch Agent Sessions (NEW — significant gap)

**ACD Rule**: "One BDD scenario. One agent session. One commit."

**What ACD specifies**:
- Each session implements exactly **one BDD scenario**
- Session ends with a commit — context resets before next session
- Pre-session setup: enumerate ALL scenarios for the story first (ordering matters — each builds on prior)
- Context load = intent summary (1-2 sentences) + feature description + **single scenario** + relevant files + prior session summary
- Context summary (not full history) passed between sessions — factual, brief, ~1 paragraph
- If pipeline fails mid-session, that session can ONLY restore green

**ACD's key insight**: "Stop optimizing your prompts. Start optimizing your decomposition." A well-scoped scenario outperforms a better model given vague scope.

**PDLC's Current Rule** (Cap 4: Work Orders): <7 files, <45 minutes, 1 commit
- ✅ Atomicity rule aligned
- ❌ No BDD scenario as the atomic boundary
- ❌ No context summary pattern between sessions
- ❌ No explicit "pipeline-red means restore-only" rule
- ❌ No pre-session scenario ordering requirement

**Impact**: Medium-High. Our rule is directionally correct but less specific. Adding the BDD scenario boundary + context summary pattern would significantly improve execution discipline.

---

### 3. Recommended Agent Configuration (NEW — significant gap)

**ACD specifies a multi-tier agent architecture** we don't cover at all:

#### Orchestrator Layer
- **Model tier**: Small/mid (no code generation)
- Manages session lifecycle, context distribution
- Does NOT write code
- Enforces pipeline-red rule (blocks new features when CI fails)
- Writes session summaries before context reset

#### Implementation Agent
- **Model tier**: Mid to frontier (reasoning required)
- Receives: intent summary + single BDD scenario + feature description + relevant files + prior session summary
- Writes acceptance tests BEFORE production code
- Does NOT review code

#### Review Orchestrator + 4 Parallel Sub-Agents
- **Model tier**: Small (coordination only)
- Returns structured JSON: `{decision: "pass"|"block", findings: [...]}`

| Review Agent | Validates | Model Tier |
|-------------|-----------|------------|
| Semantic | Logic correctness, intent alignment, untested paths | Mid-frontier |
| Security | Injection (semantic), auth gaps, missing audit events | Mid-frontier |
| Performance | Missing timeouts, resource leaks, missing fallbacks | Small-mid |
| Concurrency | Race conditions, non-idempotent consumers | Mid |

#### Skills (Prompt Templates as Versioned Artifacts)
- `/start-session` — assembles context in stability order, confirms before invoking agent
- `/review` — invokes review orchestrator, blocks commit if "block"
- `/end-session` — validates gates, writes summary, commits, resets
- `/fix` — pipeline-restore mode with minimal context

#### Pre-Commit Hook Sequence (specific ordering matters)
1. Lint-and-format → blocks commit
2. Type-check → blocks commit
3. Secret-scan → blocks commit
4. SAST (pattern injection) → blocks commit
5. Accessibility-lint → warns only
6. AI-review (invokes /review) → blocks commit

**PDLC Gap**: We have Tool-Setup-Guide with general setup, but no multi-tier architecture, no review sub-agents, no skills/prompt templates concept, no specific hook ordering.

---

### 4. Pipeline Enforcement and Expert Agents

**ACD's 5 Expert Validation Agents** (run at pipeline speed):

| Agent | Validates | Enforces |
|-------|-----------|---------|
| Test fidelity | Tests exercise scenarios, edge cases, assertions from spec | Executable Truth |
| Implementation coupling | Tests verify observable behavior, not internal state | Executable Truth |
| Architectural conformance | Implementation follows feature description constraints | Feature Description |
| Intent alignment | Combined change addresses problem in intent description | Intent Description |
| Constraint compliance | Code respects system constraints static analysis can't check | System Constraints |

**Adoption Framework** (4-step replacement cycle):
1. **Identify** — find existing manual validations in code review
2. **Automate** — deploy expert agent as pipeline gate
3. **Validate** — run agent in parallel with human review for minimum 20 cycles, target 90%+ agreement
4. **Remove** — decommission manual review after effectiveness demonstrated

**PDLC Gap**: We noted expert agents as a future gap (v1.2). The specifics here (5 agent types, 20-cycle validation, 90% threshold) are actionable enough to document now.

---

### 5. Pitfalls and Metrics

**ACD's 8 Pitfalls** vs PDLC coverage:

| Pitfall | ACD | PDLC Coverage | Status |
|---------|-----|--------------|--------|
| Agent defines own test scenarios | Human defines scenarios before coding | ✅ Gherkin guide | Covered |
| Review queue backs up | WIP limit: 3 changes, agent pauses | ❌ Not in playbook | **GAP** |
| Passing tests = correct | Human review mandatory for intent/arch | ✅ Partial (Cap 5/6) | Partial |
| No provenance tracking | Tag with agent ID, intent, prompt | ❌ Not in playbook | **GAP** |
| Agent improves out-of-scope code | System prompt constraints limit scope | ✅ Common-Anti-Patterns | Covered |
| Agent resumes without context reset | Session = commit boundary, hard reset | ✅ Execution-Guide | Covered |
| Review agent miscalibrated | Monthly precision tracking, thresholds | ❌ No expert agents yet | Future |
| Skipped prerequisite practices | Follow adoption roadmap order | ✅ Cap 0 required first | Covered |

**ACD's 4 Maintenance Practices** (all gaps in PDLC):

| Practice | What ACD Says | PDLC Coverage |
|----------|--------------|--------------|
| Version-control configuration | System prompts, skills, templates in git | ❌ Not covered |
| Scheduled refactoring | Every 3-5 feature sessions, scoped, separate commits | ❌ Not formalized |
| Track skill effectiveness | Monitor when skills need correction, update immediately | ❌ Not covered |
| Prune dead context | Quarterly review, archive completed summaries | ❌ Not covered |

**ACD's 4 Success Metrics** (all gaps in PDLC):

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Agent change failure rate | ≤ human-generated rate | Tag agent deployments, compare rollback rates (30-day windows) |
| Agent review time | Comparable to human changes | Measure review completion time; investigate if suspiciously fast |
| Test coverage ratio | ≥ team baseline | Filter coverage by agent-generated files |
| Complete artifact rate | 100% | Monthly audits for intent, test specs, features, provenance |

---

### 6. AI Adoption Roadmap

**ACD's 5-Stage Progression**:

| Stage | Activity | PDLC Coverage |
|-------|----------|--------------|
| 1. Quality Tools | Evaluate AI accuracy for your codebase | ❌ Not covered |
| 2. Clarify Work | Use AI to find spec gaps | ⚠️ Partial (Refinery) |
| 3. Harden Guardrails | Strengthen safety net | ✅ Cap 0 |
| 4. Reduce Delivery Friction | Remove manual bottlenecks | ✅ DevOps-Principles |
| 5. Accelerate with AI | Expand code generation | ✅ Cap 5 |

**Key warning from ACD**: "Do not use AI to write tests before you have deterministic pipelines and fast feedback." Skipping to test generation amplifies bad practices at machine speed.

**PDLC Gap**: Stage 1 (Quality Tools evaluation criteria) not covered. Could add to Tool-Setup-Guide or Cap-0-Guardrails.

---

### 7. Agent-Assisted Specification (NEW)

**ACD pattern for using agents in spec phases**:
- **Small-Scope**: Human uses agent to identify gaps, edge cases, and inconsistencies in a single story/feature
- **NOT Big Upfront Design**: Not designing an entire system; scoped to one story
- **Validation Gate**: Before implementation, specification goes through validation that all scenarios are enumerable and ordered
- **Human judgment drives**: Agents enhance thoroughness; humans make decisions

**PDLC Gap**: We don't cover how to use agents in the specification phases (Cap 1: Intent, Cap 3: Blueprints). Agents are primarily discussed in Cap 5 (Execution). An "Agent-Assisted Intent Guide" could be valuable.

---

### 8. Tokenomics

**ACD's 7 Optimization Strategies**:
1. Context Hygiene (only necessary context per session)
2. Target Output Verbosity (no explanations unless flagged)
3. Structured Outputs (JSON from review agents)
4. Strategic Prompt Caching (stable content first)
5. Model Routing (match model tier to task complexity)
6. Summarization Cadence (context summary replaces full history)
7. Workflow-Level Measurement (track cost per session, per deploy)

**PDLC Gap**: Cap 4 (Work Orders: <45 min, <7 files) and "fresh session per work order" in Execution-Guide cover the core intent. Missing the specifics of model routing, prompt caching, and per-session cost measurement.

---

## Disagreements and Conflicts

### None Fundamental ✅

**Key framing difference** (not a conflict):
- ACD is **pipeline-centric**: focuses on CD mechanics, agent configuration, pipeline gates
- PDLC is **capability-centric**: focuses on organizational transformation, Dojo, coaching, wave planning

These are complementary. PDLC = "How to transform your organization." ACD = "The technical mechanics of safe AI integration."

**One emphasis difference worth noting**:
- ACD says "One BDD scenario. One agent session." — more granular than our "<45 min, <7 files"
- Both achieve the same goal (small batches). ACD's framing ties more directly to the BDD/Gherkin artifacts.

---

## Recommendations by Version

### Immediate (v1.1) — Already Partially Planned

These were in the prior AGENTIC-CD-INTEGRATION-PLAN.md. Now confirmed with full subpage review:

1. **Create `02-Framework/System-Constraints.md`** — Global NFRs as first-class artifact
2. **Update `03-Implementation/05-Execution-Guide.md`**:
   - Add WIP limits (max 3 unreviewed changes, agent pauses)
   - Add provenance tracking (agent ID, intent, prompt in commits)
   - Add explicit rules: "Agents cannot promote their own changes" + "Pipeline red = restore only"
   - Add context summary pattern between sessions
3. **Update `03-Implementation/Tool-Setup-Guide.md`** — Add provenance commit template
4. **Update `03-Implementation/Common-Anti-Patterns.md`** — Add Review Queue Pileup, Ghost Commits, False Confidence
5. **Update `00-Introduction/Glossary.md`** — Add System Constraints, Provenance, WIP Limits

### New Items for v1.1 (discovered in subpage review)

6. **Update `02-Framework/Cap-4-Work-Orders.md`** — Clarify atomic unit as BDD scenario boundary ("One BDD scenario. One agent session. One commit.") and add context summary pattern
7. **Update `02-Framework/Cap-5-Execution.md`** — Add explicit constraints 7 & 8 from ACD (no self-promotion to prod, restore-only when red)
8. **Create `03-Implementation/Agentic-Maintenance-Practices.md`**:
   - Version-control prompts/skills/templates
   - Scheduled refactoring (every 3-5 sessions)
   - Track skill effectiveness
   - Prune dead context quarterly
9. **Update `05-Reference/Metrics-Framework.md`** (when created) — Include ACD's 4 specific metrics with targets

### Future (v1.2)

10. **Create `02-Framework/Cap-7-Expert-Agents.md`** (or expand Cap-5):
    - 5 expert validation agent types
    - 4-step adoption cycle (Identify → Automate → Validate → Remove)
    - 20-cycle parallel run, 90%+ agreement threshold before removing human review
11. **Create `03-Implementation/Tokenomics-and-Context-Management.md`**:
    - 7 optimization strategies
    - Model routing (match tier to task)
    - Per-session cost measurement
12. **Create `03-Implementation/Agent-Configuration-Reference.md`**:
    - Multi-tier architecture (Orchestrator + Implementation + Review)
    - 4 review sub-agents
    - Pre-commit hook sequence
    - Skills as versioned artifacts
13. **Update Tool-Setup-Guide.md** — Add pre-commit hook ordering (lint → type → secret → SAST → a11y → AI)
14. **Update `02-Framework/Cap-0-Guardrails.md`** — Add AI Tool evaluation criteria (Stage 1 of adoption roadmap)

---

## PDLC Unique Strengths (Not in ACD)

Things PDLC covers that ACD doesn't — keep and maintain:

- **Organizational transformation framework** (Dojo, coaching, wave planning, OKRs)
- **Capability progression model** (Cap 0-6) — "You can't skip ahead"
- **Intent preservation rate** (95% target metric) — unique to PDLC
- **Drift cost economics** — ROI model for intent preservation
- **Team Topologies** — before/after team structures
- **30 katas** — learning by doing
- **Coach training program** — building internal capacity
- **Readiness gates** — decision points between program waves

---

## Change Log

| Version | Date | What Changed |
|---------|------|-------------|
| v1.0 | Feb 19, 2026 (AM) | Initial comparison vs main ACD page + known subpages |
| v1.1 | Feb 19, 2026 (PM) | Full review of all 8 subpages; added Small-Batch Sessions, Agent Config, Pipeline Enforcement details; revised alignment to 82%; added 6 new recommendations |
