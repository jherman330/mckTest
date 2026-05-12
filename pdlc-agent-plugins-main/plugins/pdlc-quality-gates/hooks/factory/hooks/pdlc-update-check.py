#!/usr/bin/env python3
"""
SessionStart hook: Check for pdlc-agent-plugins updates once per day.

Runs at session start.  If the local repo is behind origin/main and
hasn't been checked in the last 24 hours, prints a notification that
gets injected as session context.

Uses shared update_check module.  See lib/update_check.py for the core logic.

Configuration in settings.json:
{
  "hooks": {
    "SessionStart": [{
      "matcher": "",
      "hooks": [{"type": "command", "command": "python3 ...pdlc-update-check.py"}]
    }]
  }
}

For SessionStart hooks:
- stdout is injected as context for the Droid
- Exit code 0 = success
"""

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
    if info:
        print(format_update_message(info, repo_root))

    sys.exit(0)


if __name__ == "__main__":
    main()
