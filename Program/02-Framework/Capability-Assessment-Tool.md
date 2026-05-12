# PDLC Capability Assessment Tool

**TL;DR**: Use this self-assessment to measure your team's PDLC maturity. Score each capability 1-5. Target: 4+ on all capabilities before graduation.

**Reading Time**: 15 minutes

---

## How to Use This Assessment

**When to use**:
- Week 2 of cohort (mid-point check)
- Week 4 of cohort (graduation assessment)
- 30/60/90 days post-graduation (sustain check)

**How to score**:
- 1 = Not started
- 2 = Aware, but not practicing
- 3 = Practicing inconsistently
- 4 = Practicing consistently
- 5 = Mastered (internalized)

**Target**: Score 4+ on all capabilities to graduate.

---

## Capability 0: Guardrails

**Score 1-5**:

- [ ] **CI/CD runs on every commit** (no exceptions)
  - 1 = No CI/CD
  - 3 = CI/CD exists but often skipped
  - 5 = CI/CD blocks all commits that fail tests

- [ ] **Pre-commit hooks enforce quality** (tests, linting)
  - 1 = No hooks
  - 3 = Hooks exist but easy to bypass
  - 5 = Hooks block bad commits automatically

- [ ] **Broken tests block commits** (not ignored)
  - 1 = Tests often fail, commits happen anyway
  - 3 = Tests sometimes block commits
  - 5 = Broken tests always block commits; fixed within 10 min

- [ ] **Security scanning is automated** (no manual checks)
  - 1 = No security scanning
  - 3 = Manual security reviews only
  - 5 = Automated scanning blocks vulnerable code

**Average Score (Cap 0)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Capability 1: Intent

**Score 1-5**:

- [ ] **PRDs are unambiguous** (no "TBD" sections)
  - 1 = PRDs are vague or missing
  - 3 = PRDs exist but have ambiguities
  - 5 = PRDs are crystal clear; agents don't hallucinate

- [ ] **Specs are locked before decomposition**
  - 1 = No locking; specs change mid-implementation
  - 3 = Sometimes locked
  - 5 = Always locked before work orders are created

- [ ] **Teams can explain every assumption in PRD**
  - 1 = Assumptions are implicit
  - 3 = Some assumptions documented
  - 5 = All assumptions explicit and documented

- [ ] **Agents don't hallucinate when reading PRDs**
  - 1 = Agents frequently add unrequested features
  - 3 = Agents sometimes hallucinate
  - 5 = Agents execute exactly what's spec'd

**Average Score (Cap 1)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Capability 2: Decomposition

**Score 1-5**:

- [ ] **Features decomposed into independent nodes**
  - 1 = No decomposition; build monolithically
  - 3 = Some decomposition but nodes leak
  - 5 = Clean decomposition; nodes are independent

- [ ] **Nodes pass independence test** (no cross-node dependencies on internals)
  - 1 = Nodes depend on each other's internals
  - 3 = Some nodes are independent
  - 5 = All nodes communicate only via public APIs

- [ ] **Foundational vs. feature work is separated**
  - 1 = No separation
  - 3 = Sometimes separated
  - 5 = Always separated; foundational built first

- [ ] **Teams can explain node boundaries**
  - 1 = Boundaries are unclear
  - 3 = Some boundaries documented
  - 5 = All boundaries explicit and justified

**Average Score (Cap 2)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Capability 3: Blueprints

**Score 1-5**:

- [ ] **Blueprints include architecture, APIs, schema, tests**
  - 1 = No blueprints
  - 3 = Blueprints exist but incomplete
  - 5 = Blueprints are comprehensive

- [ ] **No "TBD" fields in blueprints**
  - 1 = Many TBDs
  - 3 = Some TBDs
  - 5 = Zero TBDs; everything resolved

- [ ] **Failure modes documented**
  - 1 = No failure mode documentation
  - 3 = Some failure modes documented
  - 5 = All failure modes documented and handled

- [ ] **Agents can code from blueprints without clarifying questions**
  - 1 = Agents ask many questions
  - 3 = Agents ask some questions
  - 5 = Agents execute blueprints without asking

**Average Score (Cap 3)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Capability 4: Work Orders

**Score 1-5**:

- [ ] **Work orders are atomic** (1 commit, <7 files, <45 min)
  - 1 = Work orders are large (hours, many files)
  - 3 = Some work orders are atomic
  - 5 = All work orders are atomic

- [ ] **Acceptance criteria are clear and testable**
  - 1 = No acceptance criteria
  - 3 = Criteria exist but vague
  - 5 = Criteria are specific and testable

- [ ] **Dependencies are explicit**
  - 1 = Dependencies unclear
  - 3 = Some dependencies documented
  - 5 = All dependencies explicit

- [ ] **Work orders can be regenerated safely**
  - 1 = Can't regenerate without losing work
  - 3 = Some work orders regenerable
  - 5 = All work orders safely regenerable

**Average Score (Cap 4)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Capability 5: Execution

**Score 1-5**:

- [ ] **Agents execute from locked specs** (not making design decisions)
  - 1 = Agents decide what to build
  - 3 = Agents sometimes follow specs
  - 5 = Agents always execute from specs

- [ ] **Teams validate output against blueprints**
  - 1 = No validation
  - 3 = Sometimes validate
  - 5 = Always validate before committing

- [ ] **Context windows managed** (fresh sessions per work order)
  - 1 = Long sessions cause drift
  - 3 = Sometimes start fresh
  - 5 = Always start fresh per work order

- [ ] **Agents generate passing code 80%+ of the time**
  - 1 = <50% pass first try
  - 3 = 50-70% pass first try
  - 5 = 80%+ pass first try

**Average Score (Cap 5)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Capability 6: Sync

**Score 1-5**:

- [ ] **Drift detected automatically**
  - 1 = No drift detection
  - 3 = Manual drift checks only
  - 5 = Automated drift detection

- [ ] **Teams reconcile drift** (update code or spec, re-lock)
  - 1 = Drift ignored
  - 3 = Drift sometimes reconciled
  - 5 = Drift always reconciled within 1 day

- [ ] **Single source of truth maintained**
  - 1 = Multiple conflicting sources
  - 3 = Source of truth unclear sometimes
  - 5 = Always one clear source of truth

- [ ] **No orphaned assumptions**
  - 1 = Many orphaned assumptions
  - 3 = Some orphaned assumptions
  - 5 = Zero orphaned assumptions

**Average Score (Cap 6)**: _______ / 5

**Exit Criteria**: Average ≥ 4.0

---

## Overall Assessment

| Capability | Average Score | Exit Criteria | Pass? |
|------------|---------------|---------------|-------|
| Cap 0: Guardrails | _____ / 5 | ≥ 4.0 | ☐ |
| Cap 1: Intent | _____ / 5 | ≥ 4.0 | ☐ |
| Cap 2: Decomposition | _____ / 5 | ≥ 4.0 | ☐ |
| Cap 3: Blueprints | _____ / 5 | ≥ 4.0 | ☐ |
| Cap 4: Work Orders | _____ / 5 | ≥ 4.0 | ☐ |
| Cap 5: Execution | _____ / 5 | ≥ 4.0 | ☐ |
| Cap 6: Sync | _____ / 5 | ≥ 4.0 | ☐ |

**Overall Average**: _______ / 5

**Graduation Criteria**: All capabilities ≥ 4.0

---

## What the Scores Mean

### **1.0 - 2.0: Not Ready**
- Team is still learning the basics
- Focus on one capability at a time
- Pair with coach for hands-on guidance

### **2.0 - 3.0: Progressing**
- Team understands concepts but not practicing consistently
- More practice needed
- Extend cohort 1-2 weeks

### **3.0 - 4.0: Almost There**
- Team is practicing but not yet internalized
- Focus on consistency
- Review anti-patterns and common mistakes

### **4.0 - 5.0: Ready**
- Team has internalized the capability
- Can execute without coach
- Ready to graduate

---

## Action Plan Based on Scores

**If overall average < 3.0**:
- Extend cohort 2-4 weeks
- Focus on one capability at a time
- Pair with coach daily

**If overall average 3.0-3.9**:
- Extend cohort 1-2 weeks
- Focus on capabilities scored < 4.0
- Practice independently; coach observes

**If overall average ≥ 4.0**:
- Team is ready to graduate
- Schedule final demonstration
- Plan post-graduation check-ins

---

## For Coaches

**How to administer**:
1. Have team self-assess individually (anonymous)
2. Average scores across team
3. Discuss gaps as a team
4. Create action plan to improve low-scoring capabilities
5. Re-assess weekly until graduation

**Red flags**:
- Large score variance across team (some 5s, some 2s on same capability)
- Scores plateau < 4.0 for 2+ weeks
- Team scores high but can't demonstrate capability

**Green flags**:
- Scores improve week-over-week
- Team can explain why they scored themselves
- Team demonstrates capability in practice

---

**Last Updated**: February 19, 2026
**Audience**: Teams, coaches
**Source**: PDLC Capability Framework, cohort assessments
