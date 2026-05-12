#!/usr/bin/env python3
"""
PreToolUse hook: Check for pdlc-agent-plugins updates once per day.

Fires on shell tool use.  Uses a timestamp file (~/.pdlc/update-last-check)
to limit actual network checks to once per 24 hours.  When updates are
found, outputs an allow response with an informational agentMessage.

Self-contained for Cursor file-copy installs (no shared lib import).
Cursor response format: {"permission": "allow", "agentMessage": "..."}

Repo discovery relies on ~/.pdlc/plugins-repo breadcrumb written by
setup.sh, since Cursor copies hook scripts (no symlink resolution).
"""

import json
import os
import subprocess
import sys
import time

CHECK_INTERVAL = 86400  # 24 hours

PDLC_DIR = os.path.expanduser("~/.pdlc")
TIMESTAMP_FILE = os.path.join(PDLC_DIR, "update-last-check")
REPO_BREADCRUMB = os.path.join(PDLC_DIR, "plugins-repo")


def _enabled():
    return os.environ.get("PDLC_UPDATE_CHECK", "").lower().strip() not in {
        "0",
        "false",
        "no",
        "off",
        "disabled",
    }


def _should_check():
    if not _enabled():
        return False
    try:
        mtime = os.path.getmtime(TIMESTAMP_FILE)
        return (time.time() - mtime) >= CHECK_INTERVAL
    except OSError:
        return True


def _record_check():
    os.makedirs(PDLC_DIR, mode=0o700, exist_ok=True)
    with open(TIMESTAMP_FILE, "w") as f:
        f.write(str(int(time.time())))


def _find_repo():
    """Read the breadcrumb file written by setup.sh."""
    try:
        with open(REPO_BREADCRUMB, encoding="utf-8") as f:
            path = f.read().strip()
        if path and os.path.isdir(os.path.join(path, ".git")):
            return path
    except OSError:
        pass
    return None


def _check_updates(repo_root):
    try:
        result = subprocess.run(
            ["git", "-C", repo_root, "fetch", "origin", "main", "--quiet"],
            capture_output=True,
            timeout=10,
        )
    except (subprocess.TimeoutExpired, OSError):
        return None
    if result.returncode != 0:
        return None

    try:
        local_result = subprocess.run(
            ["git", "-C", repo_root, "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        remote_result = subprocess.run(
            ["git", "-C", repo_root, "rev-parse", "origin/main"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (subprocess.TimeoutExpired, OSError):
        return None
    if local_result.returncode != 0 or remote_result.returncode != 0:
        return None
    local = local_result.stdout.strip()
    remote = remote_result.stdout.strip()

    if local == remote:
        return None

    try:
        behind_result = subprocess.run(
            ["git", "-C", repo_root, "rev-list", "HEAD..origin/main", "--count"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (subprocess.TimeoutExpired, OSError):
        return None
    if behind_result.returncode != 0:
        return None
    try:
        behind = int(behind_result.stdout.strip())
    except ValueError:
        return None

    if behind == 0:
        return None

    changes = ""
    try:
        result = subprocess.run(
            [
                "git",
                "-C",
                repo_root,
                "log",
                "HEAD..origin/main",
                "--oneline",
                "--no-decorate",
                "-5",
            ],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            changes = result.stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        pass

    return {"behind_count": behind, "changes": changes}


def main():
    if not _should_check():
        sys.exit(0)

    _record_check()

    repo_root = _find_repo()
    if not repo_root:
        sys.exit(0)

    info = _check_updates(repo_root)
    if not info:
        sys.exit(0)

    behind = info["behind_count"]
    changes = info.get("changes", "")

    lines = [f"pdlc-agent-plugins is {behind} commit(s) behind origin/main."]
    if changes:
        lines.append("")
        lines.append("Recent upstream changes:")
        for line in changes.splitlines()[:5]:
            lines.append(f"  {line}")
    lines.append("")
    lines.append(
        f"Tell the user: Run `cd {repo_root} && ./plugins-update-check.sh` "
        "to review and pull updates."
    )

    print(
        json.dumps(
            {
                "permission": "allow",
                "agentMessage": "\n".join(lines),
            }
        )
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
