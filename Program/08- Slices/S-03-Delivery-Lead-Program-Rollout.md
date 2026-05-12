# S-03 — Delivery Lead: Program Rollout

**Persona**: Delivery Lead / Engineering Manager
**Topic**: Program Rollout — what you're running, how it works, and what your job is
**Use When**: First operational conversation after exec approval; onboarding a new delivery lead to the program; pre-pilot planning
**Reading Time**: 6 minutes
**Presentation Time**: 25-30 minutes

---

## Who This Is For

For an Engineering Manager or Delivery Director who has been told their org is adopting PDLC and needs to understand what they're actually running — not the theory, the operational reality.

---

## The One Thing They Need to Leave With

PDLC adoption is a capability transfer, not a training course — teams graduate when they run the delivery loop independently, and your job is to create the conditions for that to happen, not to run the sessions.

---

## Content

### What You're Actually Running

You've been asked to run a PDLC adoption. Before you plan anything, understand what you're running.

This is not a training program. Training programs measure attendance and completion. Capability transfer measures independence — teams graduate when they can take a business requirement through the full PDLC loop (PRD → decomposition → blueprint → work orders → execution → production) without a coach in the room.

The difference matters. Training produces people who sat through sessions. Capability transfer produces teams that do the work differently. The second one is what you're accountable for — and it requires a different management approach.

---

### The Four Stages

PDLC adoption runs in four stages. Each builds capacity for the next. Each has a readiness gate — a set of objective pass/fail criteria that determine whether the next stage starts. If the gate isn't passed, the stage extends. Gates do not get skipped.

**Stage 1: Pilot** *(Weeks 1-8)*

Goal: Prove PDLC works at your organization, not just in theory.

- 2-4 volunteer teams with supportive leadership
- 2 external coaches leading cohorts
- External coaches simultaneously identify and develop internal coach candidates
- Work must be real: a real feature in the actual backlog, not a practice project

Gate criteria: Teams run the full loop independently without coach direction. At least 2 internal coach candidates identified and ready for Wave 1. No unresolved tooling or environment blockers.

---

**Stage 2: Expand** *(Weeks 9-24)*

Goal: Build internal coaching capacity and prove the model scales.

- Waves 1 and 2: 20-35 teams total
- Wave 1: External coaches co-lead alongside internal coaches (internal coaches learn by doing)
- Wave 2: Internal coaches lead; external coaches advise only
- Community of Practice launches after Wave 1 graduation

Gate criteria: Wave 1 graduation rate >80%. Internal coaches demonstrate ability to co-lead independently. Tooling stable across all pilot and Wave 1 teams.

---

**Stage 3: Scale** *(Weeks 25-44)*

Goal: Prove the model runs without external coaches.

- Waves 3 and 4: 50-65 more teams onboarded (70-100 total)
- External coaches on-call only — not attending cohort sessions
- Internal coaches leading independently across multiple cohorts

Gate criteria: Internal coaches solo-lead successfully for a full wave. Graduation rate remains >80%.

---

**Stage 4: Sustain**

Goal: PDLC is how your organization works.

- No more structured waves — new teams onboard ad-hoc using internal coaches
- Community of Practice is permanent, self-organizing
- External coaches fully exit
- ~100 teams on PDLC

---

### Your Job vs. the Coach's Job

The most common delivery lead mistake: showing up to cohort sessions as if you're a co-coach. You're not.

**Your responsibilities:**
- Select the right pilot teams (criteria below)
- Protect coach time — coaches pulled onto incidents or competing priorities = program stalls
- Run the readiness gates (objective pass/fail, not relationship-based)
- Track the program metrics and escalate blockers to the exec sponsor
- Maintain the monthly exec sponsor check-in cadence
- Identify and nominate internal coach candidates

**Coach responsibilities:**
- Cohort facilitation and capability building
- Work order execution quality review
- Failure mode detection and course correction
- Developing internal coaches through co-leading

If you're in cohort sessions more than 20% of the time, something is wrong — either the coaches need support you should be providing (tooling, team protection, blockers) or you're substituting for coaching that should be happening without you.

---

### Selecting the Right Pilot Teams

Pilot team selection is the highest-leverage decision in the first 30 days. Wrong teams set the program back by months.

**Criteria for pilot teams:**
- Willing leadership (the team's manager must genuinely want this, not be voluntold)
- Real delivery backlog — not a maintenance team, not a team between projects
- CI/CD pipelines and automated testing already in place (if not, add 4-6 weeks of foundation work before coaching begins)
- Size: 5-8 engineers is ideal. Larger teams fragment attention; smaller teams don't build enough coaching repetitions.

**Do not pick:**
- Your highest-performing teams (they have the most to lose from disruption and will resist)
- Teams in the middle of a critical delivery
- Teams with leadership that is skeptical but compliant

---

### Your First 30 Days

1. **Confirm pilot team candidates** (2-4 teams). Apply the criteria above. Have the conversation with team managers — genuine willingness, not compliance.

2. **Check prerequisites** for each pilot team: CI/CD, automated testing, trunk-based development. If not in place, this is your first blocker to escalate. Add 4-6 weeks before coaching starts.

3. **Identify internal coach candidates** (6+ across your org). Curiosity and persistence matter more than seniority. These are the people you'll invest in developing into coaches across Waves 1-2.

4. **Confirm tooling path**. Which stack: 8090 Software Factory + Cursor, Factory.ai + Linear + MCP, or Claude Code + Linear + GitHub? This determines the Tool-Setup-Guide you follow. See Toolchain-Options.md if undecided.

5. **Baseline your metrics now.** Capacity Reallocation Rate and Intent Preservation Rate require pre-PDLC baselines. They cannot be reconstructed after Wave 1 starts. Administer the team surveys (06-Appendices/Surveys/) before cohorts begin.

6. **Schedule the exec sponsor cadence.** Monthly minimum. What to bring: graduation rates, metric progress, blockers that need exec action, wave readiness assessment.

---

## Presentation Outline

**Format**: Operational briefing — slides + working session
**Delivery Time**: 25-30 minutes + Q&A
**Slide Count**: 8 slides

---

**Slide 1: Running a PDLC Program — Your Operational Guide**
- Headline: "This is a capability transfer, not a training course."
- Sub: "Teams graduate when they run the loop without a coach in the room."
- Speaker note: Establish this distinction in the first 60 seconds. Everything else flows from it.

---

**Slide 2: Training vs. Capability Transfer**
- Visual: Two-column comparison table

| Training Program | Capability Transfer |
|-----------------|---------------------|
| Measures: attendance and completion | Measures: independent execution |
| Graduates: people who attended | Graduates: teams that run the loop alone |
| Risk: knowledge fades after sessions | Risk: low — capability is embedded in delivery |
| Your accountability: schedule and headcount | Your accountability: team independence |

- Speaker note: "Most program failures happen because delivery leads manage this as a training program. It's not."

---

**Slide 3: The Four Stages**
- Visual: Horizontal timeline — Pilot / Expand / Scale / Sustain
- Key details per stage: duration, team count, coach configuration
- Emphasis: Each stage has a readiness gate. Gates are objective pass/fail.
- Speaker note: "The gates are the most important element of the program structure. They are not negotiable and they do not get skipped."

---

**Slide 4: The Readiness Gate Model**
- Visual: Gate diagram — Pass → proceed / Fail → extend / Skip → not an option
- Pilot gate criteria:
  - Teams run full loop without coach direction
  - 2+ internal coach candidates identified
  - No unresolved tooling blockers
- Wave 1 gate criteria:
  - Graduation rate >80%
  - Internal coaches ready to co-lead Wave 2
- Speaker note: "Extending is not failure. Skipping is. A gate that isn't real isn't a gate."

---

**Slide 5: The Coaching Handoff Arc**
- Visual: Progression across 4 waves
  - Pilot: External coaches lead
  - Wave 1: External co-leads with Internal
  - Wave 2: Internal leads, External advises
  - Wave 3+: Internal solo, External on-call
- Key point: Internal coaches develop by doing alongside externals, not by watching
- Speaker note: "The biggest program risk is external coaches staying too long. Design for their exit from day one."

---

**Slide 6: Your Job vs. the Coach's Job**
- Visual: Two-column responsibility matrix
- Your side: team selection, time protection, gate decisions, metric tracking, exec communication
- Coach's side: cohort facilitation, capability building, failure mode detection, developing internal coaches
- Key line: "If you're in cohort sessions more than 20% of the time, that's a signal something else needs your attention."
- Speaker note: "The most valuable thing you do is remove the blockers coaches and teams can't remove themselves."

---

**Slide 7: Metrics You Own**
- Visual: Three-metric dashboard

| Metric | Wave 1 Target | Wave 3+ Target | Instrument |
|--------|--------------|----------------|------------|
| Graduation Rate | >80% | >80% | Capability Assessment |
| Intent Preservation Rate | >85% | >90% | Work Order rework log |
| Capacity Reallocation Rate | — | 40-50% NVA reduction | Survey (30/60/90 days) |

- Critical note: **Baseline surveys must happen before Wave 1 starts. Cannot be reconstructed.**
- Speaker note: "The survey is in 06-Appendices/Surveys/. Run it before the first cohort session."

---

**Slide 8: Your First 30 Days**
- Visual: Checklist

- [ ] Pilot team candidates confirmed (2-4 teams, willing leadership)
- [ ] Prerequisites checked (CI/CD, testing, trunk-based dev) — blockers escalated
- [ ] Internal coach candidates identified (6+)
- [ ] Tooling path confirmed (see Toolchain-Options.md)
- [ ] Baseline metrics and surveys scheduled
- [ ] Exec sponsor check-in cadence on the calendar

- Speaker note: End with: "What's the biggest obstacle to starting the pilot on schedule? Let's name it now."

---

## Related Playbook Docs

- [Program-Rollout.md](../07-Playbook/04-Scaling/Program-Rollout.md) — Full wave plan with OKRs per stage
- [OKRs-and-Metrics.md](../07-Playbook/04-Scaling/OKRs-and-Metrics.md) — Full metrics framework with instrumentation checklist
- [Tool-Setup-Guide.md](../07-Playbook/03-Implementation/Tool-Setup-Guide.md) — Stack-specific setup for all three toolchain options
- [Toolchain-Options.md](../07-Playbook/05-Reference/Toolchain-Options.md) — Stack decision guide
- [06-Appendices/Surveys/](../07-Playbook/06-Appendices/Surveys/) — Baseline survey instruments (run before Wave 1)
- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — The six failure patterns to watch for

---

**Slice ID**: S-03
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous Slice**: S-02 (Executive × Economics) — the conversation that preceded this one
**Next Slice**: S-04 (Delivery Lead × Metrics) — what you'll measure and report

**Gamma Presentation**: https://gamma.app/docs/g0hhi82xp3oy32k
