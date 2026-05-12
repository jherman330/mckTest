# Validation Protocols

## Validate Protocol

Validate PDLC artifact content against 8090 platform templates without
pushing. Use to check content quality before a push or as a standalone lint.

### When to Use

- Before pushing content to verify template conformance
- After authoring content in `.agents/work/` to catch issues early
- As a standalone check: "validate requirements for WO-42"

### Process

1. Pull or locate the artifact content (from pull cache or `.agents/work/`).
2. Run the appropriate validator:

```python
import sys; sys.path.insert(0, "lib")
from content_validator import validate_requirement, validate_blueprint, validate_work_order

result = validate_requirement(markdown)   # for requirements
result = validate_blueprint(markdown)     # for blueprints
result = validate_work_order(title, md)   # for work orders
```

3. Present results with actionable suggestions. Each warning includes:
   - Rule ID (e.g., `REQ_ID_FORMAT`)
   - Severity (`warning` or `info`)
   - Human-readable message
   - Line number (when applicable)
   - Suggested fix

### Validation Rules

See `references/8090-content-templates.md` for the full rule catalog with
source document references.

---

## Pre-Push Snapshots

Before each API write during Apply or Push Step 8, snapshot the current
artifact content to `.agents/work/` as a rollback safety net.

### Process

For each artifact about to be written:
1. Fetch current content via REST (`get_requirement` / `get_blueprint`).
2. Write to `.agents/work/{timestamp}-snapshot-{type}-{id}.md`.
3. Proceed with API write.

### On Partial Failure

If a multi-artifact push fails partway, the push summary includes:
```
## Rollback Instructions
The following artifacts were modified before the failure. Original content
is available in the snapshot files:
- Requirement "{title}": `.agents/work/{ts}-snapshot-requirement-{id}.md`
- Blueprint "{title}": `.agents/work/{ts}-snapshot-blueprint-{id}.md`

To restore, use the snapshot content with the Push Artifacts protocol
or paste directly into 8090 Refinery/Foundry.
```

### Retention

Snapshots are retained for 7 days. No automatic cleanup.

---

## Validator Feedback Protocol

Collect user feedback, bug reports, and feature requests and submit them to the
Validator dashboard. This operation does NOT require a Cognito token -- it uses
the X-App-Key integration header.

### When to Offer

Proactively offer feedback collection when:
- A user reports a bug or unexpected behavior during a session
- A user suggests a feature or improvement
- A session ends after resolving a non-trivial issue (ask: "Would you like to
  submit this as feedback to the Validator dashboard?")
- A user explicitly asks to "report a bug", "submit feedback", or "request a feature"

### Step 1: Gather Feedback Details

Collect from the user:
- **Description** (required): What happened, what was expected, or what is requested.
  Include enough detail for triage. Do NOT include full URLs -- use page/route names
  or relative paths only.
- **Type** (default: bug): `bug`, `feature_request`, `performance`, or `other`
- **Priority** (default: medium): `low`, `medium`, or `high`
- **Email** (optional): Contact email for follow-up

If the user provides a natural-language report, extract these fields. Confirm
before submitting: "I'll submit this as a {type} with {priority} priority:
'{description}'. Proceed?"

### Step 2: Submit via API Client

→ **Full API reference**: `references/validator-feedback-api.md`

```python
import sys; sys.path.insert(0, "lib")
from secret_provider import EnvVarProvider
from api_client_8090 import SoftwareFactoryClient

client = SoftwareFactoryClient.from_provider(EnvVarProvider())
resp = client.submit_feedback(
    description="Login page throws 500 on empty email field",
    feedback_type="bug",
    priority="high",
    user_email="user@example.com",
)
if resp.ok:
    data = resp.json()
    feedback_id = data.get("feedback_id")
```

The `from_provider` factory resolves `8090_validator_app_key` automatically.
For feedback-only usage, `SoftwareFactoryClient.for_feedback(app_key=...)` also works.

### Step 3: Report Result

- **Success**: "Feedback submitted (ID: {feedback_id}). The team can track it
  in the Validator dashboard."
- **429 Rate Limited**: "Feedback rate limit reached. Please try again later."
- **Network/Server Error**: "Failed to submit feedback: {error}. You can try
  again or report manually at factory.8090.ai."

### Error Handling

| Status | Action |
|--------|--------|
| 200-299 | Success -- report feedback_id |
| 429 | Rate limited -- inform user, do not retry |
| 4xx | Client error -- log, report to user |
| 5xx | Server error -- retry once after 3s |

---

## Proactive Token Lifecycle Management

For multi-artifact pushes, proactively manage Cognito token expiry to prevent
mid-push 401 errors.

### Pre-Push Check

Before starting API writes (Push Step 8 or Apply Step 7):

```
estimated_duration = (approved_artifact_count * 3) + 30  # seconds
remaining = client.token_remaining_seconds

if remaining is not None and remaining < estimated_duration:
    "Token expires in {remaining}s but push is estimated at {estimated_duration}s.
     Re-extracting token before proceeding..."
    → Re-extract via Playwright or manual fallback
```

### Mid-Push Re-Check

Between each artifact write:

```
if client.token_remaining_seconds is not None and client.token_remaining_seconds < 60:
    "Token expiring — pausing to re-extract..."
    → Re-extract token
    → If re-extraction fails:
        "Token re-extraction failed. {N} of {total} artifacts pushed successfully.
         Remaining artifacts skipped. Use `apply approved` to retry after
         re-authentication."
        → Report partial success, transition to FAILED state
```

### Token Source Priority

1. `SecretProvider` via `from_provider()` (preferred)
2. Cached token from `.token-cache/cognito-token.json`
3. Playwright browser extraction (valid fallback when cache and pass unavailable)
4. Manual user input (last resort)

---

## Artifact Dependency Validation

During Apply, validate artifact dependencies before pushing to prevent
inconsistencies.

### Checks

| Check | When | Detection | Warning |
|-------|------|-----------|---------|
| Requirement version staleness | Before blueprint push | Fetch live `version_id`, compare against pull/inspect snapshot | "Requirement '{title}' modified since last pull. Blueprint may be based on stale context." |
| REQ-* reference integrity | Before requirement push | Regex scan for `REQ-*` patterns in fetched blueprint content | "Requirement {id} is referenced in blueprint '{title}'. Updating without updating blueprint creates inconsistency." |

### Presentation

Each artifact's approval prompt includes a dependency status line:
- `Dependencies: OK` -- no issues detected
- `Dependencies: WARNING -- {description}` -- proceed with caution

Warnings are informational, not blocking. The user decides whether to proceed.

### Performance

Use cached artifacts from the current session. Only live-fetch `version_id`
values (lightweight GET) for staleness checks.
