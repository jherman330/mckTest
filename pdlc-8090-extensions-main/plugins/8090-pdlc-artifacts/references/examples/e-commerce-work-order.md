## WO: Implement Checkout Payment Flow

### Summary
Implement the payment submission and confirmation flow for the Checkout feature. This enables customers to submit payment after cart review and receive immediate confirmation or actionable error feedback, completing the core purchase path.

### In Scope
- Payment form UI with validation feedback
- Payment submission API endpoint with server-side validation
- Loading state and duplicate submission prevention
- Confirmation page rendering with order number and delivery date
- Error handling for failed payments with specific failure reasons
- Navigation-away handling with transaction completion

### Out of Scope
- Cart review UI and quantity editing (covered by WO: Checkout Cart Review)
- Inventory validation logic (covered by WO: Checkout Cart Review)
- Order lifecycle beyond initial creation (owned by Order Management feature)
- Notification delivery infrastructure (owned by @Notification Delivery Component Blueprint)
- Payment provider integration (Stripe adapter — separate infrastructure work order)

### Requirements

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

### Blueprints
- Checkout Feature Blueprint — Checkout flow orchestration, `#CheckoutApiController` and `#CheckoutPage` components
- Identity and Session Management — Authentication middleware for checkout API endpoint
- Order Lifecycle — `#OrderLifecycleService` for `CustomerOrder` creation

### E2E Acceptance Tests

### COV_CHK_002: Payment Submission
**File:** `e2e-validator/tests/checkout/payment/payment-submission.spec.ts`
**Tags:** checkout, payment | **Priority:** P0

**@COV_CHK_002.1 — should validate payment method before charging**
1. Sign in and navigate to checkout with items in cart
2. Enter an invalid card number in the payment form
3. Click "Pay Now"
4. Assert validation error is displayed next to the card field
5. Assert no network request was made to the payment endpoint

**@COV_CHK_002.2 — should display specific validation error without clearing form**
1. Sign in and navigate to checkout with items in cart
2. Enter a valid card number but expired date
3. Click "Pay Now"
4. Assert error message reads "Card expiration date is in the past"
5. Assert card number field still contains the entered value

**@COV_CHK_002.3 — should show loading state and prevent duplicate submission**
1. Sign in and navigate to checkout with items in cart
2. Enter valid payment details
3. Click "Pay Now"
4. Assert loading spinner is visible
5. Assert "Pay Now" button is disabled
6. Assert clicking the disabled button does not trigger a second API call

### COV_CHK_003: Payment Confirmation
**File:** `e2e-validator/tests/checkout/payment/payment-confirmation.spec.ts`
**Tags:** checkout, confirmation | **Priority:** P0

**@COV_CHK_003.1 — should display confirmation with order number and delivery date**
1. Sign in and complete checkout with valid payment
2. Assert confirmation page is displayed
3. Assert order number is visible and matches format ORD-XXXXX
4. Assert estimated delivery date is visible and is a future date

**@COV_CHK_003.2 — should return to payment form with error on failure**
1. Sign in and navigate to checkout with items in cart
2. Submit payment with a card configured to decline
3. Assert user is returned to the payment form
4. Assert error message describes the decline reason (e.g., "Card declined: insufficient funds")
5. Assert payment form fields retain previously entered values

**@COV_CHK_003.3 — should complete transaction when user navigates away**
1. Sign in and navigate to checkout with items in cart
2. Submit valid payment
3. Navigate away from the page during the loading state
4. Navigate back to checkout or order history
5. Assert the order was created and confirmation is displayed
