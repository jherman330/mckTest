# PDLC Practice Katas

**TL;DR**: 30 real-world scenarios for practicing PDLC capabilities. Start with Enterprise IT (easiest), progress to Advanced.

**Reading Time**: 10 minutes

---

## What Are Katas?

**Kata** (from martial arts) = Structured practice to build muscle memory.

**In PDLC**: Katas are realistic features you build to practice capabilities in low-risk environments.

**Each kata**:
- Describes a customer problem
- Provides acceptance criteria
- Focuses on 1-2 specific capabilities
- Takes 2-4 hours to complete
- Can be done with a coach or independently

---

## How to Use Katas

### **For Teams in Cohorts**

**Week 1**: Asset Inventory (Cap 0-1)
**Week 2**: Well Tracker or Helpdesk (Cap 2-3)
**Week 3**: Portfolio Tracker (Cap 4-5)
**Week 4**: Advanced Kata (Cap 6, full loop)

### **For Self-Paced Learning**

1. Pick a kata matching your current capability level
2. Read problem statement
3. Write PRD, decompose, create blueprint, build
4. Self-assess using capability assessment tool
5. Move to next kata when ready

---

## Kata Library (30 Total)

### **Enterprise IT (13 Katas) - Easiest**

Best for: First-time PDLC teams, Weeks 1-2 of cohort

| # | Name | Focus Capabilities | Est. Time |
|---|------|-------------------|-----------|
| 1 | **Asset Inventory** | Cap 0-1 (Guardrails, Intent) | 2-3 hrs |
| 2 | **Helpdesk Ticketing** | Cap 2 (Decomposition) | 3 hrs |
| 3 | **Room Booker** | Cap 3 (Blueprints) | 3 hrs |
| 4 | **Employee Onboarding** | Cap 4 (Work Orders) | 3 hrs |
| 5 | **Expense Report** | Cap 5 (Execution) | 3 hrs |
| 6 | **Time Entry Tracker** | Cap 6 (Sync) | 3 hrs |
| 7 | **Change Request System** | Full loop | 4 hrs |
| 8 | **Knowledge Base** | Full loop | 4 hrs |
| 9 | **Service Catalog** | Full loop | 4 hrs |
| 10 | **Status Page** | Full loop | 3 hrs |
| 11 | **Training Tracker** | Full loop | 3 hrs |
| 12 | **Vendor Directory** | Full loop | 3 hrs |
| 13 | **Announcement Board** | Full loop | 2 hrs |

---

### **Oil & Gas (12 Katas) - Medium**

Best for: Teams with domain knowledge, Weeks 2-3 of cohort

| # | Name | Focus Capabilities | Est. Time |
|---|------|-------------------|-----------|
| 14 | **Well Tracker** | Cap 2-3 (Decomposition, Blueprints) | 3 hrs |
| 15 | **Pipeline Inspector** | Cap 3-4 | 3 hrs |
| 16 | **Crew Check-In** | Cap 4-5 | 3 hrs |
| 17 | **Maintenance Log** | Cap 5-6 | 3 hrs |
| 18 | **Safety Incident Report** | Full loop | 4 hrs |
| 19 | **Tank Monitor** | Full loop | 4 hrs |
| 20 | **Permit Tracker** | Full loop | 3 hrs |
| 21 | **Drilling Logger** | Full loop | 4 hrs |
| 22 | **Invoice Processor** | Full loop | 3 hrs |
| 23 | **Lease Alerter** | Full loop | 3 hrs |
| 24 | **Environmental Samples** | Full loop | 3 hrs |
| 25 | **Rig Move Planner** | Full loop | 4 hrs |

---

### **Financial Services (4 Katas) - Medium**

Best for: Teams in finance/fintech domain

| # | Name | Focus Capabilities | Est. Time |
|---|------|-------------------|-----------|
| 26 | **Portfolio Tracker** | Cap 4-5 (Work Orders, Execution) | 3-4 hrs |
| 27 | **Trade Reconciler** | Full loop | 4 hrs |
| 28 | **Fund Performance Dashboard** | Full loop | 4 hrs |
| 29 | **Compliance Reporter** | Full loop | 4 hrs |

---

### **Advanced (5 Katas) - Hardest**

Best for: Week 4 of cohort, post-graduation skill building

| # | Name | Focus Capabilities | Est. Time |
|---|------|-------------------|-----------|
| 30 | **Sensor Data Lake** | Full loop + data engineering | 6 hrs |
| 31 | **Predictive Maintenance ML** | Full loop + ML integration | 8 hrs |
| 32 | **Document Intelligence** | Full loop + LLM integration | 6 hrs |
| 33 | **Drilling RL Agent** | Full loop + reinforcement learning | 10 hrs |
| 34 | **CI/CD Platform** | Full loop + DevOps | 8 hrs |

---

## Detailed Kata Examples

**The following katas are fully documented**:
- [Asset-Inventory-Kata.md](Asset-Inventory-Kata.md) (Enterprise IT, beginner)
- [Well-Tracker-Kata.md](Well-Tracker-Kata.md) (Oil & Gas, intermediate)
- [Portfolio-Tracker-Kata.md](Portfolio-Tracker-Kata.md) (Financial Services, intermediate)

**All other katas** (31 remaining) are structured but not fully detailed. Use the pattern from the 3 detailed examples to create your own.

---

## Kata Structure (Template)

Each kata follows this pattern:

```markdown
# [Kata Name]

**Domain**: [Enterprise IT / Oil & Gas / Financial / Advanced]
**Difficulty**: [Beginner / Intermediate / Advanced]
**Focus Capabilities**: [Cap X, Cap Y]
**Estimated Time**: [X hours]

---

## Problem Statement

[What customer problem does this solve?]

---

## User Stories

[Who needs this and why?]

---

## Acceptance Criteria

- [ ] [Specific, testable criterion]
- [ ] [Another criterion]

---

## Suggested Tech Stack

[Optional: React + Node, Python + Django, etc.]

---

## Skill Focus

**Cap X**: [What you'll practice]
**Cap Y**: [What you'll practice]

---

## Success Criteria

You've completed this kata when:
- [ ] All acceptance criteria met
- [ ] Tests pass
- [ ] Deployed (or deployable)
- [ ] No drift between specs and code
```

---

## How Katas Map to Capabilities

| Capability | Beginner Katas | Intermediate Katas | Advanced Katas |
|------------|----------------|-------------------|----------------|
| **Cap 0** | Asset Inventory | - | - |
| **Cap 1** | Asset Inventory, Helpdesk | Well Tracker | - |
| **Cap 2** | Helpdesk, Room Booker | Well Tracker, Pipeline Inspector | - |
| **Cap 3** | Room Booker, Onboarding | Pipeline Inspector, Crew Check-In | Sensor Data Lake |
| **Cap 4** | Onboarding, Expense Report | Crew Check-In, Portfolio Tracker | - |
| **Cap 5** | Expense Report, Time Entry | Maintenance Log, Portfolio Tracker | Document Intelligence |
| **Cap 6** | Time Entry | Maintenance Log | All Advanced Katas |
| **Full Loop** | Change Request, Knowledge Base | Trade Reconciler, Fund Dashboard | Predictive Maintenance |

---

## Kata Rotation Strategy

**For 4-week cohorts**:
- Week 1: 1-2 beginner katas (Asset Inventory + Helpdesk)
- Week 2: 1-2 intermediate katas (Well Tracker or Portfolio Tracker)
- Week 3: 1 full-loop kata (Trade Reconciler or Change Request)
- Week 4: 1 advanced kata (Document Intelligence or Predictive Maintenance)

**For self-paced learning**:
- Do 3-5 katas per capability level
- Move to next level only after passing capability assessment

---

## Next Steps

**Get started**:
1. Choose kata matching your current capability level
2. Read the detailed kata file (Asset Inventory, Well Tracker, or Portfolio Tracker)
3. Build it end-to-end using PDLC
4. Self-assess using [Capability-Assessment-Tool.md](../../02-Framework/Capability-Assessment-Tool.md)

**After completing 3 katas**: You're ready for real work.

---

**Last Updated**: February 19, 2026
**Audience**: Teams, coaches, self-paced learners
**Source**: EYAI-for-PDLC Appendix C, production cohorts
