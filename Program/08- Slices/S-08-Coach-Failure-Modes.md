# S-08 — Internal Coach: Failure Modes

**Persona**: Internal Coach (Senior practitioners who run cohorts independently)
**Topic**: Cap 6 + Program Health — The six failure patterns, their early warning signals, and how to course-correct
**Use When**: Internal coach onboarding; before a coach takes their first solo cohort; when a coach reports "something feels off" but can't name it; when graduation rates trend below 80%
**Reading Time**: 8 minutes
**Presentation Time**: 25-30 minutes

---

## Who This Is For

For an Internal Coach who has completed co-leading Wave 1 sessions alongside an external coach and is preparing to lead independently. The six failure modes below are what you'll encounter. Recognizing them early is the difference between a course correction and a program failure.

---

## The One Thing They Need to Leave With

Every PDLC failure mode looks like a team problem until you know where to look. Your job as a coach isn't to fix the team — it's to diagnose the root cause and address it at the right level.

---

## Content

### Why Failure Modes Need Names

When something goes wrong in a cohort, the first instinct is to work harder on coaching. More sessions, more feedback, more repetition. This is usually wrong.

Most PDLC failures don't originate at the team level. They originate at the program structure level — leadership pulling engineers off coaching time, metrics being gamed rather than measured, guardrails being skipped under delivery pressure. Working harder on team coaching when the root cause is program structure doesn't fix anything. It exhausts you.

The six failure modes below are patterns, not incidents. They accumulate over weeks. Naming them early gives you the vocabulary to escalate the right problem to the right person — rather than absorbing organizational dysfunction as a personal coaching failure.

---

### The Six Failure Modes

**1. Capability Theater**

*What it looks like*: Teams complete all the steps. PRDs are written, blueprints drafted, work orders created. Graduation ceremony happens. Two weeks later, teams are back to building without the structure — or the structure is present but hollow.

*What's actually happening*: Teams learned the format without internalizing the discipline. They know how to write a Gherkin scenario but don't understand why it eliminates rework. They produce artifacts because the coach asks for them, not because they see the value.

*Early warning signals*:
- Acceptance criteria written after implementation, not before
- Blueprint sections copied from templates without team-specific content
- Engineers who can't explain the purpose of a section they just filled out
- PRD "locking" happens in 10 minutes on a feature that should take an hour

*Course correction*: Stop reviewing artifacts. Start asking "why." Ask the PM to explain why this specific Gherkin scenario catches the failure they're trying to prevent. Ask the architect to explain what question the failure mode section answers. If they can't explain it, they haven't learned it — they've performed it.

---

**2. Coaching Bottleneck**

*What it looks like*: Teams are capable but stalled. They have questions that aren't getting answered. Cohort sessions are cancelled or shortened because the coach (you, or the external coach) isn't available. Progress depends on when the coach shows up.

*What's actually happening*: Coaching became a dependency instead of a capability transfer. The team didn't develop the ability to unblock themselves — they wait for the coach.

*Early warning signals*:
- Teams reach out outside session hours for decisions they should be making
- Work stops when coach is unavailable
- The same questions appear across multiple cohort sessions without resolution
- Internal coaches are "helping" in sessions rather than requiring teams to reason through problems

*Course correction*: Deliberately step back during sessions. When a team asks a question, resist answering. Ask: "What does the blueprint say?" / "What would the acceptance test tell you?" / "What's the rule here?" The goal is for teams to develop the internal question-answering process — not to depend on the coach for it. If the coaching bottleneck is structural (coach hours protected), escalate to the Delivery Lead.

---

**3. Guardrails Bypassed**

*What it looks like*: Teams skip quality gates "just this once" under delivery pressure. Pre-commit hooks disabled. Work orders skipped, replaced by informal agent conversations. Blueprint authoring skipped for "small" features that "don't really need it."

*What's actually happening*: The guardrails feel like overhead when deadline pressure is high, and there's no organizational consequence for bypassing them. Over time, the bypasses accumulate and the methodology degrades to a veneer over the old way of working.

*Early warning signals*:
- "We didn't have time to write the blueprint — we'll do it after" (they won't)
- Commits that don't reference work orders
- Features in production that don't have acceptance test coverage
- "The agent handled it" as a substitute for documented decisions
- Pre-commit hook failures being resolved by disabling the hook

*Course correction*: Make the bypass visible and its consequences concrete. When a guardrail is bypassed, trace the resulting rework back to the bypass in the retrospective. Don't moralize — connect the shortcut to the cost. The pattern: "We skipped the blueprint on this node. The agent made 7 design decisions. We spent 9 hours on rework. A blueprint would have taken 45 minutes." That's the conversation, not "we need to follow the process."

---

**4. Metrics Gamed**

*What it looks like*: Numbers look good. Graduation rate is above 80%. Intent Preservation Rate is trending up. But delivery outcomes haven't improved. Rework is still happening — it's just not being counted.

*What's actually happening*: Teams or Delivery Leads are managing the metrics instead of the outcomes. "Material rework" is being defined narrowly to avoid counting work that was clearly returned for revision. Graduation assessments are passing teams that shouldn't pass.

*Early warning signals*:
- Definition of "material rework" has drifted from >4 hours post-acceptance sign-off
- Graduation assessments are based on artifact completion, not live demonstration of capability
- Teams that struggled through Wave 1 are "graduating" on schedule regardless of capability evidence
- Delivery Leads report numbers but can't describe specific features that showed improvement

*Course correction*: Return to live capability demonstration in graduation assessments. Ask teams to walk through a real feature they delivered — from PRD to production — and explain every step. Look for gaps between what the artifacts say and what they can explain. For metrics gaming, reanchor the Delivery Lead conversation on specific features: "Tell me about the last three features delivered. How many returned for material rework?" Numbers without examples are suspicious.

---

**5. Premature Scaling**

*What it looks like*: Wave 2 launched before Wave 1 teams were fully capable. Internal coaches are leading new cohorts but are themselves still uncertain on key concepts. New teams onboard faster than the coaching quality can sustain. Standards dilute.

*What's actually happening*: Program pressure to show scale overrode the readiness gate criteria. Graduation rate looked okay on paper, but the underlying capability was shallower than the gate required. Internal coaches who co-led Wave 1 are now leading Wave 2 before they're ready.

*Early warning signals*:
- Internal coaches are answering questions with "I think..." rather than referring to the Playbook
- Cohort quality varies significantly between coaches leading simultaneously
- Teams in later waves can't explain why steps exist, only what the steps are
- External coaches get pulled back in to "support" Wave 2 sessions they should have exited

*Course correction*: Slow down. If this failure mode is detected mid-wave, do not accelerate through it. Extend the current wave, run additional co-lead sessions between the internal coach and an external, and re-run the readiness gate with real capability evidence (not artifact review). The cost of running a wave longer is lower than the cost of scaling diluted capability across 20 more teams.

---

**6. Leadership Withdrawal**

*What it looks like*: The executive sponsor stops attending monthly check-ins. Delivery Lead stops protecting coach time — engineers are pulled onto incidents or other priorities. PDLC continues on paper but loses organizational priority. Energy drains from teams.

*What's actually happening*: Leadership made the initial commitment but didn't maintain it through the hard part of Wave 1 (typically weeks 4-6, when the structure feels slow and the ROI isn't yet visible). Without leadership signal, the organization reads the program as optional.

*Early warning signals*:
- Engineers pulled out of cohort sessions for "critical" other work
- Coach hours reduced or rescheduled repeatedly
- Exec sponsor check-ins missed more than once without rescheduling
- Delivery Lead is managing up rather than coaching down — spending time justifying the program rather than running it

*Course correction*: This is not a coaching problem — it's a sponsor engagement problem. Escalate to the Delivery Lead with specific examples: "Coach time has been interrupted X times in the last two weeks. Here's what that costs in Wave 1 timeline." The Delivery Lead's job is to protect the program at the organizational level. If the Delivery Lead is also withdrawing, escalate to the original executive sponsor with the same structure — specific impacts, not general concerns.

---

### The Early Warning Dashboard

At the end of each cohort session, spend 5 minutes on this diagnostic:

| Signal | Green | Yellow | Red |
|--------|-------|--------|-----|
| Teams can explain *why* each step exists | All | Most | Some or none |
| Work orders reference blueprints | Always | Usually | Sometimes |
| Guardrails skipped in past week | 0 | 1-2 | 3+ |
| Rework since last session | None | Minor | Material |
| Coach hours protected | Full | Partial | Interrupted |
| Graduation criteria: live demo or artifact review? | Live demo | Mixed | Artifacts only |

Two yellows in the same session = name the failure mode. Two reds in any category = escalate.

---

## Presentation Outline

**Format**: Coach enablement session — slides + case study discussion
**Delivery Time**: 25-30 minutes + discussion
**Slide Count**: 7 slides

---

**Slide 1: What You're Actually Managing**
- Headline: "Failure modes look like team problems. They usually aren't."
- Visual: Root cause tree — program failure → manifest as team behavior
- Key point: Your job is to diagnose, not absorb.
- Speaker note: "The most common coach failure is taking organizational dysfunction personally. The six modes below exist so you can name the root cause and escalate to the right level."

---

**Slide 2: The Six Failure Modes**
- Visual: Six-card grid (name + one-line description each)
  1. Capability Theater — the format without the discipline
  2. Coaching Bottleneck — coaching as dependency, not transfer
  3. Guardrails Bypassed — shortcuts under deadline pressure
  4. Metrics Gamed — numbers managed, not outcomes
  5. Premature Scaling — scale before capability is real
  6. Leadership Withdrawal — organizational priority drops
- Speaker note: "These aren't edge cases. Over 8 years of dojo delivery, all six appear in every large-scale adoption. The question is when, not if."

---

**Slide 3: Capability Theater**
- Visual: Two-column table — What It Looks Like / What's Actually Happening
- Early warning: Artifacts complete, team can't explain why
- Course correction: Stop reviewing artifacts. Start asking "why."
- Speaker note: "The tell is the PM who writes 'Scenario: User submits form' with no Given/When/Then and calls it Gherkin. They've learned the word, not the practice."

---

**Slide 4: Guardrails Bypassed + Coaching Bottleneck**
- Visual: Two failure mode cards side by side
- Guardrails: Early warning — "we'll do it after" / pre-commit hooks disabled
- Bottleneck: Early warning — work stops when coach unavailable
- Both: Specific course corrections (trace bypass to rework cost; step back in sessions)
- Speaker note: "These two are related — teams that depend on coaches bypass guardrails when coaches aren't available. Both are capability gaps, not discipline failures."

---

**Slide 5: Metrics Gamed + Premature Scaling**
- Visual: Two failure mode cards side by side
- Gamed: Early warning — rework not counted; graduation without live demo
- Premature scaling: Early warning — internal coaches answering with "I think..."
- Shared course correction: Return to live capability demonstration
- Speaker note: "Premature scaling is often caused by metrics gaming — graduation rates look good because the criteria are soft. The two co-evolve."

---

**Slide 6: Leadership Withdrawal**
- Visual: Engagement decay curve — sponsor commitment vs. wave timeline
- Drop points: typically weeks 4-6 (structure feels slow, ROI not yet visible)
- Course correction: specific escalation to Delivery Lead, not general advocacy
- Speaker note: "You cannot coach your way out of a sponsor engagement failure. The moment you're spending more energy justifying the program than running it, that's the signal. Name it and escalate."

---

**Slide 7: The Early Warning Dashboard**
- Visual: Green/Yellow/Red table (6 signals)
- Key rule: Two yellows = name the failure mode. Two reds = escalate.
- Instruction: Run this at the end of every cohort session — 5 minutes maximum.
- Speaker note: "The dashboard is designed to surface patterns, not to generate paperwork. If you're spending more than 5 minutes on it, you're analyzing too late."

---

## Related Playbook Docs

- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — Full failure modes guide with escalation paths
- [OKRs-and-Metrics.md](../07-Playbook/04-Scaling/OKRs-and-Metrics.md) — Metrics framework with gaming-resistant definitions
- [Program-Rollout.md](../07-Playbook/04-Scaling/Program-Rollout.md) — Readiness gate criteria for each wave
- [S-03-Delivery-Lead-Program-Rollout.md](./S-03-Delivery-Lead-Program-Rollout.md) — What the Delivery Lead is accountable for (escalation target)
- [S-04-Delivery-Lead-Metrics-OKRs.md](./S-04-Delivery-Lead-Metrics-OKRs.md) — Metric definitions your Delivery Lead is using

---

**Slice ID**: S-08
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-07 (Agent Orchestrator × Work Orders + Execution) — execution failures often precede program failures
**Next in sequence**: S-09 (Internal Coach × All-Caps Teaching Overview) — the full coaching arc for running a cohort

**Gamma Presentation**: https://gamma.app/docs/fwvxoim520d3146
