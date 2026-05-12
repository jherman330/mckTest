#!/usr/bin/env python3
"""
PreToolUse hook: Remind agent to run verify command before committing.
Intercepts git commit commands and injects a reminder.

CUSTOMIZE: Replace 'npm run verify' with your project's verify command.

Droid response format: hookSpecificOutput with additionalContext.
"""

import json
import os
import re
import sys

_lib = os.environ.get("PDLC_PLUGIN_LIB")
if not _lib:
    _lib = os.path.normpath(
        os.path.join(
            os.path.dirname(os.path.realpath(__file__)),
            "..",
            "..",
            "..",
            "..",
            "..",
            "lib",
        )
    )
if os.path.isdir(_lib):
    sys.path.insert(0, _lib)

try:
    from hook_helpers import (
        HookInputError,
        extract_command,
        format_hook_response,
        read_hook_input,
    )
except ImportError:
    print(
        f"hook_helpers not found at {_lib}; pdlc-pre-commit-verify hook inactive",
        file=sys.stderr,
    )
    sys.exit(0)


def main():
    try:
        data = read_hook_input()
    except HookInputError:
        sys.exit(0)
    command = extract_command(data)

    if re.search(r"git\s+commit(?:\s|$)", command):
        reminder = (
            "[PDLC REMINDER] Before committing, confirm you have run the full "
            "verify command (typecheck + lint + tests). All gates must be green. "
            "All new functionality must have tests."
        )
        resp = format_hook_response("factory", "allow", "commit allowed with reminder")
        resp["hookSpecificOutput"]["additionalContext"] = reminder
        print(json.dumps(resp))
        sys.exit(0)

    sys.exit(0)


if __name__ == "__main__":
    main()
