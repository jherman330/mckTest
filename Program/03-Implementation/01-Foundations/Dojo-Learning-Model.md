# Dojo Learning Model

**TL;DR**: The Dojo is an immersive, hands-on learning environment where teams master PDLC by doing real work (not watching slides). 4 weeks, full-time, with expert coaching.

**Reading Time**: 20 minutes

---

## Executive Brief

### What It Is

**Dojo** = An immersive learning environment borrowed from Japanese martial arts.

**Not a Dojo**:
- Classroom training ("watch me do it")
- E-learning modules ("click through slides")
- Lunch-and-learns ("listen to a talk")

**A Dojo**:
- **Immersive**: 4 weeks, full-time (40 hours/week)
- **Hands-on**: Real work, not exercises
- **Coached**: Expert coach present daily
- **Collaborative**: Driver-Navigator pairing
- **Safe to fail**: Psychological safety built in

**The shift**: From "teach concepts" to "build capability through practice."

---

### Why It Matters

**Traditional training fails**:
- 2-day workshop → Team forgets 80% within a week
- E-learning modules → 10% completion rate
- "Lunch and learn" → No behavior change

**Why traditional training fails**:
- No practice (concepts without application)
- No feedback (no coach to correct mistakes)
- No psychological safety (can't fail in front of boss)

**Dojo learning succeeds**:
- Hands-on practice (build real features)
- Immediate feedback (coach catches anti-patterns)
- Safe environment (failing is expected)

**Research** (from Target, Capital One, Grubb): Teams trained in Dojos retain 90% of skills 6 months later. Classroom-trained teams retain 15%.

---

### How It Works (4-Week Cohort)

**Structure**:
- **10-12 people** per cohort (one team or cross-team)
- **Full-time commitment** (40 hours/week, 4 weeks)
- **Driver-Navigator pairing** (swap roles daily)
- **Real work** (ship a feature end-to-end)
- **Daily standups + retros** (15 min standup, 30 min retro)
- **Expert coach** (present full-time, guides without dictating)

**What teams build**:
- Not tutorials. Not toy apps.
- Real features (e.g., Asset Management system, Portfolio Tracker)
- Teams ship to production (not "practice environments")

**Graduation**:
- Capability assessment at Week 2 and Week 4
- Teams must run the full PDLC loop independently
- Coach declares "capable" when teams can execute without handholding

---

### What Good Looks Like

**High-Dojo teams (post-graduation)**:
- Run PDLC independently (no coach needed)
- Ship work orders in 45 minutes
- Locked specs prevent hallucination
- Sync detects drift before production
- Team velocity 10-15x baseline

**In PDLC**:
- Pilot wave: 2-4 teams graduate with >80% capability assessment
- Wave 1-4: 20-100 teams onboarded via Dojo
- Self-sustaining: Internal coaches run Dojos after Wave 3

---

## Implementation Guide

### The Dojo Model: Core Principles

#### **1. Immersive (Not Classroom)**

**Principle**: *Learning happens through doing, not watching.*

**Classroom training**:
- Teacher presents concepts
- Students take notes
- Students try it later (maybe)

**Dojo training**:
- Coach demonstrates once
- Students do it immediately
- Coach corrects mistakes in real-time

**In practice**:
- [ ] Cohorts are full-time (40 hours/week)
- [ ] Teams work on real features (not exercises)
- [ ] Coach is present daily (not "office hours")

**PDLC connection**: 4-week cohorts where teams build real features end-to-end.

---

#### **2. Driver-Navigator Model (Pair Programming)**

**Principle**: *Two people, one computer. One drives (types), one navigates (thinks).*

**Driver**:
- Uses the tools (Cursor, IDE)
- Writes code
- Operates the agent
- Follows navigator's guidance

**Navigator**:
- Reads specs
- Validates output against spec
- Catches mistakes
- Asks "Why are we doing this?"

**Swap roles daily**: Both people learn both skills.

**In practice**:
- [ ] Cohorts pair daily (no solo work)
- [ ] Roles swap daily (driver becomes navigator)
- [ ] Coach rotates through pairs (observes, corrects)

**PDLC connection**: Teams practice Cap 1-6 together. Navigator validates agent output; driver executes.

**Why it works**: Navigator catches mistakes in real-time. Driver learns by doing. Both learn faster together.

---

#### **3. Safe to Fail (Psychological Safety)**

**Principle**: *Failing is expected. Hiding failure is not.*

**In Dojos**:
- Mistakes are learning opportunities
- Coach says "Good catch—let's fix it together"
- No judgment, no blame

**Without safety**:
- Teams hide mistakes
- Coaches never see anti-patterns
- Teams fake competence

**In practice**:
- [ ] Coach models vulnerability ("I don't know—let's figure it out")
- [ ] Mistakes are celebrated (when surfaced early)
- [ ] Retros are blameless (focus on systems, not people)

**PDLC connection**: Daily blameless retros. Teams surface blockers without fear.

---

#### **4. Real Work (Not Toy Projects)**

**Principle**: *Build something that ships to production.*

**Toy projects**:
- "Build a TODO app"
- No real constraints
- Fake data, no real users
- Low stakes

**Real work**:
- Build a feature customers will use
- Real constraints (security, performance, compliance)
- Real data, real users
- High stakes (but safe to fail in the Dojo)

**In practice**:
- [ ] Teams ship to production during the cohort
- [ ] Features are real (not practice exercises)
- [ ] Coaches help teams pick appropriate scope

**PDLC connection**: Cohorts build features like Asset Management, Well Tracker, Portfolio Tracker (real systems).

**Why it works**: Real work has real constraints. Teams learn to navigate complexity.

---

#### **5. Coached (Not Self-Taught)**

**Principle**: *Experts guide. Beginners practice.*

**Self-taught learning**:
- Read docs → Try it → Get stuck → Google → Repeat
- Slow. Frustrating. High dropout.

**Coached learning**:
- Coach demonstrates → You try → Coach corrects → Repeat
- Fast. Supportive. High success rate.

**In practice**:
- [ ] Coach is present full-time (not "office hours")
- [ ] Coach observes work in real-time
- [ ] Coach corrects anti-patterns immediately

**PDLC connection**: External coaches for Pilot/Wave 1. Internal coaches for Wave 2+.

**Why it works**: Coach catches mistakes before they become habits.

---

### The 4-Week Dojo Curriculum (PDLC)

#### **Week 1: Guardrails + Intent**

**Goal**: Understand why specs matter. Build first work order.

**Activities**:
- Set up CI/CD pipelines (Cap 0: Guardrails)
- Write first PRD collaboratively (Cap 1: Intent)
- Build first work order using Cursor
- See what happens when spec is ambiguous (agent hallucinates)
- Lock specs to prevent drift

**Capability focus**: Cap 0, Cap 1

**Success looks like**: Team writes unambiguous specs. First work order ships.

---

#### **Week 2: Decomposition + Blueprints**

**Goal**: Break features into independent nodes. Write detailed blueprints.

**Activities**:
- Take a big feature, decompose into nodes (Cap 2)
- Identify foundational vs. feature work
- Write detailed blueprints (architecture, API contracts, schema) (Cap 3)
- Build 2-3 work orders from blueprints

**Capability focus**: Cap 2, Cap 3

**Capability assessment**: Mid-cohort assessment. Are teams ready for execution?

**Success looks like**: Teams decompose features without cross-node leakage. Blueprints are executable.

---

#### **Week 3: Work Orders + Execution**

**Goal**: Build features at scale using agents.

**Activities**:
- Create 5-10 atomic work orders (Cap 4)
- Execute work orders using Cursor/Claude (Cap 5)
- Review agent output against specs
- Fix drift when agents hallucinate
- Ship work orders to production

**Capability focus**: Cap 4, Cap 5

**Success looks like**: Teams execute 5-10 work orders independently. Agents generate passing code 80%+ of the time.

---

#### **Week 4: Sync + Graduation**

**Goal**: Detect and fix drift. Run the full loop independently.

**Activities**:
- Use Sync to detect drift between specs and code (Cap 6)
- Fix drift before it ships
- Run the full loop (Intent → Decomposition → Blueprints → Work Orders → Execution → Sync) without coach
- Final capability assessment

**Capability focus**: Cap 6, full loop

**Graduation criteria**: Team runs PDLC loop independently. >80% on capability assessment.

**Success looks like**: Coach declares team "capable."

---

### Daily Rhythm (Typical Dojo Day)

| Time | Activity | Purpose |
|------|----------|---------|
| **9:00 AM** | Standup (15 min) | Align on today's work, surface blockers |
| **9:15 AM - 12:00 PM** | Deep work (Driver-Navigator pairing) | Build work orders, execute, review |
| **12:00 PM - 1:00 PM** | Lunch | |
| **1:00 PM - 3:30 PM** | Deep work (continued) | |
| **3:30 PM - 4:00 PM** | Retrospective (30 min) | What worked? What didn't? What will we change tomorrow? |

**Protected time**: No meetings, no production fires, no interruptions.

---

## Dojo vs. Traditional Training

| **Traditional Training** | **Dojo Learning** |
|---|---|
| 2-day workshop | 4-week immersion |
| Classroom lectures | Hands-on practice |
| Toy exercises | Real work |
| No coach | Expert coach daily |
| Solo learning | Driver-Navigator pairing |
| Knowledge retention: 15% | Knowledge retention: 90% |
| Post-training: Teams struggle | Post-Dojo: Teams execute independently |

---

## Common Dojo Anti-Patterns (And How to Avoid Them)

### ❌ **Part-Time Dojo (Not Immersive)**

**What it looks like**:
- "Do Dojo 2 hours/day for 10 weeks"
- Teams pulled mid-cohort for production fires

**Root cause**: Leadership doesn't protect team time.

**Fix**: Full-time commitment. 4 weeks, 40 hours/week. No mid-cohort fires.

---

### ❌ **Checkbox Dojo (Fake Learning)**

**What it looks like**:
- Teams attend but don't change behavior
- Capability assessments are rubber-stamped
- Coach says "you passed" even though team still struggles

**Root cause**: Dojo is theater (not real learning).

**Fix**: Rigorous capability assessments. Teams must demonstrate mastery.

---

### ❌ **Solo Work (No Pairing)**

**What it looks like**:
- "Everyone work on your own work order"
- No Driver-Navigator pairing

**Root cause**: Confusing Dojo with "quiet work time."

**Fix**: Enforce pairing. Navigator validates; driver executes.

---

### ❌ **Theory-Heavy (Not Hands-On)**

**What it looks like**:
- Coach lectures for hours
- Little time for practice

**Root cause**: Confusing Dojo with classroom training.

**Fix**: 80% practice, 20% theory. Coach demonstrates once, then teams practice.

---

## For Coaches: How to Run a Successful Dojo

### **Before Dojo Starts**

**Prep work**:
- [ ] Select teams (willing volunteers + supportive leadership)
- [ ] Protect team time (4 weeks, no mid-cohort fires)
- [ ] Set up environments (8090 Software Factory, Cursor, CI/CD)
- [ ] Choose the kata (real feature to build)

**Coach mindset**:
- Model vulnerability ("I don't know—let's figure it out")
- Guide, don't dictate ("What do you think? Why?")
- Celebrate failures surfaced early

---

### **During Dojo**

**Week 1**:
- Build psychological safety (coach shares own failure stories)
- Demonstrate Driver-Navigator model
- Start simple (one work order)

**Week 2**:
- Mid-cohort capability assessment (identify struggling teams)
- Adjust pace based on feedback
- Increase complexity (decomposition)

**Week 3**:
- Step back (let teams execute with less guidance)
- Correct anti-patterns in real-time
- Celebrate small wins

**Week 4**:
- Final capability assessment (rigorous)
- Prepare teams for post-Dojo sustain
- Coach handoff to team's manager

---

### **After Dojo**

**30-day check-in**: Are teams still running PDLC? If not, what's blocking?

**60-day check-in**: Measure cycle time. Is it still <1 day?

**90-day check-in**: Are teams training others? (Train-the-trainer.)

---

## Checklist: Is Our Dojo Effective?

### **Immersion**
- [ ] Cohorts are full-time (40 hours/week, 4 weeks)
- [ ] Teams work on real features (not exercises)
- [ ] Coach is present daily (not "office hours")

### **Pairing**
- [ ] Teams use Driver-Navigator model daily
- [ ] Roles swap daily
- [ ] Navigator validates; driver executes

### **Psychological Safety**
- [ ] Mistakes are celebrated (when surfaced early)
- [ ] Retros are blameless
- [ ] Coach models vulnerability

### **Real Work**
- [ ] Teams ship to production during cohort
- [ ] Features are real (not toy projects)
- [ ] Constraints are real (security, performance, compliance)

### **Coaching**
- [ ] Coach corrects anti-patterns in real-time
- [ ] Coach guides without dictating
- [ ] Coach declares teams "capable" only when mastery is demonstrated

### **Capability Assessment**
- [ ] Mid-cohort assessment (Week 2)
- [ ] Final assessment (Week 4)
- [ ] >80% teams pass final assessment

---

## The Bottom Line

**The Dojo is how teams build capability.**

Classroom training teaches concepts. Dojo builds muscle memory.

**PDLC Dojos**:
- 4 weeks, full-time
- Driver-Navigator pairing
- Real features (not exercises)
- Expert coach daily
- Rigorous capability assessments

**Graduation**: Teams run PDLC independently. Coach is no longer needed.

**Post-Dojo**: Teams ship work orders in 45 minutes. Velocity 10-15x baseline.

**Next**: See the [Program Rollout](../../04-Scaling/Program-Rollout.md) for how Dojos scale from Pilot → 100 teams.

---

## Resources

### Books
- *The Toyota Kata* by Mike Rother - Practice-based learning
- *Team of Teams* by Stanley McChrystal - Immersive team training
- *The Talent Code* by Daniel Coyle - How deep practice builds skill

### Case Studies
- Target Dojo (retail transformation)
- Capital One Dojo (financial services)
- Grubb & Ellis Dojo (real estate)

### Websites
- [Dojo Consortium](https://dojoconsortium.org/)
- [IT Revolution (DevOps Dojo)](https://itrevolution.com/)

---

**Last Updated**: February 19, 2026
**Audience**: Executives, coaches, teams
**Source**: Agile Executive Primer, Dojo Consortium, PDLC program design
