# S-15 — Intent Architect: Why Your Requirements Are the Problem

**Persona**: Intent Architect (Product Manager, Product Owner, Business Analyst)
**Topic**: The intent problem from the PM's seat — why AI makes loose requirements more expensive, not less
**Use When**: First conversation with a PM who hasn't started PDLC yet; before S-05 (Writing Machine-Readable Requirements); when a PM experiences their first significant AI-generated rework
**Reading Time**: 5 minutes
**Presentation Time**: 15-20 minutes

---

## Who This Is For

For a Product Manager or Product Owner who knows AI is being used in their team's development process but hasn't connected their requirements quality to the output quality they're experiencing. This is the "why" before S-05's "how."

---

## The One Thing They Need to Leave With

You didn't get what you needed because the agent built what you wrote. The fix is not better prompting, clearer communication, or a better AI tool. It's more precise requirements.

---

## Content

### The Feedback Loop You're Living In

You write a requirement. The team — or the agent — builds it. It comes back wrong. You provide feedback. They revise. It comes back closer. You provide more feedback. It comes back right eventually.

You've normalized this loop. Most PMs have. It's called iteration, and it's how software has been built for decades.

Here's what's different with AI: the loop is faster and the gap is bigger.

Faster: an agent can implement a feature in 45 minutes that would take a human developer half a day. This is the benefit everyone talks about.

Bigger: a human developer who reads a vague requirement fills the gap from context — past conversations with you, knowledge of the domain, a quick Slack message to clarify. That context-filling is invisible. You don't see it. It mostly works.

An agent fills the same gap from inference. It reads what's written, makes the most reasonable assumption about what's missing, and builds accordingly. It doesn't send the Slack message. It doesn't ask for the meeting. It builds.

The gap between what you intended and what was built — which was always there — is now visible on every feature, because agents don't compensate for it the way humans do.

---

### What the Agent Assumes

This is the part that surprises most PMs: the agent is not making mistakes. It is implementing your requirements correctly. The output is exactly what the requirements specify, interpreted by a system that cannot read your mind.

| What you wrote | What you intended | What the agent built |
|----------------|-------------------|---------------------|
| "User can edit their profile" | Name and email editable; avatar read-only; auto-save on blur | All fields editable, save button required |
| "Show an error if login fails" | Inline error below the field, preserving the user's input | Alert box clearing the form |
| "Make the search fast" | Results in <200ms at 95th percentile | Reasonable performance with no specific target |
| "Handle the edge case where the user cancels" | Preserve partial data; show a confirmation dialog | Discard all data immediately |
| "Notify the user when complete" | Email notification with specific subject and timing | Toast notification, no email |

None of these are unreasonable interpretations of the original specification. All of them produce the wrong output. All of them produce rework.

---

### Why Better Prompting Doesn't Fix This

The instinct when AI output is wrong is to improve the prompt. Be more specific in the session. Give the agent more context. Add examples.

This doesn't fix the root cause — it moves the work from the requirements to the prompt. And it doesn't scale.

A prompt exists in one session. A requirement exists across every session that touches that feature — multiple agents, multiple work orders, multiple engineers picking up the context at different points. A precise requirement means every agent session that touches the feature works from the same complete specification. A precise prompt means one session goes better.

The other problem with fixing it in the prompt: the prompt isn't the record. When something goes wrong three weeks later, the prompt from session 12 isn't what anyone looks at. The requirement is. If the requirement was vague, the investigation hits a wall.

**Requirements are the specification that persists. Prompts are the direction for one session.** Both matter. Only one fixes the root cause.

---

### Where the Gap Lives

Most PM requirements have three specific gaps that produce the most rework with AI agents:

**Gap 1: Missing acceptance criteria**
"The user can reset their password" specifies a feature. It doesn't specify what done looks like. Does the user get a link or a code? How long does it expire? What happens if the email doesn't exist? What's the password complexity requirement? The agent will answer all of these — consistently, without asking.

**Gap 2: Missing edge cases**
The requirement covers the happy path. The agent implements the happy path correctly and invents the edge case behavior. "User submits form" → happy path in the spec. "User submits form with invalid data" → agent's choice. "User submits form twice" → agent's choice. "User submits form then loses connection" → agent's choice.

**Gap 3: Missing out-of-scope definition**
"Add search" doesn't say what search doesn't do. The agent adds search by name, email, and date range because that seems helpful. You wanted name only. The "helpful" additions aren't in the sprint plan. They need to be removed, which takes longer than building them correctly in the first place.

---

### The One Question That Changes Everything

For every sentence in your requirements, ask: **"What would the agent assume here?"**

If the assumption could be wrong — write it explicitly.
If different people on your team would make different assumptions — write it explicitly.
If you'd need to clarify it in a meeting or Slack message — write it explicitly.

Everything that stays implicit is a decision the agent makes. The agent's decision is reasonable. It is not your decision.

---

## Presentation Outline

**Format**: Candid PM conversation — short, direct, focused on real examples
**Delivery Time**: 15-20 minutes + open discussion
**Slide Count**: 5 slides

---

**Slide 1: The Loop You've Normalized**
- Headline: "The iteration loop is the same. The gap that drives it got bigger."
- Visual: Requirement → Build → Wrong → Revise → Closer → Revise → Right
- Key contrast: human developer fills gaps from context / agent fills gaps from inference
- Speaker note: "Open by asking: 'When was the last time AI output came back and required significant revision? What was the gap?' Let them answer. Whatever they say is the example you'll work with."

---

**Slide 2: The Agent Is Not Wrong — Your Requirement Is**
- Visual: Three-column table (What you wrote / What you intended / What the agent built)
- Use three examples from the table above, ideally adapted to their domain
- Key line: "None of these are unreasonable interpretations. All of them produce rework."
- Speaker note: "The reframe that matters: the agent succeeded. It implemented exactly what was specified. The specification was the problem."

---

**Slide 3: Why Better Prompting Doesn't Fix It**
- Visual: Prompt (one session, one agent) vs. Requirement (all sessions, all agents, all time)
- Key distinction: "Requirements are the specification that persists. Prompts are direction for one session."
- Key consequence: "Vague requirement + three months of sessions = three months of drift you can't trace."
- Speaker note: "This is the most important reframe for PMs who've been told to 'write better prompts.' Prompting is not the skill gap here. Specification is."

---

**Slide 4: Where the Gap Lives**
- Visual: Three gap types (Missing acceptance criteria / Missing edge cases / Missing out-of-scope)
- One concrete example per gap
- Quick diagnostic: "Does your current backlog have features with all three gaps present?"
- Speaker note: "Most PMs immediately recognize all three gaps in their own work. The recognition is the moment. Don't rush past it."

---

**Slide 5: The One Question**
- Visual: Large text — "What would the agent assume here?"
- Apply it to one sentence from their actual current requirements (use something they mention)
- Key line: "Everything that stays implicit is a decision the agent makes."
- Next step: S-05 — Writing Machine-Readable Requirements
- Speaker note: "End with their own example, not a hypothetical. If they mentioned a requirement in Slide 1 that came back wrong — apply the question to it now. The session closes with them seeing their own gap."

---

## Related Playbook Docs

- [S-05-Intent-Architect-PRD-Writing.md](./S-05-Intent-Architect-PRD-Writing.md) — The how-to that follows this why (machine-readable PRD writing)
- [Cap-1-Intent.md](../07-Playbook/02-Framework/Cap-1-Intent.md) — Full capability guide with bad vs. good PRD examples
- [Glossary.md](../07-Playbook/00-Introduction/Glossary.md) — Intent, Lock, Drift definitions

---

**Slice ID**: S-15
**Last Updated**: February 25, 2026
**Version**: 1.0
**Next in sequence**: S-05 (Intent Architect × Writing Machine-Readable Requirements) — the how after this why

**Gamma Presentation**: https://gamma.app/docs/6qmhr7cwdfehbmq
