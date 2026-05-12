# Notification Delivery — Component Specification

## Capability Summary
Notification Delivery manages the end-to-end dispatch of user-facing messages across email, SMS, and in-app channels. It selects delivery channels based on `NotificationPreference`, renders payloads from `NotificationTemplate`, and guarantees at-least-once delivery with idempotency guards. Key elements flowing through the system include `NotificationEvent`, `NotificationPreference`, and `NotificationTemplate`.

## Core Components

### Orchestration

```component
name: NotificationRouter
container: API Server
responsibilities:
	- Receiving `NotificationEvent` from upstream feature components
	- Resolving the target user's `NotificationPreference` to determine active channels
	- Fanning out one dispatch job per active channel to `#NotificationDeliveryService`
```

`#NotificationRouter` acts as the single entry point for all notification requests. When a feature component (e.g., `#OrderLifecycleService`) emits a `NotificationEvent`, the router reads the target user's `NotificationPreference` from the database, determines which channels are enabled, and enqueues a dispatch job per channel to `#NotificationDeliveryService`. This separation ensures feature code never needs to know which channels exist.

```component
name: NotificationDeliveryService
container: Task Server
responsibilities:
	- Selecting delivery channels based on `NotificationPreference` and message type
	- Rendering channel-specific payloads from `NotificationTemplate`
	- Dispatching messages through provider adapters with retry and idempotency guards
```

### Persistence

```component
name: NotificationLogStore
container: API Server
responsibilities:
	- Recording delivery attempts and outcomes for audit and debugging
	- Providing delivery status queries for `#NotificationStatusClient`
```

`#NotificationDeliveryService` writes a delivery record to `#NotificationLogStore` after each dispatch attempt, regardless of success or failure. This creates an append-only audit trail that supports both operational debugging and compliance reporting. `#NotificationLogStore` exposes query methods consumed by `#NotificationStatusClient` on the frontend.

### Presentation

```component
name: NotificationStatusClient
container: Client App
responsibilities:
	- Displaying delivery history and status to end users
	- Polling `#NotificationLogStore` for updated delivery states
```

## System Contracts

### Key Contracts
- At-least-once delivery: every `NotificationEvent` accepted by `#NotificationRouter` will result in at least one delivery attempt per active channel.
- Idempotency: duplicate `NotificationEvent` with the same event ID will not produce duplicate deliveries.
- Delivery records are immutable once written; corrections are appended as new records.

### Integration Contracts
- **Inbound event:** `NotificationEvent` — published by any feature component, consumed by `#NotificationRouter`.
- **Outbound:** Provider-specific API calls (email via SendGrid, SMS via Twilio). Adapter interface abstracts provider details.
- **Query API:** `#NotificationLogStore` exposes read endpoints for delivery status, consumed by `#NotificationStatusClient`.

## Architecture Decision Records

### ADR-001: Fan-Out at Router, Not at Feature
**Context:** Features like Checkout and Order Tracking both need to send notifications. Embedding channel selection logic in each feature would duplicate code and couple features to delivery infrastructure.
**Decision:** All features emit a generic `NotificationEvent` to `#NotificationRouter`, which handles channel fan-out centrally. Features never interact with delivery providers directly.
**Consequences:** Adding a new channel (e.g., push notifications) requires changes only in the Notification Delivery capability, not in every feature. Trade-off: the router becomes a single coordination point that must be highly available.
