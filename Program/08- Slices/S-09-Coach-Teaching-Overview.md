# S-09 — Internal Coach: All-Caps Teaching Overview

**Persona**: Internal Coach (Senior practitioners running cohorts independently)
**Topic**: All 7 Capabilities — The full coaching arc for onboarding a team through the complete PDLC loop
**Use When**: Coach preparing for first solo cohort; coach designing a Wave 1 curriculum; coach who has run slices but needs the full sequence; external coach handing off to internal
**Reading Time**: 10 minutes
**Presentation Time**: 40-45 minutes (or use as session planner, not a single delivery)

---

## Who This Is For

For an Internal Coach preparing to lead a team through the full PDLC capability arc — from Cap 0 (Guardrails) through Cap 6 (Sync). This slice maps the teaching sequence, the learning objective for each capability, and the coaching emphasis that converts knowledge into practice.

---

## The One Thing They Need to Leave With

Every capability in the loop depends on the previous one being real. Teach in order. Don't skip ahead because a team is eager. A team that can write Gherkin but can't explain why intent matters will game the Gherkin.

---

## Content

### The Coaching Arc Is Not a Curriculum

A curriculum delivers content. A coaching arc transfers capability. The difference is how you know the session worked.

In a curriculum: the session worked if participants completed the exercises.
In a coaching arc: the session worked if the team can apply the concept to a real feature from their backlog — without the coach's guidance — and explain why the concept exists.

The questions below are your diagnostic at the end of each capability session. If a team can't answer them without prompting, the capability isn't transferred. Extend. Don't advance.

---

### The Seven Capabilities: Teaching Sequence

---

**Cap 0: Guardrails — Start Here, Every Cohort**

*What it is*: The non-negotiable safety layer. Version control, automated testing, CI gates, work order provenance. These are prerequisites, not features.

*Teaching objective*: Teams understand that guardrails are what makes agent speed safe. Without them, agent output reaches production without validation. Speed without guardrails = compounded risk.

*Coaching emphasis*: Don't teach guardrails as setup steps. Teach them as the answer to "how do we know the agent didn't break anything?" Run the CI pipeline. Show what it catches. Make the protection visible.

*Capability check — teams must answer*:
- "What happens if the agent introduces a regression? How does our pipeline catch it?"
- "Where does the provenance record live for a work order? How would you audit it in 6 months?"
- "If a pre-commit hook fails, what does that tell you about the code?"

*Common failure*: Teams treat guardrail setup as a one-time IT task and never understand what the guardrails actually protect. Result: Guardrails Bypassed failure mode (S-08).

---

**Cap 1: Intent — The Lock Before Anything Builds**

*What it is*: Machine-readable requirements. Seven-section PRD structure. Gherkin acceptance criteria. Lock discipline: nothing gets decomposed from an unlocked PRD.

*Teaching objective*: Intent Architects (PMs) understand that every ambiguity in their PRD is a decision the agent will make — and will make differently from what was intended. The lock test is not a formality.

*Coaching emphasis*: Use their actual backlog features. Take an existing user story and apply the ambiguity test — ask the team "what would the agent assume here?" Pull out 5-7 assumptions per sentence. Show them how much the agent is currently guessing.

*Capability check — teams must answer*:
- "What does the agent assume about error handling if you don't specify it?"
- "Can you write the Gherkin scenario for the edge case where the user submits an empty form?"
- "Why is 'Out of Scope' a required section — what does it prevent?"

*Teaching pattern that works*: Show the bad PRD first. Ask the team to identify the gaps. Then show the good PRD. The team finds more gaps in the bad PRD than you listed. That's the session working.

*Common failure*: PMs write acceptance criteria after implementation, not before. When you see this in the wild, stop the session and return to the purpose of the lock: the criteria define done, so they must exist before build starts.

---

**Cap 2: Decomposition — Clean Nodes Before Blueprint Work**

*What it is*: Breaking a feature into independently executable nodes. The independence test. Foundational → Feature build order. Identifying leakage before blueprints begin.

*Teaching objective*: Architects understand that leaky decomposition creates sequential dependencies — one agent blocks another. Clean decomposition enables parallel execution: 3-5x faster delivery.

*Coaching emphasis*: Apply the independence test to something they're actually building. Take a current backlog feature and decompose it together. Find the leakage. Ask: "Does Node B read directly from Node A's database table?" That's the failure they're designing for.

*Capability check — teams must answer*:
- "Apply the independence test to the two nodes you just decomposed. Are they clean?"
- "What's the difference between a dependency and leakage? Give an example of each."
- "Why does foundational-before-feature matter? What breaks if you reverse the order?"

*Common failure*: Teams decompose by team ownership or sprint rather than by architectural independence. "Node A is what the backend team builds" is not a node. A node is what can be built knowing only the public APIs of its dependencies.

---

**Cap 3: Blueprints — The Specification That Eliminates Agent Design Decisions**

*What it is*: Five required sections: Architecture, API Contracts, Database Schema, Acceptance Tests (Gherkin), Failure Modes. The completeness test: would an agent have any design questions?

*Teaching objective*: Architects understand that every question the blueprint doesn't answer becomes a choice the agent makes — and agents choose reasonably, not correctly.

*Coaching emphasis*: Use the completeness test actively. After a draft blueprint, go section by section: "What would the agent assume here if this weren't specified?" The answers become additions to the blueprint. Do this live in the session.

*Capability check — teams must answer*:
- "Name one design decision your blueprint still leaves to the agent."
- "What does the failure mode section tell the agent to do when the database times out?"
- "Is this blueprint complete? Apply the completeness test."

*Teaching pattern that works*: Show a bad blueprint (one paragraph per section, vague). Ask the team to count how many design decisions the agent would make. Then show a good blueprint. Contrast the count. The difference is what the blueprint prevents.

*Common failure*: Blueprint completeness theater. Teams fill in all five sections with content that doesn't actually specify anything. "Handle errors gracefully" in the Failure Modes section is not a failure mode — it's an instruction to the agent to invent one. Push until the behavior is specific.

---

**Cap 4: Work Orders — Atomic Units of Execution**

*What it is*: One work order = one bounded piece of implementation. The work order structure: Objective, Scope (what to build), Scope (what not to build), Acceptance Criteria, Commit Message. The Out of Scope section.

*Teaching objective*: Orchestrators understand that work order precision is what prevents scope creep during agent sessions. The work order is the contract for the session — not a suggestion.

*Coaching emphasis*: Have orchestrators draft a work order for a blueprint they already have. Review the Out of Scope section together. Ask: "What would the agent add if this boundary didn't exist?" If they can answer that, the Out of Scope section belongs there.

*Capability check — teams must answer*:
- "Why does the work order need an explicit Out of Scope section?"
- "What's the difference between a work order and a task in Linear/Jira?"
- "Can you break this node into 3 atomic work orders? What's the first one?"

*Common failure*: Work orders that describe the full node instead of one atomic piece. "Build the auth service" is a node. "Implement the POST /auth/login endpoint to return a JWT on valid credentials per blueprint section 2.3" is a work order.

---

**Cap 5: Execution — One Session, One Commit**

*What it is*: Fresh Session Doctrine. Session open protocol. Think/Do separation (planning vs. writing). Validation against blueprint. Commit discipline. The one work order rule.

*Teaching objective*: Orchestrators understand that context window management is the primary skill in AI execution — not prompting technique. A clean session produces better output than a clever prompt in a dirty session.

*Coaching emphasis*: Run a live session together. Start fresh, load the work order, load the blueprint reference, confirm before coding. Show what a dirty session start looks like (summarize-and-continue) vs. a clean one (fresh + reload). The difference is observable in output quality within 20 minutes.

*Capability check — teams must answer*:
- "Describe the five steps of the session open protocol."
- "An agent proposes a different approach than the blueprint specifies. What do you do?"
- "Output fails two acceptance tests. You've done two targeted corrections. What's the rule?"

*Common failure*: The summarize-and-continue trap. Teams keep a session alive across multiple work orders because restarting feels wasteful. Show them the output degradation on the second work order — the hallucination rate increases noticeably. Fresh sessions are not overhead; they're quality control.

---

**Cap 6: Drift Detection and Sync — The Coherence Check**

*What it is*: Detecting when agent output diverges from blueprint intent. Sync gates: planned vs. built comparison. Coherence Gradient diagnosis (Incoherent / Drifting / Aligned / Locked). Escalation paths for different drift types.

*Teaching objective*: Teams understand that drift accumulates invisibly across sessions until integration fails. The sync gate exists to surface drift before it compounds across multiple nodes.

*Coaching emphasis*: Use the Coherence Gradient actively in reviews. Pull up a completed work order and walk through the gradient: Is this Locked (matches blueprint exactly), Aligned (consistent with blueprint intent), Drifting (diverged but still functional), or Incoherent (cannot be traced back to the blueprint)?

*Capability check — teams must answer*:
- "A feature was implemented correctly but the agent chose a different HTTP status code than the blueprint specified. Where on the Coherence Gradient is this?"
- "What's the difference between Drifting (blueprint gap) and Incoherent (intent gap)?"
- "Your sync gate shows 3 of 7 acceptance tests failing. What's the first question you ask?"

*Common failure*: Treating the sync gate as a rubber stamp. Teams run the gate at the end of the sprint, find drift, and document it rather than fixing it. Drift documented is not drift resolved. The gate is a decision point: fix now or accept known debt. Not both.

---

### The Coaching Arc: Session Design

Use this as a session planner, not a single delivery. Each capability is one cohort session (90-120 minutes), not a slide in a longer deck.

| Session | Capability | Real Feature Used | Gate to Advance |
|---------|-----------|-------------------|-----------------|
| 1 | Cap 0: Guardrails | Current toolchain | Pipeline runs; team explains what each gate catches |
| 2 | Cap 1: Intent | Real backlog feature | Full PRD written; lock test passes |
| 3 | Cap 2: Decomposition | Same feature | Independence test applied; leakage found and fixed |
| 4 | Cap 3: Blueprints | One node from that feature | Blueprint passes completeness test |
| 5 | Cap 4: Work Orders | That blueprint | 3 work orders written; Out of Scope section complete |
| 6 | Cap 5: Execution | First work order | Live session run; output validated; commit made |
| 7 | Cap 6: Sync | That committed output | Coherence Gradient applied; sync gate run |
| 8 | Full Loop Run | New feature from backlog | Team runs Caps 1-6 without coach direction |

**Session 8 is the graduation test.** The team applies the full loop to a feature you haven't seen before. Your role: observe only. Don't prompt, don't guide, don't answer questions. If they get stuck and can't unblock using the Playbook, they're not ready. Extend the arc. Do not graduate.

---

## Presentation Outline

**Format**: Coach planning workshop — use as reference and session planner, not a single delivery
**Delivery Time**: 40-45 minutes as a survey / 8 × 90-120 minutes as the actual coaching arc
**Slide Count**: 10 slides

---

**Slide 1: Curriculum vs. Coaching Arc**
- Visual: Two columns — Curriculum (attendance, exercises, completion) vs. Coaching Arc (capability, real features, independent application)
- Key line: "The session worked if they can apply it without you. Not if they finished the exercise."
- Speaker note: "This distinction determines how you know when to advance and when to extend. Completion is not the gate. Capability is."

---

**Slide 2: The Full Loop — Teaching in Order**
- Visual: Pipeline — Cap 0 → Cap 1 → Cap 2 → Cap 3 → Cap 4 → Cap 5 → Cap 6 → Full Loop Run
- Key point: Each capability depends on the previous one being real. Teach in order.
- Speaker note: "The temptation is to skip ahead when a team is eager. Don't. A team that can write Gherkin but doesn't understand why intent matters will game the Gherkin."

---

**Slide 3: Cap 0 — Guardrails**
- Visual: Capability summary card (Teaching Objective / Coaching Emphasis / Capability Check questions)
- Key point: Teach as protection, not setup. Make the pipeline catch something in the session.
- Speaker note: "If you teach guardrails as a checklist, they'll be bypassed the first time there's deadline pressure."

---

**Slide 4: Cap 1 — Intent**
- Visual: Capability summary card
- Key technique: Bad PRD → team finds gaps → good PRD → contrast
- Key check: Can they write the Gherkin for an edge case they haven't seen before?
- Speaker note: "The ambiguity test is the core skill. If they can apply it to any sentence, they have the capability."

---

**Slide 5: Caps 2 and 3 — Decomposition + Blueprints**
- Visual: Two capability summary cards side by side
- Decomposition key: Independence test on real feature. Leakage found and fixed in the session.
- Blueprint key: Completeness test run live. Every "the agent would assume..." becomes a blueprint addition.
- Speaker note: "These two are where Capability Theater most commonly hides. Full sections, hollow content. Push until the behavior is specific."

---

**Slide 6: Caps 4 and 5 — Work Orders + Execution**
- Visual: Two capability summary cards side by side
- Work order key: Out of Scope section — "what would the agent add if this boundary didn't exist?"
- Execution key: Run a live session. Show fresh vs. dirty start. Validate against blueprint, not intuition.
- Speaker note: "Session 6 (Execution) is the most revealing. You see everything — WO quality, blueprint gaps, validation gaps, commit discipline. Take notes."

---

**Slide 7: Cap 6 — Drift Detection**
- Visual: Coherence Gradient (Incoherent → Drifting → Aligned → Locked)
- Key application: Walk through a completed work order together. Assign a gradient position. Explain why.
- Key check: Can they diagnose whether drift is a blueprint gap or an intent gap?
- Speaker note: "The Coherence Gradient gives you a shared vocabulary for output quality conversations. 'This is Drifting' is more actionable than 'this doesn't look right.'"

---

**Slide 8: Session Design — Arc as Planner**
- Visual: 8-session table (capability / real feature / gate to advance)
- Key point: One capability per session. Use the same real feature across Sessions 2-7.
- Graduation gate (Session 8): Team runs full loop on a new feature. Coach observes only.
- Speaker note: "Using the same feature across sessions is deliberate. The team builds the artifact chain — PRD → decomposition → blueprint → work orders — on one feature. They see the whole loop before they run it from scratch."

---

**Slide 9: The Capability Check**
- Visual: Sample questions for each capability (abbreviated)
- Rule: If they can't answer without prompting, the capability isn't transferred. Extend.
- Coach instruction: Ask questions, don't hint. Silence is information.
- Speaker note: "The most common coaching error is prompting when teams hesitate. Hesitation tells you something. Give it a beat before you rescue them."

---

**Slide 10: The Graduation Test**
- Visual: Session 8 rules — New feature / Observe only / Full loop / No coach prompting
- Pass criteria: Team completes Caps 1-6 without coach direction and can explain every decision
- Fail criteria: Team stalls and cannot unblock using the Playbook
- Key line: "If they stall, they're not ready. Extend the arc. Do not graduate."
- Speaker note: "Graduation is not a ceremony. It's a capability assessment. The team is graduating into being the model for the next wave — they need to be genuinely capable, not technically complete."

---

## Related Playbook Docs

- [Framework-Overview.md](../07-Playbook/02-Framework/Framework-Overview.md) — Full 7-capability overview with the Two Layers model
- [Cap-0-Guardrails.md](../07-Playbook/02-Framework/Cap-0-Guardrails.md) through [Cap-6-Sync.md](../07-Playbook/02-Framework/Cap-6-Sync.md) — Individual capability guides
- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — All six failure modes with escalation paths
- [S-08-Coach-Failure-Modes.md](./S-08-Coach-Failure-Modes.md) — Failure mode recognition and early warning dashboard
- [Program-Rollout.md](../07-Playbook/04-Scaling/Program-Rollout.md) — Wave structure and graduation gate criteria

---

**Slice ID**: S-09
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-08 (Internal Coach × Failure Modes) — what to watch for as you run the arc
**Next in sequence**: S-16 (EY Seller × Discovery + Diagnosis) — the sales conversation that creates the team adoption opportunity

**Gamma Presentation**: https://gamma.app/docs/jency67ftnv8exv
