#!/usr/bin/env python3
"""
PreToolUse hook: Remind agent to run verify command before committing.
Intercepts git commit commands and injects a reminder.

Self-contained for Cursor file-copy installs (no shared lib import).
Cursor response format: {"permission": "allow", "agentMessage": "..."}

CUSTOMIZE: Replace the reminder text with your project's verify command.
Droid/Copilot variants use the shared lib/hook_helpers.py instead.
"""

import json
import re
import sys

_GIT_COMMIT_RE = re.compile(r"git\s+commit(?:\s|$)")


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    command = data.get("tool_input", {}).get("command", "")
    if not command:
        sys.exit(0)

    if _GIT_COMMIT_RE.search(command):
        print(
            json.dumps(
                {
                    "permission": "allow",
                    "agentMessage": (
                        "[PDLC REMINDER] Before committing, confirm you have run the full "
                        "verify command (typecheck + lint + tests). All gates must be green. "
                        "All new functionality must have tests."
                    ),
                }
            )
        )

    sys.exit(0)


if __name__ == "__main__":
    main()
