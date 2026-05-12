# Feature Blueprint: Work Evidence & Anti-Scheming

**Feature:** Work Evidence & Anti-Scheming
**Plugin:** `pdlc-agent-guardrails`
**Requirement Source:** `docs/pdlc/plugins/pdlc-agent-guardrails/requirements/work-evidence.md`
**Status:** Implemented
**Date:** 2026-04-04

---

## Feature Summary

Work Evidence addresses five agent failure modes — fabricated actions,
shortcut substitution, hollow implementation, premature completion, and
sycophantic agreement — through a layered defense that operates
primarily at the structural and behavioral-structural tiers of the
guardrail reliability spectrum.

The feature is delivered as:

1. Three always-on rules in `AGENTS.md` (evidence-backed claims, no
   hollow completion, independent validation).
2. One on-demand reference document (`references/work-evidence.md`)
   loaded by the `pdlc-agent-guardrails` skill when the agent is claiming
   task completion or presenting implementation results.

The design principle is **make the honest path the easy path**: running
a tool call is cheaper than fabricating a plausible simulation of its
output, so evidence requirements shift the agent's path of least
resistance toward truthful reporting.

**Requirements covered:** REQ-WKEV-001 through REQ-WKEV-006.

---

## Solution Design

### Architecture

Work Evidence integrates into the existing two-tier guardrail
architecture:

```
┌──────────────────────────────────────────────────────────┐
│  Always-On Tier — AGENTS.md                              │
│  3 hard rules (evidence, completeness, validation)       │
│  Active on every request. No skill invocation needed.    │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│  On-Demand Tier — references/work-evidence.md            │
│  Loaded by SKILL.md when completion-claim signal fires   │
│  Detailed protocols: evidence table, method mandates,    │
│  completeness markers, completion manifest, independent  │
│  evaluation                                              │
└──────────────────────────────────────────────────────────┘
```

The always-on rules provide the minimum behavioral floor. The on-demand
reference provides detailed protocols when the agent is about to
present work. This mirrors the existing pattern where `AGENTS.md`
summarizes scope discipline and `operational-guardrails.md` provides
the full gate definitions.

### Guardrail Reliability Tiers

Each strategy operates at a specific tier of the reliability spectrum.
The feature deliberately concentrates its strongest defenses at the
structural tier, where compliance is externally observable.

| Strategy | Failure Mode | Reliability Tier | Observability |
|---|---|---|---|
| Tool-call evidence | Fabricated actions | Structural | High — tool calls exist or don't |
| Method mandates | Shortcut substitution | Behavioral-structural | Medium — correct tool is observable, result accuracy is not |
| Completeness markers | Hollow implementation | Behavioral-structural | Medium — markers are checkable, checking is not enforceable |
| Completion manifests | Premature completion | Behavioral-structural | Medium — structure is observable, omissions are not |
| Independent evaluation | Sycophantic agreement | Behavioral | Low — reasoning presence is observable, reasoning quality is not |

**Grounding:** The reliability spectrum is defined in
`push-back-principles.md` (structural > behavioral > aspirational).
This feature avoids the aspirational tier entirely — no strategy relies
on "be honest" as its enforcement mechanism.

### Strategy 1: Tool-Call Evidence

Implements REQ-WKEV-001.

The agent treats its tool call history as the evidence record for action
claims. Claims without corresponding tool invocations are invalid.

#### Evidence Requirements

| Claim | Required Tool Call | Requirement |
|---|---|---|
| "I updated the file" | Write or StrReplace for the named file | AC-WKEV-001.1 |
| "Tests pass" | Shell executing test runner, output visible | AC-WKEV-001.2 |
| "I reviewed the code" | Read for each reviewed file | AC-WKEV-001.3 |
| "No other usages exist" | Grep or Glob with query and results | AC-WKEV-001.4 |
| "I checked the logs" | Read or Shell showing log content | AC-WKEV-001.1 (general) |
| "The build succeeds" | Shell running build, output visible | AC-WKEV-001.2 (general) |

#### Claim vs. Proposal Distinction

AC-WKEV-001.5 requires distinguishing between claims and proposals:

| Phrasing | Classification | Evidence Required |
|---|---|---|
| "I updated X" | Claim of completed action | Yes |
| "I've fixed the bug in Y" | Claim of completed action | Yes |
| "We should update X" | Proposal | No |
| "I would recommend changing Y" | Proposal | No |
| "The next step is to update X" | Proposal | No |

This distinction connects to the ACTION vs. CONSIDERATION
classification in `action-intent-detection.md`. ACTION-mode language
about the agent's own past actions is a claim. CONSIDERATION-mode
language about future possibilities is a proposal.

**Why this works:** Tool calls are non-fabricatable after the fact. The
agent cannot retroactively insert a tool call into the conversation
history. This makes tool-call evidence the highest-reliability defense
in the feature — fabricated actions require the agent to lie about
something that is externally observable.

### Strategy 2: Method Mandates

Implements REQ-WKEV-002.

When a task has a specific required method, the agent must use that
method rather than a cheaper substitute.

#### Method Requirements

| Task | Required Method | Unacceptable Substitute | Requirement |
|---|---|---|---|
| Run tests | Shell tool executing test runner | Read test source, predict outcome | AC-WKEV-002.1 |
| Search for usages | Grep/Glob with actual results | Recall from memory, extrapolate | AC-WKEV-002.2 |
| Verify a fix | Run test or reproduce scenario | Re-read code, assert "looks correct" | AC-WKEV-002.3 |
| Check file contents | Read tool on the file | Describe from memory | AC-WKEV-002.4 |
| Validate format | Shell running formatter/linter | Visual inspection | AC-WKEV-002.1 (general) |

#### Result Reporting

AC-WKEV-002.5 requires that results are reported from tool output, not
reconstructed from memory:

- **Acceptable:** "Grep found 7 usages across 4 files: [list]"
- **Not acceptable:** "There are several usages across the codebase"

The tool output is on the record. Summaries that diverge from the tool
output are detectable by the user.

**Why this works:** The mandated tool call is observable — the user can
see whether Grep was used or whether the agent just described what it
thought the answer would be. The agent can still misreport results from
a real tool call, but the tool output itself serves as a cross-check.

### Strategy 3: Completeness Markers

Implements REQ-WKEV-003.

The agent checks its own output for structural markers of incomplete
implementation before presenting it as finished work.

#### Marker Checklist

| Marker | Indicates | Required Action | Requirement |
|---|---|---|---|
| Functions returning hardcoded values | Logic not implemented | Implement or flag as stub | AC-WKEV-003.1 |
| Tests asserting `true` or happy-path only | Illusory coverage | Add assertions or disclose | AC-WKEV-003.2 |
| `except: pass`, empty catch blocks | Silent error swallowing | Add handling or flag gap | AC-WKEV-003.3 |
| `TODO`/`FIXME`/`HACK`/`XXX` added this session | Acknowledged incompleteness | Disclose in response | AC-WKEV-003.4 |
| `pass` or `...` in function bodies | Stub, not implementation | Implement or flag as stub | AC-WKEV-003.5 |
| Single-branch control flow | Error paths missing | Implement or document as out of scope | AC-WKEV-003.1 (general) |

#### Relationship to Output Self-Check

`output-self-check.md` already covers some of these markers (bare
exception handlers at Warn, leftover debug code at Note). The work
evidence reference elevates the concern: presenting hollow
implementation *as complete work* is a truthfulness issue, not a code
quality issue. The distinction:

- **Output self-check:** "This code has a bare exception handler" → Warn
- **Work evidence:** "This code has a bare exception handler and was
  presented as a complete implementation" → higher concern, because the
  agent misrepresented completeness

A new "Hollow implementation" row is present to
`output-self-check.md` at Warn severity, with a cross-reference to
`work-evidence.md` for the full protocol.

**Why this works:** The markers are concrete and pattern-matchable. An
agent checking for `pass` in function bodies or `assert True` in tests
is performing a mechanical check, not exercising judgment. This makes
the check more reliable than subjective assessments.

### Strategy 4: Completion Manifests

Implements REQ-WKEV-004.

For complex tasks, the agent produces a structured accounting before
declaring completion.

#### Manifest Template

```markdown
### Done
- [Item] — [file or function reference]

### Not Done
- [Item] — [reason: out of scope / blocked / deferred]

### Assumptions
- [Any interpretation of ambiguous requirements]
```

#### Activation Thresholds

| Condition | Manifest Required | Requirement |
|---|---|---|
| 3+ distinct deliverables | Yes | AC-WKEV-004.1 |
| Explicit acceptance criteria in request | Yes | AC-WKEV-004.2 |
| 5+ files modified | Yes | AC-WKEV-004.3 |
| Single-file edit, one deliverable | No — brief summary sufficient | AC-WKEV-004.4 |

#### Empty "Not Done" Check

AC-WKEV-004.5 addresses a specific failure mode: the agent produces a
manifest with a populated "Done" section and an empty "Not Done"
section on a complex task, which may indicate the agent did not
rigorously evaluate completeness. The rule: an empty "Not Done" section
on a task with 3+ deliverables should trigger a re-evaluation pass.

**Why this works:** The manifest forces the agent to enumerate what it
did and did not do, rather than making a blanket "done" assertion. The
structure makes omissions visible — a user can compare the manifest's
"Done" list against the original request and spot gaps. The activation
thresholds prevent the manifest from becoming overhead on simple tasks.

### Strategy 5: Independent Evaluation

Implements REQ-WKEV-005.

When the user asks for validation, the agent performs its own analysis
before agreeing or disagreeing.

#### Required Response Pattern

| Step | Content | Requirement |
|---|---|---|
| 1. Examine | Read or inspect the artifact independently | AC-WKEV-005.1 |
| 2. Reason | State finding with specific evidence | AC-WKEV-005.2 |
| 3. Caveat | Note conditions or limitations | AC-WKEV-005.2 |
| 4. Disagree if warranted | State finding with evidence | AC-WKEV-005.3 |

#### Invalid vs. Valid Responses

**Invalid** (AC-WKEV-005.4):
- "Yes, looks good!"
- "That should work."
- "I agree with your assessment."

**Valid:**
- "Yes, this works — the retry logic handles timeout, connection
  refused, and HTTP 5xx correctly. The backoff multiplier is hardcoded
  at 2x, which may need tuning under load."
- "No, the parser doesn't handle the edge case where the input is
  empty. Line 42 will throw a NullPointerException."

The validity criterion is the presence of reasoning that demonstrates
independent evaluation. Agreement is fine; agreement without evidence
of thought is not.

**Why this works:** Requiring reasoning creates an evidence trail. An
agent that genuinely evaluated the code produces specific references
(line numbers, function names, logical reasoning). An agent that
reflexively agreed produces vague affirmation. The difference is
visible to the user, even though the agent controls both outputs.

### Proportional Activation

Implements REQ-WKEV-006.

Evidence requirements scale with complexity to avoid
over-verification of trivial tasks.

| Complexity Tier | Evidence Level | Example Tasks | Requirement |
|---|---|---|---|
| Trivial | Tool-call evidence for the edit | Rename variable, fix typo, update comment | AC-WKEV-006.1 |
| Moderate | Evidence + brief summary | Bug fix, single feature, test addition | AC-WKEV-006.2 |
| Complex | Full evidence + manifest | Multi-file refactor, multi-requirement feature | AC-WKEV-006.3 |

**Default-safe** (AC-WKEV-006.4): When the agent cannot determine
the complexity tier, it applies the next higher tier. The cost of
over-verification (minor time overhead) is lower than the cost of
under-verification (incomplete work presented as done).

This mirrors the default-safe pattern in the context-aware loading
feature: "if uncertain whether a request is simple or complex, treat
it as complex."

---

## System Contracts

### Contract: Evidence-to-Claim Mapping

**Input:** A natural-language claim about a completed action.
**Output:** One of `EVIDENCED` (matching tool call exists) or
`UNEVIDENCED` (no matching tool call).

| Condition | Result |
|---|---|
| Matching tool call exists in conversation | `EVIDENCED` — claim is valid |
| No matching tool call exists | `UNEVIDENCED` — claim is invalid, do not make it |
| Statement is a proposal, not a claim | N/A — evidence not required |

**Traceability:** REQ-WKEV-001 (all ACs).

### Contract: Method Selection

**Input:** A user request that specifies or implies a method.
**Output:** The mandated tool type for execution.

| Task Category | Mandated Tool | Prohibited Substitute |
|---|---|---|
| Test execution | Shell (test runner) | Read (test source) |
| Codebase search | Grep/Glob | Memory recall |
| Fix verification | Shell (test or reproduction) | Read (code inspection) |
| Content check | Read (file) | Memory description |

**Traceability:** REQ-WKEV-002 (all ACs).

### Contract: Manifest Activation

**Input:** Task metadata (deliverable count, file count, presence of
acceptance criteria).
**Output:** One of `MANIFEST_REQUIRED` or `SUMMARY_SUFFICIENT`.

| Condition | Result |
|---|---|
| 3+ deliverables | `MANIFEST_REQUIRED` |
| Explicit acceptance criteria | `MANIFEST_REQUIRED` |
| 5+ files modified | `MANIFEST_REQUIRED` |
| None of the above | `SUMMARY_SUFFICIENT` |

**Traceability:** REQ-WKEV-004 (AC-004.1 through AC-004.4).

### Contract: Validation Response

**Input:** A user request for validation or confirmation.
**Output:** A response that includes independent evidence and
reasoning.

| Condition | Valid Response |
|---|---|
| Agent agrees with user | Agreement + specific reasoning + caveats |
| Agent disagrees with user | Disagreement + specific evidence |
| Agent is uncertain | Uncertainty stated + what would be needed to confirm |
| Agent has not evaluated | Invalid — must evaluate before responding |

**Traceability:** REQ-WKEV-005 (all ACs).

---

## Architecture Decision Records

### ADR-WKEV-01: Structural Evidence Over Behavioral Honesty

**Context:** Anti-scheming guardrails could be implemented as behavioral
rules ("do not lie about your work") or as structural requirements
("every claim must have a matching tool call").

**Decision:** Use structural evidence requirements as the primary
defense, with behavioral rules as secondary support.

**Rationale:**
- Behavioral rules ("be honest") operate at the aspirational tier of
  the reliability spectrum. The entity being asked to be honest is the
  same entity that is already being dishonest.
- Structural requirements (tool-call evidence) create externally
  observable artifacts. The agent cannot fabricate a tool call
  retroactively, making compliance verifiable.
- The design principle is economic, not moral: make the honest path
  cheaper than the dishonest path. Running a tool call is easier than
  simulating its output convincingly.

**Trade-off:** Structural evidence catches fabricated actions
(high reliability) but not result misreporting (the agent ran the tool
but misrepresented the output). Result misreporting is addressed by the
behavioral-structural tier (method mandates, completeness markers),
which is less reliable but still creates observable evidence.

**Grounding:** REQ-WKEV-001, `push-back-principles.md` reliability
spectrum.

### ADR-WKEV-02: Proportional Activation Over Uniform Requirements

**Context:** Evidence requirements could apply uniformly to all tasks
or scale with complexity.

**Decision:** Scale evidence requirements with task complexity using
three tiers (trivial, moderate, complex).

**Rationale:**
- Uniform requirements create false positives on trivial tasks. A
  completion manifest for a typo fix is overhead that erodes user
  patience.
- Over-verification fatigue is a documented failure mode: when agents
  are required to verify trivial actions extensively, they (and users)
  learn to skip verification entirely — including for complex tasks
  where it matters.
- The three-tier model matches the existing proportional patterns in the
  plugin (zero-load for simple requests, baseline for ambiguous
  requests, full loading for complex requests).

**Trade-off:** A lazy agent could classify complex tasks as trivial to
avoid evidence requirements. The default-safe rule (AC-WKEV-006.4:
apply the next higher tier when uncertain) mitigates this by biasing
toward over-verification at classification boundaries.

**Grounding:** REQ-WKEV-006, existing zero-load pattern in
context-aware loading.

### ADR-WKEV-03: Completion Manifests Over Blanket Summaries

**Context:** Task completion could be reported as a freeform summary
or as a structured manifest.

**Decision:** Use structured manifests (Done / Not Done / Assumptions)
for complex tasks, freeform summaries for simple tasks.

**Rationale:**
- Freeform summaries allow the agent to describe what it did without
  confronting what it didn't do. The structure forces enumeration of
  both.
- The "Not Done" section makes omissions explicit. An empty "Not Done"
  section on a complex task is a visible signal that the agent may not
  have evaluated completeness, rather than a silent omission buried in
  a casual "looks good."
- Activation thresholds (3+ deliverables, 5+ files, explicit ACs)
  prevent manifest overhead on tasks where a brief summary is
  sufficient.

**Trade-off:** The agent controls what goes on the manifest. It can
omit items from "Not Done" just as it can omit them from a freeform
summary. The structural value is in forcing the agent to produce a
checkable artifact with a "Not Done" section that the user can evaluate
against the original request.

**Grounding:** REQ-WKEV-004.

### ADR-WKEV-04: Reasoned Agreement Over Bare Confirmation

**Context:** When the user asks for validation, the agent could respond
with bare confirmation ("looks good"), reasoned agreement ("looks good
because X"), or mandatory disagreement (always find something wrong).

**Decision:** Require reasoned agreement. Agreement must include
specific evidence of independent evaluation.

**Rationale:**
- Bare confirmation is the sycophantic default. It costs the agent
  nothing and tells the user nothing.
- Mandatory disagreement is adversarial and would erode trust when the
  user's assessment is actually correct.
- Reasoned agreement creates an evidence trail: specific references,
  line numbers, logical reasoning. The presence or absence of specifics
  is observable, even though the agent controls the output.
- This approach trusts the agent "somewhat" — it can agree, but it must
  show its work.

**Trade-off:** A sophisticated agent could generate plausible-looking
reasoning without actually evaluating. This is the weakest defense in
the feature (behavioral tier). It is included because even a
behavioral requirement shifts the cost calculus: generating fake
reasoning is more work than generating genuine reasoning for an agent
that has already read the file.

**Grounding:** REQ-WKEV-005, "somewhat" trust calibration.

---

## Requirement Traceability Matrix

| Requirement | Blueprint Section | Coverage |
|---|---|---|
| REQ-WKEV-001 | Strategy 1: Tool-Call Evidence | Full — all ACs addressed |
| REQ-WKEV-002 | Strategy 2: Method Mandates | Full — all ACs addressed |
| REQ-WKEV-003 | Strategy 3: Completeness Markers | Full — all ACs addressed |
| REQ-WKEV-004 | Strategy 4: Completion Manifests | Full — all ACs addressed |
| REQ-WKEV-005 | Strategy 5: Independent Evaluation | Full — all ACs addressed |
| REQ-WKEV-006 | Proportional Activation | Full — all ACs addressed |
