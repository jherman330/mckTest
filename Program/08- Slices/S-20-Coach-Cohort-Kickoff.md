# S-20 — Internal Coach: Cohort Kickoff (Day 1)

**Persona**: Internal Coach (Senior practitioners running cohorts)
**Topic**: How to open a cohort — what to establish, what to avoid, and how to make Day 1 set up everything that follows
**Use When**: Coach preparing for the first session with a new team; coach who has run content sessions but not a full cohort kickoff; before Wave 1 starts
**Reading Time**: 7 minutes
**Presentation Time**: 20-25 minutes (internal coach enablement) / Used as session planner for Day 1 delivery

---

## Who This Is For

For an Internal Coach preparing to open a cohort with a new team. Day 1 is not a content delivery session — it's a relationship and diagnostic session. What you establish in the first 90 minutes determines whether the next 8 sessions produce genuine capability or performed compliance.

---

## The One Thing They Need to Leave With

Day 1 is not about PDLC. Day 1 is about the team — their specific experience of the problem, their skepticism, their current pain. PDLC enters after they've described why they need it in their own words.

---

## Content

### What Day 1 Is Not

Most coaches open cohorts by introducing PDLC — the framework, the capabilities, the methodology. This is the wrong sequence.

When you open with the framework, the team receives it as content. They evaluate it abstractly ("this sounds reasonable"). They don't connect it to their work. When a concept becomes abstract to a team, it stays abstract — and abstract concepts become Capability Theater the moment assessment pressure appears.

Day 1's job is to create the connection between PDLC's solution and the team's problem — before the solution is introduced. The sequence: surface their pain, let them name it, then show them the framework that addresses it.

---

### The Day 1 Sequence (90-120 minutes)

---

**Opening (15 minutes): The Honest Contract**

Before anything else, establish what this is and what it isn't.

What to say (in your own words):
- "This is not a certification program. You're not being evaluated on completion."
- "The goal is for your team to run this loop independently at the end of the cohort — without me in the room. That's the only definition of success we're using."
- "I will ask you to apply concepts to real work from your backlog, not hypothetical examples. If you'd rather use hypothetical examples, that's a signal that something isn't safe — tell me and we'll fix it."
- "I will be wrong sometimes. The Playbook is available to verify anything I say. If I'm wrong and you catch it, that's a good sign — it means you're engaging with the source, not just trusting me."

The last point is important: it establishes that the Playbook, not the coach, is the authority. Teams that over-rely on coaches produce the Coaching Bottleneck failure mode. Establish from Day 1 that the Playbook is where answers live.

---

**Diagnostic (30-40 minutes): Surface Their Experience**

Ask four questions. Take real notes. Do not jump to PDLC.

**Q1**: "Walk me through how your team currently uses AI in your development workflow. What's the process, step by step, on a typical feature?"

Listen for: Is there a process, or is it ad-hoc by engineer? Where does the agent enter the loop — after requirements, before, during? What does "done" mean in their current flow?

**Q2**: "Tell me about a feature in the last two months where the AI output required significant revision — not a bug, but a rebuild of something that was technically correct but didn't match what was needed."

Let them answer. Don't rush. If they can't think of one, ask: "How about a session where you had to redirect the agent significantly mid-session?" There will be an example.

**Q3**: "What happened? What was the gap between what the agent produced and what was actually needed?"

This is the root cause conversation. Listen for: requirements gaps (they didn't specify X), design gaps (the agent chose Y instead of what was intended), execution gaps (the session drifted).

**Q4**: "If you could change one thing about your current AI development workflow, what would it be?"

This tells you where the team's attention is — and where PDLC's explanation will land most naturally.

**Q4b** *(ask this before you introduce any framework)*: "Who on this team writes requirements, and who builds from them? Is that the same person, or different people?"

This is the implementation model question. If the same person or small pair is driving requirements and implementation, the team is a Focus Model context — Pipeline ceremony will feel like overhead from Day 1, and introducing it without acknowledging this creates friction. If planning and execution are genuinely separate roles, Pipeline framing applies cleanly.

You don't need to explain the model distinction to the team on Day 1 — but you need to know the answer so you're framing the framework correctly when you introduce it. A 2-person greenfield team and a 15-person delivery program both use PDLC; they implement it differently.

After Q4b: summarize what you heard without evaluation. "So what I'm hearing is: you have [specific pain they named], specifically when [specific context they described], and the cost has been [specific outcome they described]." Get confirmation. This is now your anchor for the entire cohort — you'll return to this example repeatedly.

---

**The Connection (20-30 minutes): Introduce PDLC Through Their Example**

Now, and only now, introduce PDLC — and do it through their example, not through a framework slide.

Take the feature they described in Q2. Walk through what would be different:

"If you'd locked the intent before building — written the acceptance criteria as Gherkin scenarios before the agent started — what would the agent have had to work with? Would it have made the same choice?"

Don't lecture. Ask. Let them reason through it. They'll often arrive at "no, it would have known to [X]" before you say it. That moment of self-discovery is worth more than any slide.

Then — and only then — name the capability: "That's Cap 1. Machine-readable intent. It's the first capability in the loop, and it's why the downstream correction happened."

Proceed through only one or two more capabilities this way — using their example, not abstract examples. Stop before you've introduced all seven. The goal is not to complete the framework overview; the goal is to establish that the framework addresses their real problem.

---

**Planning (10-15 minutes): The Next Session**

Close Day 1 with a concrete bridge to Session 2.

Two things to establish:

1. **The real feature they'll work on**: Pick one feature from their backlog — live, in the backlog, being worked on or soon to be worked on — that the cohort will use across sessions. Not a hypothetical. Not a practice exercise. A real feature.

   Ask: "What's the feature you're least confident about right now? The one where you'd most want to get the AI session right?" That's your feature.

2. **What they'll bring to Session 2**: "Before next session, I want you to pull up the current requirements document for that feature and apply one question to every sentence: 'What would the agent assume here?' Bring a list of assumptions. Don't fix them yet. Just find them."

This is a low-stakes, high-signal homework assignment. How they engage with it tells you a lot about readiness. If they bring a thoughtful list, they're ready for Cap 1 depth. If they bring nothing or a superficial list, the opening framing from Day 1 didn't land — you'll spend the first 15 minutes of Session 2 re-establishing the why before going further.

---

### What to Watch For on Day 1

**Team is over-polite and agreeable**: They're performing engagement, not experiencing it. The diagnostic questions didn't surface real pain. Use Q3 again — "no, specifically, what happened when it came back wrong? What did you have to rebuild?" Push gently until you get a real example.

**Team is visibly resistant**: Someone sighs. Someone checks their phone. Someone asks "how long is this program?" These are signals, not problems. Acknowledge directly: "This may feel like overhead. I'd rather address that directly than pretend it's not in the room. What specifically is the concern?" Their answer is information. Don't defend PDLC. Listen.

**Team has no AI experience**: If the team hasn't started AI-assisted development yet, the diagnostic questions won't produce the examples you're looking for. Adjust: "What do you anticipate will be the hardest thing about working with AI agents in your development workflow?" Future-tense diagnostic. Less rich, but workable.

**Team has strong AI experience**: They're running agent sessions daily. They have strong opinions about what works and what doesn't. This is a gift — their experience is your teaching material. Ask more questions, introduce less framework. Let their experience do most of the work.

---

### The Coaching Contract

Before closing Day 1, make the contract explicit:

"For this cohort to work, I need three things from the team:
1. Use real work — not hypothetical examples
2. Name it when something isn't clear — I'd rather hear 'this doesn't make sense' than watch it not land
3. Apply what we cover in actual sessions before the next cohort meeting — not to get homework right, but to bring real questions"

Get a verbal acknowledgment. This is the first capability demonstration: can they commit to specific behaviors? A team that agrees vaguely is different from a team that names the behavior specifically.

---

## Presentation Outline

**Format**: Coach enablement + session planning guide
**Delivery Time**: 20-25 minutes as enablement / 90-120 minutes as actual Day 1 delivery
**Slide Count**: 7 slides (enablement) — not slides for Day 1 itself

---

**Slide 1: Day 1 Is Not Content Delivery**
- Headline: "PDLC enters after the team has described why they need it in their own words."
- Visual: Wrong sequence (Framework → Problem) vs. Right sequence (Problem → Framework)
- Key point: Abstract concepts become Capability Theater under assessment pressure
- Speaker note: "The temptation to open with the seven capabilities is strong — it's satisfying to have an organized framework to present. Resist. The framework without the problem is a training course. You're running a coaching arc."

---

**Slide 2: The Honest Contract**
- Visual: Four statements of what this is and isn't
- Key statement: "The Playbook, not the coach, is the authority."
- Why: Prevents Coaching Bottleneck from session one
- Speaker note: "The last point — 'I will be wrong, use the Playbook to check me' — is the most unusual thing you'll say on Day 1. Say it anyway. It builds exactly the right norm."

---

**Slide 3: The Diagnostic — Five Questions**
- Visual: Five questions (numbered) with "listen for" notes on each
- Emphasis: Q2 is the anchor question. It surfaces the example you'll use for the entire cohort.
- Q4b: "Who writes requirements, and who builds from them? Same person or different people?" — the implementation model signal
- Rule: Do not jump to PDLC while they're answering. Take notes.
- Speaker note: "Q4b tells you which model this team is. A small team where roles overlap is a Focus Model context — introduce the framework that way. Don't default to Pipeline framing for every cohort. The first example they give in Q2 may be surface — wait for the second one."

---

**Slide 4: The Connection — PDLC Through Their Example**
- Visual: Transition sequence — their example → apply one capability → name the capability
- Key line: "Don't introduce the framework. Apply it."
- Target: One or two capabilities through their example. Stop there.
- Speaker note: "Stopping before the full framework is the hardest discipline on Day 1. You know the whole framework. The team needs to discover it through their own work. Don't rush the discovery."

---

**Slide 5: Closing Day 1 — Two Deliverables**
- Visual: Two outputs — the real feature + the ambiguity homework
- Feature selection: "What's the feature you're least confident about right now?"
- Homework: "Apply one question to every sentence: 'What would the agent assume here?' Bring a list. Don't fix them."
- Speaker note: "The homework is designed to surface engagement level before Session 2. A thoughtful list means Session 2 can go deep. Nothing means the Day 1 framing needs reinforcement."

---

**Slide 6: What to Watch For**
- Visual: Four scenarios (over-polite / resistant / no AI experience / strong AI experience) with response for each
- Key principle: All four are information. None are problems.
- Speaker note: "The resistant team is often the best team by wave end — their skepticism means they're thinking, not performing. The over-polite team is the one to watch."

---

**Slide 7: The Coaching Contract**
- Visual: Three explicit commitments (real work / name confusion / apply before next session)
- How to get it: Verbal acknowledgment, not signatures
- What vague agreement tells you vs. specific acknowledgment
- Speaker note: "The coaching contract is the first capability signal. A team that can commit specifically to three behaviors is already practicing the precision that PDLC asks of them."

---

## Related Playbook Docs

- [S-09-Coach-Teaching-Overview.md](./S-09-Coach-Teaching-Overview.md) — The full 8-session arc this session opens
- [S-08-Coach-Failure-Modes.md](./S-08-Coach-Failure-Modes.md) — Capability Theater and Coaching Bottleneck (the two Day 1 failure modes)
- [Program-Failure-Modes.md](../07-Playbook/03-Implementation/Program-Failure-Modes.md) — Full failure mode detail

---

**Slice ID**: S-20
**Last Updated**: February 26, 2026
**Version**: 1.0
**Next in sequence**: S-21 (Internal Coach × Readiness Gate) — how the arc closes, eight sessions later

**Gamma Presentation**: https://gamma.app/docs/jc15pygc8eo4z1v
