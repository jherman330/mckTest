# 8090-extension-ui

A plugin that brings [8090 Software Factory](https://8090.ai) into your IDE.
It gives your AI coding agent full read and write access to 8090's PDLC
pipeline — requirements, blueprints, work orders, and artifacts — through
natural language commands and a comprehensive REST API client.

---

## Table of Contents

1. [What is 8090 Software Factory?](#what-is-8090-extension-ui)
2. [What This Plugin Does](#what-this-plugin-does)
3. [Installation](#installation)
4. [Setup](#setup)
5. [Skills Reference](#skills-reference)
6. [Usage Guide](#usage-guide)
7. [What to Use the Web UI For](#what-to-use-the-web-ui-for)
8. [Troubleshooting](#troubleshooting)

---

## What is 8090 Software Factory?

8090 Software Factory is a product development platform that enforces a
structured pipeline for building software. It has three modules, each
corresponding to a stage in the Product Development Lifecycle (PDLC):

### The Three Artifact Surfaces

8090 now uses **Requirements**, **Blueprints**, and **Work Orders** as the
canonical artifact names. **Refinery**, **Foundry**, and **Planner** remain
legacy synonyms for backward compatibility with older UI labels, API settings,
and prompts.

**Requirements** (legacy: Refinery) is where requirements live. You define features, write user
stories, acceptance criteria, and product overview documents. Each feature
gets a requirements document that describes *what* should be built and *why*.
Requirements use structured IDs like `REQ-AUTH-001` with acceptance criteria
like `AC-AUTH-001.1` so they can be traced downstream.

**Blueprints** (legacy: Foundry) is where blueprints live. Blueprints are technical design
documents that translate requirements into *how* something should be built.
They cover architecture, API specifications, data models, and UI
implementation details. Every blueprint is linked to a feature in Requirements,
maintaining traceability from business intent to technical design.

**Work Orders** (legacy: Planner) is where work orders live. Work orders are atomic, implementable
units of work decomposed from blueprints. Each work order describes a single
change that can be completed in one commit. Work orders have statuses
(backlog, ready, in_progress, in_review, completed), phases for sequencing,
and explicit dependency declarations.

### The Knowledge Chain

The three modules form a dependency chain:

```
Requirements  →  Blueprints  →  Work Orders
 what & why          how           do it
```

Each layer grounds the next. You can't write a meaningful blueprint without
requirements to reference, and you can't scope work orders without a
blueprint to decompose. This chain is what keeps AI agents from drifting —
every implementation decision traces back to a business requirement.

### The 8090 Style of Work

Working with 8090 follows a deliberate sequence:

1. **Define features** in Requirements with requirements and acceptance criteria
2. **Design solutions** in Blueprints with technical blueprints grounded in those requirements
3. **Plan execution** in Work Orders by decomposing blueprints into atomic work orders
4. **Implement** by pulling a work order into your IDE, coding it, then pushing changes back

This discipline prevents the common failure mode of AI-assisted development:
jumping straight to code without clear requirements, producing work that
doesn't align with business intent and needs constant rework.

---

## What This Plugin Does

This plugin decomposes nearly every feature of the 8090 website into tools
and guidelines that your local AI coding agent can use directly from the IDE.
Instead of switching between your browser and your editor, you tell the agent
what you need in natural language and it handles the 8090 interaction for you.

### Two Representations, Explicit Sync Policy

The plugin works with two representations of the same PDLC artifacts:

- **Local mini-PDLC files** in `docs/pdlc/` — feature-scoped markdown files
  you can edit, review, and commit alongside your code. Local methodology and
  templates come from `8090-pdlc-artifacts`.
- **8090 documents** — the collaboration representation in Software Factory that
  non-engineers (PMs, architects) also edit in their browser

**Push** writes approved local files or drift updates into 8090. **Pull** writes
selected 8090 content back to local files. Current sync uses hash-based
planning, snapshots, conflict checks, and explicit user approval; it does not
perform automatic inference-driven merges.

### What's Covered

The plugin's REST client covers **all 82 API operations** across every 8090
module:

| Legacy API surface | Read | Write |
|--------|------|-------|
| Refinery | List/search/read requirements and feature trees | Save requirements, create features, rename features |
| Foundry | List/search/read blueprints and system diagrams | Patch blueprints, create system diagrams |
| Planner | List/search/read work orders | Create and update work orders |
| Common | List/search/read/download artifacts, user identity, comments, notifications | Upload artifacts, write comments, mark notifications read/unread |

The table uses legacy API surface names because the REST endpoints and settings
methods still expose those labels. User-facing docs should prefer Requirements,
Blueprints, and Work Orders.

Every write operation goes through the same REST API that the 8090 web UI
uses, with proper ProseMirror conversion and Yjs WebSocket sync so your
changes appear immediately in the browser editor.

---

## Installation

Install via the pdlc-plugin-installer skill:

```
install plugin 8090-extension-ui
```

After installation, skills are installed to your harness config directory:
- **Cursor**: `~/.cursor/skills/`
- **Factory Droid**: `~/.factory/skills/`

### Prerequisites

- **Python 3.11+** (stdlib only — no external packages for core operations)
- **[pass](https://www.passwordstore.org/)** — the Unix password manager (all secrets are stored here)
- **Git** — required for push/drift detection
- **Node.js** — required for Yjs WebSocket sync (editor visibility)
- **`8090-pdlc-artifacts` plugin** — required methodology companion for shared
  Work Order context assembly, quality rules, and execution-state templates

---

## Setup

### Step 1: Install `pass`

The plugin stores all secrets in `pass`. If you don't have it:

```bash
# macOS
brew install pass gnupg

# Initialize pass with your GPG key
gpg --gen-key              # if you don't have a GPG key
pass init <your-gpg-id>   # initialize the password store
```

### Step 2: Authenticate with 8090

The plugin uses Cognito JWT tokens for API authentication. Log in with your
8090 account credentials:

```bash
plugins/8090-extension-ui/scripts/auth.py login
```

This prompts for your email and password (entered via `getpass`, never
echoed or stored). It stores two tokens in `pass`:

| Token | `pass` Path | Lifetime |
|-------|-------------|----------|
| Access token | `pdlc/8090/cognito_token` | 1 hour |
| Refresh token | `pdlc/8090/cognito_refresh_token` | ~30 days |

The access token is refreshed automatically when it expires (as long as the
refresh token is still valid). You can manually refresh or check status:

```bash
plugins/8090-extension-ui/scripts/auth.py refresh   # silent renewal
plugins/8090-extension-ui/scripts/auth.py status    # show expiry
```

### Step 3: Initialize a Project

Every conversation with the agent needs to know which 8090 project you're
working on. Paste the project URL or UUID at the start of a conversation:

```
pull WO-42 from https://factory.8090.ai/project/abcd1234-5678-90ab-cdef-1234567890ab/planner
```

The agent extracts the project UUID, verifies your Cognito token from
`pass`, and checks connectivity.

Project identity is **conversation-scoped** — each new conversation needs a
project URL or UUID. There is no persistent project registry.

### Step 4: Verify Connectivity (Optional)

Run a preflight check to confirm everything is working:

```
preflight
```

This tests the REST client, Playwright availability, and Git access,
reporting GREEN/YELLOW/RED status for each dependency.

---

## Skills Reference

The plugin installs two skills. Each activates automatically when you use
its trigger phrases.

### pdlc-8090-sync

The transport layer. Handles pulling work orders into your IDE, detecting
implementation drift, and pushing changes back to 8090.

**What it does:**
- Pulls a work order with its full upstream context (requirement + blueprint)
  in shared PDLC dependency order
- Uses `pdlc-8090-context-assembly` from `8090-pdlc-artifacts` for Work Order
  context quality verdicts, blocking-gap rules, and execution-ready state
  boundaries
- Detects implementation drift by diffing your code against the root branch
- Generates per-artifact gap analysis reports
- Pushes approved changes back to 8090 with per-artifact approval
- Reads GitHub pull request links from 8090; link writes are server-managed by
  the GitHub webhook when PR titles or descriptions include `WO-N`
- Manages project initialization, credentials, and connectivity checks
- Validates artifact content against 8090 templates before pushing
- Monitors the 8090 changelog for API-breaking changes

**GitHub hand-off:** When used with the `pdlc-github` plugin, treat
`WorkItemReference`, `PullRequestReference`, and `ProviderCrossLinkPlan` as
the neutral PR-to-work-item contract. GitHub owns PR body/comment updates;
8090-side PR link writes are managed by the GitHub webhook. This plugin owns
Work Order comments and any explicitly approved bounded description updates.

**Trigger phrases:**

| Operation | Say This |
|-----------|----------|
| Pull a work order | "pull WO-42", "load work order 123" |
| Push changes | "push drift", "reflect changes", "sync back to Software Factory" |
| Inspect without pushing | "inspect drift", "analyze drift", "show what changed" |
| Apply from prior inspect | "apply approved", "send changes" |
| Dry-run (no API calls) | "preview push", "push drift --dry-run" |
| Push pre-written files | "push artifacts", "send to 8090" |
| Check connectivity | "preflight", "verify connection" |
| Show current project | "show project", "which project" |
| Upload a file | "upload artifact", "push file to 8090" |
| Rename feature | "rename feature Y" |
| Artifact rename status | "rename artifact X" explains that artifact rename is not supported by the current server |
| Report a bug | "report bug: description" |
| Create system diagram | "create system diagram", "create ERD" |

### pdlc-8090-setup

Manages 8090 project and artifact-surface settings. Reads and updates
Requirements, Blueprints, and Work Orders agent instructions, custom skills,
and extraction templates. Refinery, Foundry, and Planner remain accepted
legacy names for existing settings/API labels.
Provides a safe read-before-write pattern with diff preview and explicit user
approval.

**Trigger phrases:**

| Operation | Say This |
|-----------|----------|
| Settings and instructions | "update agent instructions", "configure settings", "setup 8090 modules", "push agent instructions" |

---

## Usage Guide

### Starting a New Session

Every conversation begins with a project URL. The agent bootstraps
automatically — you just start working:

```
I'm working on https://factory.8090.ai/project/abcd1234-.../planner

Pull WO-42 and let's implement it.
```

The agent resolves your project, checks your credentials, verifies the API
contract isn't stale, and loads the work order with its full PDLC chain.

### Pulling a Work Order

```
pull WO-42
```

The agent fetches the work order plus linked requirements, blueprints, and
text-readable artifacts, presenting them in dependency order:

```
Source: REST API → project abcd1234-...
Preflight: GREEN | Liveness: verified

Loaded 3 artifacts for WO-42:
  1. [REQ] User Authentication (142 lines)
  2. [BP]  User Authentication (387 lines)
  3. [WO]  WO-42: Add email validation to registration (45 lines, impl plan: 3 files)
Context is primed. Ready to implement.
```

If a requirement or blueprint contains only template boilerplate, has missing
provenance, or references an unresolved `@BlueprintName`, the agent reports a
blocking gap before treating the context as implementation-ready.

### Writing Requirements

Start from scratch or from existing code:

```
Write a requirement for the search feature based on what's in the codebase.
```

The agent analyzes your code, gathers context from existing PDLC docs and
8090, and drafts a requirements document following Requirements conventions
(REQ-IDs, user stories, acceptance criteria). It writes a draft to
`.agents/work/` for your review before saving locally or pushing to 8090.

```
I've reviewed the draft. Push it to refinery.
```

`push to refinery` remains supported as legacy phrasing for pushing
Requirements.

### Designing a Blueprint

Blueprints are grounded in requirements — the agent reads them first:

```
Write a blueprint for the search feature.
```

The agent reads the requirement (local or from 8090), gathers codebase
context, and produces a technical design with architecture diagrams, API
specs, data models, and implementation details. All design decisions
reference specific requirements.

```
Looks good. Push to foundry.
```

`push to foundry` remains supported as legacy phrasing for pushing Blueprints.

### Planning Work Orders

Work orders decompose blueprints into implementable units:

```
Decompose the search blueprint into work orders.
```

The agent reads the blueprint, applies scoping rules (single responsibility,
max 7 files, under 45 minutes), and generates atomic work orders with
dependencies. Each work order has a summary, scope boundary, verbatim
acceptance criteria from the requirement, and technical notes from the
blueprint.

```
Approved. Create them in 8090.
```

### Pushing Implementation Drift

After you've made code changes, sync them back to 8090:

```
push drift
```

The agent diffs your branch against the root, compares the changes to the
existing PDLC artifacts, and generates gap analysis reports for each artifact.
It shows you what needs updating (contradictions, missing reflections,
obsolete sections) and asks for per-artifact approval before writing anything.

If you want to see the analysis without committing to push:

```
inspect drift
```

And when you're ready to push from a prior inspection:

```
apply approved
```

### Uploading Files

```
Upload the architecture diagram at docs/arch.png to 8090.
```

### Renaming Things

```
Rename artifact "old-name.md" to "new-name.md"

Rename feature "User Login" to "User Authentication"
```

Note: renaming a feature cascades — it also renames the linked requirement
document and blueprint. The agent warns you before proceeding.

### Checking Status

```
preflight           # verify all connections
show project        # display current project UUID
```

---

## What to Use the Web UI For

The plugin covers the vast majority of 8090's functionality, but some things
are only available through the web UI at
[factory.8090.ai](https://factory.8090.ai):

| Capability | Available via Plugin? | Use Web UI |
|------------|----------------------|------------|
| Read/search all artifacts | Yes | -- |
| Write requirements, blueprints, work orders | Yes | -- |
| Create features and work orders | Yes | -- |
| Upload artifacts | Yes | -- |
| Rename artifacts | No (server has no rename endpoint) | Yes, if exposed by the web UI |
| Create system diagrams | Yes | -- |
| **Delete** features and work orders | Yes (guarded APIs only; requires explicit user approval) | Yes |
| **Delete** artifacts | No | Yes |
| **Team management** (invite members, set roles) | No | Yes |
| **Organization settings** and billing | No | Yes |
| **Comments/discussions** on requirements, blueprints, and work orders | Yes | Yes |
| **Feature tree reordering** (drag-and-drop hierarchy) | No | Yes |
| **Real-time collaborative editing** (multi-user) | No | Yes |
| **Kanban board** drag-and-drop | No (status changes are supported) | Yes |
| **8090's built-in AI agents** (Requirements/Blueprints/Work Orders platform agents; legacy: Refinery/Foundry/Planner) | No | Yes |
| **Notifications** and activity feeds | Yes | Yes |

Your IDE agent can sync, inspect, and update requirements, blueprints, and work
orders through the **pdlc-8090-sync** skill. Authoring methodology belongs to
`8090-pdlc-artifacts`; this plugin provides the REST transport, validation, and
editor-sync behavior.

---

## Troubleshooting

### "API contract is stale"

The plugin checks the 8090 changelog before each session. If the changelog
has been updated since the API endpoints were last verified, the plugin halts
to prevent data corruption.

**Fix:** Update the plugin (`cd <plugin-repo> && git pull`) and re-run the
bootstrap. If no update is available, contact the plugin maintainer to
re-verify the API contract. If you accept the risk, delete
`.api-verified-at.json` to reset the baseline (do not commit this deletion —
the file is git-versioned).

**Alternative:** The 8090 team maintains an MCP server that tracks API
changes automatically. If write operations fail after a staleness warning,
consider using the 8090 MCP for writes and this plugin for reads/sync.

### Authentication Failures

**401 Unauthorized:** Your Cognito token has expired. Refresh it:

```bash
plugins/8090-extension-ui/scripts/auth.py refresh
```

If the refresh token has also expired (~30 days), log in again:

```bash
plugins/8090-extension-ui/scripts/auth.py login
```

**403 Forbidden:** Your Cognito token lacks required permissions.
Re-authenticate:

```bash
plugins/8090-extension-ui/scripts/auth.py login
```

### "No changes detected"

The push protocol requires code changes relative to the root branch. If
you're on the root branch or haven't committed anything, there's nothing to
push.

### Content Not Visible in 8090 Editor

The plugin writes to both the 8090 document store (REST) and the TipTap
collaborative editor (Yjs WebSocket). If the Yjs sync fails, content is
saved but may not appear in the browser editor until you refresh the page.
Check that Node.js is installed — the Yjs sync requires it.

### Secret Security

The agent never asks you to paste secrets into chat. All credential
operations happen through `pass` or via terminal commands that use `getpass`
for input. If you see a secret in agent output, report it — the plugin
has output redaction filters that should catch JWT tokens.

---

## Components

| Type | Path | Purpose |
|------|------|---------|
| **Skills** | | |
| pdlc-8090-sync | `skills/pdlc-8090-sync/SKILL.md` | Transport: pull/push/inspect/apply/preflight |
| pdlc-8090-setup | `skills/pdlc-8090-setup/SKILL.md` | Project and module settings; agent instructions and templates |
| **Rules** | | |
| pdlc-api-client-types | `rules/pdlc-api-client-types.md` | Type conventions for API client code |
| **Libraries** | | |
| API Client | `lib/api_client_8090.py` | Full REST client (82 operations) |
| Artifact Writer | `lib/artifact_writer.py` | Unified write with ProseMirror + Yjs sync |
| ProseMirror | `lib/prosemirror.py` | Markdown to TipTap JSON conversion |
| Yjs Sync | `lib/yjs_sync.py` | WebSocket sync for editor visibility |
| Collab Sync | `lib/collab_sync.py` | Collaborative editing layer |
| Content Validator | `lib/content_validator.py` | Validate against 8090 templates |
| Search | `lib/search.py` | Client-side search via REST |
| Preflight | `lib/preflight.py` | Connectivity probes (GREEN/YELLOW/RED) |
| Boot | `lib/boot.py` | Session bootstrap orchestrator |
| Cognito Auth | `lib/cognito_auth.py` | Token management |
| Secret Provider | `lib/secret_provider.py` | Pluggable secret retrieval |
| Schema Validator | `lib/schema_validator.py` | API response shape validation |
| SSE Parser | `lib/sse.py` | Server-Sent Events for agent chat |
| Project Config | `lib/project_config.py` | URL parsing, platform detection |
| **Scripts** | | |
| Auth CLI | `scripts/auth.py` | Login, refresh, status |
| API Staleness Check | `scripts/api_staleness_check.py` | Verify API contract freshness |
| Rename CLI | `scripts/rename.py` | Rename features; artifact rename reports unsupported server capability |
| Reference Validator | `scripts/validate_references.py` | Check reference doc integrity |

---

## Dependencies

- **Python 3.11+**: Core runtime (stdlib only for most operations)
- **pass**: Secret storage for Cognito tokens
- **Git**: Changeset computation for push/drift detection
- **Node.js**: Yjs WebSocket sync for TipTap editor visibility
- **Playwright** (optional): Automated browser flows for edge-case auth

## Developer Notes

### Import Convention

Library modules in `lib/` use bare imports (e.g., `from prosemirror import ...`
rather than relative imports). This works because `pyproject.toml` adds `lib/`
to `pythonpath`. Always run scripts and tests from the plugin root directory
or via `pytest`. Do not attempt to import these modules from outside the
plugin without configuring `PYTHONPATH` or `sys.path` accordingly.

### Cognito Endpoint Overrides

The Cognito client ID and endpoint can be overridden via environment variables
for testing or alternative deployments:

```bash
export COGNITO_CLIENT_ID="your-client-id"
export COGNITO_ENDPOINT="https://cognito-idp.your-region.amazonaws.com/"
```

## PDLC Documentation

Detailed requirements and technical blueprints for this plugin's features:

| Stage | Path |
|-------|------|
| Requirements | `docs/pdlc/plugins/8090-extension-ui/requirements/` |
| Blueprints | `docs/pdlc/plugins/8090-extension-ui/blueprints/` |
| References | `docs/pdlc/plugins/8090-extension-ui/artifacts/` |
