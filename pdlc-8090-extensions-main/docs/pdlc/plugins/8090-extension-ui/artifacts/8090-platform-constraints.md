# 8090 Platform Constraints

Quick-reference for implementing agents. These constraints are binding for all
implementations on the 8090 platform.

**Sources**:
- `docs/pdlc-8090/AWS Python - Planner Constraints and Standards.md`
- `docs/pdlc-8090/Observability Telemetry and Audit.md`
- `docs/pdlc-8090/Blueprints/Event Workflow.md`

---

## Cloud & Platform

- **AWS-only**. No multi-cloud deployments, cloud-portable abstraction layers,
  or cross-cloud data synchronization.
- Platform alignment and operational clarity take precedence over portability.

## Allowed Compute Models

| Model | Use Case |
|-------|----------|
| AWS Lambda | Serverless, event-driven processing |
| AWS Step Functions (Standard) | Multi-step workflows with human-in-the-loop approval gates |
| AWS Step Functions (Express) | High-throughput, short-duration workflows (< 5 minutes) |
| ECS on Fargate | Long-running services and background workers |

**Prohibited**:
- Custom workflow orchestration logic in application code (use Step Functions)
- Synchronous chaining of Lambda functions for multi-step workflows (use Step Functions)

## Orchestration

- Step Functions is the **source of truth** for workflow state.
- Task Token pattern (`.waitForTaskToken`) for human approval gates.
- Approval gates may publish to SQS/SNS for UI consumption, but orchestration
  remains in Step Functions.
- Worker pools scale by workload class (ingestion, enrichment, approval),
  not per individual order.

## Processing Topology (Phase-Oriented)

The system MUST be decomposed into explicit processing phases:

1. Raw ingestion
2. Parsing and extraction
3. Data enrichment
4. Validation and approval gating
5. Export and downstream handoff

For each phase:
- A dedicated worker pool MUST exist.
- Scaling MUST be independent.
- Outputs MUST be persisted before handoff to the next phase.
- **No in-memory transitions between phases.**

## Integration Patterns

| Mechanism | Purpose |
|-----------|---------|
| Step Functions | Orchestration and state management (primary) |
| SQS / SNS | Event transport and decoupling |
| REST APIs | Synchronous calls |
| S3 / DynamoDB | Storage-mediated handoff between phases |

## Observability (Canonical Fields)

### Correlation & Causation IDs

- **Correlation ID**: Assigned at workflow entry, constant throughout lifecycle.
  Answers: "Which overall workflow does this action belong to?"
- **Causation ID**: References the specific prior event that caused the current
  event. Changes at every hop, forming a causal chain.

### Canonical Field Names (no alternatives permitted)

| Context | Fields |
|---------|--------|
| HTTP headers | `X-Correlation-Id`, `X-Causation-Id` |
| Event/queue fields | `correlation_id`, `causation_id`, `event_id`, `schema_version` |
| Log fields | `correlation_id`, `causation_id` |
| Trace attributes | `correlation_id`, `causation_id` |
| Distributed traces | W3C `traceparent` header + `correlation_id` as trace attribute |

### Required Log Fields

Every log entry must include:

| Category | Fields |
|----------|--------|
| Temporal & Service | `timestamp` (ISO 8601 UTC), `service`, `env`, `version` |
| Tracing & Attribution | `correlation_id`, `causation_id`, `event_id`, `actor_type`, `actor_id` |
| Action & Resource | `action`, `resource_type`, `resource_id` |
| Outcome & Error | `outcome` (success/failure/partial), `error_code`, `error_message` |
| Performance & Retry | `latency_ms`, `attempt`, `retry_count` |

- Format: **structured JSON** (key-value pairs).
- Log levels: `DEBUG`, `INFO`, `WARN`, `ERROR`, `CRITICAL`.

## Event Workflow Invariants

These invariants are non-negotiable for all event-driven workflows:

1. **Receipt separated from understanding**: Raw input is persisted without
   modification. No assumptions about correctness at intake.
2. **Interpretation is additive**: Extracted data is mapped to canonical schema
   without altering the original. Failure to extract is not a business failure.
3. **Progression requires explicit validation**: Orders that fail schema
   sufficiency checks do not advance. Validation outcomes are events, not
   state mutations.
4. **Reconciliation before side effects**: Intent is reconciled against the
   system of record before any external effects. No irreversible side effects
   during reconciliation.
5. **External side effects are terminal**: Export (first irreversible action)
   occurs only after all validations succeed. Exactly-once semantics enforced.
6. **Humans act through events**: Human intervention emits new events
   referencing prior attempts. Humans do not mutate state directly.
7. **Corrections are forward-only**: No historical revision or branching of
   previously successful steps. Corrections reference the most recent failed
   step and provide modified inputs.

## Keyword Triggers

This reference should be injected into pull context when blueprint or work order
content mentions any of these keywords (case-insensitive):

- **Infrastructure**: lambda, step function, ecs, fargate, sqs, sns, s3, dynamodb
- **Patterns**: workflow, orchestration, queue, event-driven, pipeline, worker pool
- **Observability**: logging, telemetry, tracing, audit, correlation
- **Processing**: intake, extraction, enrichment, validation gate, export, dlq, dead letter

## Extended References

When keyword triggers match, the condensed reference above is always injected.
For deeper context on specific topics, the skill may additionally inject
sections from the full source documents:

| Keyword Group | Extended Reference File | Sections to Inject |
|--------------|------------------------|-------------------|
| `metrics`, `alerting`, `dashboard`, `slo`, `sli`, `tracing spans` | `docs/pdlc-8090/Observability Telemetry and Audit.md` | Sections 3 (Metrics), 4 (Tracing), 5 (Alerting), 7 (Dashboards) |
| `canonical event workflow`, `canonicalization`, `idempotency`, `replay`, `correction event` | `docs/pdlc-8090/Blueprints/Event Workflow.md` | Full document |
| `fastapi`, `flask`, `framework selection`, `react`, `frontend`, `monorepo` | `docs/pdlc-8090/AWS Python - Planner Constraints and Standards.md` | Sections 2.1-2.6 (Language, Runtime & Framework Standards) |
