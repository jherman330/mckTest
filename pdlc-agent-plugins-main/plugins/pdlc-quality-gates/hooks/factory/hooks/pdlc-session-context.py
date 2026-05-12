#!/usr/bin/env python3
"""
SessionStart hook: Load project context at the beginning of every session.

This hook injects useful context into the session so the Droid starts with
awareness of the project state. Runs on: startup, resume, clear, compact.

Configuration in settings.json:
{
  "hooks": {
    "SessionStart": [{
      "matcher": "",
      "hooks": [{"type": "command", "command": "python3 \"$FACTORY_PROJECT_DIR\"/.factory/hooks/pdlc-session-context.py"}]
    }]
  }
}

For SessionStart hooks:
- stdout is injected as context for the Droid
- JSON output with hookSpecificOutput.additionalContext also works
- Exit code 0 = success

CUSTOMIZE: Adjust the context gathering to match your project's needs.
"""

import json
import os
import subprocess
import sys
from collections import deque


def _enabled(name, default=True):
    value = os.environ.get(name, "").lower().strip()
    if not value:
        return default
    return value not in {"0", "false", "no", "off", "disabled"}


def main():
    if not _enabled("PDLC_SESSION_CONTEXT"):
        sys.exit(0)

    project_dir = os.environ.get("FACTORY_PROJECT_DIR", os.getcwd())
    context_parts = []

    # 1. Check git status
    try:
        result = subprocess.run(
            ["git", "status", "--short"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.stdout.strip():
            context_parts.append(
                f"[Git Status] Uncommitted changes:\n{result.stdout.strip()}"
            )
        else:
            context_parts.append("[Git Status] Clean working tree.")
    except Exception as e:
        print(f"[pdlc-session-context] {e}", file=sys.stderr)
        context_parts.append("[Git Status] Could not determine git status.")

    # 2. Check current branch
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=5,
        )
        branch = result.stdout.strip()
        if branch:
            context_parts.append(f"[Branch] {branch}")
    except Exception as e:
        print(f"[pdlc-session-context] {e}", file=sys.stderr)

    # 3. Load project memory (last 10 entries)
    memory_file = os.path.join(project_dir, ".factory", "memories.md")
    if _enabled("PDLC_SESSION_CONTEXT_MEMORY") and os.path.exists(memory_file):
        try:
            matching = deque(maxlen=10)
            with open(memory_file, encoding="utf-8") as f:
                for line in f:
                    stripped = line.strip()
                    if stripped.startswith("- ["):
                        matching.append(stripped)
            if matching:
                context_parts.append(
                    "[Project Memory] Recent entries:\n" + "\n".join(matching)
                )
        except Exception as e:
            print(f"[pdlc-session-context] {e}", file=sys.stderr)

    # 4. Check pipeline status (test suite)
    # CUSTOMIZE: Replace with your project's test/verify command
    verify_cmd = None
    package_json = os.path.join(project_dir, "package.json")
    if os.path.exists(package_json):
        try:
            with open(package_json, encoding="utf-8") as f:
                pkg = json.load(f)
            scripts = pkg.get("scripts", {})
            if "verify" in scripts:
                verify_cmd = "npm run verify"
            elif "test" in scripts:
                verify_cmd = "npm test"
        except Exception as e:
            print(f"[pdlc-session-context] {e}", file=sys.stderr)

    pyproject = os.path.join(project_dir, "pyproject.toml")
    if not verify_cmd and os.path.exists(pyproject):
        verify_cmd = "pytest"

    go_mod = os.path.join(project_dir, "go.mod")
    if not verify_cmd and os.path.exists(go_mod):
        verify_cmd = "go test ./..."

    cargo_toml = os.path.join(project_dir, "Cargo.toml")
    if not verify_cmd and os.path.exists(cargo_toml):
        verify_cmd = "cargo test"

    pom_xml = os.path.join(project_dir, "pom.xml")
    if not verify_cmd and os.path.exists(pom_xml):
        verify_cmd = "mvn verify"

    makefile = os.path.join(project_dir, "Makefile")
    if not verify_cmd and os.path.exists(makefile):
        verify_cmd = "make test"

    if verify_cmd:
        context_parts.append(f"[Pipeline] Verify command available: `{verify_cmd}`")

    # 5. PDLC reminder
    context_parts.append(
        "[PDLC] Focus Model active. "
        "Check pipeline status before beginning work. "
        "If red -> restore green first (Rule 2). "
        "Read the work order and blueprint before writing any code."
    )

    # Output context (stdout is injected into the session for SessionStart hooks)
    print("\n".join(context_parts))
    sys.exit(0)


if __name__ == "__main__":
    main()
