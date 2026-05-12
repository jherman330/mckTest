# S-21 — Internal Coach: Readiness Gate Assessment

**Persona**: Internal Coach (Senior practitioners running cohorts)
**Topic**: How to run the graduation assessment — determining whether a team has capability or has performed capability
**Use When**: End of a wave cohort; before advancing a team to graduation; when a coach is uncertain whether a team should pass; before a Delivery Lead runs the program-level gate
**Reading Time**: 7 minutes
**Presentation Time**: 20-25 minutes (internal coach enablement)

---

## Who This Is For

For an Internal Coach running the graduation assessment at the end of a cohort wave. The graduation assessment is not a review of whether the team completed the program. It is a live demonstration that the team can run the PDLC loop independently on a feature they haven't seen before.

---

## The One Thing They Need to Leave With

Capability looks like "they did it without help." Completion looks like "they finished the sessions and filled out the artifacts." These produce different graduation decisions.

---

## Content

### Why the Gate Matters

The readiness gate is the moment where coaching quality becomes visible. A team that completed eight sessions and produced all the right artifacts may or may not have capability. The gate reveals which.

It matters because graduates become the model for the next wave. If a team graduates without real capability, two things happen:

1. The next wave inherits a broken example — "Team A graduated, so this is what graduation looks like"
2. Premature Scaling failure mode activates as Wave 2 starts from a shallower baseline

The gate is not a judgment on the team. It is a calibration of where they actually are. If they're not ready, that's information that lets you target the remaining gap — not a verdict on their potential.

---

### Gate vs. Assessment vs. Graduation

Three distinct things:

**Assessment**: The live demonstration session — 60-90 minutes where the team applies the full loop to a new feature with the coach observing. This happens once, at the end of the cohort arc.

**Gate criteria**: The objective pass/fail standards that determine whether the assessment result constitutes graduation. These are defined before the wave begins, not after the assessment.

**Graduation**: The formal confirmation that the team can run the loop independently. It is not a ceremony — it is a documented capability statement with specific evidence.

---

### Gate Criteria (Pre-Defined Before Wave 1 Starts)

These are the objective standards. They do not change based on how much the team improved, how hard they worked, or how close they came. A team that passes on most criteria but fails one still hasn't passed the gate.

**Cap 1 — Intent**
- Team writes a complete PRD section for the assessment feature, including Gherkin acceptance criteria
- Every statement passes the ambiguity test without coach prompting
- Out of Scope section present and specific
- Lock test applied: "If an agent read this with no other context, what would it build?" — and the team's answer matches what they intended

**Caps 2-3 — Decomposition + Blueprints**
- Team decomposes the assessment feature into independent nodes without coach guidance
- Independence test applied to at least two nodes — team identifies and resolves leakage without prompting
- Blueprint written for the smallest node: all five sections present, completeness test run
- If asked "what design decision would the agent still have to make?" — team can identify any remaining gaps

**Caps 4-5 — Work Orders + Execution**
- Team writes at least one atomic work order for the blueprint node
- Out of Scope section present and specific
- Session opened using the correct protocol (work order stated, blueprint referenced, confirmation before coding)
- Output validated against Gherkin acceptance criteria, not intuition
- One commit made with traceable message

**Cap 6 — Sync**
- Team applies the Coherence Gradient to at least one piece of output
- Team can distinguish: "Is this a blueprint gap or execution drift?" on a specific example
- Team identifies at least one sync gate check they would run before integration

**Metacognition (the most important criterion)**
- For any step in the process, the team can explain *why* the step exists — not just what it is
- If the team skips a step, they can identify that they skipped it and explain the tradeoff
- If asked "what would have happened if you didn't do X?" — the team gives a specific answer, not a general one

---

### How to Run the Assessment Session

**Preparation (before the session)**:
- Select a feature the team has not seen before — not from their current sprint, not discussed in prior cohort sessions
- The feature should be real enough to produce meaningful artifacts but bounded enough to work with in 60-90 minutes
- A one-paragraph problem statement is sufficient — don't pre-specify requirements
- Brief the Delivery Lead in advance on what you're looking for and what the gate criteria are

**Opening the assessment**:
Tell the team exactly what's happening:
- "This is the graduation assessment. The goal is for you to run the PDLC loop on this feature — from intent to at least one committed work order — without my direction."
- "I will observe. I will not prompt. I will not answer questions about PDLC. If you get stuck, use the Playbook."
- "If you make a decision, be ready to explain why. That's the only thing I'll ask during the session."
- Hand them the feature statement. Start the clock.

**During the assessment**:
Observe only. Take notes on:
- Steps taken in order vs. out of order
- Steps skipped vs. deliberately deferred
- Times the team looks to you for direction (signals dependency)
- Decision quality: when they make a choice, is it principled or arbitrary?
- Whether they use the Playbook when stuck

**Do not**:
- Answer questions about methodology
- Signal approval or disapproval (no nodding, no "good")
- Step in when they struggle — struggle is information

**One permitted intervention**: If the team is blocked and cannot proceed, you may ask: "Where in the Playbook would you look for guidance on this?" This is not answering the question — it's testing whether they know how to unblock themselves.

---

### Scoring the Assessment

After the session, score each criterion independently:

| Criterion | Pass | Partial | Fail |
|-----------|------|---------|------|
| Cap 1: Intent | Complete, lock-test passes | Mostly complete, one gap | Incomplete or lock-test fails |
| Caps 2-3: Decomp + Blueprint | Independent, completeness test passes | Minor leakage or one section missing | Dependent or blueprint incomplete |
| Caps 4-5: Work Orders + Execution | Atomic WO, protocol followed, output validated | WO present, minor protocol gaps | WO missing or output not validated |
| Cap 6: Sync | Gradient applied, gap diagnosed | Gradient named but not applied | Gap not diagnosed |
| Metacognition | Explains why for each step | Explains most steps | Cannot explain steps |

**Gate result**:
- All Pass: Graduate. Document the evidence.
- Mostly Pass with one Partial: Coach discretion. If the partial is on a foundational criterion (Cap 1 or Metacognition), extend. If it's on Cap 6 or a secondary criterion, graduate with a documented gap to address.
- Any Fail: Do not graduate. Identify the specific gap, create a targeted remediation plan, reassess in 2 weeks.

---

### The Difficult Conversation

When a team doesn't pass, the conversation is about the specific gap — not about the team's effort, attitude, or potential.

**Structure**:
1. Name the criterion that didn't pass: "The assessment showed a gap in [specific area]."
2. Describe what you observed: "When you reached [specific moment], you [specific behavior] instead of [expected behavior]."
3. Name the consequence: "Without this capability, [specific downstream problem occurs] — which is exactly the problem PDLC is designed to prevent."
4. Name the path: "Here's what the remediation looks like: [specific targeted sessions, specific criterion to re-assess]."

What not to say:
- "You almost made it" — this is consolation, not information
- "You clearly understand the concepts" — if they didn't demonstrate it, they haven't transferred the concept
- "We'll do a quick re-assessment" — don't minimize the re-assessment; it's the same standard

**Timing**: Have this conversation within 24 hours of the assessment. Don't let the result sit — the team will fill the gap with their own interpretation of what happened.

---

### Graduation Documentation

When a team passes, document specifically:

```
Team: [Team Name]
Wave: [Wave Number]
Assessment Date: [Date]
Assessment Feature: [One-line description]

Capability Evidence:
- Cap 1: [One sentence describing what they demonstrated]
- Caps 2-3: [One sentence]
- Caps 4-5: [One sentence]
- Cap 6: [One sentence]
- Metacognition: [One sentence]

Known Gaps at Graduation: [Any partials and the plan to address]
Internal Coach Assessment: Ready for independent delivery
```

This documentation is the evidence base for program reporting. "Graduation rate" without this documentation is not auditable — it's an attendance record.

---

## Presentation Outline

**Format**: Coach enablement — how to design and run the gate assessment
**Delivery Time**: 20-25 minutes + scenario practice
**Slide Count**: 6 slides

---

**Slide 1: Capability vs. Completion**
- Headline: "Capability looks like 'they did it without help.' Completion looks like 'they finished the sessions.'"
- Visual: Two graduation paths (artifact completion → ceremony vs. live demonstration → capability statement)
- Key consequence: Graduates become the model for Wave 2. A false graduation propagates.
- Speaker note: "Ask the room: have you ever passed someone through a program when you weren't sure they were ready? What happened six weeks later? Let them answer."

---

**Slide 2: Gate Criteria (Pre-Defined)**
- Visual: Five-criterion table (Cap 1 / Caps 2-3 / Caps 4-5 / Cap 6 / Metacognition)
- Key rule: Criteria don't change based on effort, improvement, or proximity to passing
- Key emphasis: Metacognition is the most important criterion
- Speaker note: "The metacognition criterion is what separates teams that can teach others from teams that can apply. If they can't explain why, they can't coach. And internal coaches are built from graduates."

---

**Slide 3: Running the Assessment Session**
- Visual: Three-phase flow (prep / observation / one permitted intervention)
- Opening script: "I will observe. I will not prompt. If you get stuck, use the Playbook."
- What not to do: answer questions / signal approval / step in during struggle
- Permitted intervention: "Where in the Playbook would you look?"
- Speaker note: "Silence is the hardest part of running this session. When a team struggles and you say nothing, you're demonstrating that you trust them to unblock themselves. That's the coaching."

---

**Slide 4: Scoring**
- Visual: Pass/Partial/Fail table for each criterion
- Gate result decision matrix (all pass / mostly pass / any fail)
- Discretion rule: Partial on Cap 1 or Metacognition → extend. Partial on Cap 6 or secondary → graduate with documented gap.
- Speaker note: "The discretion rule is not a loophole. It's acknowledgment that Cap 6 (drift detection) is learned best through ongoing delivery. Cap 1 (intent) must be solid before the team ships."

---

**Slide 5: The Difficult Conversation**
- Visual: Four-step structure (name criterion / describe observation / name consequence / name path)
- What not to say: "you almost made it" / "you clearly understand" / "quick re-assessment"
- Timing: Within 24 hours. Don't let the result sit.
- Speaker note: "The most common coaching failure at the gate is softening the 'fail' to the point where the team isn't sure they failed. Be specific. Be kind. Be clear."

---

**Slide 6: Graduation Documentation**
- Visual: Documentation template (team / wave / date / feature / capability evidence per criterion / known gaps)
- Key point: "Graduation rate" without this documentation is an attendance record
- Use: Program reporting, Wave 2 baseline, internal coach candidate identification
- Speaker note: "The documentation also surfaces internal coach candidates. Teams where the metacognition evidence is strongest are the ones to watch for coach development."

---

## Related Playbook Docs

- [S-09-Coach-Teaching-Overview.md](./S-09-Coach-Teaching-Overview.md) — The 8-session arc leading to this assessment
- [S-20-Coach-Cohort-Kickoff.md](./S-20-Coach-Cohort-Kickoff.md) — Day 1, where the coaching arc begins
- [S-08-Coach-Failure-Modes.md](./S-08-Coach-Failure-Modes.md) — Capability Theater and Premature Scaling (what happens when gate is soft)
- [S-12-Delivery-Lead-Failure-Modes.md](./S-12-Delivery-Lead-Failure-Modes.md) — Delivery Lead's view of premature graduation

---

**Slice ID**: S-21
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-20 (Internal Coach × Cohort Kickoff) — how the arc opens
**Next in sequence**: S-22 (Delivery Lead × Wave Transition) — what the Delivery Lead does after graduation

**Gamma Presentation**: https://gamma.app/docs/w79pir6ksg0qu25
