#!/usr/bin/env python3
"""
PreToolUse hook: Block git push, git merge, rm -rf, and destructive operations.
Enforces Maker-Checker (Rule 1) and prevents destructive operations.

Uses shared hook_helpers module. See lib/hook_helpers.py for the blocked-command list.
CUSTOMIZE: To modify blocked patterns, edit lib/hook_helpers.py BLOCKED_COMMANDS.

Copilot response format: top-level permissionDecision / permissionDecisionReason.
"""

import json
import os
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
        check_blocked,
        decide_action,
        extract_command,
        format_hook_response,
        read_hook_input,
        resolve_mode,
    )
except ImportError:
    print(
        json.dumps(
            {
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    "Safety checks unavailable — blocking for safety"
                ),
            }
        )
    )
    sys.exit(0)


def main():
    try:
        data = read_hook_input()
    except HookInputError as exc:
        print(json.dumps(format_hook_response("copilot", "deny", str(exc))))
        sys.exit(0)
    command = extract_command(data)
    result = check_blocked(command)
    if result:
        _pattern, reason, tier = result
        mode = resolve_mode(
            hook_input=data,
            config_search_paths=[os.getcwd()],
        )
        action = decide_action(tier, mode)
        if action:
            print(json.dumps(format_hook_response("copilot", action, reason)))
    sys.exit(0)


if __name__ == "__main__":
    main()
