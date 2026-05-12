# S-05 — Intent Architect: Writing Machine-Readable Requirements

**Persona**: Intent Architect (Product Manager, Product Owner, Business Analyst)
**Topic**: Cap 1 — Writing requirements that AI agents can execute without guessing
**Use When**: First coaching session with a PM; onboarding an Intent Architect to PDLC; after a team experiences their first AI-generated rework cycle
**Reading Time**: 7 minutes
**Presentation Time**: 25-30 minutes

---

## Who This Is For

For a Product Manager or Product Owner who is being asked to write "machine-readable requirements" and isn't sure what that means — or who has already experienced AI agents building something technically correct but functionally wrong.

---

## The One Thing They Need to Leave With

Every ambiguity in your PRD is a place where the AI agent will make a choice — and it will choose wrong or differently from what you needed. The fix is not better prompting. It's better requirements.

---

## Content

### Why the Feature Came Back Wrong

You wrote the requirement. The team (or the agent) built it. It came back wrong — or more accurately, it came back exactly as written, and exactly not what you meant.

This is not a failure of the AI tool. It's a precision failure in the specification.

Human developers fill in gaps from context: past conversations, domain knowledge, team norms, a quick Slack message to clarify. AI agents do not. They read what's there, make the most reasonable inference about what's missing, and build accordingly. Every gap in the PRD becomes a choice the agent makes. Usually, that choice is wrong.

The solution is not better prompting. Prompts are how you direct an agent in a session. Requirements are what determines what gets built. These are different problems.

---

### The Ambiguity Test

For every statement in your PRD, ask one question: **"What would an agent assume here?"**

If the assumption could be wrong — or if different people on your team would make different assumptions — make it explicit.

| Vague | What the Agent Assumes | What You Actually Need |
|-------|----------------------|----------------------|
| "User can edit profile" | All fields editable, saves on button click | Name and email editable; avatar and join date read-only; auto-saves on blur |
| "Add search" | Basic text match, 10 results, simple list | Search by name or email; case-insensitive; 25 results; show "No results found" if empty |
| "Make it fast" | Fast = reasonable for the context | API response <200ms at 95th percentile under normal load |
| "Handle errors gracefully" | Standard error message | Show inline error below the field, preserve the user's input, log the error server-side |
| "Reset password via email" | Link-based flow, some expiry | 6-digit code (not link), expires in 10 minutes, one-time use, invalidates on use |

None of these are unreasonable interpretations of the original specification. All of them produce the wrong output.

---

### What a Machine-Readable PRD Contains

A PRD is complete when an AI agent could implement a work order from it with zero design questions. That requires seven sections:

**1. Problem Statement** — What specific customer problem does this solve? Quantify it if possible. "Users forget their passwords frequently (top 3 support ticket category)" is better than "users need to reset their passwords."

**2. User Story** — As a [role], I want to [action] so that [measurable outcome]. Keep it singular. One story per PRD.

**3. Acceptance Criteria (Gherkin)** — The exact conditions that define "done." Written as Given/When/Then scenarios. Each scenario is a test. If you can't write a Gherkin scenario for it, you haven't thought it through.

**4. Business Rules** — Every validation rule, calculation, constraint, and edge case. Not "validate the email" — "email must match RFC 5322 format; show 'Invalid email address' below the field; do not submit the form."

**5. Security Requirements** — Who can perform this action? What authentication is required? What data is sensitive? What must be logged?

**6. Non-Functional Requirements** — Specific numbers. Response time target (<200ms). Availability requirement (99.9%). Concurrent user load (500 simultaneous). Vague NFRs are not NFRs.

**7. Out of Scope** — What this feature explicitly does not do. This prevents scope creep and prevents agents from "helpfully" adding features that weren't asked for.

---

### Before vs. After: Password Reset

Here's what the gap looks like in practice.

**Bad PRD** (4 lines):
```
Allow users to reset their forgotten password via email.
- User enters email
- System sends reset link
- User creates new password
```

Agent will ask (or assume without asking): What email subject line? How long is the link valid? Can it be reused? What are the password requirements? What happens if the email doesn't exist — error or silent success? What happens if the user clicks the link after it expires?

Result: 8-12 clarifying questions before build, ~20% first-attempt pass rate, significant rework.

**Good PRD** (full specification):
```
Feature: Password Reset via Email

Problem: Users locked out of accounts represent 23% of support tickets.
User Story: As a logged-out user, I want to reset my password so I can
            regain account access without contacting support.

Acceptance Criteria:
  Scenario: Valid email submitted
    Given I am on the login page
    When I click "Forgot password" and enter a registered email
    Then I receive an email with a 6-digit reset code within 2 minutes
    And the email subject is "Your reset code"

  Scenario: Code used successfully
    Given I have a valid, unexpired reset code
    When I enter the code and a valid new password
    Then my password is updated and I am logged in

  Scenario: Invalid/expired code
    Given I enter an incorrect or expired code
    Then I see "Invalid or expired code. Request a new one."
    And the code is not consumed (can retry)

Business Rules:
- Code: 6 digits, numeric only, expires 10 minutes after issue
- One code valid at a time; requesting a new code invalidates the previous
- Email: silent success if address not found (no enumeration)
- Password: minimum 8 characters, at least one number and one uppercase

Out of Scope: SMS reset, social login recovery, admin password reset
```

Result: 0 clarifying questions, ~85% first-attempt pass rate.

---

### The Lock Discipline

A PRD is not done when you've written everything you know. It's done when you've answered every question an agent could ask.

The lock test: **"If an AI agent read this PRD with no other context, what would it build?"** If the answer is not exactly what you need, it is not locked yet.

Locking is a gate, not a formality. Nothing gets decomposed or blueprinted from an unlocked PRD. The discipline is the point — every minute spent locking intent eliminates multiple minutes of rework downstream.

---

## Presentation Outline

**Format**: Coaching session — slides + live PRD workshop
**Delivery Time**: 25-30 minutes + live exercise
**Slide Count**: 8 slides

---

**Slide 1: Your PRD Is Why the Agent Built the Wrong Thing**
- Headline: "The agent built exactly what you wrote. That's the problem."
- Visual: Side-by-side — what was written vs. what was built vs. what was needed
- Speaker note: Open with their specific recent example if you know one. Generic examples land less well than familiar ones.

---

**Slide 2: How Agents Fill Gaps**
- Visual: Spec with three highlighted ambiguous phrases → arrows → agent's three choices
- Key line: "Every gap in the spec is a decision the agent makes. It will make the most reasonable choice. Not your choice."
- Speaker note: "This is not a failure of the AI. It's a failure of the specification. The tool worked correctly."

---

**Slide 3: The Ambiguity Test**
- Visual: Three-column table — Vague / What Agent Assumes / What You Need
- Use three examples from the table above
- Exercise prompt: "Think of the last feature that came back wrong. What was the ambiguity?"
- Speaker note: Let them answer. The example they give will be more useful than any example you prepared.

---

**Slide 4: What Machine-Readable Actually Means**
- Visual: Seven-section PRD structure (numbered list)
- One line per section describing what it contains
- Key distinction: acceptance criteria = Gherkin scenarios (testable, not aspirational)
- Speaker note: "The test for a complete PRD is: could an agent implement a work order from this with zero design questions? If not, keep writing."

---

**Slide 5: The Password Reset Example — Bad PRD**
- Visual: The 4-line bad PRD
- Callout: "8-12 agent questions before build. ~20% first-attempt pass rate."
- Ask: "What questions would you ask if you were the agent?"
- Speaker note: Let them identify the gaps themselves. They'll find more than you list.

---

**Slide 6: The Password Reset Example — Good PRD**
- Visual: The full specification (abridged for the slide, full version in the notes)
- Callout: "0 agent questions. ~85% first-attempt pass rate."
- Highlight: The Gherkin scenarios cover success, partial failure, and complete failure paths
- Speaker note: "Notice what's in the Out of Scope section. That's as important as what's in scope."

---

**Slide 7: The Lock Discipline**
- Visual: Lock gate diagram — PRD flows into lock test, either passes (→ decomposition) or returns (→ revision)
- Lock test question (large): "If an AI agent read this PRD with no other context, what would it build?"
- Key point: Locking is a gate. Nothing gets decomposed or built from an unlocked PRD.
- Speaker note: "Every minute spent locking intent eliminates multiple minutes of rework. The discipline is the return on investment."

---

**Slide 8: Start Today**
- Exercise: Pick your current lowest-quality PRD or any in-progress feature
- Apply the Ambiguity Test to every statement
- Write one Gherkin acceptance scenario
- Run the lock test: "What would the agent build?"
- Take it through the lock if it passes
- Speaker note: End with a real PRD review if time allows. The most effective coaching is on actual work, not examples.

---

## Related Playbook Docs

- [Cap-1-Intent.md](../07-Playbook/02-Framework/Cap-1-Intent.md) — Full capability guide with intent template and bad/good PRD example
- [01-Intent-Guide.md](../07-Playbook/03-Implementation/01-Intent-Guide.md) — Step-by-step how-to with Gherkin acceptance criteria
- [Gherkin-for-PDLC.md](../07-Playbook/05-Reference/Gherkin-for-PDLC.md) — Complete BDD reference guide
- [Glossary.md](../07-Playbook/00-Introduction/Glossary.md) — Definitions of Intent, Lock, Drift, Coherence Gradient

---

**Slice ID**: S-05
**Last Updated**: February 25, 2026
**Version**: 1.0
**Next in sequence**: S-06 (Architect × Decomposition + Blueprints) — what the architect does with a locked PRD

**Gamma Presentation**: https://gamma.app/docs/pp0jxhrydevu27o
