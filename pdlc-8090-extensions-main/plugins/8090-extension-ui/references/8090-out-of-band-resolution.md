# 8090 Out-of-Band Resolution Protocol

Use this protocol when an 8090 operation cannot proceed because auth,
staleness, permissions, local setup, or another blocking condition prevents
normal execution.

## Path Convention

All paths are relative to the repository root, for example
`plugins/8090-extension-ui/scripts/auth.py`, unless they begin with `~/`.

## Resolution Pattern

1. **Explain**: tell the user what condition is blocking and why it matters.
2. **Attempt direct execution**: if the command is non-interactive, run it
   directly instead of asking the user.
3. **Instruct**: for interactive commands only, give the exact command or UI
   action. Use repo-root-relative paths and do not prefix executable scripts
   with `python3`.
4. **Wait**: do not proceed until the command completes or the user confirms.
5. **Offer re-run**: after completion, offer to re-run bootstrap to verify.
6. **Re-verify**: if the user accepts, re-run `boot.py` and repeat this
   protocol if the condition still fails.

## Direct Execution Table

| Command | Agent Runs Directly | Defer To User |
|---------|:-------------------:|:-------------:|
| `auth.py refresh` | Yes | No |
| `api_staleness_check.py` | Yes | No |
| `auth.py login` | No | Yes, may require browser |
| GPG passphrase prompts | No | Yes, interactive input |
| `chmod +x` on scripts | Yes | No |

Never ask the user to paste credentials into chat. Use
`plugins/8090-extension-ui/scripts/auth.py login` for browser auth and
`plugins/8090-extension-ui/scripts/auth.py refresh` for token refresh.
