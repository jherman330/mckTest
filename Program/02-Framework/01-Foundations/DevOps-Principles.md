# DevOps Principles

**TL;DR**: DevOps = Developers and Operations collaborate to deploy continuously, safely, and automatically. PDLC requires DevOps maturity—without CI/CD, AI agents can't ship daily.

**Reading Time**: 22 minutes

---

## Executive Brief

### What It Is

**DevOps** = Breaking down the wall between developers (who build) and operations (who deploy and maintain).

**Old model** (silos):
- Developers write code → "throw over the wall" to Operations
- Operations deploys manually → code breaks → blame developers
- Developers say "it worked on my machine"
- Cycle repeats

**DevOps model** (collaboration):
- Developers write code + deployment automation
- Code deploys automatically (CI/CD pipelines)
- Developers own production (on-call for their code)
- Everyone shares responsibility for uptime

**The shift**: From "build vs. deploy" to "build **and** deploy together."

---

### Why It Matters

**Organizations without DevOps**:
- Deploy monthly (or quarterly)
- Manual deployments take hours
- Rollbacks are risky
- Mean Time to Recovery (MTTR) = days

**Organizations with DevOps**:
- Deploy daily (or multiple times per day)
- Automated deployments take minutes
- Rollbacks are instant
- MTTR = minutes

**In PDLC**: AI agents ship work orders in 45 minutes **only if** CI/CD pipelines are mature. Without DevOps, agents write code fast… and it sits in a queue for weeks.

**The ROI**: DevOps teams deploy 200x more frequently with 3x lower change failure rates (DORA research).

---

### The Three Ways of DevOps

From *The Phoenix Project* and *The DevOps Handbook*:

#### **1. Systems Thinking (Flow)**
- Optimize the entire value stream (not individual teams)
- No local optimization (e.g., "dev is fast but ops is slow" = system still slow)
- Make work visible (kanban boards, dashboards)

#### **2. Amplify Feedback Loops**
- Get feedback fast (automated tests, monitoring, customer usage)
- Short feedback loops = faster learning
- Fail fast and recover fast

#### **3. Culture of Continuous Experimentation and Learning**
- Experimentation is encouraged (not punished)
- Failures are learning opportunities
- Continuous improvement (kaizen)

**In PDLC**:
- **Systems thinking**: Optimize intent → code → deploy (not just code)
- **Feedback loops**: Work orders → tests → deploy → monitor in 45 minutes
- **Experimentation**: Cohorts try new approaches, retros identify improvements

---

### What Good Looks Like

**High-DevOps teams**:
- Automated CI/CD pipelines (deploy on every commit)
- Developers on-call for their code
- Monitoring + alerting (know when things break)
- Rollbacks in < 5 minutes
- Deploy frequency: Daily or multiple times per day

**In PDLC**:
- Guardrails (Cap 0) enforce CI/CD (no bypassing pipelines)
- Work orders deploy automatically (agents don't manually deploy)
- Sync (Cap 6) monitors drift (alert when code ≠ spec)
- Rollbacks are instant (atomic work orders = small changesets)

---

## Implementation Guide

### The Core DevOps Practices

Use this checklist to assess your DevOps maturity.

#### **1. Continuous Integration (CI)**

**What it is**: Developers merge code to the main branch multiple times per day. Every merge triggers automated tests.

**Why it matters**: Catch integration issues immediately (not weeks later).

**In practice**:
- [ ] Developers commit to main/trunk at least daily
- [ ] Automated tests run on every commit
- [ ] Broken builds are fixed within 10 minutes
- [ ] No long-lived feature branches (> 2 days)

**PDLC connection**: Atomic work orders (Cap 4) = one commit = CI runs once per work order. Trunk-based development (no feature branches).

**Anti-pattern**: "We'll merge after the sprint." (Integration hell awaits.)

---

#### **2. Continuous Delivery (CD)**

**What it is**: Code is always in a deployable state. Every commit **can** ship to production (but doesn't have to).

**Why it matters**: Removes deployment as a bottleneck. You can ship anytime.

**In practice**:
- [ ] Every commit passes tests and is deployable
- [ ] Deployment is automated (one-click or automated)
- [ ] Code can ship to production within hours (not weeks)
- [ ] Rollbacks are automated and fast

**PDLC connection**: Work orders deploy automatically after tests pass. No manual approval gates (unless regulatory compliance requires).

**Anti-pattern**: "Code is ready, but we deploy Fridays only." (CD means **can** deploy anytime.)

---

#### **3. Continuous Deployment (CD, Advanced)**

**What it is**: Every commit that passes tests **automatically** deploys to production. No human approval.

**Why it matters**: Maximum flow. Zero waiting.

**In practice**:
- [ ] Every commit deploys automatically
- [ ] Feature flags control visibility (deploy ≠ release)
- [ ] Rollbacks are instant (kill switch)

**PDLC connection**: PDLC targets continuous deployment for work orders. Guardrails (Cap 0) ensure quality. Feature flags hide incomplete features.

**Anti-pattern**: "We can't auto-deploy—what if it breaks?" (Fix: Better tests + monitoring + rollbacks.)

---

#### **4. Infrastructure as Code (IaC)**

**What it is**: Infrastructure (servers, databases, networks) is defined in code (Terraform, CloudFormation) and version-controlled.

**Why it matters**: Reproducible environments. No "works on my machine" issues.

**In practice**:
- [ ] Infrastructure is defined in code (Terraform, Pulumi, etc.)
- [ ] Environments are identical (dev = staging = prod)
- [ ] Spinning up a new environment takes minutes (not weeks)

**PDLC connection**: 8090 Software Factory environments are provisioned via IaC. New teams get identical setups.

**Anti-pattern**: Manual environment setup ("click here, then here…").

---

#### **5. Monitoring and Observability**

**What it is**: Know what's happening in production (logs, metrics, traces).

**Why it matters**: You can't fix what you can't see.

**In practice**:
- [ ] We have centralized logging (ELK, Splunk, Datadog)
- [ ] We track key metrics (error rates, latency, uptime)
- [ ] Alerts fire when metrics degrade
- [ ] We can trace requests end-to-end (distributed tracing)

**PDLC connection**: Sync (Cap 6) monitors drift (code ≠ spec). Teams add alerts for work order regressions.

**Anti-pattern**: "We'll check logs if someone complains." (Reactive, not proactive.)

---

#### **6. Automated Testing**

**What it is**: Tests run automatically on every commit. No manual QA.

**Why it matters**: Fast feedback. Catch bugs before production.

**Test pyramid**:
- **Unit tests** (fast, many): Test individual functions
- **Integration tests** (medium speed, some): Test components together
- **E2E tests** (slow, few): Test entire user flows

**In practice**:
- [ ] Unit tests run in < 10 seconds
- [ ] Integration tests run in < 2 minutes
- [ ] E2E tests run in < 10 minutes
- [ ] Tests are part of CI/CD (not manual)

**PDLC connection**: Guardrails (Cap 0) enforce testing. Every work order includes tests. Agents write tests alongside code.

**Anti-pattern**: "We'll test manually later." (Bottleneck.)

---

#### **7. Blameless Post-Mortems**

**What it is**: When incidents happen, focus on **systems** (not people). Ask "What broke?" not "Who broke it?"

**Why it matters**: Psychological safety. Teams surface problems instead of hiding them.

**In practice**:
- [ ] Post-mortems are blameless (no finger-pointing)
- [ ] Root cause analysis focuses on systems
- [ ] Action items improve the system (not punish people)
- [ ] Post-mortems are shared publicly (learning opportunity)

**PDLC connection**: Daily retros during cohorts are blameless. "The spec was ambiguous" → Fix the template (not blame the writer).

**Anti-pattern**: "Who pushed the bad code?" (Pathological culture.)

---

#### **8. Shared Responsibility (You Build It, You Run It)**

**What it is**: Developers who write code are on-call for production issues.

**Why it matters**: Immediate feedback. If your code breaks production at 2 AM, you fix it.

**In practice**:
- [ ] Developers rotate on-call shifts
- [ ] Teams own their services end-to-end (build + deploy + monitor)
- [ ] Runbooks document how to fix common issues

**PDLC connection**: Teams own work orders end-to-end. If a work order causes a regression, the team fixes it (not "operations").

**Anti-pattern**: "Ops will handle production." (Silos remain.)

---

### DevOps in PDLC Context

| DevOps Practice | How PDLC Embodies It |
|---|---|
| **Continuous Integration** | Work orders commit to trunk daily (Cap 4) |
| **Continuous Delivery** | Every work order is deployable |
| **Continuous Deployment** | Work orders auto-deploy after tests pass |
| **Infrastructure as Code** | 8090 Software Factory environments provisioned via IaC |
| **Monitoring** | Sync (Cap 6) detects drift; teams add alerts |
| **Automated Testing** | Guardrails (Cap 0) enforce testing |
| **Blameless Post-Mortems** | Daily retros are blameless |
| **Shared Responsibility** | Teams own work orders end-to-end |

**PDLC accelerates DevOps**: AI agents handle code-writing, but DevOps ensures code ships safely and fast.

---

## Common DevOps Anti-Patterns (And How to Avoid Them)

### ❌ **DevOps = Tools (Tool Worship)**

**What it looks like**:
- "We use Jenkins, so we're DevOps"
- "We bought DataDog, so we have monitoring"

**Root cause**: Confusing tools with culture.

**Fix**: DevOps is a culture (collaboration, automation, feedback). Tools enable culture, but don't replace it.

---

### ❌ **Separate DevOps Team (Silo)**

**What it looks like**:
- "The DevOps team handles deployments"
- Developers "throw code over the wall" to DevOps team

**Root cause**: Misunderstanding DevOps as a job title.

**Fix**: DevOps is a practice, not a team. Everyone does DevOps.

---

### ❌ **No Testing (Speed Without Safety)**

**What it looks like**:
- "We deploy fast!" (but code is broken)
- No automated tests
- Manual QA is the only gate

**Root cause**: Confusing "fast" with "reckless."

**Fix**: Guardrails (Cap 0). Automated tests are non-negotiable.

---

### ❌ **Manual Deployments (Automation Theater)**

**What it looks like**:
- "We have CI!" (but deploys are manual)
- "We can deploy!" (but it takes 4 hours and 20 manual steps)

**Root cause**: CI without CD.

**Fix**: Automate deployments. One-click (or fully automated).

---

### ❌ **Fear of Deployment (Deploy Fridays Only)**

**What it looks like**:
- "We only deploy on Fridays at 5 PM"
- "Don't deploy before a holiday"

**Root cause**: Deployments are risky because they're rare.

**Fix**: Deploy more frequently. Small, frequent deploys = lower risk.

---

## For Coaches: How to Foster DevOps Practices

### **Before Pilot Starts (Prerequisite)**

**Verify DevOps maturity**:
- [ ] CI/CD pipelines exist and run on every commit
- [ ] Automated tests (unit, integration, E2E)
- [ ] Teams deploy at least weekly
- [ ] Monitoring + alerting in place

**If not**: Delay PDLC. Fix DevOps first (4-6 weeks).

**Why**: PDLC assumes CI/CD maturity. Without it, work orders will pile up in a deploy queue.

---

### **During Cohorts**

1. **Enforce Guardrails (Cap 0)**: Teams set up pre-commit hooks, CI gates, linting.
2. **Deploy every work order**: Don't batch. One work order = one deploy.
3. **Monitor deployments**: Did the work order break anything? Rollback if yes.
4. **Run blameless retros**: If a deploy fails, ask "What broke?" not "Who broke it?"

---

### **After Graduation**

1. **Track DORA metrics**:
   - Deployment frequency (target: daily)
   - Lead time for changes (target: <1 hour)
   - Mean Time to Recovery (target: <10 minutes)
   - Change failure rate (target: <5%)
2. **Celebrate improvements**: "Last month MTTR was 2 hours. This month: 10 minutes. What changed?"

---

## Checklist: Are We DevOps?

Use this to assess your organization's DevOps maturity.

### **Continuous Integration**
- [ ] Developers commit to main/trunk at least daily
- [ ] Automated tests run on every commit
- [ ] Broken builds are fixed within 10 minutes
- [ ] No long-lived feature branches (> 2 days)

### **Continuous Delivery**
- [ ] Every commit passes tests and is deployable
- [ ] Deployment is automated (one-click or fully automated)
- [ ] Code can ship to production within hours
- [ ] Rollbacks are automated and fast (< 5 minutes)

### **Infrastructure as Code**
- [ ] Infrastructure is defined in code (Terraform, etc.)
- [ ] Environments are identical (dev = staging = prod)
- [ ] Spinning up a new environment takes minutes

### **Monitoring and Observability**
- [ ] We have centralized logging
- [ ] We track key metrics (error rates, latency, uptime)
- [ ] Alerts fire when metrics degrade
- [ ] We can trace requests end-to-end

### **Automated Testing**
- [ ] Unit tests run in < 10 seconds
- [ ] Integration tests run in < 2 minutes
- [ ] E2E tests run in < 10 minutes
- [ ] Tests are part of CI/CD (not manual)

### **Culture**
- [ ] Post-mortems are blameless (focus on systems, not people)
- [ ] Developers are on-call for their code
- [ ] Teams own services end-to-end (build + deploy + monitor)
- [ ] Collaboration is high (no dev vs. ops silos)

### **Deployment Practices**
- [ ] We deploy at least weekly (ideally daily)
- [ ] Deployments are low-risk events (not "all hands on deck")
- [ ] Feature flags separate deploy from release
- [ ] Rollbacks are fast and painless

---

## The DORA Metrics (How to Measure DevOps Success)

**DORA** = DevOps Research and Assessment. Four key metrics predict performance:

### **1. Deployment Frequency**

**What it is**: How often you deploy to production.

**Targets**:
- Elite: Multiple deploys per day
- High: Daily to weekly
- Medium: Weekly to monthly
- Low: Monthly or less

**PDLC target**: Multiple deploys per day (one per work order).

---

### **2. Lead Time for Changes**

**What it is**: Time from commit to production.

**Targets**:
- Elite: < 1 hour
- High: 1 day to 1 week
- Medium: 1 week to 1 month
- Low: > 1 month

**PDLC target**: < 1 hour (work orders deploy automatically after tests pass).

---

### **3. Mean Time to Recovery (MTTR)**

**What it is**: Time to recover from a failure in production.

**Targets**:
- Elite: < 1 hour
- High: < 1 day
- Medium: 1 day to 1 week
- Low: > 1 week

**PDLC target**: < 10 minutes (atomic work orders = instant rollback).

---

### **4. Change Failure Rate**

**What it is**: % of deployments that cause a production incident.

**Targets**:
- Elite: 0-5%
- High: 5-10%
- Medium: 10-15%
- Low: > 15%

**PDLC target**: < 5% (guardrails + automated tests + small changesets).

---

## The Bottom Line

**DevOps is a prerequisite for PDLC, not a bonus.**

Without CI/CD, AI agents write code fast… and it sits in a queue. With DevOps, agents write code AND ship it in 45 minutes.

**PDLC embodies DevOps**:
- Continuous integration (trunk-based development)
- Continuous delivery (work orders are always deployable)
- Automated testing (guardrails enforce quality)
- Monitoring (sync detects drift)
- Blameless culture (daily retros, psychological safety)

**The shift**: DevOps was designed for human-written code. PDLC extends DevOps to AI-native teams—agents accelerate code-writing, but DevOps ensures it ships safely.

**Next**: Understand [Product Thinking](Product-Thinking.md) to ensure you're building the right things.

---

## Resources

### Books
- *The Phoenix Project* by Gene Kim - DevOps in novel form
- *The DevOps Handbook* by Gene Kim, Jez Humble, Patrick Debois, John Willis - Comprehensive guide
- *Accelerate* by Forsgren, Humble, Kim - Research on DevOps + performance
- *Continuous Delivery* by Jez Humble, David Farley - CD foundations

### Research
- DORA State of DevOps Reports (annual research)
- Google Cloud DevOps Research (DORA metrics explained)

### Websites
- [DORA DevOps Capabilities](https://dora.dev/)
- [The Three Ways (DevOps Institute)](https://www.devopsinstitute.com/)

---

**Last Updated**: February 19, 2026
**Audience**: Executives, teams, coaches
**Source**: DevOps Handbook, DORA research, Agile Executive Primer
