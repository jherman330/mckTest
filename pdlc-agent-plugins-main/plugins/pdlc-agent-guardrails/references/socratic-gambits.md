# Socratic Gambit Catalog

A pure menu. Pick the gambit matching the surface and the failure
mode. The methodology that governs when to apply gambits lives in
`socratic-method.md`.

## The Six Gambits

Each gambit attacks a different failure mode in vague claims. Use
the table to pick the gambit that matches what is missing from the
user's answer.

| Gambit | Attacks | Trigger |
|---|---|---|
| Definition probe | Undefined or ambiguous terms | User uses a term whose meaning is not concrete |
| Scope probe | Unstated boundaries | User makes a claim without saying where it applies and where it does not |
| Alternative | Hidden trade-offs | User declares a choice without naming what was rejected |
| Consequence | Untested assumptions | User's claim depends on an assumption that has not been stress-tested |
| Restatement | Misalignment | User's claim and the agent's understanding may have drifted |
| Counter-example | Overgeneralized claims | User makes a claim that sounds universal but probably has exceptions |

Apply gambits one at a time. Recursion happens when the user's
answer to one gambit fails the test for another (e.g., an answer
that defines a term but does not bound its scope triggers a scope
probe).

---

### 1. Definition Probe

Forces the user to commit to a concrete meaning for a term they
are using.

**Form:** "What does X mean here?"

**Vague answer signal:** the answer restates the term without
adding precision. If the user says "fast means it should be
fast," the gambit has not yet succeeded — apply a counter-example
gambit to force concreteness.

---

### 2. Scope Probe

Forces the user to name where the claim applies and where it does
not.

**Form:** "What is in scope, and what is explicitly out?"

**Vague answer signal:** the answer asserts scope without naming
the boundary on the other side. "It applies to all of X" is fine;
"it applies to anything relevant" is a scope probe failure —
recurse.

---

### 3. Alternative

Forces the user to name what was rejected. Trade-offs that have no
named alternative are not trade-offs — they are defaults.

**Form:** "What did you reject, and why?"

**Vague answer signal:** the answer says "I didn't consider any
alternatives" or "this was the obvious choice." Both are alternative-
gambit failures. Apply a counter-example gambit to surface the
implicit alternatives.

---

### 4. Consequence

Forces the user to characterize what breaks if the claim is wrong.

**Form:** "What breaks if X is wrong?"

**Vague answer signal:** the answer characterizes consequences in
the abstract ("things would break"). Apply a counter-example gambit
to force a concrete failure scenario.

---

### 5. Restatement

Forces alignment between the user's claim and the agent's
understanding before recursion proceeds.

**Form:** "Restate it given Y."

**Vague answer signal:** the user restates the claim without
incorporating Y, or the restatement contradicts the user's prior
answer. If the restatement contradicts a prior answer, surface the
contradiction explicitly — that is a refinement boundary, not a
failure to recurse.

---

### 6. Counter-Example

Forces the user to test the claim against a concrete case where it
might fail.

**Form:** "Show me a case where X fails."

**Vague answer signal:** the user says "I can't think of one"
without trying to construct one. That is itself a result — the
agent should surface the absence of a counter-example as a
strengthening of the claim, then apply a scope probe to verify
the claim is actually as universal as it sounds.

---

## Composition Patterns

Use these short sequences when one gambit exposes the need for another:

| Pattern | Use When |
|---|---|
| `Definition -> Counter-example -> Restatement` | Terms are slippery and need a testable contract |
| `Alternative -> Consequence` | A choice lacks trade-off evidence |
| `Scope -> Counter-example` | A claim may overgeneralize |

Worked flows and surface phrasing live in `socratic-phrasebook.md`.

## Surface-Specific Phrasing

If you need wording examples or tone guidance, load
`socratic-phrasebook.md`. Otherwise use the forms and vague-answer
signals in this file directly.
