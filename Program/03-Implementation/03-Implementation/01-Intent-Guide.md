# How to Write Machine-Digestible PRDs (Intent Guide)

**TL;DR**: Step-by-step guide to writing PRDs that prevent AI hallucination. Lock intent before decomposition.

**Reading Time**: 20 minutes

---

## When to Use This Guide

Use this when:
- Starting a new feature
- Requirements are unclear
- Stakeholders have different expectations
- You want to prevent agent hallucination

---

## Before You Start This Guide

**This guide assumes the problem is already validated.**

If you're starting from an idea, a stakeholder request, or an assumption — rather than a confirmed customer problem — complete [00-Discovery-Guide.md](00-Discovery-Guide.md) first.

**Discovery exit gate** — pass all five before opening Step 1:
- [ ] Problem confirmed by direct customer evidence (≥5 interviews or strong behavioral signals)
- [ ] Customer segment named (not "users" — the specific segment with this problem)
- [ ] Opportunity statement written ("We've observed [X] in [segment], suggesting [Y]")
- [ ] Solution hypothesis formed ("We believe [Z] will result in [outcome] for [segment]")
- [ ] Priority justified (this is the highest-value opportunity available right now)

**If any check fails**: Return to [00-Discovery-Guide.md](00-Discovery-Guide.md). A clear PRD written on an unvalidated assumption is still a hallucination — it's just one you're confident about.

---

## The 5-Step Process

### **Step 1: Start with the Problem Statement (5 minutes)**

**Don't start with the solution.** Start with the customer problem.

**Template**:
```markdown
## Problem Statement

**Current State**: [What's broken/missing today?]

**Impact**: [Who is affected? How badly?]

**Desired State**: [What does success look like?]

**Success Metrics**: [How will we measure success?]
```

**Example**:
```markdown
## Problem Statement

**Current State**: Managers manually aggregate team status from 5 different tools (Jira, GitHub, Slack, email, Excel). Takes 2 hours per week.

**Impact**: 50 managers × 2 hours/week = 100 hours/week wasted on manual aggregation.

**Desired State**: Managers see aggregated team status in one dashboard. Updates automatically.

**Success Metrics**:
- Time spent on status aggregation: 2 hours/week → 15 minutes/week
- Adoption: 80% of managers use dashboard daily
```

**Why**: Forces clarity on what you're solving before jumping to solutions.

---

### **Step 2: Write User Stories with BDD Scenarios (15 minutes)**

**User stories** describe what users want to do (not how to build it).

**Acceptance criteria** define when the story is complete. **Use Gherkin (BDD) format** for unambiguous, executable specifications.

**Template**:
```markdown
## User Stories

As a [role], I want to [action] so that [outcome].

### Acceptance Criteria (Gherkin)

```gherkin
Feature: [Brief capability name]

  Scenario: [Specific behavior]
    Given [precondition]
    When [action]
    Then [expected outcome]
```
```

**Example**:
```markdown
## User Stories

**Story 1**: As a manager, I want to see my team's PRs at a glance so that I know what's in progress.

### Acceptance Criteria (Gherkin)

```gherkin
Feature: PR Dashboard Overview

  Background:
    Given I am logged in as a manager
    And my team has the following PRs:
      | Title        | Author | Status   | Age |
      | Add auth     | Alice  | Ready    | 5   |
      | Fix bug #123 | Bob    | Draft    | 1   |
      | Update docs  | Carol  | Approved | 2   |

  Scenario: View all team PRs
    When I open the dashboard
    Then I see 3 PRs
    And each PR shows: Title, Author, Status, Age

  Scenario: Highlight old PRs
    When I open the dashboard
    Then PRs older than 3 days are highlighted in yellow
    And "Add auth" is highlighted
    And "Fix bug #123" is not highlighted
```

**Story 2**: As a manager, I want to filter by PR status so that I can focus on what needs attention.

### Acceptance Criteria (Gherkin)

```gherkin
Feature: PR Status Filter

  Background:
    Given I am logged in as a manager
    And I am on the PR dashboard

  Scenario: Filter by Ready status
    When I select "Ready for Review" from the filter dropdown
    Then I see only PRs with "Ready" status
    And I see "Ready for Review (1)" as the filter count

  Scenario: Filter persists after refresh
    Given I have selected "Draft" filter
    When I refresh the page
    Then the "Draft" filter is still selected
    And I see only draft PRs
```
```

**Why BDD/Gherkin?**
- **Unambiguous**: No room for agent to guess what "user-friendly" means
- **Executable**: Scenarios become automated tests (Cucumber, Behave, SpecFlow)
- **Test-first ready**: Write scenario first, then code to make it pass
- **Living documentation**: Scenarios stay in sync with code

**See**: [05-Reference/Gherkin-for-PDLC.md](../../05-Reference/Gherkin-for-PDLC.md) for comprehensive BDD guide with examples, best practices, and anti-patterns.

---

### **Step 3: Define UI Behavior (15 minutes)**

**Describe exactly what happens** when users interact with the feature.

**Template**:
```markdown
## UI Behavior

### [Screen/Component Name]

**What's displayed**:
- [Element 1]: [What it shows]
- [Element 2]: [What it shows]

**User interactions**:
- When user [action] → [What happens]
- When user [another action] → [What happens]

**Edge cases**:
- If [condition] → [What's displayed/what happens]
```

**Example**:
```markdown
## UI Behavior

### Dashboard - PR List

**What's displayed**:
- Table with columns: PR Title, Author, Status, Age, Links
- Filter dropdown at top: All, Draft, Ready, Approved, Blocked
- Count badge on each filter (e.g., "Ready (5)")

**User interactions**:
- When user clicks filter → Table updates to show only matching PRs
- When user clicks PR title → Opens PR in new tab (GitHub)
- When user hovers over age → Tooltip shows exact timestamp

**Edge cases**:
- If no PRs match filter → Show "No PRs found" message
- If PR status unknown → Show "Status: Unknown" in gray
- If API call fails → Show error banner, retry button
```

**Why**: Eliminates ambiguity. Agent knows exactly what to build.

---

### **Step 4: Define Data Model (10 minutes)**

**Specify every field** in the data model.

**Template**:
```markdown
## Data Model

### [Entity Name]

| Field | Type | Required | Validation | Notes |
|-------|------|----------|------------|-------|
| [field] | [type] | Yes/No | [rules] | [notes] |
```

**Example**:
```markdown
## Data Model

### PullRequest

| Field | Type | Required | Validation | Notes |
|-------|------|----------|------------|-------|
| id | UUID | Yes | - | Primary key |
| title | String | Yes | Max 255 chars | PR title from GitHub |
| author | String | Yes | - | GitHub username |
| status | Enum | Yes | Draft, Ready, Approved, Blocked | Derived from GitHub PR state |
| age_days | Integer | Yes | >= 0 | Calculated: today - created_at |
| github_url | URL | Yes | Valid URL | Link to PR on GitHub |
| created_at | Timestamp | Yes | - | When PR was opened |
| updated_at | Timestamp | Yes | - | Last update to PR |
```

**Why**: Agent knows exactly what data to store and how to validate it.

---

### **Step 5: Document Edge Cases and Failure Modes (10 minutes)**

**What happens when things go wrong?**

**Template**:
```markdown
## Edge Cases

### Happy Path
[What happens when everything works]

### Error Conditions
- **If [error]**: [What user sees / what happens]
- **If [another error]**: [What user sees / what happens]

### Performance
- **If [slow condition]**: [What happens]
- **If [timeout]**: [What happens]

### Security
- **Who can access**: [Roles/permissions]
- **What's logged**: [Audit trail requirements]
```

**Example**:
```markdown
## Edge Cases

### Happy Path
- User opens dashboard → Sees PRs within 2 seconds
- User filters by "Ready" → Table updates instantly

### Error Conditions
- **If GitHub API is down**: Show error banner "Unable to load PRs. Retry in 5 minutes." Auto-retry every 5 min.
- **If PR has no author**: Display "Author: Unknown"
- **If created_at is null**: Display "Age: Unknown"

### Performance
- **If team has >100 PRs**: Paginate (25 per page)
- **If API response >5 seconds**: Show loading spinner, timeout after 30 seconds

### Security
- **Who can access**: Only logged-in managers who own the team
- **What's logged**: PR views logged with timestamp, user ID
```

**Why**: Agent doesn't guess. You've specified what to do in every scenario.

---

## The Ambiguity Checklist

Before locking the PRD, ask yourself:

- [ ] **Problem statement is clear**: Anyone can explain what problem this solves
- [ ] **User stories have Gherkin scenarios**: Acceptance criteria written as executable BDD scenarios
- [ ] **Scenarios are atomic**: One behavior per scenario, specific Given/When/Then
- [ ] **UI behavior is explicit**: No "make it user-friendly" vague statements
- [ ] **Data model is complete**: No "TBD" fields
- [ ] **Edge cases documented**: Covered errors, performance, security
- [ ] **No solution constraints**: Describes **what**, not **how**
- [ ] **Success metrics defined**: We'll know if this worked

**If any checkbox is unchecked**: Resolve before locking.

---

## Common Mistakes

### ❌ **"Make it intuitive" (Vague)**

**Fix**: Describe specific behaviors.
- Bad: "Make the dashboard intuitive"
- Good: "Dashboard shows PRs sorted by age (oldest first). User can filter by status."

### ❌ **"Use React" (Solution Constraint)**

**Fix**: Describe what, not how.
- Bad: "Build this using React hooks and Redux"
- Good: "User sees real-time updates when PR status changes"

### ❌ **"We'll figure it out later" (Unresolved Ambiguity)**

**Fix**: Resolve now or prototype first.
- Bad: "Error handling TBD"
- Good: "If API fails, show error banner with retry button"

---

## Example: Complete PRD

**See**: [05-Reference/Work-Order-Examples.md](../../05-Reference/Work-Order-Examples.md) for full PRD examples.

---

## Tools

### **Refinery (8090 Software Factory) - Recommended**

**What it is**: Collaborative PRD tool with AI assistance.

**How to use**:
1. Start with rough problem statement
2. Agent asks clarifying questions
3. Answer questions
4. Agent generates draft PRD
5. Review, refine, lock

**Why use it**: Agent catches ambiguities you miss.

### **Alternative: Markdown Template**

Use the template in this guide. Copy/paste into your favorite editor.

---

## Next Steps

Once PRD is locked:
1. Move to [02-Decomposition-Guide.md](02-Decomposition-Guide.md) to break into feature nodes
2. Use locked PRD as input to decomposition

---

**Last Updated**: February 19, 2026
**Audience**: Intent Architects, Product Managers, teams
**Source**: PDLC Capability Framework, production PRDs
