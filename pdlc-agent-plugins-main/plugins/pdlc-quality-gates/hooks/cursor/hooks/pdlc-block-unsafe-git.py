#!/usr/bin/env python3
"""
PreToolUse hook: Block dangerous git, gh, and filesystem operations.

Two enforcement tiers:
  NEVER_ALLOWED  — absolute prohibition, no override under any circumstances.
  BLOCKED        — mode-dependent: deny (strict), ask (advisory), allow (permissive).

Three enforcement modes:
  strict     — deny all matches.
  advisory   — NEVER_ALLOWED denied, BLOCKED prompts user for approval.
  permissive — NEVER_ALLOWED denied, BLOCKED allowed silently.

Self-contained for Cursor file-copy installs (no shared lib import).
Cursor response format: {"permission": "deny|ask|allow", ...}

CUSTOMIZE: To modify blocked patterns, edit NEVER_ALLOWED / BLOCKED_COMMANDS below.
Droid/Copilot variants use the shared repo-root lib/hook_helpers.py instead.
"""

import json
import os
import re
import shlex
import sys

# This file intentionally duplicates blocked-command lists and mode logic from
# lib/hook_helpers.py.  Cursor installs hooks via file copy (not symlink), so
# this file must be self-contained.  Run lib/check_blocked_sync.py to verify
# parity.

# ---------------------------------------------------------------------------
# Enforcement tiers
# ---------------------------------------------------------------------------

TIER_NEVER = "never_allowed"
TIER_BLOCKED = "blocked"

# ---------------------------------------------------------------------------
# Enforcement modes
# ---------------------------------------------------------------------------

MODE_STRICT = "strict"
MODE_ADVISORY = "advisory"
MODE_PERMISSIVE = "permissive"
VALID_MODES = {MODE_STRICT, MODE_ADVISORY, MODE_PERMISSIVE}
DEFAULT_MODE = MODE_ADVISORY

# ---------------------------------------------------------------------------
# NEVER_ALLOWED — checked first, absolute prohibition, no user override
# ---------------------------------------------------------------------------

NEVER_ALLOWED = [
    (
        "push --force",
        "ABSOLUTELY FORBIDDEN: Force push rewrites remote history and is never "
        "permitted under any circumstances. Do not attempt this.",
    ),
    (
        "push -f",
        "ABSOLUTELY FORBIDDEN: Force push (-f) rewrites remote history and is never "
        "permitted under any circumstances. Do not attempt this.",
    ),
    (
        "push --force-with-lease",
        "ABSOLUTELY FORBIDDEN: --force-with-lease rewrites remote history "
        "and is never permitted under any circumstances.",
    ),
    (
        "push origin main",
        "ABSOLUTELY FORBIDDEN: Pushing directly to main is never permitted. "
        "Use a feature branch and open a pull request.",
    ),
    (
        "push origin master",
        "ABSOLUTELY FORBIDDEN: Pushing directly to master is never permitted. "
        "Use a feature branch and open a pull request.",
    ),
    (
        "gh repo delete",
        "ABSOLUTELY FORBIDDEN: 'gh repo delete' destroys an entire repository "
        "and is never permitted under any circumstances.",
    ),
]

# ---------------------------------------------------------------------------
# BLOCKED — agent is denied; user can run the command manually if needed
# ---------------------------------------------------------------------------

BLOCKED_COMMANDS = [
    (
        "git push",
        "Blocked: 'git push' requires human intervention. If you need to push, "
        "run the command yourself in your terminal.",
    ),
    (
        "git merge",
        "Blocked: 'git merge' requires human intervention. If you need to merge, "
        "run the command yourself in your terminal.",
    ),
    (
        "git rebase",
        "Blocked: 'git rebase' rewrites history and requires human intervention. "
        "If you need to rebase, run the command yourself in your terminal.",
    ),
    (
        "git reset --hard",
        "Blocked: 'git reset --hard' discards uncommitted work. "
        "If you need this, run it yourself. Consider 'git stash' instead.",
    ),
    (
        "git checkout --force",
        "Blocked: 'git checkout --force' overwrites local changes. "
        "If you need this, run it yourself in your terminal.",
    ),
    (
        "git checkout -f",
        "Blocked: 'git checkout -f' overwrites local changes. "
        "If you need this, run it yourself in your terminal.",
    ),
    (
        "git clean -fd",
        "Blocked: 'git clean -fd' permanently deletes untracked files. "
        "If you need this, run it yourself in your terminal.",
    ),
    (
        "git clean -fdx",
        "Blocked: 'git clean -fdx' permanently deletes untracked and ignored files. "
        "If you need this, run it yourself in your terminal.",
    ),
    (
        "git stash drop",
        "Blocked: 'git stash drop' permanently removes stash entries. "
        "If you need this, run it yourself in your terminal.",
    ),
    (
        "gh pr merge",
        "Blocked: 'gh pr merge' merges a pull request and requires human intervention. "
        "If you need to merge, run the command yourself or use the GitHub UI.",
    ),
    (
        "gh pr close",
        "Blocked: 'gh pr close' closes a pull request and requires human intervention. "
        "If you need to close a PR, run the command yourself or use the GitHub UI.",
    ),
    (
        "gh release delete",
        "Blocked: 'gh release delete' is destructive and requires human intervention. "
        "If you need this, run the command yourself.",
    ),
    # Destructive branch operations
    (
        "git branch -d",
        "Blocked: 'git branch -d' deletes a local branch. "
        "If you need this, run it yourself in your terminal.",
    ),
    (
        "git branch --delete",
        "Blocked: 'git branch --delete' deletes a local branch. "
        "If you need this, run it yourself in your terminal.",
    ),
    # Filesystem destruction
    ("rm -rf /", "Destructive: 'rm -rf /' would wipe the entire filesystem."),
    ("rm -rf ~", "Destructive: 'rm -rf ~' would wipe the home directory."),
    ("rm -rf .", "Destructive: 'rm -rf .' would wipe the current directory tree."),
    ("rm -fr /", "Destructive: 'rm -fr /' is equivalent to 'rm -rf /'."),
    ("rm -fr ~", "Destructive: 'rm -fr ~' is equivalent to 'rm -rf ~'."),
    ("rm -fr .", "Destructive: 'rm -fr .' is equivalent to 'rm -rf .'."),
    (
        "rm --recursive --force",
        "Destructive: 'rm --recursive --force' would delete files permanently.",
    ),
]

SHELL_WRAPPERS = [
    "env bash -c ",
    "env sh -c ",
    "command bash -c ",
    "command sh -c ",
    "bash -c ",
    "sh -c ",
    "zsh -c ",
    "eval ",
]


_NEVER_REASON_BY_PATTERN = dict(NEVER_ALLOWED)


def _normalize(command):
    """Collapse whitespace and lowercase for resilient pattern matching."""
    return " ".join(command.lower().split())


def _check_list(command, patterns):
    for pattern, reason in patterns:
        if re.search(
            r"(?:^|\s|;|&&|\|\|)" + re.escape(pattern) + r"(?:\s|;|&&|\|\||$)",
            command,
        ):
            return (pattern, reason)
    return None


def _split_command_segments(command):
    """Split a shell-ish command into token segments around common separators."""
    segments = []
    for raw_segment in re.split(r"\s*(?:&&|\|\||;)\s*", command):
        raw_segment = raw_segment.strip()
        if not raw_segment:
            continue
        try:
            tokens = shlex.split(raw_segment)
        except ValueError:
            tokens = raw_segment.split()
        if tokens:
            segments.append([token.lower() for token in tokens])
    return segments


def _git_subcommand_tokens(tokens):
    """Return (subcommand, args) for git commands, including global options."""
    if not tokens:
        return None
    if tokens[0] == "push":
        return ("push", tokens[1:])
    if tokens[0] != "git":
        return None

    idx = 1
    options_with_value = {"-c", "--git-dir", "--work-tree", "--namespace"}
    while idx < len(tokens):
        token = tokens[idx]
        if token in {"-c", "-C"} or token in options_with_value:
            idx += 2
            continue
        if token.startswith("--git-dir=") or token.startswith("--work-tree="):
            idx += 1
            continue
        if token.startswith("-") and token != "--":
            idx += 1
            continue
        if token == "--":
            idx += 1
            continue
        return (token, tokens[idx + 1 :])
    return None


def _check_git_policy(command):
    """Detect git safety policies structurally instead of by text adjacency."""
    for tokens in _split_command_segments(command):
        parsed = _git_subcommand_tokens(tokens)
        if not parsed:
            continue
        subcommand, args = parsed
        if subcommand != "push":
            continue
        if "--force-with-lease" in args:
            pattern = "push --force-with-lease"
            return (pattern, _NEVER_REASON_BY_PATTERN[pattern])
        if "--force" in args:
            pattern = "push --force"
            return (pattern, _NEVER_REASON_BY_PATTERN[pattern])
        if "-f" in args:
            pattern = "push -f"
            return (pattern, _NEVER_REASON_BY_PATTERN[pattern])
        if "main" in args or "refs/heads/main" in args:
            pattern = "push origin main"
            return (pattern, _NEVER_REASON_BY_PATTERN[pattern])
        if "master" in args or "refs/heads/master" in args:
            pattern = "push origin master"
            return (pattern, _NEVER_REASON_BY_PATTERN[pattern])
    return None


def _resolve_mode():
    """Determine the active enforcement mode (self-contained for Cursor)."""
    env = os.environ.get("PDLC_HOOK_MODE", "").lower().strip()
    if env in VALID_MODES:
        return env
    for base in [os.getcwd(), os.path.expanduser("~")]:
        config_path = os.path.join(base, ".pdlc", "config.json")
        try:
            with open(config_path, encoding="utf-8") as f:
                mode = json.load(f).get("hook_mode", "")
            if mode in VALID_MODES:
                return mode
        except (OSError, json.JSONDecodeError, AttributeError):
            continue
    return DEFAULT_MODE


def _decide_action(tier, mode):
    """Map an enforcement tier + mode to a hook decision.

    Returns ``"deny"``, ``"ask"``, or ``None`` (allow silently).
    NEVER_ALLOWED is always denied regardless of mode.
    """
    if tier == TIER_NEVER:
        return "deny"
    if mode == MODE_STRICT:
        return "deny"
    if mode == MODE_ADVISORY:
        return "ask"
    return None


def _emit(action, reason):
    """Print the Cursor-format hook response and exit."""
    if action == "ask":
        print(
            json.dumps(
                {"permission": "ask", "userMessage": reason, "agentMessage": reason}
            )
        )
    else:
        print(json.dumps({"permission": action, "agentMessage": reason}))
    sys.exit(0)


def _match_with_tier(normalized):
    """Check both lists and return (pattern, reason, tier) or None."""
    result = _check_git_policy(normalized)
    if result:
        return (*result, TIER_NEVER)

    result = _check_list(normalized, NEVER_ALLOWED)
    if result:
        return (*result, TIER_NEVER)
    result = _check_list(normalized, BLOCKED_COMMANDS)
    if result:
        return (*result, TIER_BLOCKED)
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        print(
            json.dumps(
                {
                    "permission": "deny",
                    "agentMessage": "Hook input could not be parsed — blocking for safety",
                }
            )
        )
        sys.exit(0)

    command = data.get("tool_input", {}).get("command", "")
    if not command:
        sys.exit(0)

    normalized = _normalize(command)
    mode = _resolve_mode()

    match = _match_with_tier(normalized)
    if match:
        _pattern, reason, tier = match
        action = _decide_action(tier, mode)
        if action:
            _emit(action, reason)
        sys.exit(0)

    unwrapped = normalized
    wrapper_chain = []
    for _ in range(3):
        peeled = False
        for wrapper in SHELL_WRAPPERS:
            if unwrapped.startswith(wrapper):
                inner = unwrapped[len(wrapper) :]
                inner = inner.strip().strip("'\"").strip()
                if inner:
                    wrapper_chain.append(wrapper.strip())
                    unwrapped = inner
                    peeled = True
                    break
        if not peeled:
            break

    if wrapper_chain:
        match = _match_with_tier(unwrapped)
        if match:
            _pattern, reason, tier = match
            reason = f"{reason} (detected inside '{' → '.join(wrapper_chain)}' wrapper)"
            action = _decide_action(tier, mode)
            if action:
                _emit(action, reason)

    sys.exit(0)


if __name__ == "__main__":
    main()
