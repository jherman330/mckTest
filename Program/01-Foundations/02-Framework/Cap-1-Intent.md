# Capability 1: Intent

**TL;DR**: Write crystal-clear, machine-digestible PRDs so AI agents can't hallucinate. If intent isn't locked, hallucination is guaranteed.

**Reading Time**: 15 minutes

![Intent Capability](../images/pdlc-intent-capability.png)

---

## What It Is

**Intent** = Machine-readable specifications that leave no room for interpretation.

**Not this** (vague):
```
"Add a user profile page"
```

**This** (clear intent):
```
User Profile Page
- Shows: Name (editable), Email (editable), Avatar (read-only), Join Date (read-only)
- Edits auto-save on blur (no submit button)
- Auto-save shows "Saving..." for 2 seconds
- If save fails: Show error, keep old value
- Security: Only logged-in user can edit their own profile
- Data validation: Email must match regex pattern
```

**The difference**: The second spec can be executed by an agent without guessing.

---

## Why It Matters

**Every ambiguity in the spec = a place the agent will hallucinate.**

**Example**:
- Vague spec: "Add pagination"
- Agent hallucinates: Page size (10? 25? 100?), Previous/Next buttons (yes or no?), Total count display (yes or no?)
- Result: Rework.

**Clear spec**: "Pagination: 25 items per page, Previous/Next buttons, show 'Page X of Y' count"
- Agent builds exactly what you want
- Result: Ship confidently.

**The ROI**: Teams with clear specs ship 3-5x faster (less rework, less debugging).

---

## Before You Write the PRD

**Discovery precedes intent.**

A spec written from an unvalidated assumption produces a perfectly clear hallucination — you build the wrong thing with great clarity. The Ambiguity Test (below) catches ambiguity within a spec. But it can't catch a spec that describes the wrong problem.

**The single test before you open the PRD template**:

> "Is the problem in this PRD validated by direct customer evidence — or is it an assumption?"

If it's an assumption, run discovery first:
- [01-Foundations/Discovery-Practices.md](../01-Foundations/Discovery-Practices.md) — what discovery is and why it matters
- [03-Implementation/00-Discovery-Guide.md](../03-Implementation/00-Discovery-Guide.md) — the step-by-step process

**The transition**: Discovery produces a validated opportunity statement ("We've observed [pattern] in [segment], suggesting [underlying need]"). That opportunity statement becomes the Problem Statement in the PRD. The PRD doesn't create the problem definition — it formalizes one that's already confirmed.

When discovery is done, **then** eliminate ambiguity using the Ambiguity Test below.

---

## How to Build This Capability

### **The Ambiguity Test**

For every statement in the PRD, ask: **"What would an agent assume here?"**

If the assumption could be wrong, make it explicit.

**Example**:

| Vague | What Agent Assumes | Clear Intent |
|-------|-------------------|--------------|
| "User can edit profile" | Can edit all fields? Can save anytime? | "User can edit Name and Email. Avatar and Join Date are read-only. Edits auto-save on blur." |
| "Add search" | Search what? Search how? | "Search users by name or email. Case-insensitive. Max 100 results. Show 'No results' if empty." |
| "Make it fast" | Fast = 100ms? 1s? 10s? | "API response time <200ms at 95th percentile." |

---

### **Intent Template (Use This)**

```markdown
# Feature: [Name]

## Problem Statement
[What customer problem does this solve?]

## User Story
As a [role], I want to [action] so that [outcome].

## Acceptance Criteria (Gherkin)
```gherkin
Feature: [Brief capability name]

  Scenario: [Specific behavior]
    Given [precondition]
    When [action]
    Then [expected outcome]
```

**See**: [03-Implementation/01-Intent-Guide.md](../../03-Implementation/01-Intent-Guide.md) for BDD/Gherkin examples

## UI Behavior
- [Screen name]: [What's displayed, what's editable, what happens on interaction]

## Data Model
- [Field name]: [Type, required/optional, validation rules]

## Edge Cases
- What happens if [error condition]?
- What happens if [user does unexpected thing]?

## Security
- Who can access this?
- What data is logged/audited?

## Non-Functional Requirements
- Performance: [Response time, throughput]
- Accessibility: [WCAG level, screen reader support]
```

---

### **Collaborate with Agents in Refinery**

**Refinery** (8090 Software Factory tool) helps you write PRDs collaboratively with AI.

**How it works**:
1. Start with a rough idea
2. Agent asks clarifying questions
3. You answer
4. Agent generates draft PRD
5. You review and refine
6. Lock PRD when complete

**Why use Refinery**: Agents catch ambiguities you might miss.

---

## PRD: Bad vs. Good (Full Example)

The same feature — a password reset flow — written two ways.

---

### ❌ Bad PRD

```
Feature: Password Reset

Users should be able to reset their password if they forget it.
The flow should be simple and user-friendly.
Send them an email with a link.
Make sure it's secure.
```

**What an agent does with this**: Guesses everything. Token expiry? Unknown. What the email looks like? Unknown. What happens if the email isn't registered? Unknown. Rate limiting? Unknown. The agent will hallucinate plausible answers — and every guess is a future bug.

---

### ✅ Good PRD

```markdown
# Feature: Password Reset

## Problem Statement
Users who forget their password have no way to regain access without contacting support.
This creates support overhead and user churn.

## User Story
As a registered user, I want to reset my forgotten password via email
so that I can regain access without contacting support.

## Acceptance Criteria

Feature: Password Reset

  Scenario: User requests reset for a registered email
    Given a user with email "user@example.com" exists
    When the user submits the reset form with "user@example.com"
    Then the system sends a reset email within 30 seconds
    And the response shows "If that email exists, you'll receive a link shortly"
    And the email contains a single-use token link

  Scenario: User requests reset for an unregistered email
    Given no user with email "ghost@example.com" exists
    When the user submits the reset form with "ghost@example.com"
    Then the response still shows "If that email exists, you'll receive a link shortly"
    And no email is sent
    (Note: identical response prevents email enumeration)

  Scenario: User clicks a valid reset link
    Given a valid, unexpired reset token
    When the user clicks the link
    Then they see a "Set New Password" form
    And the form requires: new password + confirm password
    And submitting with matching valid passwords resets the password
    And the token is invalidated immediately after use

  Scenario: User clicks an expired or used token
    Given an expired or already-used token
    When the user clicks the link
    Then they see: "This link has expired. Request a new one."
    And a link to the reset request page

## Password Validation Rules
- Min 8 characters
- At least 1 uppercase, 1 lowercase, 1 number
- Cannot match the previous password
- Show strength meter (weak/fair/strong) in real time

## Security Requirements
- Reset tokens expire after 15 minutes
- Tokens are single-use (invalidated on first click)
- Rate limit: max 3 reset requests per email per hour
- Tokens stored as bcrypt hash (not plaintext)
- Email enumeration protection: identical response for registered/unregistered

## Email Content
- Subject: "Reset your [Product] password"
- Body: "Click this link to reset your password. Link expires in 15 minutes."
- CTA button: "Reset My Password"
- Footer: "If you didn't request this, ignore this email."

## Non-Functional Requirements
- Reset email delivered within 30 seconds (p95)
- Token validation response time <200ms
- Form accessible at WCAG 2.1 AA
```

**What an agent does with this**: Executes. No guessing required. Every edge case is specified. Security rules are explicit. The agent generates code that passes first review.

---

### The Difference in Numbers

| | Bad PRD | Good PRD |
|--|---------|---------|
| Agent clarifying questions | 8-12 | 0 |
| First-attempt pass rate | ~20% | ~85% |
| Rework cycles | 3-5 | 0-1 |
| Time to ship (net) | Longer | Shorter |

The good PRD takes ~45 minutes to write. It saves 2-3 days of rework.

---

## Anti-Patterns

### ❌ **Vague Requirements ("Make it user-friendly")**

**What it looks like**: "Make the UI intuitive" / "Add a nice dashboard"

**Root cause**: Confusing intent with solution.

**Fix**: Describe specific behaviors. "User can filter by date range. Default = last 30 days."

---

### ❌ **Mixing Intent with Solution ("Use React")**

**What it looks like**: "Build this using React hooks and Redux"

**Root cause**: Spec dictates **how**, not **what**.

**Fix**: Describe **what** to build. Let agents/engineers decide **how**.

---

### ❌ **Locking PRD with Unresolved Ambiguities**

**What it looks like**: "We'll figure that out during implementation"

**Root cause**: Rushing to execution.

**Fix**: Resolve ambiguities before locking. If uncertain, prototype first.

---

## Exit Criteria

Your team has mastered Cap 1 when:

- [ ] **PRDs are unambiguous** (no "TBD" sections)
- [ ] **Agents don't hallucinate** when reading PRDs
- [ ] **Specs are locked before decomposition**
- [ ] **Teams can explain every assumption**

**Test**: Give the PRD to a new team member. Can they build it without clarifying questions?

---

## Implementation Checklist

- [ ] Use Intent Template for all features
- [ ] Collaborate with agents in Refinery
- [ ] Pass the Ambiguity Test (no unclear assumptions)
- [ ] Lock PRDs before creating work orders
- [ ] Review PRDs with a second person (catch blind spots)

---

## For Coaches

**Demo**: Show what happens when spec is vague (agent hallucinates).

**Practice**: Write PRD collaboratively. Ask "What would the agent assume?" for every line.

**Validate**: Give PRD to agent. Does it ask clarifying questions? (If yes, PRD isn't ready.)

---

## Next

Once intent is clear, move to [Cap-2-Decomposition.md](Cap-2-Decomposition.md) to break features into independent nodes.

---

**Last Updated**: February 19, 2026
**Source**: PDLC Capability Framework
