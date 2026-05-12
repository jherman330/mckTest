# Feature Blueprint Template

Use this template with `pdlc-feature-blueprint`. Keep all sections that
apply to the feature; omit only sections that are explicitly irrelevant.

## Feature Summary

Describe what users can do, key flows, service ownership, assumptions,
and boundaries.

## Component Blueprint Composition

List shared capabilities this feature composes. For each capability,
explain `#ComponentName` usage, configuration, data flow, scoped
responsibilities, and why the feature composes instead of redefining it.

## State Machine

Include a Mermaid state diagram and state definitions when the feature has
meaningful lifecycle state.

## Domain Model

Document entity ownership, attributes, relationships, storage, and
invariants.

## Mechanisms and Workflows

Document mechanisms, workflows, saga steps, compensation steps, ordering,
concurrency, idempotency, expiration, and failure behavior when relevant.

## Feature-Specific Components

Separate frontend and backend components. Each component block must name
container, concrete responsibilities, API/data contracts, and relationship
paragraphs.

## Data Model

Document request/response/state shapes, validation, cache strategy, and
ownership. Reference existing schemas/types instead of duplicating large
definitions.

## System Contracts

Capture business rules, invariants, reliability guarantees, integration
contracts, internal interactions, events published/consumed, and REST API
endpoints.

## Architecture Decision Records

For each non-obvious decision, include Context, Decision, and
Consequences.

## Traceability Matrix

Map each requirement ID and acceptance criterion to blueprint coverage:
components, entities, schemas, endpoints, contracts, workflows, or ADRs.
