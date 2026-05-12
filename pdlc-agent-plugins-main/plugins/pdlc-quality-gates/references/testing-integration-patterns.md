# Integration Testing Patterns

Use with `pdlc-testing` integration scope.

- Prefer real infrastructure boundaries in controlled scope.
- Use Testcontainers or equivalent ephemeral dependencies when available.
- Mock only external systems that cannot run locally; prefer contract
  stubs or recorded fixtures over hand-written behavior.
- Isolate data per test and clean up deterministically.
- Assert behavior at public boundaries, not internal implementation.
- Keep integration suites selective enough for CI gating.

## Infrastructure

Use Testcontainers or language equivalents for PostgreSQL/MySQL, Redis,
Kafka/RabbitMQ, and local cloud emulators when those dependencies are part
of the boundary under test.

Rules:

- Pin image versions; no floating `latest`.
- Wait for readiness explicitly.
- Expose only required ports.
- Tear down cleanly.

## External HTTP Boundaries

Use controlled simulators:

- WireMock for backend/service-level provider stubs.
- MSW for frontend/client-side network interception.

Stub only external systems outside the current service boundary. Keep
stubs contract-shaped and assert method, path, headers, body, and response
mapping.

## Data State

Every test owns its starting state:

- Explicit seeding only.
- No hidden dependence on existing rows.
- Reset through transaction rollback, truncation, schema reset, or
  container reset.
- Deterministic IDs, timestamps, and random values where asserted.

## Boundary Assertions

Assert both behavioral outcome and boundary correctness: persisted record,
message shape, HTTP call shape, cache effect, or query effect.

## Scenario Matrix

Cover happy path, validation/error path, missing dependency, timeout/retry,
serialization/deserialization edge cases, and idempotency where applicable.

Reject shared mutable data, sleep-based timing, over-mocked internals, and
implicit global fixtures.
