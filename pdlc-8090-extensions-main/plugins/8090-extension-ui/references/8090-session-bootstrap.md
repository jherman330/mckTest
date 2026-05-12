# 8090 Session Bootstrap

All Python paths assume CWD is the repository root. Before any 8090 operation,
including read-only listing, complete this sequence.

## 0. API Staleness Check

Resolve the plugin directory using `references/8090-client-initialization.md`,
then run:

```bash
$FACTORY_PLUGIN_PATH/scripts/api_staleness_check.py
```

- Exit code 0: API contract is fresh. Continue.
- Exit code 1: a newer API version exists. Explain that the user can continue
  with the current version or update to the latest plugin code. If the user
  chooses Continue, proceed. If the user chooses Update, wait for confirmation
  and offer to re-run bootstrap.
- Missing `.api-verified-at.json`: the script creates a baseline timestamp.
  Continue.

## 1. Run Boot

Run `lib/boot.py` with the project URL or UUID:

```python
result = boot("<url_or_uuid>")
```

CLI equivalent:

```bash
python3 $FACTORY_PLUGIN_PATH/lib/boot.py <url_or_uuid>
```

## 2. Check Auth Status

- `"resolved"`: Cognito token found and valid. Continue.
- `"not_found"`: explain that no Cognito token was found in `pass`, direct the
  user to run `plugins/8090-extension-ui/scripts/auth.py login`, then offer to
  re-run bootstrap.
- `"expired"`: run `plugins/8090-extension-ui/scripts/auth.py refresh` directly
  when non-interactive. If refresh also expires, direct the user to run
  `plugins/8090-extension-ui/scripts/auth.py login`.
- `"error"`: read `auth_error` and follow
  `references/8090-out-of-band-resolution.md`.

Never ask the user to paste credentials into chat.

## 3. Check Ready

- `true`: report the project UUID, credentials resolved, and preflight green.
- `false`: diagnose the failing preflight probe and follow
  `references/8090-out-of-band-resolution.md`.

## 4. Verify API Liveness

Call `initialize_user()`. It returns the full user profile with organization
details including `org_id`, role, and billing status.

- Success: connection is live. Continue.
- Failure: Cognito token may be expired. Run or direct the user to
  `plugins/8090-extension-ui/scripts/auth.py refresh`.

## 5. Changelog Monitoring

On first activation per session, run
`docs/pdlc/plugins/8090-extension-ui/artifacts/8090-changelog-monitoring.md`.
If BREAKING entries are found, surface an alert and get user acknowledgement
before proceeding.

Only after this sequence completes should the operation proceed.
