# Program Failure Modes

**TL;DR**: Most PDLC rollouts fail the same six ways. Know the patterns. Catch them early.

---

## Why This Document Exists

Teams that fail at PDLC adoption rarely fail because of the framework. They fail because of predictable organizational patterns that the framework alone can't prevent.

This document names those patterns so coaches and sponsors can recognize them before they cause permanent damage.

---

## The Six Program Failure Modes

### 1. Capability Theater

**What it looks like**
Teams go through the motions — writing PRDs, creating blueprints, generating work orders — but the artifacts are low-quality and nobody checks them. Agents hallucinate. Teams blame the tool, not the spec.

**Early warning signs**
- PRDs still contain "TBD" sections
- Blueprints are being skipped or rubber-stamped
- Work orders exceed 7 files or 45 minutes regularly
- Team says "we're doing PDLC" but output quality isn't improving

**Detection**
Spot-check 3 artifacts per week. If any fail the exit criteria test, you have theater.

**Fix**
Return to Cap 1 (Intent). Require a coach to review and approve every PRD before decomposition begins. No exceptions.

---

### 2. Coaching Bottleneck

**What it looks like**
The program depends on 1-2 coaches to unblock every team. Coaches become the critical path. Scaling stalls after Wave 1.

**Early warning signs**
- Coach is in every meeting
- Teams can't make decisions without coach sign-off
- Internal coach candidates haven't been identified by Week 4
- Wave 2 is delayed because there aren't enough coaches

**Detection**
Count how many teams can operate for 48 hours without coach input. If fewer than half, you have a bottleneck.

**Fix**
Identify 6+ internal coach candidates by Week 4 of the Pilot. Begin coach-the-coach sessions immediately. Coaches should be teaching, not doing.

---

### 3. Guardrails Bypassed "Temporarily"

**What it looks like**
A deadline approaches. Someone suggests disabling pre-commit hooks or skipping tests "just this once." Leadership approves it. The guardrails never come back.

**Early warning signs**
- CI/CD pipeline has manual override switches that get used
- "We'll add tests later" appears in code reviews
- Security scans are scheduled but skipped under pressure
- Teams treat Cap 0 as optional rather than foundational

**Detection**
Run a weekly CI/CD audit. Any bypassed guardrail is a red flag.

**Fix**
Guardrails are not a toggle. They are the floor. If a deadline requires bypassing quality gates, the deadline is wrong, not the gate. Escalate to the sponsor — this requires executive intervention, not a local workaround.

---

### 4. Metrics Gamed

**What it looks like**
Teams optimize for the metrics being reported rather than actual capability development. Work order count goes up; work order quality goes down. Velocity looks great; production defects increase.

**Early warning signs**
- Work orders are being split artificially to inflate counts
- Teams report green on assessments but coaches observe different behavior
- Readiness gates pass but the next wave underperforms
- Teams stop asking questions because they don't want to appear behind

**Detection**
Triangulate metrics with qualitative coach observation. Numbers should match behavior. If they don't, the numbers are wrong.

**Fix**
Separate reporting metrics (for executives) from coaching metrics (for teams). Coaches should report on capability maturity, not throughput. Reward honest assessment.

---

### 5. Premature Scaling

**What it looks like**
Wave 1 looks good enough. Leadership pushes to expand to Wave 2 before the Pilot results are fully validated. Problems that should have been caught in the Pilot propagate to dozens of teams.

**Early warning signs**
- Wave 1 launch is approved before Pilot readiness gate is completed
- Readiness gate criteria are softened to allow faster expansion
- Internal coaches are pulled from Pilot teams to support Wave 1 before graduation
- "Good enough" replaces "exit criteria met"

**Detection**
Enforce readiness gates. If a gate is being waived, require written justification from the sponsor — not the coach.

**Fix**
Phased, evidence-based scaling is not optional. Each wave must prove the model works before the next wave launches. If Pilot fails, fix it. Don't expand a broken model.

---

### 6. Leadership Withdrawal

**What it looks like**
Executive sponsors sign off on the program and disappear. Teams lose protected time as competing priorities creep in. Mid-immersion fires happen. Coaching becomes reactive.

**Early warning signs**
- Team members are pulled for other projects during cohort weeks
- Sponsor stops attending monthly readiness reviews
- "PDLC is the team's thing, not leadership's thing"
- Budget or headcount decisions are made without considering PDLC impact

**Detection**
Count sponsor touchpoints per month. If fewer than 2, withdrawal is in progress.

**Fix**
Executive commitment is a prerequisite, not an assumption. The program kickoff must include explicit agreement on: protected time, readiness gate authority, and escalation path for guardrail bypass requests. If leadership can't commit, don't start the Pilot.

---

## Early Warning Dashboard

Use this at monthly readiness reviews to surface problems before they compound.

| Signal | Healthy | Warning | Critical |
|--------|---------|---------|---------|
| PRD quality (coach-assessed) | All pass exit criteria | >20% fail | >40% fail |
| Work order size | Avg <5 files, <35 min | Avg 6-7 files | Avg >7 files |
| CI/CD bypass frequency | 0 per month | 1-2 per month | Any per week |
| Teams that can operate 48h without coach | >80% | 50-80% | <50% |
| Readiness gate pass rate | 100% (no waivers) | 1 waiver | >1 waiver |
| Sponsor touchpoints | 4+ per month | 2-3 per month | <2 per month |

**Green = proceed. Yellow = intervene. Red = escalate to sponsor.**

---

## What To Do If You See a Failure Mode

1. **Name it explicitly** — Don't soften it. "We have a coaching bottleneck" is more useful than "we're a little stretched."
2. **Escalate with a fix** — Don't escalate problems without proposed resolutions.
3. **Don't expand while broken** — Pause scaling until the root cause is resolved.
4. **Document it** — Future cohorts benefit from knowing what went wrong and how it was fixed.

---

## Related Documents

- [Program-Rollout.md](../04-Scaling/Program-Rollout.md) — Full risk register with mitigations
- [Cap-0-Guardrails.md](../02-Framework/Cap-0-Guardrails.md) — Why guardrails are non-negotiable
- [Readiness-Gates.md](Readiness-Gates.md) — How to run readiness assessments
- [Coach-Playbook.md](Coach-Playbook.md) — Coaching practices that prevent bottlenecks

---

**Last Updated**: February 24, 2026
**Audience**: Coaches, sponsors, program leads
**Reading Time**: 10 minutes
