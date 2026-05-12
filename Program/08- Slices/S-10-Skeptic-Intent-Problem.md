# S-10 — Skeptic: Why This Isn't More Process

**Persona**: Skeptic / Change-Resistant Engineer (engineers told to adopt PDLC who aren't convinced)
**Topic**: The intent problem from the ground level — connecting PDLC structure to problems engineers already experience
**Use When**: First cohort session with a resistant team; when engineers express "this is just more overhead"; when a team has tried AI tools and is frustrated but unsure why
**Reading Time**: 6 minutes
**Presentation Time**: 20-25 minutes

---

## Who This Is For

For an engineer who has been told their team is adopting PDLC and hasn't asked for any of this. They may be using AI tools already. They may be skeptical of yet another methodology. They've been through Agile transformations. They've sat through process sessions before. They're willing to listen — once.

---

## The One Thing They Need to Leave With

PDLC exists because of a problem you've already experienced. It's not a solution to a problem someone else named. The goal isn't to convince you to follow more process. The goal is to show you why the sessions that went wrong went wrong — and what makes them not go wrong.

---

## Content

### What's Actually Going On in That Session

You run an AI session. You give the agent context. The agent writes code. Some of it is good. Some of it is... adjacent to what you asked for. You fix it. You move on. This happens consistently — not always catastrophically, but consistently. The agent interprets something slightly differently than you intended. You correct it. You continue.

Here's what's happening: the agent is filling gaps. Every place in your instructions where the behavior wasn't completely specified, the agent made a choice. It made a reasonable choice. It just didn't make your choice.

If the session produces 200 lines of code and 12 of them reflect choices you didn't make — that's recoverable. If you're running 10 sessions a week and each has 12 choice-divergences — that's 120 places per week where the code doesn't quite match the intent. Some of those are irrelevant. Some of them interact. One of them surfaced at integration and cost you an afternoon.

That accumulation is the intent gap. PDLC is the answer to it.

---

### This Is Not About Adding Process for Its Own Sake

The specific friction point: PDLC requires more specification work upfront. Writing Gherkin scenarios before building feels like documentation overhead when you'd rather be coding.

Here's the test: think about the last agent session where you had to significantly revise the output. Not minor cleanup — actual rework. How long did that rework take?

Now: what would the agent have needed to not make that choice in the first place? In almost every case, it's a specific piece of information that wasn't in the original prompt or context — the expected status code, the validation rule, the edge case behavior.

Writing that specification upfront is faster than the rework. The Gherkin scenario that would have caught the failure takes 10 minutes to write. The rework took an afternoon. The math is not in favor of skipping the spec.

The reason it feels like more process is because the cost of the spec is visible (it's upfront work you're doing now) and the benefit is invisible (it's rework you're not doing later). PDLC makes the math explicit.

---

### What Changes for You

Concretely, three things change in a PDLC cohort:

**1. The context you work from is complete before you start the session.**
You don't spend the first 20 minutes of an agent session establishing context — the blueprint has it. The API contracts, the schema, the edge case behavior. The agent reads it at session start. You get to the code faster.

**2. The work order tells you when you're done.**
One of the most common frustrations with AI sessions is not knowing when to stop — the agent keeps expanding scope, or you're not sure if you've covered all the cases. The work order has a defined acceptance criteria list. When those pass, the session is done. That's it.

**3. The commit is atomic and traceable.**
When something breaks in integration, you know exactly which work order and which session introduced the change. Not "somewhere in the last sprint." The specific commit, with the specific work order reference. Debugging costs drop significantly.

None of these require you to do more work in aggregate. They require you to do different work at a different time — specification before sessions rather than rework after.

---

### The Honest Tradeoff

PDLC does require upfront discipline that feels slower than running a session immediately. If you have a feature that's simple, well-understood, and only you will build it — the overhead is real and the benefit is smaller.

Where it pays back more than it costs:
- Features that will be built by agents across multiple sessions
- Work that will be handed to another engineer or another agent later
- Anything that has non-obvious edge cases (auth, payments, state machines)
- Any node that another node depends on

Where it's overkill:
- A one-off script no one else will touch
- A quick configuration change
- A UI tweak with no API surface

PDLC is not claiming that every line of code needs a blueprint. It's claiming that the features that go wrong systematically have a specific root cause — the intent gap — and that fixing the root cause is cheaper than the rework cycle.

If you think your current rework rate is acceptable, PDLC isn't the right investment of your time. If you think it's not — this is why it happens, and what to do about it.

---

### The Question to Sit With

What was the last feature your team built where the output required significant revision — not a bug, but a rebuild of something that was technically implemented correctly but didn't match what was actually needed?

How long did that take to fix?

What would the agent have needed to not make that choice?

If you can answer those three questions for a real example from your own experience, you already understand the intent problem. PDLC is the systematic answer to it.

---

## Presentation Outline

**Format**: Candid team conversation — not a lecture, not a pitch
**Delivery Time**: 20-25 minutes + Q&A / open discussion
**Slide Count**: 6 slides

---

**Slide 1: The Session That Went Sideways**
- Headline: "This is about a problem you've already had. Not a hypothetical one."
- Visual: An agent session timeline — prompt → code output → review → rework → correction
- Key line: "Every place you didn't specify, the agent chose. It chose reasonably. Not the same as choosing correctly."
- Speaker note: "Open by asking the room for a real example. 'When did an agent session produce something adjacent to what you asked for, instead of what you meant?' Let them answer. Whatever they say is the problem you're solving."

---

**Slide 2: The Intent Gap — What's Happening**
- Visual: Specification → agent fills gaps → output with 12 divergent choices → most invisible → one surfaces at integration
- Key point: Not every divergence costs you. The accumulation does.
- Line: "120 divergences per week. Some irrelevant. Some interact. One of them cost you an afternoon."
- Speaker note: "Don't exaggerate. If the room pushes back on the numbers, agree and adjust. The point is that accumulation is real, not that every session is a disaster."

---

**Slide 3: The Math Is Not in Favor of Skipping the Spec**
- Visual: Two timelines
  - Left: Write Gherkin scenario (10 min) → agent implements correctly → done
  - Right: Skip spec → agent makes wrong choice → rework (90 min) → done
- Key line: "The spec cost is upfront and visible. The rework cost is later and invisible. That's why it feels like more process."
- Speaker note: "This slide is the core argument. Everything else is context. If they leave with this one thing, the session worked."

---

**Slide 4: What Concretely Changes for You**
- Visual: Three changes (numbered)
  1. Context is complete before you start — no 20 minutes establishing it
  2. You know when the session is done — acceptance criteria list
  3. Commits are atomic and traceable — debugging is faster
- Key point: Different work at a different time. Not more work in total.
- Speaker note: "Be specific about the 'know when you're done' point. Engineers find the open-ended nature of AI sessions frustrating. The work order closes that loop."

---

**Slide 5: The Honest Tradeoff**
- Visual: Two columns — Where PDLC pays back / Where it's overkill
- Where it pays: multi-session features, shared code, non-obvious edge cases, foundational nodes
- Where it's overkill: one-off scripts, config changes, simple UI tweaks
- Key line: "PDLC isn't for every line of code. It's for the features that go wrong systematically."
- Speaker note: "This slide is what earns trust with skeptics. If you claim PDLC is for everything, you lose the room. Conceding where it's overkill makes everything else more credible."

---

**Slide 6: The Question to Sit With**
- Visual: Large text — "What was the last feature that required significant revision — not a bug, but a rebuild of something technically correct that didn't match what was needed?"
- Three questions: How long did it take to fix? / What would the agent have needed? / Is that specification work less than the rework?
- Key line: "If you can answer those three questions for a real example, you already understand the problem PDLC solves."
- Speaker note: "End here. Don't close with a call to action. End with the question. Let the room sit with it. If the question lands, the conversation continues. If it doesn't, this wasn't the right time — and forcing it doesn't help."

---

## Related Playbook Docs

- [Cap-1-Intent.md](../07-Playbook/02-Framework/Cap-1-Intent.md) — Full intent capability guide with bad vs. good PRD example
- [S-05-Intent-Architect-PRD-Writing.md](./S-05-Intent-Architect-PRD-Writing.md) — The PM's version of this problem
- [S-07-Agent-Orchestrator-Execution.md](./S-07-Agent-Orchestrator-Execution.md) — What the session protocol looks like from the orchestrator's perspective
- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — Capability Theater failure mode (what happens when adoption is performed but not internalized)

---

**Slice ID**: S-10
**Last Updated**: February 25, 2026
**Version**: 1.0
**Use After**: Some team experience with AI-assisted development exists — this landing better mid-Wave-1 than at kickoff
**Previous in sequence**: S-09 (Internal Coach × Teaching Overview) — the coach who might use this

**Gamma Presentation**: https://gamma.app/docs/prke10gocqindq0
