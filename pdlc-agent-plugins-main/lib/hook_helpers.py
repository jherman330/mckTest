#!/usr/bin/env python3
"""
hook_helpers.py — Shared utilities for PDLC agent hook scripts.

Consolidates command extraction, blocked-pattern checking, and response
formatting that was previously duplicated across per-harness hook scripts.

Two enforcement tiers:
  NEVER_ALLOWED  — absolute prohibition, no override under any circumstances.
  BLOCKED        — agent is denied; user can run the command themselves if needed.

Three enforcement modes control how BLOCKED-tier matches are handled:
  strict     — deny.
  advisory   — prompt the user for approval.
  permissive — allow silently.

NEVER_ALLOWED is always denied regardless of mode.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys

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
VALID_MODES: set[str] = {MODE_STRICT, MODE_ADVISORY, MODE_PERMISSIVE}
DEFAULT_MODE = MODE_ADVISORY

_HARNESS_MODE_MAP: dict[str, str] = {
    "off": MODE_PERMISSIVE,
    "auto-high": MODE_PERMISSIVE,
    "auto-medium": MODE_ADVISORY,
    "auto-low": MODE_STRICT,
    "spec": MODE_STRICT,
}


def extract_command(data: dict) -> str:
    """Extract the shell command from a hook payload.

    Handles both VS Code agent mode (tool_input.command) and
    Copilot CLI mode (toolArgs as JSON string).
    """
    command = data.get("tool_input", {}).get("command", "")
    if not command:
        tool_args = data.get("toolArgs", "")
        if tool_args:
            try:
                command = json.loads(tool_args).get("command", "")
            except (json.JSONDecodeError, AttributeError):
                command = ""
    return command


# ---------------------------------------------------------------------------
# NEVER_ALLOWED — checked first, absolute prohibition, no user override
# ---------------------------------------------------------------------------

NEVER_ALLOWED: list[tuple[str, str]] = [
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

BLOCKED_COMMANDS: list[tuple[str, str]] = [
    # Git operations requiring human intervention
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
    # Destructive git operations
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
    # gh CLI operations requiring human intervention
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

SHELL_WRAPPERS: list[str] = [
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


def _normalize(command: str) -> str:
    """Collapse whitespace and lowercase for resilient pattern matching."""
    return " ".join(command.lower().split())


def _check_list(
    command: str, patterns: list[tuple[str, str]]
) -> tuple[str, str] | None:
    """Check normalized command against a list of (pattern, reason) tuples.

    Uses word-boundary-aware matching so e.g. 'git pushd' does not
    trigger the 'git push' pattern.
    """
    for pattern, reason in patterns:
        if re.search(
            r"(?:^|\s|;|&&|\|\|)" + re.escape(pattern) + r"(?:\s|;|&&|\|\||$)",
            command,
        ):
            return (pattern, reason)
    return None


def _split_command_segments(command: str) -> list[list[str]]:
    """Split a shell-ish command into token segments around common separators."""
    segments: list[list[str]] = []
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


def _git_subcommand_tokens(tokens: list[str]) -> tuple[str, list[str]] | None:
    """Return ``(subcommand, args)`` for git commands, including global options."""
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
        if token == "-c":
            idx += 2
            continue
        if token in {"-C", "-c"}:
            idx += 2
            continue
        if token in options_with_value:
            idx += 2
            continue
        if token.startswith("--git-dir=") or token.startswith("--work-tree="):
            idx += 1
            continue
        if token.startswith("-") and token not in {"--"}:
            idx += 1
            continue
        if token == "--":
            idx += 1
            continue
        return (token, tokens[idx + 1 :])
    return None


def _check_git_policy(command: str) -> tuple[str, str] | None:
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


def _match_with_tier(normalized: str) -> tuple[str, str, str] | None:
    """Check structural policies and pattern lists, returning the enforcement tier."""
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


def check_blocked(command: str) -> tuple[str, str, str] | None:
    """Check if a command matches any blocked pattern.

    Normalizes the command (collapse whitespace, lowercase) before matching.
    Checks NEVER_ALLOWED first (absolute prohibition), then BLOCKED_COMMANDS
    (user-override). Returns ``(matched_pattern, reason, tier)`` if blocked,
    ``None`` otherwise. Callers use the tier with :func:`decide_action` to
    determine the enforcement decision based on the active mode.
    """
    normalized = _normalize(command)

    result = _match_with_tier(normalized)
    if result:
        return result

    unwrapped = normalized
    wrapper_chain: list[str] = []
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
        inner_result = _match_with_tier(unwrapped)
        if inner_result:
            pattern, reason, tier = inner_result
            return (
                pattern,
                f"{reason} (detected inside '{' → '.join(wrapper_chain)}' wrapper)",
                tier,
            )
    return None


def resolve_mode(
    hook_input: dict | None = None,
    config_search_paths: list[str] | None = None,
) -> str:
    """Determine the active enforcement mode.

    Resolution order:
      1. ``PDLC_HOOK_MODE`` env var.
      2. Harness ``permission_mode`` from *hook_input* (Factory/Droid).
      3. First valid ``.pdlc/config.json`` found in *config_search_paths*.
      4. :data:`DEFAULT_MODE` (``strict``).
    """
    env = os.environ.get("PDLC_HOOK_MODE", "").lower().strip()
    if env in VALID_MODES:
        return env

    if hook_input:
        harness_mode = hook_input.get("permission_mode", "")
        if harness_mode:
            mapped = _HARNESS_MODE_MAP.get(harness_mode)
            if mapped:
                return mapped

    for base in config_search_paths or []:
        config_path = os.path.join(base, ".pdlc", "config.json")
        try:
            with open(config_path, encoding="utf-8") as f:
                mode = json.load(f).get("hook_mode", "")
            if mode in VALID_MODES:
                return mode
        except (OSError, json.JSONDecodeError, AttributeError):
            continue

    return DEFAULT_MODE


def decide_action(tier: str, mode: str) -> str | None:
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


def format_hook_response(harness: str, decision: str, reason: str) -> dict:
    """Build the hook JSON response for the given harness."""
    if harness == "cursor":
        resp: dict = {"permission": decision}
        if decision == "ask":
            resp["userMessage"] = reason
        resp["agentMessage"] = reason
        return resp
    elif harness == "copilot":
        return {"permissionDecision": decision, "permissionDecisionReason": reason}
    else:  # factory / droid
        return {
            "hookSpecificOutput": {
                "permissionDecision": decision,
                "permissionDecisionReason": reason,
            }
        }


class HookInputError(Exception):
    """Raised when hook stdin cannot be parsed."""


def read_hook_input() -> dict:
    """Read and parse JSON from stdin.

    Raises HookInputError on parse failure so callers must handle it
    explicitly rather than silently allowing all commands.
    """
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError) as exc:
        raise HookInputError(
            "Hook input could not be parsed — blocking for safety"
        ) from exc
