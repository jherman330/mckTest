# Team Topologies for AI-Native Development
## Research Synthesis for Customer 0 RFP

---

## The Bottom Line

**Team Topologies doesn't change with AI — it becomes more important.** The four team types and three interaction modes stay. What changes is team size (smaller), scope (bigger), and who does the work (humans + agents). The framework's creators (Skelton & Pais) confirm this directly.

---

## What the Experts Are Saying

### Matthew Skelton & Manuel Pais (Team Topologies creators)
> "Team Topologies is like the infrastructure for agency — agency in human teams and agency with AI agents."

- The two core principles still apply: **flow of value** and **cognitive load**
- Teams may take on **larger domains** as cognitive load drops via AI tooling
- OR organizations keep boundaries but run **smaller teams, faster**
- **Warning from Pais**: If you speed up code generation without speeding up product decisions and testing, the system actually **slows down**. You must optimize the whole flow, not just coding.

### Conflux (AI-Native Operating Models consultancy)
> "Team Topologies makes no distinction between human and AI team members."

- Same four team types apply to mixed human-AI compositions
- The three interaction modes govern human-AI team coordination, not just human-human
- Critical quote: *"Leaders who deny their people agency but expect autonomous AI to work are in for a rude awakening."*

### Deloitte (Tech Trends 2026: "The Great Rebuild")
- 70% of tech leaders plan to **grow** teams, not shrink them
- Developers evolve from code-writers to **"directors" managing AI agents**
- CIO role expands to **"orchestrator and integrator"**
- Recommended: product-aligned pods, platform engineering providing AI building blocks, continuous governance

### HatchWorks (AI Development Team of the Future)
- Traditional teams: **8-12 people** → AI-native pods: **3-5 people**
- Every team member needs: prompt fluency, constraint design, agentic systems thinking
- New specialist roles emerge: AI Solutions Architect, Prompt Librarian

---

## Today vs Tomorrow: The Four Team Types

### 1. Stream-Aligned Teams (Product Teams)

| | Today | Tomorrow (AI-Native) |
|---|---|---|
| **Size** | 8-12 people | 3-5 people per pod |
| **Core roles** | PM, Scrum Master, 4-6 Devs, QA, Designer | Product Strategist + Engineering Lead + QA Guide |
| **How they work** | Humans write code, review PRs, manual testing | Humans direct AI agents, validate output, own decisions |
| **Scrum Master** | Runs ceremonies, removes blockers | **Not needed** — agents handle workflow, coaches handle blockers |
| **Developers** | Write code line by line | Orchestrate agents, design constraints, review AI output |
| **QA** | Gatekeepers at the end | Embedded quality guides working alongside agents |
| **Designers** | Create Figma before dev starts | Validate experience continuously during rapid iteration |
| **Domain scope** | Narrow — one service or feature area | Wider — team can handle more because AI reduces cognitive load |
| **Throughput** | Features in weeks/quarters | Features in days/weeks |

**Key shift**: The team gets smaller but covers more ground. Product thinking and engineering judgment become the bottleneck, not coding speed.

### 2. Platform Teams

| | Today | Tomorrow (AI-Native) |
|---|---|---|
| **What they provide** | CI/CD pipelines, cloud infra, shared services | All of today's work PLUS agent infrastructure |
| **New responsibilities** | — | Template repos with pre-commit hooks, agent instruction files (CLAUDE.md, .cursorrules), CI gates with AI-aware scanning, MCP server configurations |
| **Interaction mode** | X-as-a-Service | X-as-a-Service (unchanged) |
| **Why they matter more** | Reduce toil for product teams | **Define the constraints that make AI agents safe and effective** |
| **Key output** | Pipelines, platforms, tools | Guardrails, templates, policies that agents must follow |

**Key shift**: Platform teams become **the most critical team type**. They don't just build infrastructure — they define the boundaries within which AI agents operate. Bad platform = bad agent output across every product team.

> From the Customer 0 meeting — James described this exactly: *"The platform engineering team would create template repos in GitHub that would have your pre-commit hook, your agent instructions, all your skills, your CI/CD framework. Whenever I spin up a repo, I would use one of those templates."*

### 3. Enabling Teams

| | Today | Tomorrow (AI-Native) |
|---|---|---|
| **Purpose** | Coach teams on practices (Agile, DevOps) | Coach teams on AI-native practices + sense emerging AI capabilities |
| **What they teach** | Agile ceremonies, CI/CD adoption, TDD | Prompt engineering, constraint design, agent orchestration, validation patterns |
| **Duration** | Temporary engagement | **More persistent** — AI landscape changes weekly |
| **New function** | — | Sensing mechanism: scan for new AI developments, assess risks, share learnings org-wide |
| **Interaction mode** | Facilitating | Facilitating (unchanged) |
| **Who becomes this** | Agile coaches | **Top Product Owners and Architects retrained as AI PDLC Coaches** |

**Key shift**: Enabling teams become the primary vehicle for scaling AI adoption. In the Customer 0 context, this is the cohort-based coaching model — train 2 teams, then 10, then 30, then 100. AI PDLC Coaches come from the cream of the crop: full-stack Product Owners/Managers who understand intent and outcomes, and senior Architects/Engineers who understand constraints and quality. This is a substance role, not a process role — Scrum Masters likely won't make the cut.

### 4. Complicated-Subsystem Teams

| | Today | Tomorrow (AI-Native) |
|---|---|---|
| **Purpose** | Deep specialists (ML models, complex algorithms, legacy integrations) | Same purpose + new AI-specific specializations |
| **Examples** | Data science team, security team, legacy integration team | AI Solutions Architects, ML Ops, Agent Reliability Engineering |
| **When needed** | When domain requires PhD-level expertise | When agent systems require specialized orchestration or domain models |
| **Interaction mode** | Collaboration or X-as-a-Service | Same (unchanged) |

**Key shift**: These teams may grow as organizations build more sophisticated agent systems. They handle what product teams shouldn't have to think about.

---

## The Three Interaction Modes — What Changes

| Mode | Today | Tomorrow |
|---|---|---|
| **Collaboration** | Two teams work closely together temporarily | Same — but now includes human-agent collaboration patterns |
| **X-as-a-Service** | Platform provides self-service tools | Platform provides self-service **agent-ready templates and guardrails** |
| **Facilitating** | Enabling team coaches a product team | Enabling team coaches teams on **AI-native practices and agent orchestration** |

The modes don't change. What flows through them does.

---

## Role Transformation Summary

| Today's Role | Tomorrow's Role | What Changes |
|---|---|---|
| Product Manager | **Product Strategist** | Uses AI to pressure-test ideas, simulate outcomes, validate against strategic goals |
| Scrum Master | **Eliminated** | Role has no function in AI-native flow; process facilitation is absorbed by agents and coaches |
| Software Engineer | **Engineering Lead / AI Orchestrator** | Directs agents, designs constraints, reviews output — doesn't write code line-by-line |
| QA Engineer | **Embedded Quality Guide** | Works alongside dev, not after; validates AI output proactively |
| UX Designer | **Experience Validator** | Tells agents what right looks like; may not create Figma manually |
| DevOps/SRE | **Context Engineer** (platform team) | Defines constraints, templates, and guardrails that agents must follow |
| Security Champion | **Context Engineer** (platform team) | Security policies become agent instructions, not just documentation |
| Project Manager | **Eliminated or absorbed** | If shipping in days not months, project management overhead disappears |
| Architect | **Architect (elevated importance)** | Front-loads decisions that agents execute; architecture discipline is non-negotiable |

---

## The Ecosystem View (for the RFP slide)

This is what Aravinda and Parul asked for — show how ALL team types evolve together, not just the product team:

```
┌─────────────────────────────────────────────────────────────┐
│                    STRATEGIC ALIGNMENT                       │
│  Customer 0 Goals → Product Vision → PRD → AI-Validated       │
│  (AI interrogates: does this product meet strategic goals?)  │
└──────────────────────────┬──────────────────────────────────┘
                           │
    ┌──────────────────────┼──────────────────────┐
    │                      │                      │
    ▼                      ▼                      ▼
┌─────────┐      ┌──────────────┐      ┌──────────────────┐
│ENABLING │      │STREAM-ALIGNED│      │COMPLICATED-      │
│TEAMS    │─────▶│TEAMS (PODS)  │◀─────│SUBSYSTEM TEAMS   │
│         │      │              │      │                  │
│Coaches  │      │3-5 people    │      │AI Solutions Arch │
│train    │      │Product Strat │      │ML Ops            │
│teams on │      │Eng Lead      │      │Agent Reliability │
│AI-native│      │QA Guide      │      │                  │
│practices│      │+ AI Agents   │      │                  │
└─────────┘      └──────┬───────┘      └──────────────────┘
                        │
                        │ Uses templates, guardrails,
                        │ pipelines as-a-service
                        ▼
              ┌──────────────────┐
              │ PLATFORM TEAMS   │
              │                  │
              │ Template repos   │
              │ Agent configs    │
              │ Pre-commit hooks │
              │ CI/CD gates      │
              │ Security policies│
              │ MCP connections  │
              └──────────────────┘
```

---

## What This Means for Customer 0 Specifically

1. **Their 60-70% DevOps-mature teams** are a strong starting point — these teams already own build/run/retire
2. **Top Product Owners and Architects** are the natural AI PDLC Coach pipeline — substance over process
3. **Product teams shrink** from 8-12 to 3-5 per pod, but cover more domain scope
4. **Platform engineering becomes critical** — they must build the template repos, guardrails, and agent configurations that every product pod uses
5. **The DPM (Digital Product Management) lifecycle they already have** maps directly to PDLC intent capabilities — strategic goals → product roadmap → features → build/run/retire
6. **Scaling path**: 2 EY-coached teams → train best POs and Architects as AI PDLC Coaches → 30 self-sustaining teams → 100 teams with internal coaching capacity

---

## Sources

1. **Team Topologies Blog** (Jan 2025): "Building Bridges: How Team Topologies Can Transform Generative AI Integration" — teamtopologies.com
2. **Conflux**: "AI-native operating models with fast flow and Team Topologies" — confluxhq.com
3. **Deloitte Tech Trends 2026**: "The great rebuild: Architecting an AI-native tech organization" — deloitte.com
4. **Thoughtworks Podcast**: "Organizational design and Team Topologies after AI" (featuring Skelton & Pais) — thoughtworks.com
5. **HatchWorks**: "The AI Development Team of the Future" — hatchworks.com
6. **Customer 0 AI PDLC RFP Response Meeting** (Feb 16, 2026) — internal transcript
