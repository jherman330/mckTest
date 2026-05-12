# S-11 — Executive: What PDLC Actually Is

**Persona**: Executive Sponsor (C-suite, VP, Director)
**Topic**: The Three Disciplines — what PDLC is, what it isn't, and why the disciplines matter
**Use When**: After budget is approved; when an exec asks "so what exactly are we implementing?"; when a sponsor needs to explain PDLC to their peers or board
**Reading Time**: 5 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For an Executive Sponsor who has approved the investment and now needs to understand — at an appropriate level of depth — what they've bought. Not the technical details. The structure, the logic, and specifically what PDLC is not, so they don't conflate it with adjacent programs they've seen fail.

---

## The One Thing They Need to Leave With

PDLC is three disciplines that address a specific root cause. It is not an AI tool rollout, not an Agile reboot, and not a training course. Understanding what it isn't is as important as understanding what it is.

---

## Content

### Why Executives Need This Conversation

Most executives who approve PDLC do so based on the economics conversation (S-02) — rework cost, team size lever, payback period. That's the right conversation for the decision. But once the decision is made, a different conversation is needed: what is actually being implemented, and how does the exec sponsor support it?

Without this conversation, three things happen:
1. The exec explains PDLC to colleagues as "an AI tool rollout" — which creates wrong expectations and wrong metrics
2. The exec pulls engineers out of coaching time for "more important" work — which stalls the program (Leadership Withdrawal failure mode)
3. The exec measures success in the wrong ways — adoption rate, lines of code, sprint velocity — rather than intent preservation and rework reduction

This conversation closes those gaps.

---

### The Three Disciplines

PDLC is not a technology. It is three disciplines that address the root cause of AI-assisted development failure: the gap between what is intended and what gets built.

**Discipline 1: Product Management — Intent**
*(Capability 1)*

What it addresses: The specification gap. AI agents build exactly what they're told. Loose requirements produce incorrect output that looks correct until it's reviewed. Every ambiguity in a requirement is a decision the agent makes.

What it changes: Product managers write machine-readable requirements — precise enough that an agent can implement them with zero design questions. Features are "locked" before any build begins. Nothing gets decomposed or blueprinted from an unlocked requirement.

What this looks like in practice: A requirement isn't done when the PM has written everything they know. It's done when an AI agent could implement a work order from it with no clarifying questions. That standard is higher than traditional user story writing.

---

**Discipline 2: Architecture — Decomposition and Blueprints**
*(Capabilities 2 and 3)*

What it addresses: The design specification gap. Even with precise requirements, agents make design decisions during implementation — which HTTP status code, which index to create, what happens when an upstream service fails. Without explicit specifications, agents choose reasonably but not correctly.

What it changes: Architects decompose features into independently executable nodes and write blueprints complete enough that agents make no design decisions. The completeness standard: if an agent would ask a design question, the blueprint isn't done.

What this looks like in practice: A blueprint for one feature node may be 3-5 pages of specification — API contracts with every status code, database schema with every column type and constraint, failure behaviors for every dependency. This is not over-documentation. It's the specification that eliminates rework.

---

**Discipline 3: Engineering — Execution and Quality**
*(Capabilities 0, 4, 5, and 6)*

What it addresses: The execution structure gap. Even with perfect requirements and blueprints, agents can drift during execution — extending scope, making undocumented choices, accumulating small decisions that add up to significant misalignment.

What it changes: Engineers run atomic work order sessions — one bounded task per session, committed and validated before the next begins. Quality gates are automated. Every commit traces back to a specific work order and blueprint. Drift is detected and corrected before it compounds.

What this looks like in practice: An engineer session opens with a specific work order, reads the blueprint, writes code, validates against the acceptance criteria in the blueprint, commits with a traceable message, and closes. The next session opens fresh. This replaces open-ended "work with the agent on this feature" with bounded, validated, committed units.

---

### Why All Three Are Required

This is the most important point for an executive to understand: each discipline alone is insufficient.

**Product Management without Architecture + Engineering**: Precise requirements go into agent sessions without complete design specifications. Agents still make design decisions. Rework reduces but doesn't stop.

**Architecture without Product Management + Engineering**: Blueprints are built from loose requirements. Blueprint gaps trace back to intent gaps. Execution is atomic but built on shaky specifications.

**Engineering without Product Management + Architecture**: Atomic sessions and quality gates execute against vague requirements and incomplete blueprints. The pipeline catches technical failures; it doesn't catch intent failures.

Three disciplines together: intent locked before decomposition begins. Decomposition complete before blueprints begin. Blueprints complete before work orders begin. Work orders atomic before sessions begin. Each gate enforced. This is why the intent preservation rate goes to >85% on Wave 1 teams — the root causes are addressed at the right layer.

---

### What PDLC Is Not

| PDLC Is... | PDLC Is Not... |
|------------|---------------|
| A methodology that works with any AI tool | A specific AI tool or platform |
| Coaching that transfers capability to internal teams | A training course that produces attendance records |
| Structured to eliminate external dependency | A consulting engagement that continues indefinitely |
| Three disciplines that address specific root causes | An Agile reboot or process overlay |
| Measured by rework reduction and intent preservation | Measured by AI adoption rate or lines of code |
| Designed for teams doing AI-assisted development | Appropriate for all development contexts |

---

### What the Exec Sponsor Owns

Three things determine whether the program succeeds at the sponsor level:

**1. Protecting coaching time**: Engineers in coaching cohorts must be protected from being pulled into incidents, competing priorities, or other programs during coaching sessions. When coaching time is interrupted, the program stalls — and it doesn't restart naturally.

**2. Monthly check-ins with the Delivery Lead**: The sponsor receives three things each month: program health (graduation rates, coach development), metric progress (intent preservation rate, cycle time), and blockers requiring exec action. The sponsor's job at these check-ins is to clear the blockers — not to understand the methodology in detail.

**3. Visible commitment**: The sponsor's public framing of the program shapes organizational behavior. If the sponsor describes PDLC as "an AI tool rollout," engineers treat it as optional adoption. If the sponsor describes it as "how we do AI-assisted development now," engineers treat it as the new standard. The framing matters.

---

## Presentation Outline

**Format**: Executive briefing — slides + Q&A
**Delivery Time**: 20-25 minutes + Q&A
**Slide Count**: 6 slides

---

**Slide 1: What You've Invested In**
- Headline: "Three disciplines. One root cause. Specific outcomes."
- Visual: Three-discipline model (PM → Architecture → Engineering) with root cause in the center (the intent gap)
- Key line: "PDLC addresses why AI-assisted development fails — not which tools to use."
- Speaker note: "Open by distinguishing PDLC from tooling. The exec has likely heard 'AI transformation' framed as a tooling decision. This is the moment to reset that framing."

---

**Slide 2: Discipline 1 — Product Management**
- Visual: Discipline card (What it addresses / What changes / What it looks like)
- Key stat: "Bad PRD → 8-12 agent questions, ~20% first-attempt pass rate. Good PRD → 0 questions, ~85% pass rate."
- Key line: "A requirement isn't done when you've written what you know. It's done when an agent could implement from it with no questions."
- Speaker note: "The lock discipline is the hardest cultural shift for PMs. It requires more upfront work for significantly better downstream results."

---

**Slide 3: Discipline 2 — Architecture**
- Visual: Discipline card
- Key concept: "Blueprint completeness standard — if an agent would ask a design question, the blueprint isn't done."
- Visual example: Blueprint section showing an API contract with all status codes specified
- Speaker note: "The 3-5 page blueprint per node surprises executives who expect to see lighter documentation. The context: that blueprint prevents rework that would otherwise cost 2-4x more."

---

**Slide 4: Discipline 3 — Engineering**
- Visual: Discipline card
- Key concept: One work order → one session → one commit → close session → repeat
- Key outcome: "Drift detected before it compounds. Every commit traceable."
- Speaker note: "The 'close the session' rule feels counterintuitive to engineers. The context: agents carry no memory. Keeping a session alive past one work order degrades output quality."

---

**Slide 5: What PDLC Is Not**
- Visual: Two-column table (PDLC Is... / PDLC Is Not...)
- Use the table from above
- Key emphasis: Not a training course (attendance), not an indefinite consulting engagement, not an Agile reboot
- Speaker note: "The 'not a training course' point is the one to land hardest. Executives who've sponsored training programs that didn't stick have a specific failure pattern in mind. PDLC is designed around the capability transfer model, not the training model."

---

**Slide 6: What You Own**
- Visual: Three boxes — Protect Coaching Time / Monthly Check-ins / Public Framing
- For each: specific, concrete description of what the action looks like
- Key line: "Your public framing shapes whether engineers treat this as optional. If you describe it as 'how we do AI-assisted development now,' it is."
- Speaker note: "End here. Ask: 'What's the biggest obstacle you anticipate to protecting coaching time for Wave 1 teams?' The answer tells you where the program needs your attention."

---

## Related Playbook Docs

- [Framework-Overview.md](../07-Playbook/02-Framework/Framework-Overview.md) — Full seven-capability framework with Two Layers model
- [Quick-Start-Executive.md](../07-Playbook/00-Introduction/Quick-Start-Executive.md) — One-page executive reference including "What PDLC Is NOT"
- [PDLC-In-One-View.md](../07-Playbook/00-Introduction/PDLC-In-One-View.md) — Three-minute single-page reference
- [S-01-Executive-Intent-Problem.md](./S-01-Executive-Intent-Problem.md) — The "why" before this "what"
- [S-02-Executive-Economics-ROI.md](./S-02-Executive-Economics-ROI.md) — The economics conversation that precedes this one

---

**Slice ID**: S-11
**Last Updated**: February 25, 2026
**Version**: 1.0
**Previous in sequence**: S-02 (Executive × Economics + ROI) — the decision conversation
**Next in sequence**: S-03 (Delivery Lead × Program Rollout) — what happens operationally after exec approval

**Gamma Presentation**: https://gamma.app/docs/w9i281rtm1lvgrs
