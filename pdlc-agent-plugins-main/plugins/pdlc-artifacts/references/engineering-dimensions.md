# Engineering Dimensions

Eight orthogonal dimensions for scoring PDLC artifact quality. Each is
scored on a 1–5 scale and evaluated against artifact-type profiles that
define what "healthy" looks like for requirements, specifications, and work
orders.

---

## Dimension Definitions

| # | Dimension | Definition | Scale |
|---|-----------|-----------|-------|
| 1 | **Precision** | Specificity of language. Vague ("handle appropriately") vs. exact ("return HTTP 422 within 200ms"). | 1 (ambiguous) → 5 (exact) |
| 2 | **Atomicity** | Single-concern focus. Compound ("A and B and C") vs. singular ("A"). | 1 (entangled) → 5 (singular) |
| 3 | **Traceability** | Connected to upstream and downstream artifacts via explicit IDs and mentions. | 1 (orphaned) → 5 (fully linked) |
| 4 | **Testability** | Can a test be written directly from this content? | 1 (untestable) → 5 (executable spec) |
| 5 | **Implementability** | Enough information for the next stage to act without material ambiguity. | 1 (hand-waving) → 5 (clear path) |
| 6 | **Abstraction Fidelity** | Content lives at the correct level — WHAT for requirements, HOW for specifications, WHAT EXACTLY for work items. | 1 (wrong level) → 5 (perfect level) |
| 7 | **Coherence** | Internal consistency and logical flow. No contradictions, no orphan references. | 1 (contradictory) → 5 (watertight) |
| 8 | **Completeness** | Coverage of the relevant concern space. Edge cases, error conditions, boundary behavior. | 1 (happy path only) → 5 (comprehensive) |

---

## Dimension Profiles by Artifact Type

Expected score ranges differ by artifact type. The gradient from abstract
(requirements) to concrete (work items) is intentional — requirements
expect high Abstraction Fidelity but low Implementability, while work
orders invert this.

| Dimension | Requirements | Specifications | Work Items |
|-----------|-------------|-----------|-------------|
| Precision | **Expected High** (4–5) | Moderate (3–4) | **Expected High** (4–5) |
| Atomicity | **Expected High** (4–5) | Moderate (3–4) | **Maximum** (5) |
| Traceability | Moderate (3–4) | **Expected High** (4–5) | **Maximum** (5) |
| Testability | **Expected High** (4–5) | Moderate (3–4) | **Expected High** (4–5) |
| Implementability | Expected Low (2–3) | **Expected High** (4–5) | **Maximum** (5) |
| Abstraction Fidelity | **Maximum** (5) | High (4) | Moderate (3–4) |
| Coherence | **Expected High** (4–5) | **Expected High** (4–5) | Moderate (3–4) |
| Completeness | **Expected High** (4–5) | **Expected High** (4–5) | Moderate (3–4) |

### Reading the Profile

- **Expected High / Maximum**: This dimension is critical for this artifact
 type. Scores below the range indicate a quality deficiency.
- **Moderate**: Important but not the primary quality signal. Scores of 3
 are acceptable.
- **Expected Low**: Intentionally constrained. A *high* score here may
 signal the wrong abstraction level (e.g., a requirement with
 Implementability 5 likely contains implementation detail).

---

## Flag Conditions

Flag when any of these conditions hold:

| Condition | When to Flag |
|-----------|-------------|
| Any dimension **≤ 2** on an artifact type where it's Expected High or Maximum | Always — quality deficiency |
| Precision **≤ 2** on any artifact | Always — ambiguity blocks downstream |
| Atomicity **≤ 2** on a work item | Always — violates single responsibility |
| Abstraction Fidelity **≤ 2** on a requirement | Always — implementation detail in requirements |
| Implementability **≤ 2** on a specification | Always — architecture fiction |
| Testability **≤ 2** on a requirement | Always — untestable acceptance criteria |

---

## Scoring Protocol

### When to Score

- After drafting a new artifact (before presenting to user)
- During quality review of existing artifacts
- When assessing drift between artifacts and implementation

### How to Score

1. Read the artifact in full.
2. Score each dimension independently on the 1–5 scale. Each dimension
 is assessed in isolation — do not let one dimension influence another.
3. Compare scores against the artifact type's profile (table above).
4. Flag any dimension that falls below its profile threshold.
5. For flagged dimensions, identify the specific content that drives
 the low score and propose targeted improvements.

### Score Interpretation

| Score | Meaning |
|-------|---------|
| 1 | Fundamentally deficient — blocks downstream work |
| 2 | Below threshold — needs revision before proceeding |
| 3 | Adequate — meets minimum bar, room for improvement |
| 4 | Strong — clear, specific, well-connected |
| 5 | Exemplary — could serve as a reference example |

### Self-Assessment Loop

Before presenting an artifact to the user, the agent can self-score and
iterate:

1. Draft the artifact
2. Score on all 8 dimensions
3. If any Expected High dimension scores ≤ 2, revise and re-score
4. Present the artifact with scores to the user

This loop is the expansion analog of the contraction loop used in
presentation distillation — iterating toward a quality floor rather
than compressing toward a constraint ceiling.

---

## Relationship to Existing Checklists

The binary checklists in each skill (product, design, implementation) are a
fast pre-screen. Dimensional scoring is the deeper quality pass:

| Quality Layer | Speed | Depth | When to Use |
|--------------|-------|-------|-------------|
| Binary checklist | Fast | Surface | Every artifact, always |
| Dimensional scoring | Moderate | Deep | Complex artifacts, quality reviews, flagged deficiencies |

The checklist catches structural omissions (missing sections, missing IDs).
Dimensional scoring catches quality gradients (sections exist but are
shallow, IDs present but traceability is incomplete).

---

## Reference

- **Source**: Coherence Transformation whitepaper §5.1
- **Date**: 2026-03-29
