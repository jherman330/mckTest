# Investigation: Reverse-Engineering 8090 Write APIs via Playwright Network Capture

**Created**: 2026-03-06
**Status**: Historical — superseded by `20260306-api-contract-8090-write.md`

> **Note:** This investigation plan was written before write APIs were
> verified. The companion doc `20260306-api-contract-8090-write.md`
> contains the verified API contract with full endpoint shapes. Do not
> treat this document as current truth.
**Goal**: Capture the HTTP endpoints that 8090's frontend calls when mutating
requirements, blueprints, and work orders — so we can call them directly instead
of driving the UI with Playwright token spend.

---

## Motivation

The current solution design (Stage 5, Decision D-03) uses Playwright browser
automation to update requirements and blueprints because no write API has been
identified for those modules. Work orders have a REST write API
(`update_work_order()`).

If we can capture the raw HTTP calls the 8090 frontend makes during mutations,
we can potentially:

1. **Eliminate Playwright for push operations entirely** — call endpoints directly
2. **Reduce token cost** — no snapshot/click/type/verify loops
3. **Increase reliability** — no UI selector fragility
4. **Increase speed** — direct API calls vs. multi-step browser automation

---

## Scope

| Module | Operation | Capture Target |
|--------|-----------|----------------|
| Foundry (Blueprints) | Edit via Agent Chat Panel → Accept | Final mutation endpoint(s) |
| Refinery (Requirements) | Edit via Agent Chat Panel → Accept | Final mutation endpoint(s) |
| Planner (Work Orders) | Edit field directly | Mutation endpoint; compare against REST `update_work_order()` |

**Focus**: Final mutation endpoints (what actually writes data), not the intermediate
chat/AI interaction calls.

---

## Test Environment

- **Project URL**: `https://factory.8090.ai/project/80e8d2b8-d139-437a-95c2-d5bb54c5a914`
- **Foundry entry point**: `https://factory.8090.ai/project/80e8d2b8-d139-437a-95c2-d5bb54c5a914/foundry/7ac0f853-9710-468c-b67f-4a2f606f86b0`
- **Auth**: Existing browser session (Playwright inherits session)

---

## Execution Plan

### Phase 1: Setup & Baseline Capture

**Objective**: Confirm authentication, establish network traffic baseline.

1. Navigate Playwright to the Foundry URL
2. `browser_snapshot` — verify authenticated and page loaded
3. `browser_network_requests` — capture baseline traffic on page load
4. Note the domain, auth headers (Bearer tokens, cookies), and any
   WebSocket connections established on load

**Output**: Baseline request log; auth mechanism identified.

---

### Phase 2: Mutation Capture — Foundry (Blueprints)

**Objective**: Capture the endpoint(s) called when a blueprint edit is accepted.

1. Open a blueprint document in Foundry (use sidebar navigation)
2. `browser_snapshot` — confirm document is open
3. Locate the Agent Chat Panel input
4. `browser_type` — enter a small, reversible edit request:
   ```
   Add the following sentence to the end of the first paragraph:
   "This is a test sentence for API capture — delete after investigation."
   ```
5. Submit the request (Enter or send button)
6. `browser_wait_for("Accept")` — wait for the AI suggestion to appear
7. `browser_network_requests` — capture traffic BEFORE accepting
8. `browser_click("Accept")` — apply the edit
9. `browser_network_requests` — capture traffic AFTER accepting
10. Diff the before/after request logs to isolate the mutation call(s)
11. Record: method, URL, request headers, request body, response status, response body

**Cleanup**: Undo the test edit (Ctrl+Z or another Agent Chat Panel request).

**Key questions to answer**:
- Is the mutation a REST call (POST/PUT/PATCH) or part of a WebSocket stream?
- What auth header is used? (Bearer token? Cookie?)
- What does the request body look like? (Full document replace? Delta/patch? Section-level?)
- Is there a document version/ETag for optimistic concurrency?

---

### Phase 3: Mutation Capture — Refinery (Requirements)

**Objective**: Same as Phase 2, but for requirements documents.

1. Navigate to the Refinery module for the same project
2. Open a requirements document
3. Repeat the Agent Chat Panel edit/accept flow from Phase 2
4. Capture and record the mutation endpoint(s)

**Key questions to answer** (in addition to Phase 2 questions):
- Does Refinery use the same API pattern as Foundry, or different endpoints?
- Are requirements and blueprints stored in the same backend service?

---

### Phase 4: Mutation Capture — Planner (Work Orders)

**Objective**: Capture the endpoint called when a work order is edited via the UI,
and compare it against REST `update_work_order()`.

1. Navigate to the Planner module
2. Open a work order
3. Edit a field (e.g., description) directly in the UI
4. Save the change
5. Capture the mutation endpoint
6. Compare against the REST PUT endpoint:
   - Same base URL?
   - Same request body shape?
   - Same auth mechanism?

**Key questions to answer**:
- Can we confirm the same backend endpoint is used?
- Are there additional fields the UI can set that the REST client cannot?

---

### Phase 5: Distill into API Contract Document

**Objective**: Compile raw captures into a structured API contract.

For each discovered endpoint, document:

```
### {Module} — {Operation}

**Endpoint**: {METHOD} {URL pattern}
**Auth**: {Bearer token / Cookie / API key — header name and format}

**Request Headers**:
| Header | Value |
|--------|-------|
| Content-Type | application/json |
| Authorization | Bearer {token} |
| ... | ... |

**Request Body**:
```json
{
  // schema with field descriptions
}
```

**Response** ({status code}):
```json
{
  // response schema
}
```

**Notes**: {any quirks — versioning, rate limits, WebSocket fallback, etc.}
```

---

## Risk Register

| Risk | Impact | Mitigation |
|------|--------|------------|
| Agent Chat Panel uses WebSockets for the entire flow, including the final mutation | Cannot replay via simple HTTP calls | Investigate whether the WS message can be sent standalone, or if there's a REST fallback |
| Auth tokens are short-lived / session-bound | Captured tokens won't work in scripted calls | Identify token refresh mechanism; check if REST auth can be reused |
| Mutation endpoint requires CSRF token | Direct calls will fail without it | Capture the CSRF flow; check if it's a cookie or header |
| Edit is not a single endpoint but a multi-step transaction | More complex to script than expected | Document the full sequence; assess if it's still simpler than Playwright |
| 8090 API is undocumented and may change without notice | Fragile integration regardless of approach | Accept the risk; direct API is still more stable than UI selectors |

---

## Success Criteria

| Criterion | Threshold |
|-----------|-----------|
| Identify mutation endpoint(s) for Foundry | At least 1 endpoint captured with full request/response |
| Identify mutation endpoint(s) for Refinery | At least 1 endpoint captured with full request/response |
| Capture Planner endpoint | Endpoint identified; comparison documented |
| Determine auth mechanism | Auth header/cookie identified and documented |
| Assess feasibility of direct API calls | Clear YES/NO with rationale |

---

## Expected Output

1. **Raw capture log**: Network requests per phase, saved to
   `.agents/work/20260306-capture-foundry.md`, `-refinery.md`, `-planner.md`
2. **API contract document**: Structured endpoint documentation, saved to
   `.agents/work/20260306-api-contract-8090-write.md`
3. **Feasibility assessment**: Can we replace Playwright with direct API calls?
   Updated in this document's conclusion section.

---

## Conclusion

**Investigation completed 2026-03-06.**

### Summary

All three mutation endpoints were successfully captured via Playwright network interception:

| Module | Endpoint | Method | Body Format |
|--------|----------|--------|-------------|
| Foundry (Blueprints) | `/foundry/projects/{pid}/blueprintsv2/{bid}?reason=debounce` | PATCH | `markdown_text` + `doc_prosemirror` (full doc replace) |
| Refinery (Requirements) | `/v2/project/{pid}/requirements/document/save` | POST | `version_id` + `content_markdown` (full doc replace, optimistic concurrency) |
| Planner (Work Orders) | `/planner/{pid}/work-orders/{woid}` | PUT | `description` + `description_prosemirror` + other fields (partial update) |

### Feasibility: Can we replace Playwright with direct API calls?

**YES.** Direct API calls are feasible for all three modules. The auth mechanism is Cognito JWT (Bearer token from localStorage). The mutation format is straightforward (markdown + optional ProseMirror JSON).

**Recommended approach**: Direct API for requirements (simplest — markdown only), direct API for blueprints (needs ProseMirror testing), REST for work orders (already solved).

### Impact on Solution Design

Decision D-03 from `5-solution-design.md` should be updated:
- **Original**: Use Playwright for requirements/blueprints, REST for work orders
- **Updated**: Use REST API for all three
- **Result**: Playwright is needed ONLY for authentication (extracting Cognito tokens), not for push operations

Full API contract documented in `.agents/work/20260306-api-contract-8090-write.md`.
