# Beat Taxonomy

Beats are tagged structural elements within PDLC artifacts, analogous to
story beats in fiction or rhetorical beats in a presentation. Each artifact
type has a defined set of beats. Missing beats signal structural
deficiencies — just as a missing narrative beat signals a plot hole.

---

## Requirement Beats

Each requirement document is a sequence of beats that establish a feature's
behavioral contract.

| Beat | What It Tags | Example |
|------|-------------|---------|
| `problem_stated` | The user story — who needs what and why | "As a customer, I want to review my cart..." |
| `behavior_specified` | An acceptance criterion — observable system behavior | "When the customer changes quantity, the system shall update within 500ms" |
| `boundary_set` | A constraint that limits the solution space | "Stock checks use real-time inventory, not cached values" |
| `edge_case_addressed` | An unusual condition with specified handling | "When an item is no longer in stock, display a warning badge" |
| `interaction_defined` | Cross-requirement behavior in Feature Behavior & Rules | "Cart validation is performed on page load and after every quantity change" |

### Where Beats Appear in an FRD

| FRD Section | Expected Beats |
|-------------|---------------|
| Overview | `problem_stated` (feature-level problem context) |
| Requirements → User Story | `problem_stated` (per-requirement) |
| Requirements → Acceptance Criteria | `behavior_specified`, `edge_case_addressed` |
| Requirements → Acceptance Criteria | `boundary_set` (constraint-type ACs) |
| Feature Behavior & Rules | `interaction_defined`, `boundary_set`, `edge_case_addressed` |

---

## Specification Beats

Each specification is a sequence of beats that establish a feature's
technical design.

| Beat | What It Tags | Example |
|------|-------------|---------|
| `capability_composed` | A shared Component Specification is wired in | "Checkout composes @Identity and Session Management for auth" |
| `component_defined` | A new component block is declared | `component: CheckoutApiController` |
| `model_defined` | A data shape is established | `model: CustomerOrder` |
| `relationship_connected` | Two components' interaction is explained | "#CheckoutApiController calls #OrderLifecycleService to create a CustomerOrder" |
| `contract_established` | A system or integration contract is documented | "Key Contract: inventory checks are real-time, never cached" |
| `decision_recorded` | An ADR captures a non-obvious choice | "ADR-001: Payment validation happens server-side only" |

### Where Beats Appear in a Feature Specification

| Specification Section | Expected Beats |
|-------------------|---------------|
| Feature Summary | (none — narrative context, not a beat) |
| Component Specification Composition | `capability_composed` (one per composed specification) |
| Solution Design | `component_defined`, `model_defined`, `relationship_connected` |
| System Contracts | `contract_established` |
| Architecture Decision Records | `decision_recorded` |

### Where Beats Appear in a Component Specification

| Specification Section | Expected Beats |
|-------------------|---------------|
| Capability Summary | (none — narrative context) |
| Core Components | `component_defined`, `relationship_connected` |
| System Contracts | `contract_established` |
| Architecture Decision Records | `decision_recorded` |

---

## Work Item Beats

Each work item is a sequence of beats that establish an atomic
implementation unit.

| Beat | What It Tags | Example |
|------|-------------|---------|
| `scope_bounded` | In-scope and out-of-scope declarations | "In Scope: Cart review UI. Out of Scope: Payment form" |
| `requirement_linked` | REQ/AC IDs attached to the work item | "REQ-CHK-001: Cart Review" with verbatim ACs |
| `specification_referenced` | Source specification identified | "Checkout Feature Specification — #CheckoutPage, cart review UX" |
| `dependency_declared` | Requires/Blocks relationships stated | "Requires: None. Blocks: Implement payment submission flow" |
| `test_specified` | Acceptance test with COV_ ID | "COV_CHK_001: should display cart items with totals on checkout open" |
| `technical_guidance_given` | Implementation hints from the specification | "Use #InventoryService for stock checks — real-time, not cached" |

### Where Beats Appear in a Work Item

| Work Item Section | Expected Beats |
|-------------------|---------------|
| Summary | (none — narrative context) |
| In Scope / Out of Scope | `scope_bounded` |
| Requirements | `requirement_linked` |
| Specifications | `specification_referenced` |
| Dependencies | `dependency_declared` |
| E2E Acceptance Tests | `test_specified` |
| Technical Notes | `technical_guidance_given` |

---

## Beat Completeness as a Quality Signal

Missing beats signal structural deficiencies. Use this table during
quality reviews to identify gaps.

| Missing Beat | Signal | Severity |
|-------------|--------|----------|
| Requirement without `behavior_specified` | Vague requirement — no testable AC | **Critical** |
| Requirement without `problem_stated` | No user story — why does this requirement exist? | **Significant** |
| Requirement without `interaction_defined` (multi-requirement features) | Missing cross-requirement behavior — edge cases will be discovered during implementation | **Significant** |
| Specification without `component_defined` | Architecture fiction — narrative without components | **Critical** |
| Specification without `contract_established` | Missing system guarantees — implementers will invent their own | **Significant** |
| Specification without `relationship_connected` | Components exist in isolation — no wiring documented | **Significant** |
| Feature Specification without `capability_composed` | Not composition-first — shared capabilities bypassed | **Significant** |
| Work item without `scope_bounded` | Unbounded scope — kitchen sink risk | **Critical** |
| Work item without `requirement_linked` | No traceability — what is this implementing? | **Critical** |
| Work item without `test_specified` | No verification — how do you know it's done? | **Significant** |
| Work item without `dependency_declared` | Implicit dependencies — execution ordering is a guess | **Significant** |

### Severity Definitions

- **Critical**: The artifact is structurally incomplete and should not be
 approved without this beat. Downstream artifacts will be unreliable.
- **Significant**: The artifact is functional but has a gap that increases
 risk. Flag for author attention; may be acceptable with justification.

---

## Relationship to Dimensional Scoring

Beats and dimensions are complementary quality tools:

| Tool | What It Measures | How It Works |
|------|-----------------|-------------|
| **Beat completeness** | Structural presence — are the right elements present? | Check/no-check per beat type |
| **Dimensional scoring** | Quality gradient — how good are the elements? | 1–5 score per dimension |

A specification can have all beats present (complete) but score poorly on
dimensions (e.g., `component_defined` beats exist but Implementability
is 2/5 because the component blocks lack specific responsibilities). Use
beat completeness for fast structural screening, then dimensional scoring
for deeper quality assessment.

---

## Reference

- **Source**: Coherence Transformation whitepaper §5.2
- **Dimensions**: `references/engineering-dimensions.md`
- **Date**: 2026-03-29
