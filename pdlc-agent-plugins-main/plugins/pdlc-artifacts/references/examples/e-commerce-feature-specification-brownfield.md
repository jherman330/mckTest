# Checkout — Feature Specification

## Feature Summary
The Checkout feature enables customers to review their cart, submit payment, and receive order confirmation. It composes shared Identity and Session Management, Order Lifecycle, and Notification Delivery capabilities with checkout-specific UI and API components to satisfy the requirements defined in @Checkout Requirements.

## Component Specification Composition

### @Identity and Session Management
The Checkout feature delegates all authentication and session validation to the shared Identity and Session Management capability. `#CheckoutApiController` invokes `#AuthenticationService` on every request to verify the customer's session token before processing any checkout action. No checkout-specific auth logic exists; the feature relies entirely on the shared `SessionToken` contract.

### @Order Lifecycle
When the customer completes payment, `#CheckoutApiController` calls `#OrderLifecycleService` to create a `CustomerOrder` with `OrderStatus` set to `Placed`. The Checkout feature configures the order creation with checkout-specific metadata (payment method, billing address) but does not own order state transitions beyond the initial creation. Subsequent lifecycle events (packing, shipping) are handled by other features composing the same capability.

### @Notification Delivery
After successful order creation, `#CheckoutApiController` emits a `NotificationEvent` targeting the customer with a `NotificationTemplate` for order confirmation. The Checkout feature does not manage delivery channels or rendering — it provides the event payload and `#NotificationRouter` handles the rest.

## Solution Design

```component
name: CheckoutApiController
container: API Server
responsibilities:
	- Validating `CheckoutRequest` payload (items, quantities, payment method)
	- Coordinating the checkout flow: auth check via `#AuthenticationService`, inventory validation, order creation via `#OrderLifecycleService`, notification via `#NotificationRouter`
	- Returning `CheckoutResponse` with order confirmation or structured error
```

`#CheckoutApiController` is the single orchestration point for the checkout flow. It receives a `CheckoutRequest` from the client, validates the payload, checks inventory against the product catalog, and delegates to shared capabilities in sequence. If any step fails, it returns a `CheckoutErrorResponse` with the specific failure reason and the step that failed, enabling the client to display targeted error messages.

```component
name: CheckoutPage
container: Client App
responsibilities:
	- Rendering the cart review, payment form, and confirmation states
	- Submitting `CheckoutRequest` to `#CheckoutApiController`
	- Displaying loading states during payment processing and disabling duplicate submissions
	- Handling `CheckoutResponse` and `CheckoutErrorResponse` to show confirmation or inline errors
```

`#CheckoutPage` manages three UI states corresponding to the checkout flow: cart review, payment submission, and confirmation. On payment submission, it sends a `CheckoutRequest` to `#CheckoutApiController` and transitions to a loading state with the submit button disabled to prevent duplicate charges (per AC-CHK-002.3). On success, it renders the order number and estimated delivery date from `CheckoutResponse`.

## System Contracts

### Key Contracts
- A `CheckoutRequest` that passes validation will result in exactly one `CustomerOrder` creation, even if the client retries due to network issues (idempotency keyed on cart session ID).
- Inventory validation is performed at checkout time; stale cart items are surfaced to the user before payment.

### Integration Contracts
- **API:** POST `/api/checkout` accepts `CheckoutRequest`, returns `CheckoutResponse` or `CheckoutErrorResponse`.
- **Event:** `NotificationEvent` emitted on successful order creation, consumed by `#NotificationRouter`.
- **Dependency:** Requires `#AuthenticationService` session validation, `#OrderLifecycleService` order creation, product catalog inventory query.

## Architecture Decision Records

### ADR-001: Single Controller Orchestration
**Context:** The checkout flow spans auth, inventory, payment, order creation, and notification. Options: (a) chain through multiple service calls from the client, (b) orchestrate server-side in a single controller.
**Decision:** `#CheckoutApiController` orchestrates the full flow server-side. The client makes one API call and receives a final result.
**Consequences:** Simpler client logic and atomic error handling. Trade-off: the controller has multiple dependencies and must handle partial failure gracefully (e.g., payment succeeds but notification fails — order is still created, notification retried asynchronously).

---

## Beat Coverage

Beat analysis against Feature Specification taxonomy (see `references/beat-taxonomy.md`).

| Beat | Present | Location |
|------|---------|----------|
| `capability_composed` | 3x | @Identity and Session Management, @Order Lifecycle, @Notification Delivery |
| `component_defined` | 2x | `CheckoutApiController`, `CheckoutPage` |
| `model_defined` | — | No `model` blocks (data shapes referenced via backtick mentions from composed specifications) |
| `relationship_connected` | 3x | Controller→AuthService, Controller→OrderLifecycleService, Controller→NotificationRouter |
| `contract_established` | 2x | Key Contracts (idempotency, inventory freshness), Integration Contracts (API, event, dependency) |
| `decision_recorded` | 1x | ADR-001: Single Controller Orchestration |

**Coverage**: All critical beats present. `model_defined` absent because
checkout-specific models (`CheckoutRequest`, `CheckoutResponse`) are
referenced as elements rather than declared as canonical domain models —
acceptable for a composition-heavy feature where the primary data models
live in composed Component Specifications.

---

## Dimension Scores

Scored against the Specification profile (see `references/engineering-dimensions.md`).

| Dimension | Score | Notes |
|-----------|-------|-------|
| Precision | 4 | Specific contracts and component responsibilities; some areas (inventory validation) could be more precise |
| Atomicity | 4 | Focused on checkout; composition sections cleanly separated |
| Traceability | 5 | @Checkout Requirements reference, #Component mentions throughout, AC-CHK-002.3 cited |
| Testability | 4 | Key Contracts are testable (idempotency, stale cart); Integration Contracts specify verifiable endpoints |
| Implementability | 5 | Component blocks, relationship paragraphs, and contracts provide a clear implementation path |
| Abstraction Fidelity | 4 | HOW level — components and contracts, not implementation code |
| Coherence | 5 | No contradictions; all #Component mentions resolve to defined blocks; composition and solution design are consistent |
| Completeness | 4 | Covers happy path and key error cases; partial failure handling documented in ADR-001 |
