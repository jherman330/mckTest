# S-22 — Delivery Lead: Wave Transition (Pilot → Wave 1)

**Persona**: Delivery Lead / Engineering Manager
**Topic**: The pilot-to-Wave-1 transition — what needs to be true, what to set up, and what the expansion changes
**Use When**: Pilot week 6-8; preparing to advance to Wave 1; when the pilot is complete and the next wave is being planned; any readiness gate transition
**Reading Time**: 6 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For a Delivery Lead who has completed the pilot and is preparing to expand to Wave 1. The wave transition is not an administrative step — it is the highest-leverage inflection point in the program. What you get right here determines whether Wave 1 builds on the pilot's gains or resets them.

---

## The One Thing They Need to Leave With

The pilot proved PDLC works in your organization. Wave 1 proves it scales. These require different preparation, and the transition between them is where most programs either accelerate or stall.

---

## Content

### What the Pilot Proved (and Didn't Prove)

The pilot answered one question: does PDLC produce results in your specific organizational context, with your specific teams, on your specific toolchain?

If the pilot passed its gate, you have evidence that:
- The methodology works with your team dynamics and cultural norms
- Your toolchain can support the required workflow (CI/CD, blueprints, work order tracking)
- Internal coach candidates exist and are developing

The pilot did not prove that PDLC scales. Two volunteer teams with highly supportive leadership in a protected environment are not representative of the 20-35 teams you'll onboard in Wave 1. Wave 1 will include teams with less enthusiasm, less ideal tooling, and managers who are compliant rather than genuinely bought in.

This is the framing for Wave 1 planning: you know the methodology works. Now you're learning how to scale it under realistic conditions.

---

### The Pilot Gate: Three Criteria

Before Wave 1 begins, three things must be true. These are objective. If they're not met, extend the pilot — do not advance.

**1. Teams run the full loop independently without coach direction.**
Test this: present a pilot team with a new feature they haven't seen. Tell them to run the full PDLC loop — PRD to committed work order — without asking the coach for direction. If they can't, the pilot isn't done.

This is not the same as teams completing all cohort sessions. Completion is attendance. The gate is independent capability.

**2. At least 2 internal coach candidates identified and ready to co-lead Wave 1.**
"Ready to co-lead" means: they understand all seven capabilities well enough to facilitate discussion and recognize when a team is going wrong. They don't need to be perfect — they'll learn by co-leading. But they need a working mental model, not just attendance credit.

Assess this with a direct conversation: "Walk me through how you'd run Session 3 (Decomposition) with a new team. What questions would you ask? What would you look for?" Their answer tells you if they're ready to co-lead.

**3. No unresolved tooling or environment blockers.**
Pre-commit hooks installed and running. Blueprint storage location agreed and accessible to agents. CI/CD pipeline instrumented and stable. Work order tracking connected to cycle time measurement.

If tooling blockers exist, Wave 1 teams will encounter them on top of learning the methodology. This compounds difficulty unnecessarily. Resolve before expanding.

---

### Choosing the Wave 1 Configuration

The pilot result should inform how you configure Wave 1 — not just whether to proceed.

| Pilot Result | Wave 1 Configuration |
|-------------|---------------------|
| Strong pilot: teams graduated, 3+ coach candidates, tooling solid | Moderate track — 20-35 teams, 2 coaches co-leading with internals |
| Good pilot: teams graduated, 2 coach candidates, minor tooling gaps | Conservative start — 15-20 teams, extend tooling resolution window |
| Marginal pilot: some teams graduated, 1 coach candidate, tooling patchy | Extend pilot, don't advance — one more cycle with 2 additional teams |
| Weak pilot: graduation rates <70%, no clear coach candidates | Stop and diagnose — pilot failure mode review before any Wave 1 planning |

Be honest about which row your pilot is in. A marginal pilot that advances to Wave 1 typically produces a Wave 1 that stalls — and stalled Wave 1 programs rarely recover cleanly.

---

### What to Set Up Before Wave 1 Starts

Seven things. Do not skip any.

**1. Internal coach readiness confirmed** — Coach candidates formally co-leading Wave 1 sessions alongside external coaches. Not "planning to help." Calendared, committed, responsible for specific sessions.

**2. Wave 1 team selection finalized** — 20-35 teams selected using the same criteria as the pilot (willing leadership, real delivery backlog, CI/CD in place, 5-8 engineers). Apply the criteria again — don't assume Wave 1 teams are equivalent to pilot teams.

**3. Metrics baseline extended** — If Capacity Reallocation Rate surveys weren't run before the pilot, run them now, before Wave 1 starts. Wave 1 teams need their own baseline — the pilot baseline doesn't transfer.

**4. Blueprint storage location documented in CLAUDE.md or equivalent** — Every Wave 1 agent must know where blueprints live. This is typically one line in the agent's context file. If it's not there, agents will improvise and create inconsistency across teams.

**5. Rework logging process confirmed** — The definition of "material rework" agreed with team managers. Logging mechanism in place (label in Linear/GitHub Issues, linked to originating work order). Without this, Intent Preservation Rate for Wave 1 is unmeasurable.

**6. Community of Practice launch planned** — CoP should launch at or shortly after Wave 1 graduation. The launch requires: a champion, a cadence (bi-weekly minimum), and a format (case study presentation, not status updates). Don't wait until Wave 2 to start planning this.

**7. Exec sponsor briefing on Wave 1** — The exec sponsor needs to know what Wave 1 involves: team count, timeline, expected metrics movement, what their role is during the wave. Don't let Wave 1 be a surprise at the monthly check-in.

---

### What Changes for Wave 1 Teams vs. Pilot Teams

Wave 1 teams need a different opening than pilot teams got. Pilot teams were volunteers who understood the context. Wave 1 teams may include reluctant adopters, teams in the middle of other priorities, and managers who agreed because the program was positioned as mandatory.

**What to brief Wave 1 managers on before cohorts start**:
- Coaching time is protected: X hours per week, Y weeks total. This is a commitment, not a suggestion.
- Teams will be using real backlog work. There is no separate "practice project."
- Graduation is a capability demonstration, not a completion certificate.
- The manager's job during the wave: remove obstacles, not evaluate methodology.

**What to brief Wave 1 teams on in their Day 1 session**:
Same as the pilot (see S-20) — but with explicit acknowledgment that not everyone chose to be here. "Some of you wanted this, some of you were enrolled. Both groups are starting from the same place, and what you leave with depends on what you put in."

Do not pretend that Wave 1 teams have uniform enthusiasm. Acknowledging the reality is more effective than mandating engagement.

---

### The Transition Meeting

Run a transition meeting between pilot graduation and Wave 1 launch. Attendees: external coaches, internal coach candidates, Delivery Lead.

Agenda:
1. **Pilot retrospective (30 min)**: What worked? What didn't? What would you change in Session 3 if you ran it again? Get specific — not "we need to improve" but "the Decomposition session ran long because we spent too much time on the independence test concept before applying it to a real feature."
2. **Wave 1 configuration review (20 min)**: Team list, coach assignments, timeline, tooling status
3. **Coach role assignments (20 min)**: Who leads which sessions? Who observes which sessions? How do internal coaches get feedback from external coaches between sessions?
4. **Open risks (10 min)**: What are the three things most likely to go wrong in Wave 1? What's the mitigation for each?

This meeting is not optional. External coaches who move from pilot to Wave 1 without a retrospective carry unprocessed lessons into a larger cohort. That's where pilot-specific workarounds become Wave 1 norms.

---

## Presentation Outline

**Format**: Working session — slides + transition planning exercise
**Delivery Time**: 20-25 minutes + 30-minute transition planning
**Slide Count**: 6 slides

---

**Slide 1: What the Pilot Proved and Didn't**
- Headline: "The pilot proved it works. Wave 1 proves it scales. These require different preparation."
- Visual: Pilot conditions (volunteer, supportive, protected) vs. Wave 1 conditions (mixed enthusiasm, realistic constraints)
- Key line: "Wave 1 includes teams you wouldn't have picked for the pilot. That's the test."
- Speaker note: "The most common Wave 1 mistake is treating it as a larger pilot. It's not. The conditions are different, the team mix is different, and the coaching challenge is different."

---

**Slide 2: The Pilot Gate — Three Criteria**
- Visual: Three criteria (independent capability / coach candidates ready / tooling clean) with pass/fail language
- Key rule: All three must be met. Two of three is not a pass.
- Test for criterion 1: "New feature, no coach direction, full loop." This is the only test that matters.
- Speaker note: "The most commonly gamed criterion is 'coach candidates identified.' Identification is not readiness. A candidate who can describe the framework is not the same as one who can facilitate a Decomposition session with a skeptical team."

---

**Slide 3: Wave 1 Configuration Matrix**
- Visual: Four-row pilot result table with Wave 1 configuration for each
- Key decision: Don't advance a marginal pilot
- Honest question: "Which row is your pilot in?"
- Speaker note: "The hardest conversation is the bottom two rows. Program timeline pressure and exec expectations create strong incentives to advance despite weak pilot results. Name the tradeoff explicitly: 'advancing now costs us X weeks in Wave 1 recovery. Extending costs us X weeks now.' The math usually favors the extension."

---

**Slide 4: Pre-Wave-1 Setup Checklist**
- Visual: Seven-item checklist with owner and deadline for each
- Critical items: coach readiness calendared / metrics baseline extended / rework logging in place
- Key line: "Don't let Wave 1 teams encounter tooling blockers on top of learning the methodology."
- Speaker note: "Run through each item: which are done, which are in progress, which haven't started? Assign owners and deadlines before leaving this session."

---

**Slide 5: Briefing Wave 1 Teams and Managers**
- Visual: Two briefing scripts — manager brief / team brief
- Manager brief: coaching time protected / real work / graduation is capability / manager's role is obstacle removal
- Team brief: acknowledge mixed enthusiasm / same starting point for all
- Key line: "Don't pretend Wave 1 teams have uniform enthusiasm. Acknowledging it is more effective than mandating it."
- Speaker note: "The team brief language — 'some of you wanted this, some of you were enrolled' — will feel risky. It's actually the most trust-building thing a coach can say to a wave with skeptics in it."

---

**Slide 6: The Transition Meeting**
- Visual: Four-item agenda (pilot retrospective / Wave 1 config review / coach role assignments / open risks)
- Attendees: external coaches, internal coach candidates, Delivery Lead
- Key output: Specific session-level improvements from retrospective, not "we'll do better"
- Speaker note: "The retrospective item is the most skipped. External coaches move from pilot to Wave 1 carrying unprocessed lessons. Those lessons become Wave 1 norms. 30 minutes here saves weeks later."

---

## Related Playbook Docs

- [Program-Rollout.md](../07-Playbook/04-Scaling/Program-Rollout.md) — Full wave plan with gate criteria for all transitions
- [S-03-Delivery-Lead-Program-Rollout.md](./S-03-Delivery-Lead-Program-Rollout.md) — Program structure and stage overview
- [S-21-Coach-Readiness-Gate.md](./S-21-Coach-Readiness-Gate.md) — The team-level gate that feeds the program-level gate
- [S-24-Coach-Development-Arc.md](./S-24-Coach-Development-Arc.md) — How internal coaches develop from co-lead to solo

---

**Slice ID**: S-22
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-03 (Delivery Lead × Program Rollout) — the full wave structure this transition lives within
**Next in sequence**: S-23 (Executive Sponsor × Mid-Program Check-in) — the exec's role during Wave 1

**Gamma Presentation**: https://gamma.app/docs/bh30urx8pvg8kom
