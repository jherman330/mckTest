#!/usr/bin/env python3
"""
update_check.py — Core logic for the daily update-check hook.

Checks whether the pdlc-agent-plugins repo is behind origin/main and
provides a notification message when updates are available.  Uses a
timestamp file (~/.pdlc/update-last-check) to limit network checks to
once per 24-hour period across all projects and sessions.
"""

from __future__ import annotations

import os
import subprocess
import time

CHECK_INTERVAL = 86400  # 24 hours

PDLC_DIR = os.path.expanduser("~/.pdlc")
TIMESTAMP_FILE = os.path.join(PDLC_DIR, "update-last-check")
REPO_BREADCRUMB = os.path.join(PDLC_DIR, "plugins-repo")


def update_check_enabled() -> bool:
    """Return False when update checks are explicitly disabled by environment."""
    return os.environ.get("PDLC_UPDATE_CHECK", "").lower().strip() not in {
        "0",
        "false",
        "no",
        "off",
        "disabled",
    }


def should_check() -> bool:
    """Return True if at least CHECK_INTERVAL seconds have elapsed."""
    if not update_check_enabled():
        return False
    try:
        mtime = os.path.getmtime(TIMESTAMP_FILE)
        return (time.time() - mtime) >= CHECK_INTERVAL
    except OSError:
        return True


def record_check() -> None:
    """Touch the timestamp file to record the current check time."""
    os.makedirs(PDLC_DIR, mode=0o700, exist_ok=True)
    with open(TIMESTAMP_FILE, "w") as f:
        f.write(str(int(time.time())))


def find_plugins_repo(script_path: str | None = None) -> str | None:
    """Locate the pdlc-agent-plugins repo root.

    Strategy order:
      1. Resolve script_path (works for symlink installs) and walk up
         looking for .git + plugins-update-check.sh as markers.
      2. Read ~/.pdlc/plugins-repo breadcrumb (works for file-copy installs).
      3. Return None if neither works.
    """
    if script_path:
        resolved = os.path.realpath(script_path)
        candidate = os.path.dirname(resolved)
        for _ in range(10):
            if os.path.isdir(os.path.join(candidate, ".git")) and os.path.isfile(
                os.path.join(candidate, "plugins-update-check.sh")
            ):
                return candidate
            parent = os.path.dirname(candidate)
            if parent == candidate:
                break
            candidate = parent

    try:
        with open(REPO_BREADCRUMB, encoding="utf-8") as f:
            path = f.read().strip()
        if path and os.path.isdir(os.path.join(path, ".git")):
            return path
    except OSError:
        pass

    return None


def check_for_updates(repo_root: str) -> dict | None:
    """Check if the repo is behind origin/main.

    Returns ``{"behind_count": int, "changes": str}`` when behind,
    or ``None`` when up-to-date, ahead-only, or on error.
    """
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
    except (subprocess.TimeoutExpired, OSError, ValueError):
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


def format_update_message(info: dict, repo_root: str) -> str:
    """Format the user-facing update notification message."""
    behind = info["behind_count"]
    changes = info.get("changes", "")

    lines = [
        f"pdlc-agent-plugins is {behind} commit(s) behind origin/main.",
    ]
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
    return "\n".join(lines)
