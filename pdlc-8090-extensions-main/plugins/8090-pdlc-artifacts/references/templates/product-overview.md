# Product Overview Document Templates

These are the six default Product Overview documents initialized for every 8090 Software Factory project. Each captures a different facet of the high-level WHY and WHAT for the product.

Write all Product Overview docs in plain language understandable by anyone in the company. Focus on motivation — make the reader feel why the problem matters and why the product exists.

---

## Business Problem

### Template

```markdown
# Business Problem

## Problem Statement
[2-3 paragraphs describing the core pain points the product addresses and why they matter. Ground in real user/business impact — lost revenue, wasted time, compliance risk, competitive disadvantage.]

## Impact
[Quantify the problem where possible. Who is affected? How frequently? What is the cost of inaction?]

## Root Causes
[What systemic factors perpetuate this problem? Why hasn't it been solved?]
```

---

## Current State

### Template

```markdown
# Current State

## Existing Solutions
[Describe how users currently solve this problem — manual processes, competing tools, workarounds, spreadsheets, tribal knowledge.]

## Limitations
[What specific shortcomings make current solutions inadequate? Be concrete — slow, error-prone, doesn't scale, requires expertise, poor UX.]

## Migration Considerations
[If replacing an existing system: data migration needs, integration dependencies, user transition plan.]
```

---

## Personas

### Template

```markdown
# Personas

## [Persona Name] — [Role Title]
**Goals:** [What this persona is trying to accomplish]
**Pain Points:** [What frustrates them today]
**Success Criteria:** [What "success" looks like from their perspective]
**Usage Context:** [When, where, and how often they interact with the product]

## [Persona Name] — [Role Title]
[Repeat structure for each distinct persona]
```

### Writing Guidance
- Make personas feel like real people, not abstractions.
- Each persona should have distinct goals — if two personas share identical goals, merge them.
- 3-5 personas is typical. More signals unclear product scope.

---

## Product Description

### Template

```markdown
# Product Description

## Overview
[2-3 paragraphs: What is the product? What does it do at a high level? How do its parts fit together? This should give any reader a complete mental model of the product in under 2 minutes.]

## Key Capabilities
[Bulleted list of the product's major capability areas. Each should map roughly to a feature or feature group.]

## User Journey
[Describe the primary end-to-end flow a user takes through the product. Optional: include secondary flows.]

## Differentiators
[What makes this product different from existing alternatives? Why will users choose this?]
```

---

## Success Metrics

### Template

```markdown
# Success Metrics

## North Star Metric
[The single metric that best captures whether the product is delivering its intended value.]

## Key Performance Indicators

| Metric | Definition | Target | Measurement Method |
|---|---|---|---|
| [Metric name] | [What it measures] | [Target value/range] | [How it's collected] |

## Leading Indicators
[Early signals that predict movement toward the North Star. These help teams course-correct before lagging metrics reveal problems.]

## Anti-Metrics
[Metrics that should NOT degrade as a consequence of optimizing for success metrics. Guards against gaming.]
```

---

## Technical Requirements

### Template

```markdown
# Technical Requirements

These are cross-cutting constraints that apply across all features.

## Authentication & Authorization
[Auth strategy, SSO requirements, role/permission model, session management.]

## Security
[Data encryption, PII handling, compliance requirements (SOC2, HIPAA, GDPR), vulnerability management.]

## Performance
[Latency targets, throughput requirements, concurrent user expectations, data volume projections.]

## Scalability
[Horizontal/vertical scaling needs, geographic distribution, multi-tenancy model.]

## Integrations
[Required third-party integrations, API compatibility requirements, webhook/event contracts.]

## Reliability
[Uptime SLA, disaster recovery, backup strategy, data durability guarantees.]

## Observability
[Logging, monitoring, alerting, tracing requirements.]

## Accessibility
[WCAG compliance level, screen reader support, keyboard navigation requirements.]
```
