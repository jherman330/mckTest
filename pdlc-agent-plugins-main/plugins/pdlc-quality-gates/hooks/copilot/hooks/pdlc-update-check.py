#!/usr/bin/env python3
"""
PreToolUse hook: Check for pdlc-agent-plugins updates once per day.

Uses a timestamp file to limit actual checks to once per 24 hours.
When updates are found, outputs an allow response with an informational
message for the agent.

Uses shared update_check module.  See lib/update_check.py for the core logic.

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
    from update_check import (
        check_for_updates,
        find_plugins_repo,
        format_update_message,
        record_check,
        should_check,
    )
except ImportError:
    sys.exit(0)


def main():
    if not should_check():
        sys.exit(0)

    record_check()

    repo_root = find_plugins_repo(script_path=__file__)
    if not repo_root:
        sys.exit(0)

    info = check_for_updates(repo_root)
    if not info:
        sys.exit(0)

    message = format_update_message(info, repo_root)
    print(
        json.dumps(
            {
                "permissionDecision": "allow",
                "permissionDecisionReason": message,
            }
        )
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
