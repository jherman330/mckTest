# Gherkin for PDLC: Writing Executable Acceptance Criteria

**TL;DR**: Use BDD Features and Gherkin Scenarios to write unambiguous, executable acceptance criteria. Prevents hallucination, enables test automation, locks intent.

**Reading Time**: 25 minutes

---

## Why Gherkin in PDLC

**Gherkin** = Structured language for writing acceptance criteria that both humans and machines can read.

**In PDLC context**:
- **Intent locked**: Unambiguous specifications prevent agent hallucination
- **Test-first ready**: Scenarios become automated tests (Cucumber, SpecFlow, Behave)
- **Executable blueprints**: Gherkin scenarios ARE the specification
- **Sync verification**: Scenarios verify code matches intent

**The PDLC flow**:
```
PRD → Gherkin Features → Blueprint → Work Orders → Code → Tests verify scenarios
```

---

## Gherkin Structure

### Feature Files

**Features** group related scenarios around a capability.

**Template**:
```gherkin
Feature: [Brief capability name]

  [2-3 sentence description explaining business value]

  Background:
    [Setup steps common to all scenarios in this feature]

  Scenario: [Specific behavior in active voice]
    Given [precondition]
    When [action]
    Then [expected outcome]
```

**Example**:
```gherkin
Feature: Pull Request Dashboard Filter

  Managers need to filter PRs by status to focus on what needs attention.
  Filters persist across sessions to maintain manager context.

  Background:
    Given I am logged in as a manager
    And my team has the following PRs:
      | Title           | Status   | Age |
      | Add auth        | Draft    | 1   |
      | Fix bug #123    | Ready    | 5   |
      | Update docs     | Approved | 2   |
      | Refactor DB     | Blocked  | 8   |

  Scenario: Filter by Ready status
    When I select "Ready for Review" from the filter dropdown
    Then I see only PRs with "Ready" status
    And I see "Ready for Review (1)" as the filter label
    And the table shows 1 row

  Scenario: Filter persists after page refresh
    Given I have selected "Blocked" filter
    When I refresh the page
    Then the "Blocked" filter is still selected
    And I see only blocked PRs
```

---

## Given/When/Then Pattern

### Given (Preconditions)

**Sets up context** before the action.

**Rules**:
- Describe state, not actions (use "I am", "there is", "the system has")
- Can have multiple Given steps
- Use Background for setup common to all scenarios

**Good**:
```gherkin
Given I am logged in as an admin
Given the user "john@example.com" exists
Given the database has 50 pending PRs
```

**Bad**:
```gherkin
Given I click the login button          # This is an action (use When)
Given the system should show a message  # This is an outcome (use Then)
```

---

### When (Actions)

**Triggers the behavior** being tested.

**Rules**:
- One primary action per scenario (keeps scenarios atomic)
- Use active voice, imperative
- Be specific about what happens

**Good**:
```gherkin
When I click "Submit"
When I enter "invalid-email" in the email field
When the API returns a 404 error
```

**Bad**:
```gherkin
When I submit the form successfully  # "Successfully" is an outcome, not action
When I do some stuff                 # Too vague
```

---

### Then (Outcomes)

**Asserts expected results**.

**Rules**:
- Observable outcomes only (what user sees or system does)
- Can have multiple Then steps
- Use "And" for readability

**Good**:
```gherkin
Then I see "Email is required" error message
Then the PR status changes to "Approved"
Then an email is sent to the PR author
And the email subject is "PR #123 approved"
```

**Bad**:
```gherkin
Then the code should work correctly    # Not observable
Then the user is happy                 # Not measurable
Then the variable x equals 5           # Implementation detail
```

---

## Data Tables

Use **tables** for structured test data.

### Inline Tables

**For setup data**:
```gherkin
Given the following users exist:
  | Name  | Email            | Role    |
  | Alice | alice@co.com     | Admin   |
  | Bob   | bob@co.com       | Manager |
  | Carol | carol@co.com     | User    |
```

### Examples Tables (Scenario Outlines)

**For testing multiple inputs**:
```gherkin
Scenario Outline: Password validation
  When I enter "<password>" in the password field
  Then I see "<message>"

  Examples:
    | password  | message                              |
    | abc       | Password must be at least 8 chars    |
    | 12345678  | Password must include a letter       |
    | abcdefgh  | Password must include a number       |
    | Pass123   | Password accepted                    |
```

**Why**: One scenario definition → 4 test executions. Efficient and comprehensive.

---

## Best Practices

### 1. One Scenario = One Behavior

**Bad** (multiple behaviors):
```gherkin
Scenario: User management
  When I create a user
  Then the user is created
  When I edit the user
  Then the user is updated
  When I delete the user
  Then the user is deleted
```

**Good** (atomic scenarios):
```gherkin
Scenario: Create user
  When I submit the create user form with valid data
  Then the user is created
  And I see "User created successfully"

Scenario: Edit user
  Given user "john@example.com" exists
  When I update the user's name to "John Doe"
  Then the user's name is "John Doe"
  And I see "User updated"

Scenario: Delete user
  Given user "john@example.com" exists
  When I click "Delete" on the user row
  And I confirm the deletion
  Then the user "john@example.com" no longer exists
  And I see "User deleted"
```

**Why**: Atomic scenarios → easier debugging, clearer intent.

---

### 2. Write from User Perspective

**Bad** (implementation details):
```gherkin
Scenario: Database insert
  When the INSERT query executes
  Then the users table has a new row
```

**Good** (user behavior):
```gherkin
Scenario: Create account
  When I submit the signup form with valid details
  Then I see "Account created"
  And I receive a confirmation email
```

**Why**: Specifications describe **what**, not **how**.

---

### 3. Be Specific, Not Vague

**Bad**:
```gherkin
Then the system works correctly
Then I see some data
Then the UI looks good
```

**Good**:
```gherkin
Then I see "Login successful" message
Then the dashboard displays 5 PRs
Then the PR title is "Fix bug #123"
```

**Why**: Specificity prevents agent hallucination.

---

### 4. Avoid Conjunctive Steps

**Bad**:
```gherkin
When I click submit and the API returns success
Then I see a success message and the form clears
```

**Good**:
```gherkin
Given the API will return success
When I click submit
Then I see "Submitted successfully"
And the form is cleared
```

**Why**: Separates preconditions (Given), actions (When), outcomes (Then).

---

### 5. Use Background for Common Setup

**Bad** (duplicated setup):
```gherkin
Scenario: Filter by Draft
  Given I am logged in
  And I am on the dashboard
  When I select "Draft"
  Then I see draft PRs

Scenario: Filter by Ready
  Given I am logged in
  And I am on the dashboard
  When I select "Ready"
  Then I see ready PRs
```

**Good** (DRY with Background):
```gherkin
Background:
  Given I am logged in
  And I am on the dashboard

Scenario: Filter by Draft
  When I select "Draft"
  Then I see draft PRs

Scenario: Filter by Ready
  When I select "Ready"
  Then I see ready PRs
```

---

## Gherkin in the PDLC Workflow

### 1. Intent (PRD Phase)

**Write Features and Scenarios in the PRD**:

```markdown
## User Story 1: Filter PRs by Status

As a manager, I want to filter PRs by status so that I can focus on what needs attention.

### Acceptance Criteria (Gherkin)

```gherkin
Feature: PR Status Filter

  Background:
    Given I am logged in as a manager
    And my team has PRs in all statuses

  Scenario: Filter by Ready status
    When I select "Ready for Review"
    Then I see only PRs with Ready status
    And the count shows "Ready (3)"
```
```

**Why**: Locks intent unambiguously. No room for agent to guess.

---

### 2. Decomposition

**Features map to feature nodes**:

```
Feature: PR Status Filter → Node: "PR-Filter"
  ├─ Scenario: Filter by Ready → Work Order: "Implement Ready filter"
  ├─ Scenario: Persist filter → Work Order: "Add filter persistence"
  └─ Scenario: Count badge → Work Order: "Show count badges"
```

**Each scenario becomes testable work**.

---

### 3. Blueprint

**Gherkin scenarios become acceptance tests in blueprint**:

```markdown
## Acceptance Tests

The following Gherkin scenarios define acceptance:

```gherkin
[Copy scenarios from PRD]
```

## Implementation Notes

- Scenarios run as automated tests (Cucumber/Behave)
- All scenarios must pass before marking work order complete
- No code changes without corresponding scenario
```

**Why**: Blueprint traces to locked intent. No drift.

---

### 4. Work Orders

**Each work order references specific scenarios**:

```markdown
WO-123: Implement Ready filter

Scope: Make this scenario pass:

```gherkin
Scenario: Filter by Ready status
  When I select "Ready for Review"
  Then I see only PRs with Ready status
```

Acceptance:
- [ ] Scenario passes in test suite
- [ ] No other scenarios break
```

**Why**: Atomic work unit with unambiguous definition of done.

---

### 5. Execution

**Agent writes code to make scenario pass**:

1. Agent reads scenario
2. Writes test first (scenario → automated test)
3. Implements code to make test pass
4. Runs scenario → green
5. Commits

**No guessing**. Scenario is the specification.

---

### 6. Sync

**Drift check = Do scenarios still pass?**

```bash
# Run Gherkin scenarios against code
cucumber features/

# If scenarios fail → code drifted from intent
# Fix: Update code to make scenarios pass again
```

**Why**: Scenarios are living documentation. Always reflect current behavior.

---

## Gherkin Anti-Patterns

### ❌ Implementation Details in Scenarios

**Bad**:
```gherkin
Scenario: Database query
  When the SELECT statement executes
  Then the result set contains 5 rows
```

**Fix**: Describe user-observable behavior.

---

### ❌ Testing Multiple Things

**Bad**:
```gherkin
Scenario: Complete user flow
  When I create a user
  And I edit the user
  And I delete the user
  Then everything works
```

**Fix**: One scenario per behavior.

---

### ❌ Vague Outcomes

**Bad**:
```gherkin
Then the system behaves correctly
Then I see the right data
```

**Fix**: Be specific about what's observable.

---

### ❌ UI Automation Details

**Bad**:
```gherkin
When I click the button with id "submit-btn"
Then the div with class "message" contains "Success"
```

**Fix**: Describe user intent, not DOM.
```gherkin
When I submit the form
Then I see "Success" message
```

---

## Domain Examples

### Enterprise IT: Asset Inventory

```gherkin
Feature: Asset Search

  Background:
    Given the following assets exist:
      | Name       | Type   | Status     | Owner |
      | Laptop-123 | Laptop | Deployed   | Alice |
      | Router-456 | Router | Available  | Bob   |
      | Server-789 | Server | Deprecated | Carol |

  Scenario: Search by name
    When I search for "Laptop"
    Then I see 1 result
    And the result shows "Laptop-123"

  Scenario: Filter by status
    When I filter by "Deployed" status
    Then I see 1 result
    And the asset is "Laptop-123"

  Scenario Outline: Invalid search
    When I search for "<query>"
    Then I see "No assets found"

    Examples:
      | query          |
      | XYZ-999        |
      | NonexistentCo  |
```

---

### Oil & Gas: Well Tracker

```gherkin
Feature: Well Status Updates

  Background:
    Given well "WELL-001" has status "Drilling"
    And I am logged in as a field engineer

  Scenario: Update well to producing
    When I change well "WELL-001" status to "Producing"
    And I enter production rate "500 bbl/day"
    Then the well status is "Producing"
    And the production rate is recorded
    And well owner receives notification

  Scenario: Cannot skip safety inspection
    When I try to change status to "Producing"
    And safety inspection is not complete
    Then I see "Safety inspection required"
    And the status remains "Drilling"
```

---

### Financial Services: Trade Reconciliation

```gherkin
Feature: Trade Matching

  Background:
    Given the following trades exist:
      | Trade ID | Broker | Shares | Price  | Status    |
      | T-001    | BAML   | 100    | 150.00 | Pending   |
      | T-002    | GS     | 200    | 75.50  | Matched   |

  Scenario: Auto-match trade
    Given broker "BAML" sends confirmation for trade "T-001"
    And confirmation matches our records
    When the matching engine runs
    Then trade "T-001" status is "Matched"
    And no manual review is required

  Scenario: Manual review for mismatch
    Given broker "BAML" sends confirmation for trade "T-001"
    But confirmation shows 105 shares (we show 100)
    When the matching engine runs
    Then trade "T-001" status is "Review Required"
    And I see "Quantity mismatch: 100 vs 105"
    And the trade is added to review queue
```

---

## Tools and Frameworks

### Test Automation

**Cucumber (JavaScript/TypeScript)**:
```javascript
// features/filter.feature → Gherkin scenarios
// steps/filter.steps.js → Step definitions

Given('I am logged in as a manager', async function() {
  await this.loginAs('manager');
});

When('I select {string}', async function(filter) {
  await this.page.selectFilter(filter);
});

Then('I see only PRs with {string} status', async function(status) {
  const prs = await this.page.getPRs();
  prs.forEach(pr => expect(pr.status).toBe(status));
});
```

**Behave (Python)**:
```python
# features/filter.feature → Gherkin scenarios
# steps/filter.py → Step definitions

@given('I am logged in as a manager')
def step_impl(context):
    context.browser.login_as('manager')

@when('I select "{filter}"')
def step_impl(context, filter):
    context.page.select_filter(filter)

@then('I see only PRs with "{status}" status')
def step_impl(context, status):
    prs = context.page.get_prs()
    assert all(pr.status == status for pr in prs)
```

**SpecFlow (C#/.NET)**:
```csharp
// features/filter.feature → Gherkin scenarios
// steps/FilterSteps.cs → Step definitions

[Given(@"I am logged in as a manager")]
public void GivenIAmLoggedInAsManager()
{
    _context.LoginAs("manager");
}

[When(@"I select ""(.*)""")]
public void WhenISelect(string filter)
{
    _page.SelectFilter(filter);
}

[Then(@"I see only PRs with ""(.*)"" status")]
public void ThenISeeOnlyPRsWithStatus(string status)
{
    var prs = _page.GetPRs();
    Assert.All(prs, pr => Assert.Equal(status, pr.Status));
}
```

---

## Integration with 8090 Software Factory

**Refinery (Intent tool)**:
- Write Gherkin scenarios directly in PRD
- Scenarios lock intent before decomposition

**Foundry (Blueprint tool)**:
- Import scenarios from locked PRD
- Scenarios become acceptance tests in blueprint

**Planner (Work Order tool)**:
- Each work order references specific scenarios
- Work order complete = scenarios pass

**Sync tool**:
- Runs scenarios against code
- Alerts when scenarios fail (drift detected)

---

## Quick Reference

### Gherkin Keywords

| Keyword    | Purpose                          | Example                               |
|------------|----------------------------------|---------------------------------------|
| Feature    | Group related scenarios          | `Feature: PR Dashboard`               |
| Background | Common setup for all scenarios   | `Background: Given I am logged in`    |
| Scenario   | Single behavior test             | `Scenario: Filter by status`          |
| Given      | Precondition (state)             | `Given user "Alice" exists`           |
| When       | Action (trigger)                 | `When I click "Submit"`               |
| Then       | Outcome (assertion)              | `Then I see "Success"`                |
| And        | Additional step (same type)      | `And the form is cleared`             |
| But        | Negative step (same type)        | `But I don't see error message`       |
| Examples   | Data table for Scenario Outline  | `Examples: | input | output |`        |

### Checklist: Good Scenario

- [ ] One behavior per scenario
- [ ] Written from user perspective (not implementation)
- [ ] Specific, observable outcomes
- [ ] No conjunctive steps (split into Given/When/Then)
- [ ] No UI automation details (IDs, classes)
- [ ] Scenario name describes behavior in active voice

---

## Resources

**Official Gherkin Documentation**: https://cucumber.io/docs/gherkin/

**BDD Fundamentals**: https://cucumber.io/docs/bdd/

**Example Feature Files**: See [03-Implementation/Katas/](../../03-Implementation/Katas/) for domain-specific examples

---

**Last Updated**: February 19, 2026
**Audience**: Intent Architects, QA Engineers, Development Teams
**Source**: BDD/TDD best practices, PDLC production implementations
