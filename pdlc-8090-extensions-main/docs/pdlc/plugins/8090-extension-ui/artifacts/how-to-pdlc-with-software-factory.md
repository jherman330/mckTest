# How-to PDLC with Software Factory (8090.ai)

A Playwright action map for driving the full Product Development Lifecycle
through the 8090 Software Factory web UI.

**Sources**: 8090.ai official docs, learn guides, blueprint/work-order writing guides,
and Ry Walker Research analysis. Ranked and synthesized from the top 10 most
actionable documentation pages (March 2026).

---

## Table of Contents

1. [Platform Overview](#platform-overview)
2. [End-to-End PDLC Flow Diagram](#end-to-end-pdlc-flow-diagram)
3. [Module 1: Organization & Project Setup](#module-1-organization--project-setup)
4. [Module 2: Refinery (Requirements)](#module-2-refinery-requirements)
5. [Module 3: Foundry (Blueprints)](#module-3-foundry-blueprints)
6. [Module 4: Planner (Work Orders)](#module-4-planner-work-orders)
7. [Module 5: Validator (Feedback Loop)](#module-5-validator-feedback-loop)
8. [Cross-Module Sync Workflows](#cross-module-sync-workflows)
9. [Agent Integration](#agent-integration)
10. [Screen Reference Index](#screen-reference-index)

---

## Platform Overview

Software Factory is an AI-native SDLC orchestration platform with four core modules:

```
Refinery --> Foundry --> Planner --> Validator
(What)       (How)       (Do)        (Verify)
```

| Module      | Purpose                                      | Primary Artifact        |
|-------------|----------------------------------------------|------------------------|
| **Refinery**  | Define product requirements (PRD)            | Requirements Documents |
| **Foundry**   | Translate requirements into technical specs  | Blueprints             |
| **Planner**   | Break specs into executable tasks            | Work Orders            |
| **Validator** | Capture user feedback, close the loop        | Feedback Items/Tickets |

**Key Concept**: A Knowledge Graph connects all artifacts across modules.
Changes in one module propagate alerts downstream.

---

## End-to-End PDLC Flow Diagram

```mermaid
flowchart LR
    subgraph Setup["1. Setup"]
        A["Create Org"] --> B["Create Project"]
        B --> C["Connect Repo<br/>(optional)"]
        B --> D["Upload Artifacts<br/>(optional)"]
    end

    subgraph Refinery["2. Refinery"]
        E["Initialize Requirements"] --> F["Define Product Context<br/>(Q&A)"]
        F --> G["Create Feature<br/>Requirements"]
        G --> H["Review &<br/>Version"]
    end

    subgraph Foundry["3. Foundry"]
        I["Select Template"] --> J["Fill Foundation<br/>Blueprints"]
        J --> K["Fill Feature<br/>Blueprints"]
        K --> L["Sync with<br/>Requirements"]
    end

    subgraph Planner["4. Planner"]
        M["Extract Work Orders<br/>from Blueprints"] --> N["Organize into<br/>Phases"]
        N --> O["Assign &<br/>Sequence"]
        O --> P["Execute via<br/>agent"]
    end

    subgraph Validator["5. Validator"]
        Q["Collect Feedback<br/>(API)"] --> R["Enrich &<br/>Categorize"]
        R --> S["Generate<br/>Tickets"]
        S --> T["Flow back to<br/>Refinery/Planner"]
    end

    Setup --> Refinery --> Foundry --> Planner --> Validator
    Validator -.->|"feedback loop"| Refinery
```

---

## Module 1: Organization & Project Setup

### Screen: Sign-In / Organization Selection

```
URL: https://app.8090.ai/  (or org-specific URL)
```

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Sign in | SSO / Email form | `button:has-text("Sign In")` | credentials |
| Create new org | "Create Organization" button | `button:has-text("Create")` | org name |
| Join existing org | Invitation link | N/A (email link) | invite code |

### Screen: Project Overview Dashboard

```
URL: https://app.8090.ai/{org}/projects
```

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Create project | "Start New Project" button | `button:has-text("Start New Project")` | project name |
| Open project | Project card/row | `[data-project-id]` or project name link | click |

### Screen: Integrations (Repository Connection)

```
Navigation: Project > Settings > Integrations
```

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Install GitHub App | "Install Github App" button | `button:has-text("Install Github App")` | GitHub OAuth flow |
| Enter repo URL | Repository URL input | `input[placeholder*="repository"]` | `https://github.com/org/repo` |
| Authorize | "Authorize" button | `button:has-text("Authorize")` | click |

**State indicators**: "Indexing in progress" confirmation message after authorization.

### Screen: Artifacts Upload

```
Navigation: Project > Artifacts
```

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Upload file | Upload area / button | `button:has-text("Upload")` or drop zone | file path(s) |
| View artifact | Artifact list item | artifact name link | click |

---

## Module 2: Refinery (Requirements)

### Navigation

```
Module Selector (top-left) > Refinery
URL pattern: https://app.8090.ai/{org}/{project}/refinery
```

### Refinery Screen Layout

```
+--------------------------------------------------+
|  Module Selector  |  Project Name  |  User Menu   |
+-------------------+------------------------------+
|                   |                              |
|  Document         |  Document Editor             |
|  Outline Panel    |  (Rich Markdown)             |
|  (left sidebar)   |                              |
|                   |                              |
|  - Product        |  +------------------------+  |
|    Overview       |  | Document Content       |  |
|  - Technical      |  |                        |  |
|    Requirements   |  |                        |  |
|  - Feature A      |  +------------------------+  |
|  - Feature B      |  |                        |  |
|  + New Feature    |  | Agent Chat Panel       |  |
|                   |  | (right side/bottom)    |  |
+-------------------+------------------------------+
```

### Document Types

| Type | Purpose | Created When |
|------|---------|-------------|
| **Product Overview** | High-level strategic context | Project initialization |
| **Technical Requirements** | Cross-cutting constraints (auth, security, perf) | Project initialization |
| **Feature Requirements** | Per-feature specs with user stories & AC | Explicitly by user/agent |

### Workflow: Initialize Requirements

```mermaid
flowchart TD
    A["Open Refinery"] --> B{"Getting Started<br/>Alert visible?"}
    B -->|Yes| C["Click alert in<br/>Agent Chat Panel"]
    C --> D{"Existing project<br/>or fresh start?"}
    D -->|"Existing"| E["Agent reverse-engineers<br/>from artifacts/code"]
    D -->|"Fresh"| F["Agent asks Q&A:<br/>business problem,<br/>current solution,<br/>target users"]
    E --> G["Agent drafts<br/>Product Overview"]
    F --> G
    G --> H["Agent proposes<br/>initial feature set"]
    H --> I["User reviews &<br/>refines"]
```

### Screen Actions: Refinery

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Switch to Refinery | Module selector dropdown | `[data-module="refinery"]` or dropdown with "Refinery" | click |
| Open document | Document name in sidebar | sidebar list item | click |
| Create feature requirement | "+" or "New Feature" in sidebar | `button:has-text("New Feature")` or `+` icon | feature name |
| Edit document | Document editor area | rich text editor container | text input |
| Engage agent (Getting Started) | Alert in agent chat panel | alert banner in chat panel | click |
| Ask agent question | Chat input field | `textarea` or `input` in chat panel | question text |
| Accept agent suggestion | Accept/Apply button on suggestion | `button:has-text("Accept")` or `button:has-text("Apply")` | click |
| Reject agent suggestion | Reject/Dismiss button | `button:has-text("Reject")` or `button:has-text("Dismiss")` | click |
| Import document | Import button | `button:has-text("Import")` | `.docx` or `.md` file |
| Export document | Export button/menu | `button:has-text("Export")` | format selection (pdf/docx/md) |
| View version history | Version history control | version/history icon or menu | click |
| Compare versions | Version comparison | compare control | select two versions |

### Agent Chat Panel Actions (Refinery)

| Agent Action | How to Trigger | Expected Behavior |
|-------------|---------------|-------------------|
| Initialize from artifacts | "Getting Started" alert | Agent analyzes uploaded artifacts, drafts PRD |
| Start fresh Q&A | "Getting Started" alert | Agent asks structured questions about business problem |
| Draft feature requirement | "Create a feature for [X]" in chat | Agent creates new feature doc with standard outline |
| Review for gaps | "Review this document" in chat | Agent flags ambiguity, gaps, conflicts as comments |
| Answer question | Free-form question in chat | Agent answers with references to source content |
| Suggest feature reorganization | "Should we split/merge features?" | Agent proposes structural changes, awaits confirmation |

---

## Module 3: Foundry (Blueprints)

### Navigation

```
Module Selector (top-left) > Foundry
URL pattern: https://app.8090.ai/{org}/{project}/foundry
```

### Foundry Screen Layout

```
+--------------------------------------------------+
|  Module Selector  |  Project Name  |  User Menu   |
+-------------------+------------------------------+
|                   |                              |
|  Blueprint        |  Blueprint Editor            |
|  Outline Panel    |  (Rich Markdown + Mermaid)   |
|  (left sidebar)   |                              |
|                   |  +------------------------+  |
|  FOUNDATIONS       |  | Blueprint Content      |  |
|  - Tech Stack     |  | - component blocks     |  |
|  - Security       |  | - model blocks         |  |
|  SYSTEM DIAGRAMS  |  | - relationship prose    |  |
|  - Architecture   |  | - Mermaid diagrams     |  |
|  - Data Flow      |  +------------------------+  |
|  FEATURES         |  |                        |  |
|  - Feature A      |  | Agent Chat Panel       |  |
|  - Feature B      |  | - Edit suggestions     |  |
|  + New Blueprint  |  | - Drift alerts         |  |
|                   |  | - Q&A                  |  |
+-------------------+------------------------------+
```

### Blueprint Types

| Type | Category | Purpose | Example |
|------|----------|---------|---------|
| **Container Blueprint** | Foundation | C4 container: deployable unit | API Server, Client App |
| **Component Blueprint** | Foundation | Reusable system capability | Auth & Session Management |
| **System Diagram** | Foundation | Visual architecture/data flow | System Architecture ERD |
| **Feature Blueprint** | Feature | Per-feature technical plan | Checkout Feature |

### Workflow: Initialize Foundry

```mermaid
flowchart TD
    A["Open Foundry"] --> B["Select Template"]
    B --> C{"Template type?"}
    C -->|"Common"| D["Platform-provided<br/>standard template"]
    C -->|"Organization"| E["Admin-created<br/>internal template"]
    D --> F["Template creates scaffolding:<br/>Foundations + System Diagrams<br/>+ Feature Blueprint outlines"]
    E --> F
    F --> G["Fill Foundation Blueprints<br/>(tech stack, arch principles,<br/>security, deployment)"]
    G --> H["Pick a Feature Blueprint"]
    H --> I["Work with Foundry Agent<br/>(Quick Q&A)"]
    I --> J["Agent drafts blueprint<br/>with component blocks,<br/>models, diagrams"]
    J --> K["User reviews &<br/>accepts/rejects edits"]
```

### Screen Actions: Foundry

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Switch to Foundry | Module selector dropdown | `[data-module="foundry"]` or "Foundry" in dropdown | click |
| Select template | Template selection dialog | template card/radio | click template, confirm |
| Open blueprint | Blueprint name in sidebar | sidebar list item | click |
| Edit blueprint | Blueprint editor area | rich text editor | text/markdown input |
| Create new blueprint | "+" in sidebar | `button` or `+` icon near category header | blueprint name + type |
| Accept agent edit | Accept on color-coded diff | `button:has-text("Accept")` on diff block | click |
| Reject agent edit | Reject on diff | `button:has-text("Reject")` on diff block | click |
| Quick Q&A with agent | "Quick Q&A" action in chat | chat panel action button | follow guided questions |
| View drift alerts | Alert banner in agent panel | alert/notification area | click to engage |
| Resolve drift | Engage drift alert | alert interaction | follow guided workflow |

### Agent Chat Panel Actions (Foundry)

| Agent Action | How to Trigger | Expected Behavior |
|-------------|---------------|-------------------|
| Draft blueprint content | "Write the [section] for this blueprint" | Agent generates component blocks, prose, diagrams |
| Generate Mermaid diagram | "Create a system diagram for [X]" | Agent produces Mermaid code embedded in blueprint |
| Review for gaps | "Review this blueprint" | Agent flags issues as comments with summary |
| Answer architecture question | Free-form question | Agent responds with references across all blueprints |
| Sync with requirements | Drift alert engagement | Agent explains discrepancy, suggests updates |
| Search codebase | "Search the code for [pattern]" | Agent uses code search sub-agent |

### Blueprint Syntax Quick Reference

```markdown
<!-- Component Block -->
```component
name: OrderLifecycleService
container: API Server
responsibilities:
    - Creating and managing `CustomerOrder` lifecycle
    - Validating `CheckoutRequest` inputs
    - Publishing `OrderCreated` events
```

<!-- Model Block -->
```model
name: CustomerOrder
store: Postgres
description: Canonical order model for checkout and fulfillment.
fields:
    - id: UUID (required)
    - status: Draft | Placed | Shipped | Delivered (required)
    - total_amount: decimal (required)
constraints:
    - unique order_number
    - total_amount is non-negative
```

<!-- Mentions -->
`#ComponentName`  -- runtime component reference
`ElementName`     -- data shape / contract reference
@DocumentName     -- platform entity reference
```

---

## Module 4: Planner (Work Orders)

### Navigation

```
Module Selector (top-left) > Planner
URL pattern: https://app.8090.ai/{org}/{project}/planner
```

### Planner Screen Layout

```
+------------------------------------------------------------+
|  Module Selector  |  Project Name  |  User Menu   |
+-------------------+------------------------------+
|                   |                                        |
|  Work Order       |  Table View                            |
|  Outline Panel    |  +----------------------------------+  |
|  (left sidebar)   |  | Search | Filters | Group By      |  |
|                   |  +----------------------------------+  |
|  - WO-001         |  | # | Title | Status | Phase |     |  |
|  - WO-002         |  |   |       | Assign | Type  |     |  |
|  - WO-003         |  +----------------------------------+  |
|  + New WO         |  | WO-001 | Setup... | Ready | P1  |  |
|                   |  | WO-002 | Auth ... | Backlog| P1 |  |
|                   |  | WO-003 | API  ... | Done  | P2  |  |
|                   |  +----------------------------------+  |
|                   |                                        |
|                   |  Agent Chat Panel (collapsible)        |
+-------------------+----------------------------------------+
```

### Work Order Detail Panel

```
+--------------------------------------------------+
|  WO-{number}: {Title}                    [Status] |
+--------------------------------------------------+
|  Assignee: [dropdown]   Phase: [dropdown]         |
|  Feature: [link]        Blueprint: [link]         |
+--------------------------------------------------+
|  Description (rich text editor)                   |
|  - Purpose                                        |
|  - Acceptance Criteria                            |
|  - Out of Scope                                   |
+--------------------------------------------------+
|  Implementation Plan (collapsible)                |
|  - File: path/to/file.py                         |
|    Action: modify                                 |
|    Description: Add auth middleware               |
+--------------------------------------------------+
|  Activity & Comments                              |
|  - [timestamp] Status changed to Ready            |
|  - [timestamp] User comment: "Need clarification" |
+--------------------------------------------------+
```

### Work Order Statuses

```mermaid
stateDiagram-v2
    [*] --> Backlog
    Backlog --> Ready : Assign + sequence
    Ready --> In_Progress : Developer picks up
    In_Progress --> In_Review : Work complete
    In_Review --> Completed : Reviewed & approved
    In_Review --> In_Progress : Changes requested
    Completed --> [*]
```

### Workflow: Extract and Manage Work Orders

```mermaid
flowchart TD
    A["Open Planner"] --> B{"Work orders<br/>exist?"}
    B -->|No| C["Configure extraction<br/>strategy in Settings"]
    C --> D["Click 'Extract Work Orders'<br/>in agent chat"]
    D --> E["Agent reads blueprints<br/>+ requirements"]
    E --> F["Agent proposes<br/>work orders"]
    F --> G["User reviews &<br/>accepts/modifies"]
    B -->|Yes| H["View Table View"]
    G --> H
    H --> I["Group by Phase"]
    I --> J["Drag & drop to<br/>sequence within phases"]
    J --> K["Assign work orders<br/>to team members"]
    K --> L["Set statuses to Ready"]
    L --> M["Connect coding agent"]
```

### Screen Actions: Planner

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Switch to Planner | Module selector dropdown | `[data-module="planner"]` or "Planner" in dropdown | click |
| Extract work orders | "Extract Work Orders" in agent chat | chat panel action button | click, review proposals |
| Create work order manually | "+" in sidebar/outline | `button` or `+` control | fill creation form |
| Open work order detail | Work order row in table | table row or sidebar item | click |
| Change status | Status dropdown in detail/table | `select` or status badge dropdown | select new status |
| Change phase | Phase column dropdown | inline phase dropdown | select phase number |
| Assign work order | Assignee dropdown | assignee selector | select team member |
| Drag to reorder | Work order row | drag handle on row | drag & drop |
| Drag to different phase | Work order row | drag handle | drop into phase group |
| Search work orders | Search input above table | `input[type="search"]` or search field | search text |
| Filter by status | Filter controls | filter dropdown/chips | select status |
| Filter by assignee | Filter controls | filter dropdown | select assignee |
| Filter by phase | Filter controls | filter dropdown | select phase |
| Update implementation plan | "Update with AI" in WO detail | update button in impl plan section | click |

### Agent Chat Panel Actions (Planner)

| Agent Action | How to Trigger | Expected Behavior |
|-------------|---------------|-------------------|
| Extract work orders | "Extract Work Orders from Blueprints" action | Agent reads blueprints, proposes WOs |
| Phase planning | "Phase Planning" action | Agent proposes phase assignments for unassigned WOs |
| Batch edit | "Move these to Phase 2 and set Ready" | Agent bulk-updates multiple WOs |
| Refine implementation plan | "Update with AI" on WO detail | Agent rewrites plan using codebase patterns |
| Create work order | "Create a work order for [X]" | Agent drafts WO with title, description, plan |
| Update from blueprints | Blueprint-change alert engagement | Agent flags outdated WOs, suggests updates |

### Work Order Fields Reference

| Field | Location | Input Type | Values |
|-------|----------|-----------|--------|
| Title | Detail header | text input | free text |
| Status | Detail header / table column | dropdown | Backlog, Ready, In Progress, In Review, Completed |
| Assignee | Detail metadata | dropdown | team members |
| Phase | Detail metadata / table column | dropdown | Phase 1, 2, 3, ... |
| Description: Purpose | Description section | rich text | free text |
| Description: Acceptance Criteria | Description section | rich text | bullet list |
| Description: Out of Scope | Description section | rich text | bullet list |
| Implementation Plan | Collapsible section | structured list | file path, action (create/modify/delete), description |
| Blueprint link | Metadata / Knowledge Graph | auto-linked | blueprint reference |
| Requirements link | Metadata / Knowledge Graph | auto-linked | requirement reference |
| Comments | Activity section | text input | free text + attachments |

---

## Module 5: Validator (Feedback Loop)

### Navigation

```
Module Selector (top-left) > Validator
URL pattern: https://app.8090.ai/{org}/{project}/validator
```

### Validator Screen Layout

```
+--------------------------------------------------+
|  Module Selector  |  Project Name  |  User Menu   |
+-------------------+------------------------------+
|                   |                              |
|  Validator Inbox                                 |
|  +----------------------------------------------+
|  | Search | Filters | Priority | Category       |
|  +----------------------------------------------+
|  | Score | Feedback Summary | Category | Tags   |
|  |  85   | Checkout broken  | Bug      | high   |
|  |  72   | Add dark mode    | Feature  | medium |
|  |  45   | Slow load on..   | Perf     | low    |
|  +----------------------------------------------+
|                                                  |
|  Feedback Detail (on selection)                  |
|  - User report text                              |
|  - Device/browser context                        |
|  - Recent code changes                           |
|  - Generated ticket link                         |
+--------------------------------------------------+
```

### Workflow: Feedback Loop

```mermaid
flowchart LR
    A["User reports issue<br/>(via API integration)"] --> B["Validator captures<br/>with context"]
    B --> C["AI categorizes:<br/>Bug / Feature / Perf"]
    C --> D["Score assigned<br/>(priority)"]
    D --> E{"Critical?"}
    E -->|Yes| F["Slack alert<br/>to team"]
    E -->|No| G["Appears in<br/>Validator Inbox"]
    F --> G
    G --> H["AI generates<br/>GitHub/Jira ticket"]
    H --> I["Task flows to<br/>Planner / Refinery"]
```

### Screen Actions: Validator

| Action | UI Element | Playwright Selector Hint | Input |
|--------|-----------|--------------------------|-------|
| Switch to Validator | Module selector | `[data-module="validator"]` or dropdown | click |
| View inbox | Inbox table/list | main content area | browse |
| Filter by category | Category filter | filter dropdown | Bug/Feature/Performance |
| Filter by priority | Priority filter | filter dropdown/slider | High/Medium/Low |
| Search feedback | Search input | `input[type="search"]` | search text |
| Open feedback detail | Feedback row | list/table row | click |
| Generate ticket | "Create Ticket" action | `button:has-text("Create")` or auto-generated | click |
| Configure App Key | Settings / Integrations | settings area | generate/copy key |
| Configure Slack webhook | Settings | webhook URL input | paste Slack webhook URL |

### API Integration (for collecting feedback)

```javascript
// One-line integration in your deployed app
fetch('https://api.8090.ai/v1/feedback', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer sf-int-xxxxx',  // App Key
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    message: 'Checkout button broken on Safari',
    context: {
      browser: navigator.userAgent,
      url: window.location.href
    }
  })
});
```

---

## Cross-Module Sync Workflows

### Drift Detection Flow

```mermaid
flowchart TD
    A["Code pushed to<br/>indexed branch"] --> B["Foundry detects<br/>code vs blueprint drift"]
    B --> C["Alert surfaces in<br/>Foundry Agent Panel"]
    C --> D["User engages alert"]
    D --> E["Agent explains<br/>discrepancy"]
    E --> F{"Update blueprint<br/>or revert code?"}
    F -->|"Update blueprint"| G["Agent suggests<br/>blueprint edits"]
    F -->|"Revert code"| H["User reverts<br/>in codebase"]
    G --> I["User accepts/rejects<br/>diff suggestions"]

    J["PRD updated<br/>in Refinery"] --> K["Foundry detects<br/>requirements drift"]
    K --> C

    L["Blueprint updated<br/>in Foundry"] --> M["Planner detects<br/>work order drift"]
    M --> N["Alert in Planner<br/>Agent Panel"]
    N --> O["Agent suggests<br/>WO updates"]
    O --> P["User reviews &<br/>applies"]
```

### Sync Alert Types

| Alert Source | Detected In | Trigger | Resolution |
|-------------|-------------|---------|------------|
| Code change | Foundry | Code pushed to indexed branch | Update blueprint or revert code |
| PRD update | Foundry | Requirements changed in Refinery | Update feature blueprint |
| Foundation update | Foundry | Foundation blueprint changed | Check feature blueprint conflicts |
| Blueprint update | Planner | Blueprint heavily edited | Create new WOs or update existing |
| New blueprint | Planner | Blueprint newly completed | Extract work orders |

---

## Agent Integration

Coding agents sync with Software Factory through the project’s **REST API client**
(`8090-extension-ui` plugin). Use that client for work orders, blueprints,
requirements, artifacts, and identity checks — not a separate protocol layer.

### Setup Flow

```mermaid
flowchart TD
    A["Open Planner"] --> B["Open Agent Connection"]
    B --> C["Agent Connection<br/>dialog opens"]
    C --> D{"Agent type?"}
    D -->|"One-click support"| E["Click 'Install'<br/>for agent"]
    D -->|"Manual setup"| F["Follow harness docs<br/>for plugin / REST auth"]
    E --> G["Complete agent setup"]
    F --> G
    G --> H["Connection status:<br/>Connected"]
    H --> I["Agent uses REST client<br/>for 8090 operations"]
```

---

## Screen Reference Index

Quick lookup for Playwright automation targeting.

### Global Navigation Elements

| Element | Location | Selector Hint |
|---------|----------|---------------|
| Module selector | Top-left | dropdown/select with module names |
| Project name | Top center | project title element |
| User menu | Top-right | avatar/user icon |
| Agent chat panel | Right side or bottom | collapsible panel |
| Agent chat input | Bottom of agent panel | `textarea` or `input` in chat |
| Agent action buttons | Agent panel | action chips/buttons |

### Per-Module Key Screens

| Module | Screen | Key Elements |
|--------|--------|-------------|
| **Setup** | Project Overview | "Start New Project" button, project cards |
| **Setup** | Integrations | "Install Github App", repo URL input, "Authorize" |
| **Setup** | Artifacts | Upload area, artifact list |
| **Setup** | Project Settings | Extraction strategy, Refinery template config |
| **Refinery** | Document List | Sidebar with document tree (Overview, Technical, Features) |
| **Refinery** | Document Editor | Rich text editor, version history, import/export |
| **Foundry** | Template Selection | Template cards/options on first init |
| **Foundry** | Blueprint List | Sidebar with Foundations, System Diagrams, Features |
| **Foundry** | Blueprint Editor | Rich text + Mermaid support, diff suggestions |
| **Planner** | Table View | Searchable/filterable/groupable table of WOs |
| **Planner** | Work Order Detail | Status, assignee, phase, description, impl plan, activity |
| **Planner** | Agent Connection Dialog | Agent selection, install / harness setup |
| **Validator** | Inbox | Filterable list of feedback items with scores |
| **Validator** | Feedback Detail | Report text, context, generated ticket link |
| **Validator** | Settings | App Key generation, Slack webhook config |

### Common UI Patterns

| Pattern | Behavior | Playwright Note |
|---------|----------|-----------------|
| Agent edit suggestion | Color-coded diff in editor | Look for diff container with Accept/Reject buttons |
| Drift alert | Banner in agent panel | Alert/notification element, click to engage |
| Inline dropdown | Click to edit in table | Dropdown appears on click in table cell |
| Drag & drop reorder | Resequence within phase groups | Drag handle on table rows when grouped by Phase |
| Version history | Side panel or modal | Triggered from toolbar/menu in document editors |
| Modal dialog | Confirmation/creation forms | Dialog/modal overlay with form fields |
| Toast notification | Success/error feedback | Transient notification element |

---

## Appendix: Ranked Source URLs

The following 10 sources (from 60+ search results) provided the most actionable
screen-level and workflow information for this guide:

| Rank | URL | Content Value |
|------|-----|---------------|
| 1 | `8090.ai/docs/modules/planner` | Full work order lifecycle, agent setup, agent actions |
| 2 | `8090.ai/docs/modules/foundry` | Blueprint types, editor workflow, drift sync |
| 3 | `8090.ai/docs/modules/refinery` | Requirements workflow, document types, agent Q&A |
| 4 | `8090.ai/docs/general/quickstart` | End-to-end 8-step walkthrough |
| 5 | `8090.ai/docs/opinions/blueprint-writing-guide` | Blueprint syntax spec (SOFA-BWS) |
| 6 | `8090.ai/docs/modules/validator` | Feedback API, inbox, ticket generation |
| 7 | `8090.ai/docs/general/introduction` | Platform overview, module summaries |
| 8 | `8090.ai/learn/general/quickstart` | Learn version of quickstart (mirrors docs) |
| 9 | `8090.ai/learn/modules/foundry` | Foundry tutorial walkthrough |
| 10 | `rywalker.com/research/8090-extension-ui` | Independent analysis, pricing, competitive context |
