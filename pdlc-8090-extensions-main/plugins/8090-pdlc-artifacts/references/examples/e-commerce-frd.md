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

**Acceptance Criteria:**
- **AC-CHK-001.1:** When the customer opens the checkout page, the system shall display all cart items with name, quantity, unit price, and line total.
- **AC-CHK-001.2:** When the customer changes an item quantity, the system shall update the line total and order total within 500ms.
- **AC-CHK-001.3:** When an item in the cart is no longer in stock, the system shall display a warning badge on that item and disable the proceed-to-payment button.

### REQ-CHK-002: Payment Submission
**User Story:** As a customer, I want to submit my payment details securely, so that I can complete my purchase.

**Acceptance Criteria:**
- **AC-CHK-002.1:** When the customer submits payment, the system shall validate the payment method before initiating the charge.
- **AC-CHK-002.2:** When payment validation fails, the system shall display the specific validation error without clearing the form.
- **AC-CHK-002.3:** When the payment is processing, the system shall display a loading indicator and disable the submit button to prevent duplicate charges.

### REQ-CHK-003: Payment Confirmation
**User Story:** As a customer, I want to receive confirmation after my payment is processed, so that I can know my order was placed successfully.

**Acceptance Criteria:**
- **AC-CHK-003.1:** When payment processing succeeds, the system shall display a confirmation page with the order number and estimated delivery date.
- **AC-CHK-003.2:** When payment processing fails, the system shall return the user to the payment form with an error message describing the failure reason.
- **AC-CHK-003.3:** When the user navigates away during processing, the system shall complete the transaction and display the confirmation on their next visit.
