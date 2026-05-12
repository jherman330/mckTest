# PDLC Toolchain Options

**TL;DR**: PDLC is tool-agnostic. The reference implementation uses 8090 Software Factory + Cursor + GitHub Actions. Multiple viable stacks exist. Pick based on what your organization already runs.

**Reading Time**: 15 minutes
**Audience**: Architects, coaches, platform engineers evaluating PDLC adoption

---

## Implementation Model Comes First

Before selecting a toolchain, choose your implementation model. See [Implementation-Models.md](../02-Framework/Implementation-Models.md) for the full comparison.

**Pipeline Model** — Planning tools produce locked artifacts; execution agent receives finished specs. The three stacks below (8090, Factory.ai, Cursor/Claude Code) all instantiate this model to varying degrees.

**Focus Model** — Human and agent collaborate continuously from requirements through implementation; no planning handoff. Claude Code is the primary execution layer for Focus Model teams. Toolchain selection is lighter: you need Cap 0 (guardrails), a way to store checkpoint artifacts, and whatever the agent can read directly.

**The distinction matters for toolchain selection**: Pipeline Model stacks are optimized for structured handoffs between tools. If your context is Focus Model (1–5 engineers, same person driving requirements and implementation), applying Pipeline Model toolchain ceremony creates overhead that teams route around.

The stacks compared below are evaluated for Pipeline Model fit. Claude Code users working in Focus Model should read the [Implementation-Models.md](../02-Framework/Implementation-Models.md) section on Focus Model toolchain needs.

---

## Why Toolchain Choice Matters (And Why It Doesn't)

**It matters because**: The wrong tool for a capability creates friction teams will route around. A team with no structured intent tooling will skip Cap 1. A team with no work order tracking will skip Cap 4. Friction → skipping → Capability Theater.

**It doesn't matter because**: PDLC's value comes from the discipline, not the software. A team that writes tight PRDs in markdown, decomposes in a whiteboard session, and tracks work orders in a spreadsheet will outperform a team that uses every tool in the stack but skips the thinking behind them.

**The Two Layer rule** (see Framework-Overview.md):
- **Layer 1** — Tool-agnostic principles: lock before execute, atomic tasks, drift detection, human-in-the-loop. These never change.
- **Layer 2** — Reference implementation: 8090, Cursor, GitHub Actions, Claude. These are the recommended stack, not the only stack.

---

## Capability → Tool Mapping

For each PDLC capability, what the tool must do — and what fills the gap if 8090 isn't the choice.

### Cap 0: Guardrails

**What it must do**: Automatically block merges that fail quality gates. No manual override. Tests, linting, security scanning run on every commit.

| Option | Type | Notes |
|---|---|---|
| **GitHub Actions** | Free/included | Reference implementation. Works with every stack. |
| **GitLab CI** | Free/included | Equivalent; use if org runs GitLab |
| **Bitbucket Pipelines** | Paid | Atlassian shops; weaker ecosystem |
| **Factory.ai Reviewer Droid** | Add-on | Adds PR-level quality review on top of CI — catches convention violations before CI runs |

**Key configuration**: Encode System Constraints (see `System-Constraints.md`) as permanent guardrail rules — in CI config AND in whatever agent execution tool you use. Guardrails must be in both.

---

### Cap 1: Intent (PRD Authoring + Lock)

**What it must do**: Guide teams to write unambiguous, machine-readable PRDs. Support collaborative AI-assisted refinement. Enforce lock before downstream work begins.

| Option | Type | Strengths | Gaps |
|---|---|---|---|
| **8090 Refinery** | 8090 native | AI-assisted PRD drafting, built-in ambiguity detection, native lock workflow | Vendor dependency |
| **[Spec Workflow MCP](https://github.com/Pimzino/spec-workflow-mcp)** | MCP (community) | Structured phases (Requirements → Design → Tasks → Implementation), approval gates, dashboard | Newer; less enterprise validation |
| **Linear** (official MCP) | SaaS + MCP | Issue templates enforce PRD structure; Claude Code reads/writes via MCP; good program visibility | No AI-assisted PRD drafting built in |
| **Notion** (official MCP) | SaaS + MCP | Rich templates, database views for coaching visibility, collaborative editing | Requires template discipline; no lock enforcement |
| **Confluence** (community MCP) | SaaS + MCP | Atlassian integration; familiar to enterprise teams | Weakest AI integration; no lock workflow |
| **Markdown in repo** | Zero-tooling | No cost, works everywhere, agents read natively | Requires highest discipline; no templates; easy to skip |

**Recommended path by team maturity**:
- Teams starting out: Spec Workflow MCP + Linear (structured from day one)
- Enterprise Atlassian shops: Confluence MCP + Jira hierarchy (lowest procurement friction)
- DigitalBrain/Obsidian teams: Obsidian MCP + Linear (already in workflow)

---

### Cap 2: Decomposition (Feature → Independent Nodes)

**What it must do**: Support breaking features into independent, bounded nodes. Make dependencies explicit. Enforce the independence test before work begins.

| Option | Type | Strengths | Gaps |
|---|---|---|---|
| **8090 Decomposition** | 8090 native | Guided decomposition workflow with independence checks | Vendor dependency |
| **Linear** (official MCP) | SaaS + MCP | Parent → child → sub-issue hierarchy maps to Feature → Node → Work Order; dependency linking enforces independence | No automated independence test; human judgment required |
| **[Sequential Thinking MCP](https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking)** | MCP (official) | Use during decomposition sessions to reason through boundaries, validate independence, identify shared dependencies before committing to Linear | Not a tracking tool; reasoning only |
| **Jira** (MCP) | SaaS + MCP | Epic → Story → Sub-task hierarchy; dependency tracking | Heavyweight; brings Agile ceremony overhead |
| **GitHub Projects** (GitHub MCP) | SaaS + MCP | Milestones → Issues → Sub-issues; lightweight | Minimal structure enforcement |

**Pattern**: Linear + Sequential Thinking MCP is the strongest non-8090 option. Use Sequential Thinking MCP during the decomposition session to reason through boundaries, then commit the result to Linear's issue hierarchy.

---

### Cap 3: Blueprints (Executable Specs)

**What it must do**: Store structured, human-editable specs that include: architecture decisions, API contracts, data schema, test requirements, failure modes, assumptions. Must be readable by agents executing work orders.

| Option | Type | Strengths | Gaps |
|---|---|---|---|
| **8090 Blueprints** | 8090 native | Structured templates, lock workflow, native work order generation | Vendor dependency |
| **Markdown in `.factory/docs/`** | Zero-tooling | Factory.ai indexes natively; agents read without extra config; cheapest | No template enforcement; no lock; requires discipline |
| **Notion** (official MCP) | SaaS + MCP | Database templates enforce Blueprint fields; coaching visibility; collaborative | Claude Code can draft sections via MCP |
| **Obsidian** (community MCP — already installed) | Local + MCP | Already in DigitalBrain workflow; Claude Code reads/writes natively | Local only; no multi-user collaboration |
| **Confluence** (community MCP) | SaaS + MCP | Enterprise familiar; page templates | Weakest agent readability; not markdown-native |
| **GitHub repo (GitHub MCP)** | SaaS + MCP | Version-controlled, diff-able, agent-readable; PR history provides audit trail | Requires structured naming conventions; no templates |

**Key rule regardless of tool**: Blueprints must be in a location the execution agent can read without a context switch. For Factory.ai stacks, `.factory/docs/blueprints/` is the right path. For Cursor/Claude Code stacks, in-repo markdown works. Blueprints stored in a tool the agent can't reach are effectively not blueprints.

---

### Cap 4: Work Orders (Atomic Task Management)

**What it must do**: Track atomic tasks (1 commit, <7 files, <45 min). Manage dependencies. Provide traceability from Work Order → Blueprint → PRD. Support status workflow (pending → in-progress → complete).

| Option | Type | Strengths | Gaps |
|---|---|---|---|
| **8090 Work Orders** | 8090 native | Native work order format, dependency management, triggerable by agents | Vendor dependency |
| **Factory.ai Work Orders** | Factory native | Stored as markdown in `.factory/docs/`; triggerable from Jira/GitHub issues; Factory Droids execute directly | No dependency graph; no size constraint enforcement |
| **Linear** (official MCP) | SaaS + MCP | Issues as work orders; status workflow; dependency blocking; cycle management; Claude Code reads/writes via MCP | No size constraint enforcement (<7 files, <45 min) |
| **GitHub Issues** (GitHub MCP) | SaaS + MCP | Native to most dev teams; labels for status; milestone grouping | Minimal structure; no dependency management |
| **Jira** (MCP) | SaaS + MCP | Enterprise familiarity; complex workflows; reporting | Overhead; story points and sprints are anti-patterns for agent work |
| **Shortcut** (official MCP) | SaaS + MCP | Developer-friendly PM; Stories and Epics; MCP announced Feb 2026 | Smaller ecosystem than Linear |

**Linear is the strongest non-8090 option** for teams not using Factory.ai's native work orders. Its developer focus, MCP support, and hierarchy model match PDLC's work order requirements closely.

**Factory.ai note**: If using Factory.ai as execution platform, use Factory's native Work Orders (`.factory/docs/`) for agent-triggerable tasks and Linear for program-level tracking. They complement each other.

---

### Cap 5: Execution (Agent Runs Work Orders)

**What it must do**: Execute work orders from locked specs. Validate output against blueprints. Manage context windows (fresh session per work order). Generate passing code 80%+ of the time.

| Option | Type | Strengths | Gaps |
|---|---|---|---|
| **Cursor + Claude Code** | IDE + CLI | Cursor for in-editor agent work; Claude Code for orchestration; both support CLAUDE.md system prompts | Manual orchestration; no autonomous PR generation |
| **Factory.ai Droids** | SaaS | Autonomous execution; full SDLC coverage (refactor, debug, migrate, feature, review); PR automation; codebase indexing | Less flexible prompt control; less transparent reasoning |
| **Claude Code (standalone)** | CLI | Direct, transparent, full MCP ecosystem access; best for orchestration scripts | No IDE integration; less ergonomic for engineers |
| **GitHub Copilot Workspace** | IDE/Web | Tight GitHub integration; improving rapidly | Limited orchestration; Microsoft ecosystem lock |
| **Devin (Cognition)** | SaaS | Fully autonomous long-running agent | Least transparent; hardest to supervise; highest hallucination risk without tight specs |
| **Windsurf** | IDE | Cursor alternative; strong agentic mode | Smaller ecosystem; fewer MCP integrations |

**Key selection criterion**: Can you give it a work order and a blueprint and get passing code without it asking design questions? That's the bar. Test it with 5 work orders before committing.

---

### Cap 6: Sync (Spec ↔ Code Alignment)

**What it must do**: Detect when code has drifted from specs. Surface drift to the team before it compounds. Enable reconciliation (update code to match spec, or update spec to match new reality).

| Option | Type | Strengths | Gaps |
|---|---|---|---|
| **8090 Sync** | 8090 native | Automated drift detection, reconciliation workflow | Vendor dependency |
| **Factory.ai Reviewer Droid** | Factory native | PR-level drift detection (code doesn't match design doc); ongoing code review | Session-level only; not long-term codebase drift |
| **Linear issue lifecycle** | SaaS | Closed issues with merged PRs = done. Open issues with merged PRs = drift signal | Requires process discipline; no automated detection |
| **GitHub MCP** | MCP | Query open PRs, stale issues, files changed without blueprint update | Requires custom tooling/scripts to operationalize |
| **Semgrep / custom linters** | CI tool | Encode architectural rules as automated checks; runs in CI | Rule authoring cost; misses semantic drift |
| **Manual coach review** | Process | Always available; no tooling cost | Doesn't scale; misses subtle drift |

**Realistic approach for non-8090 stacks**: Combine Factory.ai Reviewer Droid (PR-level) + Linear issue lifecycle discipline (program-level) + monthly coach review (strategic-level). Automated spec↔code alignment at the codebase level is the hardest capability to replicate without 8090.

---

## Full Stack Comparison

| Stack | Cap 0 | Cap 1 | Cap 2 | Cap 3 | Cap 4 | Cap 5 | Cap 6 | Cost Profile |
|---|---|---|---|---|---|---|---|---|
| **8090 + Cursor + GitHub Actions** *(reference)* | GitHub Actions | 8090 Refinery | 8090 | 8090 | 8090 | Cursor + Claude Code | 8090 | 8090 license + Cursor |
| **Factory.ai + Linear + Spec Workflow MCP** | GitHub Actions + Factory Reviewer | Spec Workflow MCP + Linear | Linear + Seq. Thinking MCP | `.factory/docs/` + GitHub MCP | Factory.ai native + Linear | Factory.ai Droids | Factory Reviewer + Linear lifecycle | Factory.ai + Linear + free MCPs |
| **Factory.ai + Notion + Linear** | GitHub Actions + Factory Reviewer | Notion MCP + Linear | Linear + Seq. Thinking MCP | Notion MCP | Factory.ai native + Linear | Factory.ai Droids | Factory Reviewer + Notion | Factory.ai + Notion + Linear |
| **Factory.ai + Jira/Confluence** | GitHub Actions | Confluence MCP + Jira | Jira hierarchy | Confluence MCP | Factory.ai ↔ Jira native | Factory.ai Droids | Factory Reviewer + Jira lifecycle | Factory.ai + existing Atlassian |
| **Cursor + Linear + GitHub** *(no 8090, no Factory)* | GitHub Actions | Linear + markdown PRDs | Linear + Seq. Thinking MCP | Markdown in repo | Linear issues | Cursor + Claude Code | Manual + Linear | Linear + Cursor |
| **Production Model only** *(no specialized tooling)* | Repo hooks + CI | Markdown discipline | Manual | Markdown in repo | Markdown task lists | Any LLM | Manual coach review | Near zero |

---

## MCP Stack for Claude Code Users

If your team uses Claude Code as the primary agent orchestrator, these MCPs give Claude Code direct access to your toolchain:

| MCP | What It Unlocks | Status |
|---|---|---|
| **GitHub MCP** (official) | PR creation, issue management, CI status, blueprint files in repo | Official — already available |
| **Linear MCP** (official) | Read/write PRDs, work orders, decomposition hierarchy | Official — production-ready |
| **Notion MCP** (official) | Blueprint templates, coaching dashboards | Official — v2.0.0 |
| **Spec Workflow MCP** (community) | Structured PRD phases, approval gates, validation agents | Community — production-ready |
| **Sequential Thinking MCP** (official) | Decomposition reasoning, independence validation | Official — already installed |
| **Obsidian MCP** (community — already installed) | DigitalBrain vault read/write for blueprints and PRDs | Community — already in use |
| **Jira MCP** (community) | Enterprise work order integration | Community — production-ready |
| **Shortcut MCP** (official) | Stories and Epics as work orders | Official — released Feb 2026 |
| **ClickUp MCP** (official) | Full workspace orchestration, time tracking | Official — GA on all plans |

**Minimum viable MCP stack for Factory.ai-first teams**:
1. GitHub MCP (guardrails, blueprints)
2. Linear MCP (intent, decomposition, work orders)
3. Spec Workflow MCP (PRD authoring with approval gates)
4. Sequential Thinking MCP (already installed)

---

## Decision Guide: Which Stack for Which Organization?

**Use 8090 Software Factory (reference implementation) if:**
- Buying a complete, integrated PDLC system is the goal
- Team wants minimum configuration overhead
- Tightest possible integration between caps is required
- Budget exists for platform licensing

**Use Factory.ai + Linear + Spec Workflow MCP if:**
- Autonomous PR generation and codebase-level execution automation matters
- Team wants best-in-class execution with structured intent tooling
- Comfortable with MCP configuration

**Use Factory.ai + existing Atlassian if:**
- Enterprise procurement blocks new tooling
- Jira/Confluence already deeply embedded
- Willing to accept weaker intent tooling in trade for zero procurement friction

**Use Cursor/Claude Code + Linear + GitHub (no factory) if:**
- Team wants full transparency and control over agent reasoning
- No autonomous PR generation needed
- Claude Code's MCP ecosystem is the primary orchestration layer

**Use Production Model only (no tooling) if:**
- Proving the principles before any tooling investment
- Very small team with high discipline
- Evaluating PDLC before committing budget

---

## Related Documents

- [Framework-Overview.md](../02-Framework/Framework-Overview.md) — Two-layer model (principles vs. implementation)
- [Strategic-Positioning.md](Strategic-Positioning.md) — Competitive analysis and objection handling
- [System-Constraints.md](../02-Framework/System-Constraints.md) — What goes in the guardrails/production bible
- [Cap-5-Execution.md](../02-Framework/Cap-5-Execution.md) — Execution patterns including think/do separation

---

**Last Updated**: February 26, 2026
**Audience**: Architects, coaches, platform engineers
**Reading Time**: 15 minutes
