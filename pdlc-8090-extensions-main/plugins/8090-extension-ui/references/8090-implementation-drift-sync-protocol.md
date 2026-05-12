# 8090 Implementation Drift Sync Protocol

Use this protocol when the user asks to sync implementation drift, code drift,
code to docs, code to PDLC, code to 8090, or local PDLC drift.

The flow is three-tier: code -> local PDLC docs -> 8090.

## Phase 1: Code To Docs Coverage Analysis

1. Run:

   ```bash
   plugins/8090-extension-ui/scripts/pdlc-sync.py analyze --json
   ```

   This produces `.agents/work/analysis-report.json` with authored code module
   inventory, coverage matrix, orphan docs, and summary statistics.

2. Present the coverage percentage, undocumented modules, and orphan docs.
   Group by plugin and highlight high-value gaps.

3. For each undocumented module or stale doc:
   - Read the smallest relevant code region needed to understand purpose and
     behavior.
   - Check whether a feature-level doc already covers the module group.
   - If no doc exists and the plugin has `docs/pdlc/plugins/<plugin>/`
     requirement/blueprint directories, create docs there.
   - If no PDLC directory exists, create a working document in
     `.agents/work/YYYYMMDD_HHMM-<slug>.md`.
   - If a doc exists but is stale, read code and doc, identify the delta, and
     update the doc in place.

4. Present the list of docs created or updated and wait for user confirmation
   before proceeding to Phase 2.

## Phase 2: Docs To 8090 Drift Detection

5. Run:

   ```bash
   plugins/8090-extension-ui/scripts/pdlc-sync.py plan
   ```

   This bootstraps the 8090 session, resolves mappings, and shows drifted
   items, new features, artifacts to upload, and items already in sync.

   If `.sync-mapping.json` is missing, `plan`, `execute`, and `sync`
   auto-invoke `init-mapping` in fast mode. Run `pdlc-sync.py init-mapping`
   without `--skip-verify` for full per-ID API verification. Use `--no-init` to
   fail fast when mapping is missing.

6. Present the sync plan. Highlight items created or updated in Phase 1.

7. Wait for explicit user approval before executing.

## Phase 3: Execute

8. Run:

   ```bash
   plugins/8090-extension-ui/scripts/pdlc-sync.py execute \
     --create-missing --upload-artifacts --yes
   ```

   The script pushes drifted content, creates new features for unmapped docs,
   uploads reference artifacts, and enforces a 34% API-failure circuit breaker.
   Validation failures are reported separately and do not trigger the breaker.
   Product-overview narrative docs use relaxed validation.

9. Report success/failure counts and specific failures. The script saves a
   detailed summary under `.agents/work/`.

## Decision Matrix

| Scenario | Phase 1 Action | Phase 2-3 Action |
|----------|----------------|------------------|
| Code module has no docs and no PDLC dir | Create working doc in `.agents/work/` | Skip; working docs do not sync |
| Code module has no docs and PDLC dir exists | Create requirement and blueprint in `docs/pdlc/` | Sync new doc to 8090 |
| Code module has stale docs | Update existing doc | Push updated content |
| Doc exists with no code changes | Skip | Check 8090 drift anyway |
| Orphan doc with no matching code | Flag for user review | Sync if content differs |
