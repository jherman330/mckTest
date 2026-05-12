# Project Initialization Protocol

> All Python paths assume CWD is the repository root.

Project identity is **conversation-scoped** — no persistent registry. On each
new conversation, the project UUID must be established before any operation.

## On First Invocation

1. **Extract UUID** from the user's message using URL parsing or regex:
```python
import sys; sys.path.insert(0, "plugins/8090-extension-ui/lib")
from project_config import parse_8090_url

result = parse_8090_url(user_url)
project_uuid = result["project_id"]
```
   Or extract a bare UUID from the user message (`_UUID_RE` pattern).

2. **No UUID provided** → prompt: "Please provide the 8090 project URL or UUID."

3. **Resolve credentials** → see `8090-credential-resolution.md`.

4. **Store in conversation context** — no file, no registry, just a variable.
   Report: "Project UUID: `{uuid}`. Credentials resolved."

## Legacy Cleanup

On first initialization in a workspace, remove deprecated files if present:
- `~/.factory/8090-projects.json` (old persistent project registry)
- `{plugin_dir}/.token-cache/` (old file-based token cache)

These are no longer used — credentials live in `pass` and project context
is conversation-scoped.

## Context-Window Recovery

Project identity is stored as a conversation-scoped variable. If the
context window truncates or auto-summarizes, the agent has become
unmoored — the project UUID, credentials, and session state may be lost.

**Recovery protocol:**

1. **Detect**: If you cannot recall the project UUID, or if the harness
   indicates context was summarized/truncated, assume you are unmoored.
2. **List working files**: Enumerate all files in `.agents/work/` from
   this session so the user can see what was produced.
3. **Stop**: Tell the user: "My context has been truncated and I've lost
   session state. Here are the working files from this session. Please
   start a fresh conversation and provide the project URL again."
4. **Do not attempt to recover** by guessing the UUID, re-reading
   working files, or continuing operations. A fresh session is required.

## Show Project

Report the current conversation's project UUID. If none established,
prompt to initialize.
