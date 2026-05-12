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

## Solution Design
Describe the feature-specific technical approach for anything not covered
by composed capabilities.

### Data Model
Define entity data models and relationships. Reference models defined in
other blueprints rather than duplicating them.

### API Implementation
Name and summarize the required API endpoints and request/response models.

### UI Implementation
Name and summarize the key UI components, their behaviors, and state
management.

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
