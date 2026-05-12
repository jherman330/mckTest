#!/usr/bin/env python3
"""
merge_hooks.py — Merge or unmerge a plugin's hook entries into a target
hooks config file.  Supports Cursor hooks.json and Droid settings.json.

Usage:
    merge_hooks.py <plugin_name> <plugin_dir> <source_json> <target_json> <uninstall> [<prefix_rewrite>]
    merge_hooks.py --prune-missing <hooks_json> <hooks_dir> [--dry-run]

    plugin_name     — used to tag entries for later unmerge
    plugin_dir      — absolute path to the plugin directory
    source_json     — the plugin's hooks config file to merge from
    target_json     — the target config file to merge into (created if absent)
    uninstall       — "true" to unmerge, "false" to merge
    prefix_rewrite  — optional, format "old_prefix:new_prefix"
                      When provided, command strings are rewritten during merge:
                      1. Guard wrappers (if [ -f ... ]; then ...; fi) are unwrapped
                      2. old_prefix/ references are replaced with "new_prefix/" (quoted)
                      Used by plugins-install.sh for user-level Cursor installs where
                      relative .cursor/hooks/ paths must become $HOME/.cursor/hooks/.

Entry tagging:
    Each merged entry gets a "__plugin": "<name>" field so unmerge can
    identify which entries belong to which plugin.  The tag is ignored
    by all known harness hook loaders.

Schemas handled:
    Cursor  — { "version": 1, "hooks": { "<event>": [ {command, matcher, ...} ] } }
    Droid   — { "hooks": { "<Event>": [ { "matcher": "...", "hooks": [ {type, command} ] } ] } }
"""

import re
import sys
from pathlib import Path

from json_io import load_json, save_json


def tag_entries(entries: list, plugin_name: str) -> list:
    """Add __plugin tag to each entry (or nested hook entry)."""
    tagged = []
    for entry in entries:
        e = dict(entry)
        e["__plugin"] = plugin_name
        if "hooks" in e and isinstance(e["hooks"], list):
            e["hooks"] = [dict(h, __plugin=plugin_name) for h in e["hooks"]]
        tagged.append(e)
    return tagged


def strip_plugin_entries(entries: list, plugin_name: str) -> list:
    """Remove entries tagged with the given plugin name."""
    return [e for e in entries if e.get("__plugin") != plugin_name]


def is_cursor_format(data: dict) -> bool:
    return "version" in data


# ---------------------------------------------------------------------------
# Command path rewriting for user-level installs
# ---------------------------------------------------------------------------

_GUARD_RE = re.compile(r"^if \[ -f \S+ \]; then (.+); fi$")


def rewrite_command(cmd: str, old_prefix: str, new_prefix: str) -> str:
    """Rewrite hook command paths for user-level installs.

    1. Unwrap ``if [ -f <path> ]; then <inner>; fi`` guard wrappers.
    2. Replace ``old_prefix/SCRIPT`` with ``"new_prefix/SCRIPT"`` (quoted).

    Returns the command unchanged when *old_prefix* does not appear in it.
    """
    if old_prefix not in cmd:
        return cmd

    m = _GUARD_RE.match(cmd.strip())
    if m:
        cmd = m.group(1)

    def _replace(match: re.Match) -> str:
        return f'"{new_prefix}/{match.group(1)}"'

    escaped = re.escape(old_prefix)
    cmd = re.sub(r"(?<![/\w$])" + escaped + r"/([^\s;\"']+)", _replace, cmd)
    return cmd


def rewrite_entries(entries: list, old_prefix: str, new_prefix: str) -> list:
    """Apply ``rewrite_command`` to every command string in *entries*."""
    result = []
    for entry in entries:
        e = dict(entry)
        if "command" in e:
            e["command"] = rewrite_command(e["command"], old_prefix, new_prefix)
        if "hooks" in e and isinstance(e["hooks"], list):
            e["hooks"] = [
                dict(h, command=rewrite_command(h["command"], old_prefix, new_prefix))
                if "command" in h
                else dict(h)
                for h in e["hooks"]
            ]
        result.append(e)
    return result


def _validate_entries(source_hooks: dict) -> None:
    """Raise ``ValueError`` if any hook entry is malformed."""
    for event, entries in source_hooks.items():
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"hook entry under '{event}' is not an object")
            if "command" not in entry and "hooks" not in entry:
                raise ValueError(
                    f"hook entry under '{event}' missing 'command' or 'hooks' field"
                )


def merge(
    plugin_name: str,
    source: dict,
    target: dict,
    prefix_rewrite: "tuple[str, str] | None" = None,
) -> dict:
    """Merge source hook entries into target, tagged by plugin_name.

    Raises ``ValueError`` if any source entry is malformed.
    """
    source_hooks = source.get("hooks", {})
    if not source_hooks:
        return target

    _validate_entries(source_hooks)

    if is_cursor_format(source) or is_cursor_format(target):
        if "version" not in target:
            target["version"] = source.get("version", 1)

    target.setdefault("hooks", {})
    for event, entries in source_hooks.items():
        tagged = tag_entries(entries, plugin_name)
        if prefix_rewrite:
            tagged = rewrite_entries(tagged, *prefix_rewrite)
        existing = target["hooks"].get(event, [])
        cleaned = strip_plugin_entries(existing, plugin_name)
        target["hooks"][event] = cleaned + tagged

    return target


def unmerge(plugin_name: str, target: dict) -> dict:
    """Remove all entries tagged with plugin_name from target."""
    hooks = target.get("hooks", {})
    empty_events = []
    for event, entries in hooks.items():
        hooks[event] = strip_plugin_entries(entries, plugin_name)
        if not hooks[event]:
            empty_events.append(event)
    for event in empty_events:
        del hooks[event]
    if not hooks:
        target.pop("hooks", None)
    return target


def _extract_script_path(command: str) -> str | None:
    """Extract the script path from a hook command string.

    Handles forms like:
      python3 "/path/to/script.py"
      python3 /path/to/script.py
      "/path/to/script.py"
      if [ -f /path/to/x.py ]; then python3 /path/to/x.py; fi
    """
    m = _GUARD_RE.match(command.strip())
    if m:
        command = m.group(1)

    for pattern in [
        r'python3\s+"([^"]+)"',
        r"python3\s+(\S+)",
        r'"([^"]+\.(?:py|sh))"',
        r"(\S+\.(?:py|sh))",
    ]:
        match = re.search(pattern, command)
        if match:
            path = match.group(1)
            if path.startswith("$HOME/"):
                path = str(Path.home() / path[6:])
            elif path.startswith("$FACTORY_PROJECT_DIR/"):
                return None
            return path
    return None


def prune_missing_scripts(
    target: dict, hooks_dir: str, dry_run: bool = False
) -> tuple[dict, int]:
    """Remove hook entries whose referenced scripts do not exist on disk.

    Returns the pruned target dict and the count of removed entries.
    """
    hooks_path = Path(hooks_dir)
    hooks = target.get("hooks", {})
    pruned_count = 0
    empty_events = []

    for event, entries in hooks.items():
        kept = []
        for entry in entries:
            cmd = entry.get("command", "")
            script_path = _extract_script_path(cmd)
            if script_path is None:
                kept.append(entry)
                continue
            resolved = Path(script_path)
            if not resolved.is_absolute():
                resolved = hooks_path / resolved
            if resolved.exists():
                kept.append(entry)
            else:
                plugin_tag = entry.get("__plugin", "unknown")
                label = f"  Pruned broken hook ({plugin_tag}): {script_path}"
                if dry_run:
                    label = f"  [dry-run] Would prune broken hook ({plugin_tag}): {script_path}"
                print(label)
                pruned_count += 1
        hooks[event] = kept
        if not kept:
            empty_events.append(event)

    for event in empty_events:
        del hooks[event]
    if not hooks:
        target.pop("hooks", None)

    return target, pruned_count


def is_target_empty(target: dict) -> bool:
    """Check if the target has no meaningful content left."""
    remaining = {k: v for k, v in target.items() if k != "version"}
    return not remaining


def parse_prefix_rewrite(arg: str) -> "tuple[str, str] | None":
    """Parse ``old_prefix:new_prefix`` into a tuple, or return *None*.

    Both prefixes must be POSIX paths without ``:`` characters — the first
    ``:`` is used as the delimiter, so colons in either path will mis-split.
    """
    if not arg:
        return None
    parts = arg.split(":", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return None
    return (parts[0], parts[1])


def main():
    # --prune-missing mode: remove entries referencing non-existent scripts
    if len(sys.argv) >= 2 and sys.argv[1] == "--prune-missing":
        if len(sys.argv) < 4:
            print(
                f"Usage: {sys.argv[0]} --prune-missing <hooks_json> <hooks_dir> [--dry-run]",
                file=sys.stderr,
            )
            sys.exit(1)
        target_path = sys.argv[2]
        hooks_dir = sys.argv[3]
        dry_run = "--dry-run" in sys.argv[4:]

        target_p = Path(target_path)
        target = load_json(target_p)
        if not target:
            return

        target, pruned = prune_missing_scripts(target, hooks_dir, dry_run=dry_run)
        if pruned == 0:
            return
        if not dry_run:
            if is_target_empty(target):
                target_p.unlink(missing_ok=True)
                print(f"  Removed {target_path} (no hooks remaining after prune)")
            else:
                save_json(target_p, target)
        return

    if len(sys.argv) < 6 or len(sys.argv) > 7:
        print(
            f"Usage: {sys.argv[0]} <plugin_name> <plugin_dir> <source_json> <target_json> <uninstall> [<prefix_rewrite>]",
            file=sys.stderr,
        )
        sys.exit(1)

    plugin_name = sys.argv[1]
    _plugin_dir = sys.argv[2]  # noqa: F841 — accepted for positional compat; reserved for future use
    source_path = sys.argv[3]
    target_path = sys.argv[4]
    uninstall = sys.argv[5].lower() == "true"
    prefix_rewrite = parse_prefix_rewrite(sys.argv[6] if len(sys.argv) > 6 else "")

    target_p = Path(target_path)
    target = load_json(target_p)

    if uninstall:
        if not target:
            return
        target = unmerge(plugin_name, target)
        if is_target_empty(target):
            target_p.unlink(missing_ok=True)
            print(f"  Removed {target_path} (no hooks remaining)")
        else:
            save_json(target_p, target)
            print(f"  Unmerged {plugin_name} hooks from {target_p.name}")
    else:
        source = load_json(Path(source_path))
        if not source.get("hooks"):
            return
        try:
            target = merge(plugin_name, source, target, prefix_rewrite=prefix_rewrite)
        except ValueError as exc:
            print(f"  Error: {exc}", file=sys.stderr)
            sys.exit(1)
        save_json(target_p, target)
        print(f"  Merged {plugin_name} hooks into {target_p.name}")


if __name__ == "__main__":
    main()
