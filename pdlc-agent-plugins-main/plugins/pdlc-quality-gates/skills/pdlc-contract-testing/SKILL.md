---
name: pdlc-contract-testing
description: Use consumer-driven contract testing with Pact to verify API/event compatibility between independently deployed services without requiring a full end-to-end environment.
---

# Contract Testing Skill

Prevent integration breakages by validating that consumers and providers agree on shared contracts.

## Outcomes

- Consumer expectations are codified as executable contracts.
- Provider compatibility is verified continuously.
- Deployment is gated by compatibility checks (`can-i-deploy`).

## Use This Skill When

- Services are independently deployed.
- Teams own separate consumer/provider codebases.
- You need confidence in backward-compatible API or event evolution.

## Tooling Baseline

Use Pact tooling available in your stack.

<!-- CUSTOMIZE: Insert stack-specific Pact package and CLI commands. -->
- Pact JS / Pact JVM / Pact Python / Pact .NET / Pact Go
- Pact Broker or PactFlow for contract publishing and verification status

## Full Pact Workflow (Mandatory)

### 1) Consumer Interaction Definition

For each consumer use case:

- Define provider state preconditions.
- Define request/event shape.
- Define expected response/message shape and semantics.
- Generate pact file from passing consumer contract tests.

Rules:
- Focus on behaviors consumer truly relies on.
- Do not encode provider internals.
- Keep interactions small and purpose-specific.

### 2) Publish Contracts

Publish generated pact files to Pact Broker with:

- Consumer version (git SHA/build number)
- Target provider name
- Branch/tag metadata

### 3) Provider Verification

Provider pipeline MUST:

- Fetch relevant pacts from Broker.
- Stand up provider in verification mode.
- Configure provider states deterministically.
- Verify each interaction and publish results.

### 4) `can-i-deploy` Gate

Before release, run `can-i-deploy` for the deploy candidate versions.

Deploy only when broker reports compatible matrix status.

## Matcher Reference (Use Matchers, Not Literals, When Appropriate)

Prefer semantic matchers to avoid brittle contracts.

Common matcher categories:

- **Type matcher**: value is string/number/object/etc.
- **Regex matcher**: value matches allowed format
- **Date/time matcher**: ISO date/time format
- **Array min/max/each-like**: collection structure constraints
- **Enum/one-of matcher**: constrained value set

Guidance:
- Use exact literal assertions only for behaviorally significant constants.
- Use permissive matchers for volatile fields (IDs, timestamps) while constraining format.

## Async/Event Contract Patterns

For message-driven systems, model contracts as message expectations:

- **Consumer side**: define expected event schema + required fields + semantic rules.
- **Provider side**: verify emitted/consumed messages against pact message contracts.

Patterns:
- Topic/queue key + headers as contract surface
- Message versioning with backward compatibility rules
- Optional fields must remain optional unless major version change

For async flows, also validate:
- Ordering assumptions (if any)
- Idempotency keys
- Retry-safe semantics

## Contract Evolution Rules

- Additive changes preferred (new optional fields).
- Breaking changes require coordinated version strategy.
- Deprecations require migration period and consumer tracking.

## Anti-Patterns

- Using full end-to-end tests as substitute for contracts
- Verifying only happy-path interactions
- Contract tests that call real external systems
- Publishing pacts without version metadata
- Skipping provider state setup

## Output Format

Report:

1. Consumer interactions added/updated
2. Pact publish status
3. Provider verification status
4. `can-i-deploy` result
5. Breaking-change risks and migration notes
