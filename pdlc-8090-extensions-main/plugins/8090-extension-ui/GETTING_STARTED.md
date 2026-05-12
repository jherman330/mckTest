# Getting Started with 8090-extension-ui

A step-by-step tutorial that walks you through installing, configuring, and
using the 8090 Software Factory plugin to run a full Product Development
Lifecycle from your IDE.

Every example in this guide uses a fictional project called **StreamVault**
— a movie streaming platform — so you can follow along with concrete
prompts and see realistic output at each stage.

---

## Table of Contents

1. [What You'll Learn](#what-youll-learn)
2. [Prerequisites](#prerequisites)
3. [Part 1: Install the Plugin](#part-1-install-the-plugin)
4. [Part 2: Authenticate with 8090](#part-2-authenticate-with-8090)
5. [Part 3: Start Your First Session](#part-3-start-your-first-session)
6. [Part 4: Author Local PDLC Files](#part-4-author-local-pdlc-files)
7. [Part 5: Push Local PDLC Files to 8090](#part-5-push-local-pdlc-files-to-8090)
8. [Part 6: Pull Design Decisions from 8090](#part-6-pull-design-decisions-from-8090)
9. [Part 7: Work with Work Orders](#part-7-work-with-work-orders)
10. [Part 8: Manage Implementation Drift](#part-8-manage-implementation-drift)
11. [Part 9: Chat with the Blueprints Agent](#part-9-chat-with-the-blueprints-agent)
12. [Part 10: Advanced Operations](#part-10-advanced-operations)

---

## What You'll Learn

This guide progresses from simple setup to advanced workflows:

| Part | Difficulty | What You'll Do |
|------|------------|----------------|
| 1–3 | Beginner | Install, authenticate, connect to a project |
| 4–5 | Intermediate | Author feature-scoped local PDLC files, compose and push them to 8090 |
| 6–7 | Intermediate | Pull upstream changes into local PDLC files, fetch and manage work orders |
| 8 | Advanced | Detect implementation drift and push reconciled changes back to 8090 |
| 9 | Advanced | Use the Blueprints Agent from your IDE for architecture Q&A |
| 10 | Advanced | Upload artifacts, rename features, create system diagrams, submit feedback |

### Two Representations, Explicit Sync Policy

The plugin bridges two representations of the same product artifacts:

- **Local PDLC files** in `docs/pdlc/` — feature-scoped markdown files you
  edit, review, and commit alongside your code. Local methodology and
  templates come from `8090-pdlc-artifacts`.
- **8090 documents** — the collaboration representation in Software
  Factory that PMs, architects, and other stakeholders edit in their browser

**Push** writes approved local files or drift updates into 8090. **Pull**
writes selected 8090 content back to local PDLC files. Current sync uses
hash-based planning, snapshots, conflict checks, and explicit approval; it does
not perform automatic inference-driven merges.

This composition/decomposition model is central to everything in this guide.

---

## Prerequisites

Before starting, make sure you have:

- [ ] An [8090 Software Factory](https://8090.ai) account with at least one project
- [ ] Your project URL (looks like `https://factory.8090.ai/project/<uuid>/planner`)
- [ ] **Python 3.10+**
- [ ] **Git**
- [ ] **Node.js** (for collaborative editor sync)
- [ ] **[pass](https://www.passwordstore.org/)** — the Unix password manager

If you don't have `pass` installed:

```bash
# macOS
brew install pass gnupg

# Generate a GPG key if you don't have one
gpg --gen-key

# Initialize pass with your GPG key ID
pass init <your-gpg-id>
```

---

## Part 1: Install the Plugin

Tell your AI coding agent:

```
install plugin 8090-extension-ui
```

The agent reads the plugin-installer skill and runs the installation
script. After installation, the plugin's two skills are symlinked into
your harness config directory and available in every conversation.

### Verify Installation

```
list installed plugins
```

You should see `8090-extension-ui` in the output with its two
skills: **pdlc-8090-sync** and **pdlc-8090-setup**. Install
`8090-pdlc-artifacts` when you also want the authoring skills:
**pdlc-8090-requirements**, **pdlc-8090-blueprints**, and
**pdlc-8090-work-orders**.

---

## Part 2: Authenticate with 8090

The plugin stores all secrets in `pass`. Authentication is a one-time setup
that you run in your terminal (not through the agent — passwords must never
appear in chat).

### Step 1: Log In

Run this in a separate terminal:

```bash
plugins/8090-extension-ui/scripts/auth.py login
```

It prompts for your 8090 email and password (entered via `getpass`, never
echoed). On success, it stores two tokens in `pass`:

| Token | `pass` Path | Lifetime |
|-------|-------------|----------|
| Access token | `pdlc/8090/cognito_token` | 1 hour (auto-refreshed) |
| Refresh token | `pdlc/8090/cognito_refresh_token` | ~30 days |

### Step 2: Verify

```bash
plugins/8090-extension-ui/scripts/auth.py status
```

You should see something like:

```
Token for you@company.com — expires in 58 minutes
Refresh token: present
```

### Refreshing Later

The access token refreshes automatically when it expires (as long as the
refresh token is valid). If your refresh token expires after ~30 days, just
run `auth.py login` again.

---

## Part 3: Start Your First Session

Every conversation with the agent needs to know which 8090 project you're
working on. Project identity is conversation-scoped — each new chat starts
fresh.

### Connect to Your Project

Paste your project URL and tell the agent what you want to do:

```
I'm working on https://factory.8090.ai/project/abcd1234-5678-90ab-cdef-1234567890ab/planner

Run preflight.
```

The agent:
1. Extracts your project UUID from the URL
2. Checks the API contract freshness (guards against upstream breaking
   changes)
3. Verifies your Cognito token from `pass`
4. Runs connectivity probes against the REST API, Git, and Node.js

You'll see output like:

```
Project UUID: abcd1234-5678-90ab-cdef-1234567890ab
Credentials resolved.

Preflight Results:
  REST Client    GREEN   API responds, token valid
  Git            GREEN   git available, root branch: main
  Node.js        GREEN   node available for Yjs sync

Preflight: GREEN. Ready to operate.
```

If any probe shows YELLOW or RED, the agent explains what's wrong and how
to fix it before proceeding.

### Quick Status Check

At any point during a conversation, you can ask:

```
show project
```

```
which project am I connected to?
```

---

## Part 4: Author Local PDLC Files

Now we'll stand up the full set of local PDLC artifacts for StreamVault's
search feature — requirements, blueprint, and work orders — all as local
markdown files before touching 8090.

### The Local PDLC Directory Layout

Local PDLC files live in `docs/pdlc/` with a predictable layout:

```
docs/pdlc/
  pdlc-8090-extensions/
    requirements/
      product-overview/       # Overview docs (business problem, personas)
    blueprints/                  # Feature blueprints
    artifacts/
      foundation/             # Architecture decisions
      system-diagrams/        # System-level diagrams
    plugins/
      <plugin-name>/
        requirements/             # Plugin-scoped requirements
        blueprints/              # Plugin-scoped blueprints
```

Each feature gets one requirements file and one blueprint file, named with
a kebab-case slug of the feature name.

### Step 1: Write Requirements

Tell the agent to author requirements for a feature. It reads your
codebase, gathers context, and drafts a requirements document following
8090 Requirements conventions.

```
Write a requirement for the search feature. StreamVault needs full-text
search across movies and TV shows, with filters for genre, release year,
and rating. Users should see results as they type.
```

The agent:
1. Analyzes your codebase for existing search-related code
2. Checks 8090 for any existing requirements (finds none — fresh project)
3. Drafts a requirements document with REQ-IDs, user stories, and
   acceptance criteria
4. Writes the draft to `.agents/work/` for your review

You'll see a draft like:

```markdown
# Feature: Search

## Summary

Search provides real-time full-text discovery across StreamVault's movie
and TV show catalog. Users type a query and see ranked results immediately,
with the ability to narrow results by genre, release year, and rating.

## Problem

Users currently browse the catalog by scrolling through category rows.
Finding a specific title requires scanning multiple pages with no way to
filter or search directly.

## Functional Requirements

### FR-1: Full-Text Search

The system shall provide full-text search across movie and TV show titles,
descriptions, and cast names. Results shall appear within 300ms of the user
pausing input.

### FR-2: Faceted Filtering

The system shall support filtering search results by genre (multi-select),
release year (range), and rating (minimum threshold).

### FR-3: Typeahead Results

The system shall display ranked results as the user types, updating after
each keystroke pause of 150ms or more.

## Acceptance Criteria

- [ ] AC-SRCH-001.1: Searching for a movie title returns it in the top 3
  results
- [ ] AC-SRCH-001.2: Searching for a cast member returns all titles
  featuring that person
- [ ] AC-SRCH-002.1: Applying a genre filter narrows results to only that
  genre
- [ ] AC-SRCH-002.2: Applying a year range filter excludes titles outside
  the range
- [ ] AC-SRCH-003.1: Results update within 300ms of the last keystroke
```

Review the draft and approve it:

```
Looks good. Save it locally.
```

The agent writes it to `docs/pdlc/plugins/8090-extension-ui/requirements/search.md`.

### Step 2: Write a Blueprint

Blueprints translate requirements into technical designs. The agent reads
the requirement you just created as input context.

```
Write a blueprint for the search feature.
```

The agent:
1. Reads `docs/pdlc/plugins/8090-extension-ui/requirements/search.md` for context
2. Analyzes your codebase architecture (framework, database, patterns)
3. Drafts a blueprint with architecture, data model, API specs, and UI
   implementation details
4. Grounds every design decision in a specific requirement

You'll see a draft with sections like:

```markdown
# Blueprint: Search

## Overview

This blueprint specifies the technical implementation of StreamVault's
search feature, translating the requirements in FR-1 through FR-3 into
a searchable index, API layer, and typeahead UI component.

## Architecture

### Component Interaction

​```mermaid
flowchart TD
    UI[SearchBar Component] --> API[GET /api/search]
    API --> IDX[Search Index]
    IDX --> DB[(Movie Database)]
​```

## Solution Design

### Data Model

### `search_index` Table

...

### API Implementation

#### `GET /api/search`

...

### UI Implementation

...
```

After review:

```
Looks good. Save the blueprint locally.
```

The agent writes it to `docs/pdlc/plugins/8090-extension-ui/blueprints/search.md`.

### Step 3: Plan Work Orders

Work orders decompose the blueprint into atomic, independently executable
units of work.

```
Decompose the search blueprint into work orders.
```

The agent:
1. Reads the blueprint and requirement
2. Applies scoping rules: single responsibility, max 5-7 files, under 45
   minutes of agent time
3. Generates atomic work orders with dependencies

You'll see a plan like:

```
Work Order Plan: Search Feature (4 work orders)

WO-1: Add search index and database migration
  In scope: search_index table, migration script
  Requires: None
  Blocks: WO-2, WO-3

WO-2: Implement search API endpoint
  In scope: GET /api/search, query parsing, index queries
  Requires: WO-1
  Blocks: WO-3

WO-3: Add faceted filtering to search API
  In scope: genre, year, rating filter parameters
  Requires: WO-2
  Blocks: WO-4

WO-4: Build typeahead search UI component
  In scope: SearchBar component, debounced input, result rendering
  Requires: WO-2
  Blocks: None
```

At this point, everything exists as local PDLC files. Nothing has been
sent to 8090 yet.

---

## Part 5: Push Local PDLC Files to 8090

Now we'll compose the local PDLC files into 8090's unified documents. This
is where the plugin shines — it doesn't just copy files over. It reads what
already exists in 8090 (if anything), merges intelligently, and asks for
your approval before writing.

### Push Requirements to 8090

```
Push requirements to refinery.
```

`refinery` remains supported as legacy phrasing for the Requirements surface.

The agent:
1. Scans `docs/pdlc/*/requirements/` for local requirement files
2. Reads the 8090 requirements tree via the REST client
3. Finds no match for "Search" upstream — classifies as a new feature
4. Creates the feature in 8090 (which scaffolds a requirement doc and
   auto-links a blueprint)
5. Composes your local content into the new requirement document
6. Shows you a BEFORE/AFTER diff and asks for approval

```
Push plan:
  [CREATE] feature: Search
    → Creates feature node + scaffolded requirement + linked blueprint
  [UPDATE] requirement: Search (compose local content into 8090)

Approve? [per-artifact]
```

After you approve:

```
Approve the requirement push.
```

The agent writes to 8090 via the REST client. The content appears
immediately in the 8090 Requirements editor.

### Push Blueprints to 8090

```
Push blueprints to foundry.
```

`foundry` remains supported as legacy phrasing for the Blueprints surface.

Same flow — the agent finds the auto-linked blueprint that was created when
the feature was created, composes your local blueprint content into it, and
pushes after approval.

### Push Work Orders to 8090

```
Push work orders to planner.
```

`planner` remains supported as legacy phrasing for the Work Orders surface.

The agent creates each work order in 8090, links them to the Search
blueprint, and sets up the dependency chain.

```
Created 4 work orders in 8090:
  WO-1: Add search index and database migration (backlog, phase 1)
  WO-2: Implement search API endpoint (backlog, phase 1)
  WO-3: Add faceted filtering to search API (backlog, phase 1)
  WO-4: Build typeahead search UI component (backlog, phase 2)
All linked to blueprint: Search
```

### Push Everything at Once

If you prefer a single command, the 8090-sync skill can push all pre-written
local PDLC files in one pass:

```
Push artifacts to 8090.
```

This scans `.agents/work/` and `docs/pdlc/` for files matching 8090
patterns, resolves targets, and pushes with per-artifact approval.

---

## Part 6: Pull Design Decisions from 8090

Your PM just updated the Search requirements in the 8090 web UI — they
added a new requirement for search history. An architect updated the
blueprint with caching decisions. You need to pull those changes into your
local PDLC files.

### Pull Requirements

```
Pull requirements from refinery.
```

The agent:
1. Fetches the full requirements tree from 8090
2. Reads each requirement document
3. Matches 8090 documents to local files by feature title
4. Decomposes the unified 8090 document into feature-scoped local files
5. Diffs the decomposed content against your existing local files
6. Presents the diff for per-file approval

```
Pull plan:
  search.md — 3 additions detected:
    + FR-4: Search History (new requirement from PM)
    + AC-SRCH-004.1: Recent searches displayed on focus
    + AC-SRCH-004.2: Search history clearable by user

  Approve updates to docs/pdlc/plugins/8090-extension-ui/requirements/search.md?
```

After approval, your local file is updated with the new content from 8090.

### Pull Blueprints

```
Pull blueprints from foundry.
```

Same decomposition flow — the agent fetches blueprints from 8090, matches
them to local files, diffs, and presents changes for approval.

```
Pull plan:
  search.md — 2 modifications detected:
    ~ Architecture section: added Redis caching layer (architect's update)
    ~ API Implementation: added cache-aside pattern to GET /api/search

  Approve updates to docs/pdlc/plugins/8090-extension-ui/blueprints/search.md?
```

### Pull Work Orders

```
Pull work orders from planner.
```

The agent fetches all work orders grouped by phase, associates them with
their linked blueprints, and generates feature-scoped plan files.

```
Pull plan:
  search-workorders.md — 1 new work order from upstream:
    + WO-5: Implement search history storage and display (new, backlog)

  Approve writing docs/pdlc/plugins/8090-extension-ui/blueprints/search-workorders.md?
```

---

## Part 7: Work with Work Orders

### Fetch and Browse Work Orders

List all work orders grouped by phase:

```
Show me all the work orders for this project.
```

The agent calls the REST client's `list_work_orders_grouped()` method and
presents the results:

```
Work Orders (5 total, grouped by phase):

Phase 1 (3 items):
  WO-1: Add search index and database migration    [backlog]
  WO-2: Implement search API endpoint               [backlog]
  WO-3: Add faceted filtering to search API          [backlog]

Phase 2 (2 items):
  WO-4: Build typeahead search UI component          [backlog]
  WO-5: Implement search history storage and display [backlog]
```

### Filter Work Orders

```
Show me only the in-progress work orders.
```

```
Show me work orders assigned to me.
```

```
Show me work orders in phase 2.
```

The agent uses the REST client's filtering parameters (`status`,
`assignee`, `phase`) to narrow results.

### Pull a Work Order with Full Context

When you're ready to implement, pull a specific work order. This fetches
the work order plus its entire upstream PDLC chain — the linked requirement
and blueprint — giving you full context.

```
Pull WO-1.
```

```
Source: REST API → project abcd1234-...
Preflight: GREEN | Liveness: verified

Loaded 3 artifacts for WO-1:
  1. [REQ] Search (94 lines)
  2. [BP]  Search (247 lines)
  3. [WO]  WO-1: Add search index and database migration
           (32 lines, impl plan: 2 files)

Context is primed. Ready to implement.
```

The agent now has the full knowledge chain in context — what the feature
requires, how it should be built, and exactly what this work order covers.

### Update Work Order Status

As you work, keep the status current:

```
Set WO-1 to in-progress.
```

The agent calls `set_status(wo_id, "in_progress")` (the per-field setter that replaced the legacy composite `update_work_order()` in v0.35.3).

### Complete a Work Order

After implementation:

```
Mark WO-1 as completed.
```

The agent updates the status and optionally updates the work order
description to reflect what was actually built:

```
Set WO-1 to in-review. Update the description to reflect that the
migration uses a GIN index instead of the B-tree index from the blueprint.
```

### Create a New Work Order

Discovered work during implementation? Create a work order for it without
leaving your IDE:

```
Create a work order: "Add search index monitoring dashboard". It should
track query latency p95 and index size growth. Link it to the Search
blueprint, put it in phase 2.
```

The agent creates the work order via the REST client, links it to the
blueprint, and sets the phase.

---

## Part 8: Manage Implementation Drift

You've been implementing the search feature. The code has diverged from
what the PDLC artifacts describe — you chose Elasticsearch instead of the
PostgreSQL GIN index the blueprint specified, and you added autocomplete
suggestions that weren't in the requirements. This is **implementation
drift**, and the plugin helps you reconcile it.

### Step 1: Inspect Drift (Read-Only)

Start by analyzing the drift without writing anything:

```
Inspect drift.
```

The agent:
1. Computes a three-layer diff against the root branch (committed + staged
   + unstaged changes)
2. Fetches the current PDLC artifacts from 8090
3. Compares your code changes against each artifact
4. Generates per-artifact gap analysis reports

```
Drift Analysis for WO-1 (3 artifacts):

[REQ] Search — 2 findings:
  MISSING: Autocomplete suggestions behavior not captured in requirements
  MISSING: No requirement for Elasticsearch-specific features (fuzzy match)

[BP] Search — 3 findings:
  CONTRADICTION: Blueprint specifies PostgreSQL GIN index, implementation
    uses Elasticsearch
  MISSING: Elasticsearch cluster configuration not documented
  MISSING: Autocomplete suggestion endpoint not specified

[WO] WO-1 — 1 finding:
  SCOPE ADDITION: Search monitoring metrics added (not in original scope)

Reports written to .agents/work/
```

This is safe to run repeatedly — it never writes to 8090.

### Step 2: Review the Gap Analysis

The agent writes detailed reports to `.agents/work/` with BEFORE/AFTER
diffs for each artifact. Review them:

```
Show me the blueprint drift report.
```

The report shows exactly what changed and proposes specific updates:

```
## Blueprint: Search — Drift Report

### Contradiction: Data Store Choice

BEFORE (blueprint):
  "Search uses a PostgreSQL GIN index on the movies table"

AFTER (proposed update):
  "Search uses an Elasticsearch cluster with a movies index.
   Documents are synced from PostgreSQL via a change-data-capture
   pipeline."

### Missing: Autocomplete Endpoint

PROPOSED ADDITION:
  "#### `GET /api/search/suggest`
   Returns autocomplete suggestions based on partial query input..."
```

### Step 3: Push Approved Changes

Once you've reviewed the reports and are satisfied:

```
Push drift.
```

The agent presents each proposed change for per-artifact approval:

```
Push plan (3 artifacts):

  [UPDATE] requirement: Search
    + Add FR-5: Autocomplete Suggestions
    + Add FR-6: Fuzzy Matching
    Role advisory: requirements are typically owned by a requirements author.
    Approve? [y/n]

  [UPDATE] blueprint: Search
    ~ Replace PostgreSQL GIN index with Elasticsearch architecture
    + Add autocomplete suggest endpoint
    + Add Elasticsearch cluster configuration section
    Role advisory: blueprints are typically owned by an architect.
    Approve? [y/n]

  [UPDATE] work_order: WO-1
    ~ Update description to reflect Elasticsearch migration
    Approve? [y/n]
```

Approve the ones you want:

```
Approve all three.
```

The agent:
1. Snapshots the current upstream content (for rollback safety)
2. Validates content against 8090 templates
3. Writes each approved artifact via the REST client
4. Syncs changes to the collaborative editor via Yjs WebSocket
5. Records push receipts for audit

```
Push complete:
  ✓ requirement: Search (HTTP 200)
  ✓ blueprint: Search (HTTP 200)
  ✓ work_order: WO-1 (HTTP 200)

Summary written to .agents/work/20260322_1430-push-summary.md
```

### Alternative: Two-Step Inspect + Apply

If you want to inspect now and push later (maybe after discussing with
your team):

```
Inspect drift.
```

*...review reports, discuss with team...*

```
Apply approved changes from the last inspection.
```

The agent reads the drift reports from `.agents/work/`, validates that
nothing has changed upstream since the inspection (warns if it has), and
pushes only the changes you approve.

### Dry-Run Mode

To see exactly what would be pushed without making any API calls:

```
Preview push.
```

This constructs full request bodies, validates them, checks token expiry
against estimated push duration, and writes a report — but makes zero HTTP
calls.

---

## Part 9: Chat with the Blueprints Agent

The 8090 platform has a built-in Blueprints Agent (legacy: Foundry Agent) that can answer architecture
questions across all your blueprints. The plugin's REST client can talk to
it directly from your IDE via Server-Sent Events (SSE).

### Ask Architecture Questions

```
Ask the Blueprints Agent: "How should search results be ranked? What signals
should we use for relevance scoring?"
```

The agent constructs a chat request and streams the response:

```
Blueprints Agent response:

Based on the Search blueprint, relevance scoring should consider:

1. **Text match quality** — BM25 scoring on title, description, and cast
   fields with boosted weights (title: 3x, description: 1x, cast: 2x)

2. **Popularity signal** — View count from the analytics pipeline can
   serve as a secondary ranking factor

3. **Recency** — Recently added titles should receive a mild boost to
   surface new content

The blueprint's `GET /api/search` endpoint currently specifies a simple
text match. Consider adding a `sort_by` parameter to let users choose
between relevance, popularity, and recency.

[Conversation: conv-abc123 | Model: claude-sonnet]
```

### Blueprint-Scoped Questions

You can scope the conversation to a specific blueprint:

```
Ask the Blueprints Agent about the Search blueprint: "Does the caching
strategy handle cache invalidation when new movies are added?"
```

The agent passes the `blueprint_id` in the request, focusing the Blueprints
Agent's context on that specific blueprint.

---

## Part 10: Advanced Operations

### Upload Artifacts

Upload files (architecture diagrams, test reports, exported docs) to the
8090 Artifacts module:

```
Upload the architecture diagram at docs/arch/search-architecture.png
to 8090.
```

The agent uses the two-step presigned URL flow: register metadata via
REST, then upload the raw file to S3.

For in-memory text content:

```
Upload a text artifact called "search-load-test-results.md" with the
content from .agents/work/load-test-output.md.
```

### Organize Artifacts into Folders

```
Create an artifact folder called "Search Feature" in 8090, then upload
the architecture diagram into it.
```

The agent calls `create_artifact_folder()` first, then passes the
`parent_folder_id` to the upload.

### Rename Artifacts

```
Rename artifact "search-arch-v1.png" to "search-architecture.png".
```

The current 8090 server does not expose an artifact rename endpoint.
The agent reports that limitation instead of attempting a write. Upload a
new artifact with the desired name, then use the web UI if the old artifact
needs to be removed.

### Rename Features

Renaming a feature cascades — it also renames the linked requirement
document and blueprint. The agent warns you before proceeding:

```
Rename feature "Search" to "Content Discovery".
```

```
WARNING: Renaming this feature will also rename:
  - Requirement document: "Search" → "Content Discovery"
  - Blueprint: "Search" → "Content Discovery"

This is a server-side cascade. Continue? [y/n]
```

### Create System Diagrams

Create visual architecture diagrams in 8090 Blueprints:

```
Create a system diagram called "Search Architecture" with a mermaid
diagram showing the flow from the SearchBar UI through the API to
Elasticsearch.
```

The agent constructs the Mermaid diagram, calls `create_system_diagram()`,
and optionally populates the diagram's blueprint with additional markdown
content.

### Submit Feedback

Report bugs or request features for the 8090 platform itself:

```
Report bug: The Blueprints editor loses cursor position when accepting an
agent suggestion while scrolled to the bottom of a long blueprint.
```

The agent calls the Validator feedback API with X-App-Key auth (no Cognito
token needed):

```
Feedback submitted:
  Type: bug
  Priority: medium
  ID: feedback-xyz789
```

---

## Quick Reference: Prompt Cheat Sheet

### Session Management

| What You Want | Say This |
|---------------|----------|
| Connect to a project | `"I'm working on https://factory.8090.ai/project/<uuid>/planner"` |
| Check connectivity | `"preflight"` |
| Show current project | `"show project"` or `"which project"` |

### Authoring (local PDLC files)

| What You Want | Say This |
|---------------|----------|
| Write requirements | `"Write a requirement for the search feature"` |
| Write a blueprint | `"Write a blueprint for the search feature"` |
| Plan work orders | `"Decompose the search blueprint into work orders"` |

### Pushing (Local → 8090)

| What You Want | Say This |
|---------------|----------|
| Push requirements | `"Push requirements to refinery"` |
| Push blueprints | `"Push blueprints to foundry"` |
| Push work orders | `"Push work orders to planner"` |
| Push everything | `"Push artifacts to 8090"` or `"Send to 8090"` |

### Pulling (8090 → Local)

| What You Want | Say This |
|---------------|----------|
| Pull requirements | `"Pull requirements"` or `"Sync requirements down"` |
| Pull blueprints | `"Pull blueprints"` or `"Sync blueprints down"` |
| Pull work orders | `"Pull work orders"` or `"Sync work orders down"` |

### Work Orders

| What You Want | Say This |
|---------------|----------|
| List all work orders | `"Show me all work orders"` |
| Filter by status | `"Show me in-progress work orders"` |
| Pull with full context | `"Pull WO-42"` or `"Load work order 42"` |
| Update status | `"Set WO-42 to in-progress"` |
| Create new | `"Create a work order: <title>"` |

### Drift Management

| What You Want | Say This |
|---------------|----------|
| Analyze drift | `"Inspect drift"` or `"Analyze drift"` |
| Push changes | `"Push drift"` or `"Reflect changes"` |
| Apply from prior inspect | `"Apply approved"` |
| Preview without pushing | `"Preview push"` or `"Push drift --dry-run"` |

### Advanced

| What You Want | Say This |
|---------------|----------|
| Upload a file | `"Upload artifact docs/arch.png to 8090"` |
| Check artifact rename support | `"Rename artifact old-name.md to new-name.md"` |
| Rename a feature | `"Rename feature Search to Content Discovery"` |
| Create a diagram | `"Create system diagram: Search Architecture"` |
| Ask Blueprints Agent | `"Ask the Blueprints Agent: <question>"` |
| Report a bug | `"Report bug: <description>"` |

---

## Troubleshooting

### "API contract is stale"

The plugin compares the current API-tracking version against
`.api-verified-at.json` before each session. If the API has changed since
the endpoints were last verified, it halts to prevent data corruption.

**Fix:** Contact the plugin maintainer to re-verify. If you accept the risk,
delete `.api-verified-at.json` (do not commit this deletion).

### Authentication Failures

**401 Unauthorized** — Your Cognito token expired. Refresh it:

```bash
plugins/8090-extension-ui/scripts/auth.py refresh
```

If the refresh token also expired (~30 days), log in again:

```bash
plugins/8090-extension-ui/scripts/auth.py login
```

**403 Forbidden** — Your Cognito token lacks required permissions.
Re-authenticate:

```bash
plugins/8090-extension-ui/scripts/auth.py login
```

### "No changes detected"

The push protocol requires code changes relative to the root branch. If
you're on the root branch or haven't committed anything, there's nothing
to push.

### Content Not Visible in 8090 Editor

The plugin writes to both the document store (REST) and the collaborative
editor (Yjs WebSocket). If Yjs sync fails, content is saved but may not
appear until you refresh the browser. Verify Node.js is installed.

### Secret Security

The agent never asks you to paste secrets into chat. All credential
operations use `pass` or `getpass`. If you ever see a token in agent
output, report it — the plugin has output redaction filters that should
catch JWTs.

---

## What's Only in the Web UI

Most 8090 functionality is covered by the plugin, but some things require
the browser at [factory.8090.ai](https://factory.8090.ai):

| Capability | Plugin? | Web UI? |
|------------|---------|---------|
| Read/write requirements, blueprints, work orders | Yes | Yes |
| Create features, upload artifacts | Yes | Yes |
| **Delete** anything | No | Yes |
| **Team management** (invite, roles) | No | Yes |
| **Organization settings** and billing | No | Yes |
| **Comments/discussions** on requirements, blueprints, and work orders | Yes | Yes |
| **Kanban drag-and-drop** | No | Yes |
| **Real-time collaborative editing** (multi-user) | No | Yes |
| **Notifications** and activity feeds | Yes | Yes |

---

## Next Steps

You now know how to:

- Install and authenticate with the plugin
- Author feature-scoped local PDLC files
- Push approved local PDLC files or drift updates into 8090
- Pull selected 8090 documents into local PDLC files
- Manage the full work order lifecycle from your IDE
- Detect and reconcile implementation drift
- Chat with the Blueprints Agent for architecture guidance
- Upload artifacts, rename features, create diagrams, and submit feedback

For the full API surface, see the
[README](README.md#components). For the complete skill reference with
protocol details, see each skill's `SKILL.md` file under `skills/`.
