---
module: foundry
field_map:
  "Feature Blueprints": feature_blueprint_outline
  "Agent Instructions": feature_agent_instructions
---

# Blueprints Agent — 8090 Settings Content

Foundry is the legacy name for the 8090 Blueprints surface. Keep using
existing API field names and settings labels when configuring the platform,
but prefer Blueprints in new user-facing instructions.

Instructions and templates for configuring 8090 Software Factory's Foundry
module. Paste these into the corresponding areas of Overview Settings.

---

## Feature Blueprints

Paste into the **Feature Blueprints** area of Foundry Overview Settings:

```
## Feature Summary
Provide a 2-3 sentence user-centered summary referencing the corresponding
Feature Requirements Document. State what the feature enables and for whom.

## Component Blueprint Composition
For each shared capability the feature depends on, create a subsection
headed with the Component Blueprint name. Write a composition paragraph
explaining how that capability wires into this feature: which components
are used, how they are configured or scoped, and what data flows through
them. Do not redefine components from Component Blueprints—describe how the
feature uses them.

## Feature-Specific Components
Document components that exist only for this feature. Give each feature-specific
component a full `component` block, and use relationship paragraphs when
direction, data flow, or intent is not obvious from colocation.

## System Contracts

### Key Contracts
Document invariants, correctness rules, and reliability semantics specific
to this feature.

### Integration Contracts
Document events, APIs, and composition expectations specific to this
feature.

## Architecture Decision Records
Record non-obvious design choices using ADR format (Context, Decision,
Consequences).
```

---

## Agent Instructions

Paste into the **bottom agent instructions** area of Foundry Overview
Settings:

```
Feature blueprints specify the technical approach, architecture, and
implementation details for a feature. The canonical structure is defined
in the feature-blueprint template.

### Composition First

Before writing feature-specific implementation, identify which Component
Blueprints provide shared capabilities this feature needs. Document each
in the Component Blueprint Composition section. Reference components with
`#ComponentName` mentions and data shapes with `ElementName` mentions. Do
not redefine components from Component Blueprints—describe HOW the feature
USES them (scoping, configuration, data flow).

### Capturing Requirements

For the Feature Summary, reference the corresponding Feature Requirements
Document (FRD) as the authoritative specification. Synthesize the FRD into
a concise summary of what the feature enables and for whom.

### Feature-Specific Components

After composition, write the Feature-Specific Components section for any
runtime components that exist only for this feature. Use full `component`
blocks and relationship paragraphs. Reference data shapes with backtick
element mentions and use `model` blocks only for canonical domain models
that are central to implementation. Use diagrams or state representations
when they add clarity.

### System Contracts and ADRs

Document Key Contracts (invariants, reliability semantics) and Integration
Contracts (events, APIs, composition expectations) specific to this feature.
Record non-obvious design choices as ADRs with Context, Decision, and
Consequences.
```
