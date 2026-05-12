---
name: 8090-extension-ui
description: |
  Synchronize PDLC context between the IDE and 8090 Software Factory.
  Pull work orders and upstream artifacts into agent context; push
  implementation drift back into the platform via direct API calls.
  Triggers: any 8090 project URL (factory.8090.ai, app.8090.ai,
  www.8090.ai), any 8090 project UUID, "tell me about <uuid>",
  "summary of <url>", "about this project",
  "pull WO-", "push drift", "inspect drift", "apply approved",
  "push drift --dry-run", "preview push", "push artifacts",
  "preflight", "load work order", "reflect changes", "sync back",
  "send to 8090", "upload to Software Factory",
  "show project", "which project", "current project",
  "write to 8090", "update 8090", "edit 8090",
  "8090 API", "8090 write", "8090 push",
  "rename artifact", "rename file", "rename folder",
  "rename feature", "change artifact name", "change feature name",
  "sync pdlc", "sync artifacts", "pdlc sync", "sync local",
  "push all local", "sync docs to 8090", "full sync",
  "sync implementation drift", "implementation drift",
  "code drift", "code to docs", "code to pdlc",
  "sync drift to 8090", "code to 8090", "drift analysis",
  "analyze implementation", "sync local pdlc".
disable-model-invocation: false
---

# Software Factory 8090 Skill

Synchronize the PDLC knowledge chain (Requirements -> Blueprints -> Work
Orders) between 8090 Software Factory and the local coding environment.

## Non-Negotiable Guardrails

- **Canonical interface:** all 8090 operations use the REST API client in
  `plugins/8090-extension-ui/lib/api_client_8090.py`. Do not use MCP tools, browser automation, direct HTTP
  bypasses, or clipboard-paste workarounds for 8090 operations.
- **Bootstrap first:** before any 8090 operation, including read-only listing,
  run the session bootstrap in `plugins/8090-extension-ui/references/8090-session-bootstrap.md`.
- **Destructive writes require explicit consent:** live write probes and real
  mutations must follow `plugins/8090-extension-ui/references/8090-live-api-probing-guardrail.md`.
- **No secrets in chat:** never ask the user to paste credentials. Route auth
  problems through `plugins/8090-extension-ui/scripts/auth.py`.
- **Parse responses correctly:** API methods return `ApiResponse`; use
  `resp.json()` and `resp.ok`, not `json.loads(resp.body)`.
- **Protect work-order descriptions:** add notes, gap analyses, and reviews
  with `create_work_order_comment()`. Do not append to `description` unless
  the user explicitly requests bounded visible description text.

## Operating Model

Requirements, Blueprints, and Work Orders are the canonical 8090 artifact
names. Refinery, Foundry, and Planner remain accepted legacy synonyms for older
prompts, settings, URLs, and API labels.

`8090-pdlc-artifacts` owns local methodology, artifact templates, and authoring
conventions, including the shared `pdlc-8090-context-assembly` protocol for
Work Order context ordering, quality verdicts, and execution-state layout. This
skill owns REST transport, snapshots, validation, and explicit push/pull
execution. Treat 8090 as the collaboration surface unless the user explicitly
chooses a remote-wins pull or sync operation.

Sync is plan/execute based: compare hashes, snapshot upstream content before
writes, surface conflicts, and require approval before mutation. Do not promise
automatic inference-driven merging.

## Mandatory Activation Sequence

1. Resolve the plugin path using `plugins/8090-extension-ui/references/8090-client-initialization.md`.
2. Run `plugins/8090-extension-ui/scripts/api_staleness_check.py`. If a newer API exists, follow
   `plugins/8090-extension-ui/references/8090-out-of-band-resolution.md` and get user acknowledgement
   before proceeding.
3. Run `plugins/8090-extension-ui/lib/boot.py <url_or_uuid>` or `boot("<url_or_uuid>")`.
4. Check auth, readiness, and API liveness. Use
   `plugins/8090-extension-ui/references/8090-session-bootstrap.md` for the full decision tree.
5. On first activation per session, run the changelog monitoring protocol at
   `docs/pdlc/plugins/8090-extension-ui/artifacts/8090-changelog-monitoring.md`.

Only proceed after the bootstrap completes or the user explicitly accepts the
documented risk.

## Intent Detection

Before matching an intent, check whether `plugins/8090-extension-ui/lib/boot.py` has run for this session. If
the user message contains a new 8090 URL or project UUID, extract the UUID and
re-run boot for that project.

| User Says | Operation | Load This Protocol |
|-----------|-----------|--------------------|
| 8090 URL, project UUID, "summary of", "show project" | Session bootstrap | `plugins/8090-extension-ui/references/8090-session-bootstrap.md` |
| "pull WO-42", "load work order 123" | Pull | `plugins/8090-extension-ui/references/8090-pull-protocol.md` |
| "push drift", "reflect changes", "sync back" | Push | `plugins/8090-extension-ui/references/8090-push-protocol.md` |
| "inspect drift", "analyze drift" | Inspect only | `plugins/8090-extension-ui/references/8090-inspect-protocol.md` |
| "apply approved", "send changes" | Apply prior inspect | `plugins/8090-extension-ui/references/8090-apply-protocol.md` |
| "push drift --dry-run", "preview push" | Dry run | `plugins/8090-extension-ui/references/8090-dry-run-protocol.md` |
| "push artifacts", "send to 8090" | Push artifacts | `plugins/8090-extension-ui/references/8090-upload-protocol.md` |
| "sync pdlc", "sync artifacts", "full sync" | Local docs -> 8090 | Run `plugins/8090-extension-ui/scripts/pdlc-sync.py plan`, present output, then execute only after approval |
| "sync implementation drift", "code drift", "code to docs", "code to 8090" | Code -> docs -> 8090 | `plugins/8090-extension-ui/references/8090-implementation-drift-sync-protocol.md` |
| "preflight" | Connectivity check | `docs/pdlc/plugins/8090-extension-ui/artifacts/8090-preflight-protocol.md` |
| "report bug", "feature request" | Validator feedback | `docs/pdlc/plugins/8090-extension-ui/artifacts/validator-feedback-api.md` |
| "upload artifact", "push file to 8090" | Upload artifact | `plugins/8090-extension-ui/references/8090-upload-protocol.md` |
| "validate content", "lint artifacts" | Offline validation | `docs/pdlc/plugins/8090-extension-ui/artifacts/8090-validation-protocols.md` |
| "rename artifact", "rename file", "rename folder" | Unsupported artifact rename | Explain no server rename endpoint; suggest uploading under the desired name |
| "rename feature", "change feature name" | Rename feature | `plugins/8090-extension-ui/references/8090-rename-protocol.md` |
| "create system diagram", "create ERD" | Create system diagram | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "list system diagrams" | List system diagrams | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "create child work order", "create sub-task" | Create child WO | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "add comment", "reply", "resolve comment", "flag comment" | Comments | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "show dependencies", "blocked by", "blocking" | WO detail | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "link PR", "unlink PR", "show linked PRs" | PR linkage | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "show notifications", "mark read", "mark unread" | Notifications | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "setup 8090", "configure 8090", "push agent instructions" | Setup | `pdlc-8090-setup` skill |
| "show settings", "update settings", "reset settings" | Settings | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| "list hooks", "agent hooks", "custom skills" | Settings APIs | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |

### Disambiguation

- Work order number mentioned -> Pull.
- "drift" + "implementation"/"code"/"local PDLC" -> Implementation Drift Sync.
- "sync" + "pdlc"/"docs"/"artifacts"/"local"/"8090" -> PDLC Doc Sync.
- "drift", "changes", "reflect" with git context and no code-doc wording -> Push.
- "inspect"/"analyze" without implementation/code -> Inspect only.
- "dry-run", "preview", "simulate" -> Dry Run.
- "comment" on blueprint/requirement -> comment thread; on work order -> WO comment.
- Ambiguous -> ask: "Pull a work order, push git drift, or sync implementation drift to 8090?"

### Verification Signals

Triggers: "verify", "confirm", "is it true that", "I've been told",
"someone said". Attempt to disprove the claim first, gather evidence from all
relevant surfaces, say when it is false, and never treat "verify" as "find
supporting evidence".

## Protocol Index

Load **only** the matching protocol or reference. Do not pre-load the entire
reference pack.

| Topic | Path |
|-------|------|
| Out-of-band remediation | `plugins/8090-extension-ui/references/8090-out-of-band-resolution.md` |
| Session bootstrap | `plugins/8090-extension-ui/references/8090-session-bootstrap.md` |
| Destructive live API probing | `plugins/8090-extension-ui/references/8090-live-api-probing-guardrail.md` |
| Client initialization and plugin path resolution | `plugins/8090-extension-ui/references/8090-client-initialization.md` |
| API surface map and read sanitization | `plugins/8090-extension-ui/references/8090-api-surface-map.md` |
| Implementation drift sync | `plugins/8090-extension-ui/references/8090-implementation-drift-sync-protocol.md` |
| Error recovery and self-checks | `plugins/8090-extension-ui/references/8090-error-recovery.md` |
| Batch operations | `plugins/8090-extension-ui/references/8090-batch-operations.md` |
| Pull | `plugins/8090-extension-ui/references/8090-pull-protocol.md` |
| Work Order context assembly REST adapter | `plugins/8090-extension-ui/references/context-assembly-rest-adapter.md` |
| Push | `plugins/8090-extension-ui/references/8090-push-protocol.md` |
| Inspect | `plugins/8090-extension-ui/references/8090-inspect-protocol.md` |
| Apply | `plugins/8090-extension-ui/references/8090-apply-protocol.md` |
| Dry run | `plugins/8090-extension-ui/references/8090-dry-run-protocol.md` |
| Rename | `plugins/8090-extension-ui/references/8090-rename-protocol.md` |
| Upload | `plugins/8090-extension-ui/references/8090-upload-protocol.md` |
| Credential issues | `plugins/8090-extension-ui/references/8090-credential-resolution.md` |
| Write operations | `plugins/8090-extension-ui/references/8090-write-operations.md` |
| State machine | `docs/pdlc/plugins/8090-extension-ui/artifacts/8090-state-machine.md` |
| Platform constraints | `docs/pdlc/plugins/8090-extension-ui/artifacts/8090-platform-constraints.md` |

## Utility Scripts

| Script | Purpose |
|--------|---------|
| `plugins/8090-extension-ui/scripts/pdlc-sync.py analyze` | code -> docs coverage, no API writes |
| `plugins/8090-extension-ui/scripts/pdlc-sync.py health` | blueprint health check, no API writes |
| `plugins/8090-extension-ui/scripts/pdlc-sync.py plan` | docs -> 8090 drift, reads API |
| `plugins/8090-extension-ui/scripts/pdlc-sync.py execute` | push to 8090, writes API |
| `plugins/8090-extension-ui/scripts/api_staleness_check.py` | API contract freshness gate |
| `plugins/8090-extension-ui/scripts/validate_references.py` | file reference validator |
| `plugins/8090-extension-ui/scripts/wo_split.py` | split partially complete work orders |
| `plugins/8090-extension-ui/scripts/wo_batch_status.py` | batch status updates with comments |
