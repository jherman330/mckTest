# S-12 — Delivery Lead: Failure Modes

**Persona**: Delivery Lead / Engineering Manager
**Topic**: The six failure modes — what they look like at the program level, when to intervene, when to escalate
**Use When**: Pre-Wave-1 briefing; when graduation rates drop below 80%; when metrics trend wrong for two consecutive check-ins; when a coach flags a problem they can't resolve
**Reading Time**: 7 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For a Delivery Lead or Engineering Manager running a PDLC adoption who needs to know what failure looks like from their seat — not the coaching signals (that's the coach's job) but the program-level patterns, the escalation thresholds, and the specific actions that are theirs to take.

---

## The One Thing They Need to Leave With

Most PDLC failures are recoverable if caught in the first two weeks. They become expensive if caught after the wave ends. Your job is to watch the signals, name the failure mode, and act at the right level — not absorb it as a coaching problem.

---

## Content

### Why the Delivery Lead Has a Different View

Coaches see failure modes through team behavior — artifacts, session quality, capability demonstration. Delivery leads see them through program structure — graduation rates, metric trends, coach capacity, resource protection.

The same failure mode looks different from each seat. Coaching Bottleneck looks like "teams can't unblock themselves" from the coach's perspective. From yours, it looks like "coach hours are being interrupted and recovery time isn't being protected." Both are true. The intervention is different.

This slice focuses on the delivery lead's signals and actions — not the coaching layer, which is documented in S-08.

---

### The Six Failure Modes: Delivery Lead View

---

**1. Capability Theater**

*What it looks like at the program level*: Graduation rate is above 80%. Artifacts are complete. But six weeks after graduation, the teams that went through the cohort are not applying PDLC in their daily delivery. The structure was performed, not internalized.

*Your signal*: Post-graduation check-in at Week 6 shows teams have reverted to pre-PDLC practices. Rework rate hasn't changed despite graduation. Internal coaches report that graduated teams aren't applying the loop.

*Your action*: This is primarily a coaching quality issue. Talk to the coaches — specifically, were graduation assessments based on artifact completion or live capability demonstration? If artifact completion, the graduation standard needs to change before Wave 2. Do not push teams through graduation if the capability evidence isn't there.

*Escalation threshold*: If two cohorts graduate without measurable rework improvement, escalate to the external coaching lead. The issue is in how coaching capability is being built, not in the teams.

---

**2. Coaching Bottleneck**

*What it looks like at the program level*: The program is proceeding, but everything moves at the speed of coach availability. Teams wait for coach sessions to make decisions they should be making independently. Work stalls when coaches are unavailable.

*Your signal*: Coach calendar is fully booked; teams are asking to add slots rather than resolving questions using the Playbook. You're receiving escalations that are questions, not blockers. Progress reports show completion clustered around session days.

*Your action*: This is a time protection problem combined with a coaching methodology problem. First: are you protecting coach hours? A coach whose calendar is 60% meeting overhead cannot build team capability. Clear the meetings that aren't coaching. Second: talk to the coaches about the pedagogical approach — are they answering questions or requiring teams to answer using the Playbook? These are different coaching behaviors.

*Escalation threshold*: If coach hours are protected and the bottleneck persists, the coach is teaching content rather than transferring capability. Escalate to the external coaching lead for methodology review.

---

**3. Guardrails Bypassed**

*What it looks like at the program level*: Sprint velocity looks good. Features are shipping. But pre-commit hooks are disabled on some repos. Work orders aren't being created for some features. "Small" features are being built without blueprints.

*Your signal*: CI/CD pipeline data shows inconsistent enforcement. Commit history shows commits without work order references. Post-sprint rework is increasing even as completion rate looks healthy.

*Your action*: Guardrail enforcement is a gate decision — not a coaching conversation. Make bypassing guardrails visible and consequential. If a pre-commit hook was disabled, it must be re-enabled before the next commit. If a work order wasn't created, the feature doesn't count toward Wave completion metrics. The bypass has to cost something or it will continue.

*Escalation threshold*: If team leadership is directing engineers to bypass guardrails under delivery pressure, this requires an executive-level conversation. "We skipped the blueprint to ship faster" is a leadership decision with known cost consequences. Put the rework cost of the bypass in writing and send it to the team's manager.

---

**4. Metrics Gamed**

*What it looks like at the program level*: Numbers look good. Graduation rate above target. Intent Preservation Rate trending up. But you can't point to specific features that show improved outcomes. The Delivery Lead reporting meeting has numbers but no stories.

*Your signal*: When you ask "tell me about a feature from last sprint that demonstrates improved intent preservation," coaches or team leads can't give a specific example. Or the definition of "material rework" has quietly shifted — rework that would previously have been flagged is now being categorized as "enhancement."

*Your action*: Return to the definition. "Material rework" is >4 hours of revision after acceptance sign-off. Pull three recent features from each team and trace them: was there any revision after acceptance? If yes, was it logged? The metric is only as good as the definition and the logging discipline.

*Escalation threshold*: If Delivery Leads are managing the metric rather than the outcome — deliberately defining rework narrowly to show green numbers — escalate to the exec sponsor. Metrics gaming at the program level is a trust failure, not a coaching failure.

---

**5. Premature Scaling**

*What it looks like at the program level*: Wave 2 launched on schedule. Internal coaches are leading. But coaching quality is inconsistent across cohorts. Teams in Wave 2 are getting different answers to the same questions from different coaches. Graduation rate in Wave 2 is below 80%.

*Your signal*: Internal coaches answer questions differently from each other and differently from the Playbook. External coaches are being pulled back in to "support" Wave 2 sessions they should have exited. Wave 2 graduation rate is below the 80% gate.

*Your action*: Slow down. Do not start Wave 3 until Wave 2's graduation rate is above 80% for two consecutive cohorts. Pull the external coaches back into co-lead status for Wave 2 — the Wave 2 → Wave 3 transition is the critical handoff, and it needs to be clean. Run the readiness gate for Wave 2 with live capability demonstration, not artifact review.

*Escalation threshold*: If the program timeline is creating pressure to launch Wave 3 before Wave 2 is clean, escalate to the exec sponsor. "We need to extend Wave 2 by 4 weeks" is a much better conversation than "Wave 3 diluted the capability we built."

---

**6. Leadership Withdrawal**

*What it looks like at the program level*: The exec sponsor has missed two monthly check-ins. Team managers are pulling engineers out of coaching sessions for "critical" work. You're spending more time justifying the program than running it.

*Your signal*: Exec sponsor check-in attendance drops. Engineer availability for coaching sessions decreases. You're fielding "is this still happening?" questions from team managers.

*Your action*: This is not a coaching problem and not a team problem. It's a sponsor engagement problem. Request a direct meeting with the exec sponsor — not a report, a conversation. Come with: specific examples of coaching time that was lost, specific impact on wave timeline, and a clear ask (protected time, re-commitment, a communication to team managers). Do not accept "we'll try to do better" — get a specific commitment.

*Escalation threshold*: If the exec sponsor is not reachable or doesn't act on the specific ask, the program is at risk. Document the situation and share it with EY leadership. A program that loses exec sponsorship doesn't recover without intervention.

---

### The Delivery Lead's Early Warning Dashboard

Check these weekly — takes 10 minutes.

| Signal | Green | Yellow | Red |
|--------|-------|--------|-----|
| Graduation rate (most recent wave) | >80% | 60-80% | <60% |
| Coach hours protected (last 2 weeks) | Full | 1-2 interruptions | 3+ interruptions |
| Rework logged vs. estimated | Within 10% | 10-25% gap | >25% gap |
| Exec sponsor check-in attendance | Monthly | Missed once | Missed twice |
| Internal coaches answering consistently | Yes | Minor variation | Significant variation |
| Post-graduation reversion rate | None known | Anecdotal | Confirmed cases |

**Rule**: Two yellows in any week = name the failure mode. One red = act immediately.

---

## Presentation Outline

**Format**: Working session — slides + scenario review
**Delivery Time**: 20-25 minutes + 20-minute scenario discussion
**Slide Count**: 6 slides

---

**Slide 1: Your Signals Are Different From the Coach's Signals**
- Headline: "Coaches watch team behavior. You watch program structure."
- Visual: Two-lane view — Coach sees (artifacts, capability, session quality) vs. Delivery Lead sees (graduation rates, metric trends, resource protection)
- Key line: "Same failure mode, different signal, different intervention."
- Speaker note: "The most common Delivery Lead error is trying to solve program-level failures at the coaching level. Name the level before prescribing the fix."

---

**Slide 2: The Six Failure Modes**
- Visual: Six cards (name + one-line program-level signal each)
- Emphasis: All six are recoverable if caught in the first two weeks of a wave
- Key line: "Most PDLC failures are recoverable early. They become expensive after the wave ends."
- Speaker note: "For each failure mode, there's a clear line between 'yours to fix' and 'escalate.' The slides below draw that line."

---

**Slide 3: Capability Theater + Metrics Gamed**
- Visual: Two failure modes with delivery lead signals and actions
- Shared theme: Graduation standards — are they based on capability demonstration or artifact completion?
- Shared action: Pull three specific features; trace them through the outcome
- Escalation trigger: Two cohorts without measurable improvement / definition drift
- Speaker note: "These two reinforce each other. Capability Theater produces graduated teams that don't improve outcomes. Metrics Gaming hides that fact. Look for both together."

---

**Slide 4: Coaching Bottleneck + Premature Scaling**
- Visual: Two failure modes with delivery lead signals and actions
- Bottleneck: Are coach hours protected? Is the coaching methodology building independence?
- Premature scaling: Wave 2 graduation rate + consistency across coaches
- Shared action: Slow down before launching the next wave
- Speaker note: "The hardest decision in Wave management is extending when the timeline pressure says go. The cost of a 4-week extension is lower than the cost of diluting coaching quality across the next 20 teams."

---

**Slide 5: Guardrails Bypassed + Leadership Withdrawal**
- Visual: Two failure modes with delivery lead signals and actions
- Guardrails: Bypasses must cost something. Make enforcement visible and consistent.
- Leadership Withdrawal: Request a meeting, come with specifics, get a commitment
- Both: Not coaching problems — program structure problems
- Speaker note: "Leadership Withdrawal is the one you're least equipped to fix alone. Get help early. A program that loses executive visibility doesn't recover without external intervention."

---

**Slide 6: Your Early Warning Dashboard**
- Visual: Green/Yellow/Red table (six signals)
- Review cadence: Weekly, 10 minutes
- Rule: Two yellows = name the failure mode. One red = act immediately.
- Speaker note: "Print this. Put it in your weekly program review. If you find yourself explaining why a yellow isn't really a yellow — that's a signal."

---

## Related Playbook Docs

- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — Full failure modes guide with detailed escalation paths
- [S-08-Coach-Failure-Modes.md](./S-08-Coach-Failure-Modes.md) — The coach's view of the same six failure modes
- [S-04-Delivery-Lead-Metrics-OKRs.md](./S-04-Delivery-Lead-Metrics-OKRs.md) — Metrics framework and instrumentation
- [Program-Rollout.md](../07-Playbook/04-Scaling/Program-Rollout.md) — Readiness gate criteria and wave structure

---

**Slice ID**: S-12
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-04 (Delivery Lead × Metrics + OKRs) — the measurement framework failure modes can corrupt
**Next in sequence**: S-08 (Internal Coach × Failure Modes) — the coach's view of the same patterns

**Gamma Presentation**: https://gamma.app/docs/eeyzusrfxjb944u
