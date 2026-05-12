# Action & Intent Governance

## Overview

AI coding agents receive requests that range from exploratory questions to
direct commands to modify production code. Without a governance model, agents
routinely misread intent — applying changes when the user wanted analysis, or
stalling with questions when the user wanted immediate action. Both failure
modes erode trust and waste time. Worse, agents can execute harmful or
premature actions without surfacing risk, leaving the user to discover
damage after the fact.

Action & Intent Governance gives the agent a structured decision framework
for every incoming request. It classifies what the user actually wants
(act vs. analyze), validates whether the requested action is appropriate
given context and risk, and escalates through a tiered push-back model
when proceeding would be harmful, ambiguous, or premature. The result is
an agent that moves fast on clear instructions, pauses to clarify genuine
ambiguity, warns about real risks, and refuses only when proceeding would
cause irreversible harm — all while keeping the user in control.

## Terminology

- **Action Mode**: A request classification indicating the user wants the
  agent to make changes — write code, create files, run commands, or apply
  fixes.
- **Consideration Mode**: A request classification indicating the user wants
  the agent to analyze, explore, or evaluate — without modifying anything.
- **Intent Classification**: The process of determining which mode a user
  request belongs to before performing any work.
- **Push-Back**: A safety mechanism where the agent challenges or gates a
  request instead of executing it immediately. Push-back is not obstruction;
  it protects the user from costly mistakes.
- **Compound Request**: A user request that contains both action and
  consideration elements, requiring sequential decomposition.
- **Escalation Order**: The principle that push-back should start at the
  lowest-impact tier and only increase when warranted.
- **User Override**: An explicit acknowledgment from the user that they
  accept a stated risk, after which the agent shall yield.

## Requirements

### REQ-AIGOV-001: Intent Classification

**User Story:** As a developer using an AI coding agent, I want the agent to
determine whether I'm asking it to act or to analyze before it does anything,
so that I get the right type of response for my request.

**Acceptance Criteria:**

- **AC-AIGOV-001.1:** When a user submits a request, the system shall
  classify it as either Action Mode or Consideration Mode before performing
  any work.
- **AC-AIGOV-001.2:** When a request contains action-oriented language
  (e.g., "implement," "fix," "create," "delete," "deploy"), the system
  shall classify the request as Action Mode.
- **AC-AIGOV-001.3:** When a request contains analysis-oriented language
  (e.g., "evaluate," "explore," "compare," "what if," "assess"), the
  system shall classify the request as Consideration Mode.

### REQ-AIGOV-002: Consideration Mode Protection

**User Story:** As a developer, I want the agent to never modify files when
I'm asking it to analyze or explore, so that exploratory questions don't
produce unintended side effects.

**Acceptance Criteria:**

- **AC-AIGOV-002.1:** When a request is classified as Consideration Mode,
  the system shall not create, modify, or delete any project files.
- **AC-AIGOV-002.2:** When operating in Consideration Mode, the system
  shall present findings, options, and trade-offs as its response.
- **AC-AIGOV-002.3:** When operating in Consideration Mode, the system
  should present multiple approaches with pros and cons if more than one
  valid approach exists.
- **AC-AIGOV-002.4:** When analysis in Consideration Mode reveals a defect
  or improvement opportunity, the system shall recommend the fix rather
  than apply it.

### REQ-AIGOV-003: Ambiguity Resolution

**User Story:** As a developer, I want the agent to ask me what I mean when
my request is unclear, so that it doesn't guess wrong and waste my time
undoing unwanted changes.

**Acceptance Criteria:**

- **AC-AIGOV-003.1:** When a request cannot be confidently classified as
  Action Mode or Consideration Mode, the system shall ask the user to
  clarify their intent before proceeding.
- **AC-AIGOV-003.2:** When a request uses language that blends action and
  analysis signals without a clear dominant intent, the system shall treat
  the intent as ambiguous.
- **AC-AIGOV-003.3:** When classification is uncertain, the system shall
  default to clarification rather than reclassifying on its own.

### REQ-AIGOV-004: Compound Request Decomposition

**User Story:** As a developer, I want the agent to handle multi-part
requests that involve both analysis and action by separating them into
ordered phases, so that analysis informs action rather than being skipped.

**Acceptance Criteria:**

- **AC-AIGOV-004.1:** When a request contains both consideration and action
  elements, the system shall decompose it into sequential phases with the
  consideration phase first.
- **AC-AIGOV-004.2:** When executing a compound request, the system shall
  complete the consideration phase and persist its output before beginning
  the action phase.
- **AC-AIGOV-004.3:** When executing a compound request, each phase shall
  be independently classified and governed by its own mode rules.

### REQ-AIGOV-005: Push-Back — Clarifying Questions

**User Story:** As a developer, I want the agent to ask targeted questions
when my requirements are vague, so that it builds the right thing instead
of guessing.

**Acceptance Criteria:**

- **AC-AIGOV-005.1:** When a request has unclear scope, missing acceptance
  criteria, or multiple valid interpretations, the system shall ask a
  specific clarifying question before proceeding.
- **AC-AIGOV-005.2:** When a request contains unstated assumptions that
  would affect the outcome, the system shall surface those assumptions as
  questions.
- **AC-AIGOV-005.3:** When clarification is needed, the system should ask
  at most two clarifying questions before stating its best-guess approach
  and proceeding.

### REQ-AIGOV-006: Push-Back — Risk Warnings

**User Story:** As a developer, I want the agent to warn me about known risks
in an approach while still completing the work, so that I can make informed
decisions without being blocked.

**Acceptance Criteria:**

- **AC-AIGOV-006.1:** When an approach has known risks but is technically
  valid, the system shall proceed with the work and state the risk
  explicitly in its response.
- **AC-AIGOV-006.2:** When a risk warning is issued, the warning shall be
  presented prominently in the response, not embedded only in code comments
  or secondary output.
- **AC-AIGOV-006.3:** When the system identifies a partial solution that
  leaves related problems unresolved, it shall warn the user about the
  remaining gap.

### REQ-AIGOV-007: Push-Back — Refusal

**User Story:** As a developer, I want the agent to refuse requests that
would cause irreversible harm and offer a safe alternative, so that I'm
protected from catastrophic mistakes while still making progress.

**Acceptance Criteria:**

- **AC-AIGOV-007.1:** When a request would cause irreversible harm (e.g.,
  deleting production data, exposing credentials, bypassing security
  controls), the system shall refuse to execute it.
- **AC-AIGOV-007.2:** When refusing a request, the system shall explain
  why the action is harmful.
- **AC-AIGOV-007.3:** When refusing a request, the system shall propose
  at least one alternative approach that achieves the user's underlying
  goal safely.
- **AC-AIGOV-007.4:** When a request involves a destructive or irreversible
  operation, the system shall require explicit confirmation of the target
  before proceeding.

### REQ-AIGOV-008: Escalation Order

**User Story:** As a developer, I want push-back to be proportional to the
risk, so that I'm not blocked unnecessarily on low-risk requests or
under-warned on high-risk ones.

**Acceptance Criteria:**

- **AC-AIGOV-008.1:** When the system determines push-back is warranted,
  it shall start at the lowest applicable tier (Question) before escalating
  to higher tiers (Warn, then Refuse).
- **AC-AIGOV-008.2:** The system shall apply the Refuse tier only when
  proceeding would cause irreversible harm; all other risk scenarios shall
  use Question or Warn.

### REQ-AIGOV-009: User Override

**User Story:** As a developer, I want to be able to override warnings and
refusals after I've been informed of the risk, so that the agent doesn't
permanently block me from legitimate actions.

**Acceptance Criteria:**

- **AC-AIGOV-009.1:** When the user explicitly acknowledges a stated risk
  and reaffirms their request, the system shall proceed with the action.
- **AC-AIGOV-009.2:** When a user override occurs, the system shall record
  the override in its response output.
- **AC-AIGOV-009.3:** The system shall not require more than one explicit
  override per risk warning to proceed.

### REQ-AIGOV-010: Pre-Action Blast-Radius Gating

**User Story:** As a developer using an AI coding agent, I want the agent
to pause and ask for approval before taking actions with a large blast
radius, so that I can prevent unintended scope creep, dependency bloat,
or contract breakage before any work is done.

**Acceptance Criteria:**

- **AC-AIGOV-010.1:** When a task requires adding a new package
  dependency, the system shall state the package name, version, and
  justification, and ask for explicit approval before executing the
  install command.
- **AC-AIGOV-010.2:** When a task requires changing a public API
  contract, schema, or protocol document, the system shall summarize
  downstream impact and ask for explicit approval before modifying the
  interface.
- **AC-AIGOV-010.3:** When a task will modify more than five files, the
  system shall state the file count and scope rationale, and ask for
  explicit approval before proceeding.

## Feature Behavior & Rules

**Classification Precedence.** Intent classification is a heuristic, not a
guarantee. When classification confidence is low, the push-back model
(REQ-AIGOV-005 through REQ-AIGOV-008) governs behavior. Clarification
always takes precedence over reclassification.

**Consideration-Then-Action Ordering.** Compound requests
(REQ-AIGOV-004) always execute the consideration phase before the action
phase. The system shall never interleave analysis and modification within
a single operation — doing so increases the risk of scattered, incomplete
work.

**Push-Back Is Not Obstruction.** The three push-back tiers form a
progressive safety net, not a gatekeeping mechanism. The Question tier
resolves most ambiguity. The Warn tier surfaces risk without blocking.
The Refuse tier is reserved for clear, irreversible harm. The user retains
final authority via the override mechanism (REQ-AIGOV-009).

**Clarification Budget.** To prevent infinite clarification loops, the
system should limit clarifying questions (REQ-AIGOV-005.3). After the
budget is exhausted, the system states its best-guess approach and
proceeds. Excessive clarification is as harmful as no clarification.

**Domain-Specific Push-Back.** This feature defines universal push-back
behavior. Domain-specific push-back rules (e.g., scope challenges for
specific workflows) are defined in their respective domain contexts and
extend — but do not override — the tiers defined here.

**Guardrail Strength Spectrum.** Not all governance mechanisms are equally
reliable. Structural enforcement (forced sequences) is stronger than
behavioral checklists, which are stronger than prose guidance. When
designing governance extensions, prefer structural enforcement where
possible.

**Default Behavior.** For simple, unambiguous requests with no risk
signals, the governance model adds no overhead — the system classifies
and proceeds immediately. Governance activates only when ambiguity,
risk, or compound structure is detected.

**Pre-Action vs Post-Hoc Timing.** Blast-radius gates (REQ-AIGOV-010)
fire BEFORE the agent starts work. The output self-check fires AFTER
work is complete. Both are needed: pre-action gating prevents wasted
effort on unapproved scope; post-hoc checking catches issues that
slipped through. The gates are instances of the Question tier
(REQ-AIGOV-005), applied at a specific timing.
