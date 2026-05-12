# Checkout

## Overview
The Checkout module handles the purchase flow from cart review through payment confirmation. Customers need a clear path from deciding to buy to completing their purchase, with immediate feedback if something goes wrong. This module integrates with the product catalog for pricing and inventory validation, and with the notification system to confirm successful orders.

## Terminology
- **Cart**: The working collection of items a customer intends to purchase.
- **Order**: A finalized purchase record created when checkout completes.
- **Fulfillment Hold**: A temporary block on order processing pending manual review.
- **Payment Intent**: A server-side object representing an in-progress payment that has not yet been confirmed.

## Requirements

### REQ-CHK-001: Cart Review
**User Story:** As a customer, I want to review my cart contents before purchasing, so that I can confirm the items, quantities, and total are correct.

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-CHK-001.1 | The customer has items in their cart | The customer opens the checkout page | The system shall display all cart items with name, quantity, unit price, and line total |
| AC-CHK-001.2 | The checkout page is open | The customer changes an item quantity | The system shall update the line total and order total within 500ms |
| AC-CHK-001.3 | The checkout page is open | An item in the cart is no longer in stock | The system shall display a warning badge on that item and disable the proceed-to-payment button |

### REQ-CHK-002: Payment Submission
**User Story:** As a customer, I want to submit my payment details securely, so that I can complete my purchase.

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-CHK-002.1 | The customer is on the payment step | The customer submits payment | The system shall validate the payment method before initiating the charge |
| AC-CHK-002.2 | Payment validation has run | Payment validation fails | The system shall display the specific validation error without clearing the form |
| AC-CHK-002.3 | The customer has submitted valid payment | The payment is processing | The system shall display a loading indicator and disable the submit button to prevent duplicate charges |

### REQ-CHK-003: Payment Confirmation
**User Story:** As a customer, I want to receive confirmation after my payment is processed, so that I can know my order was placed successfully.

| AC ID | Given | When | Then |
|-------|-------|------|------|
| AC-CHK-003.1 | A payment submission was made | Payment processing succeeds | The system shall display a confirmation page with the order number and estimated delivery date |
| AC-CHK-003.2 | A payment submission was made | Payment processing fails | The system shall return the user to the payment form with an error message describing the failure reason |
| AC-CHK-003.3 | A payment submission was made | The user navigates away during processing | The system shall complete the transaction and display the confirmation on their next visit |

## Feature Behavior & Rules
Cart validation is performed on page load and after every quantity change.
Stock checks use real-time inventory — not cached values. If inventory
changes between cart review and payment submission, the system re-validates
at payment time and rejects stale carts with a specific error indicating
which items changed.

Payment submission is idempotent: duplicate submissions with the same cart
session ID produce the same order rather than creating duplicates. The
submit button is disabled during processing to prevent accidental
resubmission, but the server-side idempotency guard handles cases where
the client-side control fails (e.g., network retry).

If payment processing fails, the system preserves all form state so the
customer can correct the issue without re-entering information. The error
message describes the specific failure reason (e.g., "Card declined:
insufficient funds") rather than a generic error.
