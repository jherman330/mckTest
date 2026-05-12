# Agent Methodology & Governance

## Overview

Agent Methodology & Governance provides the behavioral frameworks, output
quality controls, and document conventions that shape how AI agents interact
with users and produce artifacts during product development. While other
feature areas govern what agents build (code, tests, architecture), this
area governs how agents think, communicate, and self-regulate — ensuring
that agent behavior is predictable, agent output meets professional
standards, and agent-user interactions follow structured methodologies.

Within the **8090-pdlc-artifacts** plugin, this feature area covers
document formatting, terminology, and reusable templates for PDLC artifacts.
Related behavioral governance (intent-before-action, output self-checks, and
Focus Model interaction methodology) is specified under sibling plugins; see
[Related documentation](#related-documentation) below.

Together with those related specs, the ecosystem aims for agents that move
fast on clear instructions, pause to clarify ambiguity, produce consistently
formatted output, and maintain coherence across long multi-turn sessions.

## Terminology

- **Intent Classification**: The process of determining whether a user
  request is an action (make changes) or a consideration (analyze without
  modifying) before performing any work.
- **Push-Back**: A safety mechanism where the agent challenges or gates a
  request instead of executing immediately, protecting the user from costly
  mistakes.
- **Focus Model**: A structured interaction methodology that reframes agent
  interaction as progressive coherence transformation using composable
  primitives and assembly recipes.
- **Coherence**: The degree to which agent output stays aligned with stated
  requirements and prior decisions across turns and sessions.
- **Checkpoint Document**: A written artifact capturing the current state
  of understanding, persisted to disk so it survives context loss.
- **Think-Do Separation**: The discipline of completing analysis (producing
  a document) before implementation (producing code), ensuring the agent
  fully understands a problem before solving it.

## Feature Composition

This feature area comprises two child features scoped to artifact authoring
in this plugin:

| Feature | Description |
|---------|-------------|
| [Document Methodology Conventions](agent-methodology-governance/document-methodology-conventions.md) | Terminology consistency, section ordering, cross-reference format, and writing style conventions for all agent-produced documents |
| [Document Templates & Examples](agent-methodology-governance/document-templates-examples.md) | Reusable templates for requirements, blueprints, work orders, and other standard PDLC artifacts |

## Requirements

---

### REQ-AMGV-001: Intent-Before-Action Discipline

**User Story:** As a developer, I want the agent to classify my intent
before taking action, so that it analyzes when I want analysis and acts
when I want action, rather than defaulting to one mode regardless of
context.

**Acceptance Criteria:**

- **AC-AMGV-001.1:** When the agent receives a request, it shall classify
  it as Action (modify something) or Consideration (analyze without
  modifying) before performing any work.
- **AC-AMGV-001.2:** When a request is classified as Consideration, the
  agent shall produce analysis output and shall not modify files, run
  commands with side effects, or create artifacts.
- **AC-AMGV-001.3:** When a request contains both action and consideration
  elements (compound request), the agent shall decompose it into sequential
  steps, completing the consideration before the action.
- **AC-AMGV-001.4:** When an action request carries risk (irreversible
  changes, broad blast radius, ambiguous scope), the agent shall apply
  the tiered push-back model before proceeding.

---

### REQ-AMGV-002: Coherence Across Sessions

**User Story:** As a developer working across multiple agent sessions, I
want the agent to recover context cleanly from persisted artifacts, so
that I do not lose progress or re-explain decisions when a session ends
or context is truncated.

**Acceptance Criteria:**

- **AC-AMGV-002.1:** When the agent produces analysis during a Think step,
  it shall persist the analysis as a checkpoint document that can be loaded
  into a fresh session.
- **AC-AMGV-002.2:** When a new session begins with a checkpoint document,
  the agent shall recover the state of understanding from the document
  rather than re-deriving it from scratch.
- **AC-AMGV-002.3:** When the Focus Model methodology is applied, the
  agent shall select the assembly recipe whose depth of process matches
  the complexity of the task (right-sizing), applying full coherence
  pipelines only when warranted.
