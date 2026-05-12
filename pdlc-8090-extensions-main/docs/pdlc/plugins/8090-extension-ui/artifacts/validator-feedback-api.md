# Validator Feedback API Reference

Submit user feedback, bug reports, and feature requests to the Software Factory
Validator dashboard. No Cognito token required -- uses X-App-Key auth.

## Context

The Validator module helps teams:
- Collect and triage user feedback from production applications
- Track bugs and feature requests with automatic prioritization
- Convert feedback into actionable tickets and development tasks
- Monitor application quality through real-time user reports

---

## API Contract

### Endpoint

```
POST https://api.factory.8090.dev/v1/integration/validator/feedback
```

### Headers

| Header | Value | Source |
|--------|-------|--------|
| `Content-Type` | `application/json` | Static |
| `X-App-Key` | Integration key | Secret provider key `validator_app_key` (see Key Resolution below) |

### Request Body

| Field | Type | Required | Default | Values |
|-------|------|----------|---------|--------|
| `description` | string | Yes | -- | Non-empty text |
| `feedback_type` | string | No | `"bug"` | `bug`, `feature_request`, `performance`, `other` |
| `priority` | string | No | `"medium"` | `low`, `medium`, `high` |
| `user_email` | string | No | `null` | Valid email for follow-up |

### Response (Success)

```json
{
  "success": true,
  "feedback_id": "fb-abc123",
  "message": "Feedback submitted successfully"
}
```

### Error Responses

| Status | Meaning | Action |
|--------|---------|--------|
| 200-299 | Success | Report `feedback_id` to user |
| 429 | Rate limited | Inform user, do NOT retry |
| 4xx | Client error | Log error, report to user |
| 5xx | Server error | Retry once after 3 seconds |

---

## Agent Submission Protocol

### Step 1: Gather Feedback Details

Collect from the user (or extract from conversation context):

- **Description** (required): What happened, what was expected, or what is requested.
  Include enough detail for triage.
- **Type** (default: `bug`): `bug`, `feature_request`, `performance`, or `other`
- **Priority** (default: `medium`): `low`, `medium`, or `high`
- **Email** (optional): Contact email for follow-up

If the user provides a natural-language report, extract these fields. Confirm
before submitting: "I'll submit this as a **{type}** with **{priority}** priority:
'{description}'. Proceed?"

### Step 2: Submit via API Client

**Preferred -- via SecretProvider** (reads `validator_app_key` from provider):

```python
import sys; sys.path.insert(0, "lib")
from secret_provider import EnvVarProvider
from api_client_8090 import SoftwareFactoryClient

provider = EnvVarProvider()
client = SoftwareFactoryClient.from_provider(provider)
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

**Alternative -- feedback-only client** (explicit key):

```python
import sys; sys.path.insert(0, "lib")
from api_client_8090 import SoftwareFactoryClient

client = SoftwareFactoryClient.for_feedback(app_key="<key>")
resp = client.submit_feedback(
    description="Search results slow on large datasets",
    feedback_type="performance",
    priority="medium",
)
```

### Step 3: Report Result

- **Success**: "Feedback submitted (ID: {feedback_id}). The team can track it
  in the Validator dashboard."
- **429 Rate Limited**: "Feedback rate limit reached. Please try again later."
- **Network/Server Error**: "Failed to submit feedback: {error}. You can try
  again or report manually at factory.8090.ai."

---

## When to Proactively Offer

Offer feedback collection when:
- A user reports a bug or unexpected behavior during a session
- A user suggests a feature or improvement
- A session ends after resolving a non-trivial issue (ask: "Would you like to
  submit this as feedback to the Validator dashboard?")
- A user explicitly asks to "report a bug", "submit feedback", or "request a feature"

---

## Rules

- **Privacy**: Do NOT include full URLs in feedback descriptions. Use page/route
  names or relative paths only (e.g., "/settings" not "https://app.example.com/settings?user=123").
- **Validation**: Description must be non-empty. `feedback_type` and `priority`
  must be from the allowed values. The `lib/api_client_8090.py` validates these
  before sending.
- **Error handling**: Always handle network failures gracefully. Report user-friendly
  messages, not raw exceptions.
- **No Cognito**: This endpoint uses `X-App-Key` auth only. The Bearer token from
  the client is NOT sent.
- **Rate limits**: If a 429 is returned, inform the user and do not retry.
  Automatic error capture (if configured) should debounce or batch submissions.

---

## Configuration

### Key Resolution

The app key is resolved in this order:

1. `SecretProvider.get("validator_app_key")` -- preferred (supports all
   provider backends)
2. `EnvVarProvider` reads env var `validator_app_key` from `os.environ`
3. `PassProvider` (prefix `pdlc/8090`) reads pass path
   `pdlc/8090/validator_app_key`
4. Explicit parameter to `SoftwareFactoryClient.for_feedback(app_key=...)`

| Context | Name |
|---------|------|
| SecretProvider key | `validator_app_key` |
| `pass` path (PassProvider, prefix `pdlc/8090`) | `pdlc/8090/validator_app_key` |
| Environment variable (EnvVarProvider) | `validator_app_key` |
| Constructor parameter | `SoftwareFactoryClient(validator_app_key=...)` |

Never hardcode the app key in skill prompts or committed code.
