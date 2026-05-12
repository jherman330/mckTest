#!/usr/bin/env python3
"""
check_hooks.py — Check hook script consistency across harness copies.

Scans all plugins for per-harness hook scripts and reports divergence
between copies that should be identical or structurally similar.

Scripts that intentionally differ across harnesses (e.g. different response
formats) can be listed in KNOWN_DIVERGENT to suppress false positives.

Usage:
    python3 lib/check_hooks.py [--verbose] [--strict]
"""

from __future__ import annotations

import argparse
import hashlib
import pathlib
import sys

# Scripts that intentionally differ across harnesses due to different
# response formats or harness-specific behavior.  These are reported
# as informational but do not fail the check.
KNOWN_DIVERGENT: set[tuple[str, str]] = {
    ("pdlc-quality-gates", "pdlc-update-check.py"),
}


def hash_file(path: pathlib.Path) -> str:
    """Return SHA-256 hex digest of a file's content."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_hook_scripts(
    plugins_dir: pathlib.Path,
) -> dict[str, dict[str, list[pathlib.Path]]]:
    """Find all hook scripts grouped by plugin and script name.

    Returns: {plugin_name: {script_name: [path_per_harness, ...]}}
    """
    result: dict[str, dict[str, list[pathlib.Path]]] = {}

    for plugin_dir in sorted(plugins_dir.iterdir()):
        if not plugin_dir.is_dir() or plugin_dir.name.startswith("."):
            continue
        hooks_dir = plugin_dir / "hooks"
        if not hooks_dir.exists():
            continue

        scripts: dict[str, list[pathlib.Path]] = {}

        for harness in ["cursor", "factory", "copilot"]:
            harness_dir = hooks_dir / harness
            if not harness_dir.exists():
                continue
            for script in sorted(harness_dir.rglob("*")):
                if script.suffix in (".py", ".sh") and script.is_file():
                    scripts.setdefault(script.name, []).append(script)

        if scripts:
            result[plugin_dir.name] = scripts

    return result


def check_consistency(
    plugins_dir: pathlib.Path,
    verbose: bool = False,
    strict: bool = False,
) -> int:
    """Check consistency and return number of unexpected issues found."""
    all_scripts = find_hook_scripts(plugins_dir)
    issues = 0
    known = 0

    for plugin_name, scripts in sorted(all_scripts.items()):
        plugin_has_issue = False

        for script_name, paths in sorted(scripts.items()):
            if len(paths) < 2:
                continue

            hashes = {}
            for p in paths:
                h = hash_file(p)
                harness = p.relative_to(plugins_dir / plugin_name / "hooks").parts[0]
                hashes[harness] = h

            unique_hashes = set(hashes.values())

            if len(unique_hashes) == 1:
                if verbose:
                    print(
                        f"  [OK] {plugin_name}/{script_name} — identical across {', '.join(sorted(hashes.keys()))}"
                    )
            else:
                is_known = (plugin_name, script_name) in KNOWN_DIVERGENT

                if not plugin_has_issue:
                    print(f"\n{plugin_name}:")
                    plugin_has_issue = True

                label = "[KNOWN] " if is_known else "[DIVERGENT] "
                print(f"  {label}{script_name}")
                hash_groups: dict[str, list[str]] = {}
                for harness, h in hashes.items():
                    hash_groups.setdefault(h[:12], []).append(harness)

                for h_short, harnesses in hash_groups.items():
                    print(f"    {h_short}  {', '.join(harnesses)}")

                if is_known:
                    print("    (intentional — different response format per harness)")
                    known += 1
                else:
                    issues += 1

                if verbose:
                    for p in paths:
                        harness = p.relative_to(
                            plugins_dir / plugin_name / "hooks"
                        ).parts[0]
                        lines = len(p.read_text(encoding="utf-8").splitlines())
                        print(f"    {harness}: {lines} lines ({p})")

    if issues == 0 and known == 0:
        print("All hook scripts are consistent across harnesses.")
    elif issues == 0:
        print(f"\nAll consistent. {known} known divergence(s) (intentional).")
    else:
        print(f"\n{issues} unexpected divergence(s), {known} known.")
        print("Consider consolidating using lib/hook_helpers.py for shared logic.")

    fail = issues > 0 if strict else False
    return 1 if fail else 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check hook script consistency across harnesses"
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Show detailed comparison"
    )
    parser.add_argument(
        "--strict", action="store_true", help="Exit non-zero even for known divergences"
    )
    parser.add_argument(
        "--plugins-dir",
        type=pathlib.Path,
        default=None,
        help="Path to plugins directory (default: auto-detect)",
    )
    args = parser.parse_args()

    if args.plugins_dir:
        plugins_dir = args.plugins_dir
    else:
        script_dir = pathlib.Path(__file__).resolve().parent.parent
        plugins_dir = script_dir / "plugins"

    if not plugins_dir.exists():
        print(f"Error: Plugins directory not found: {plugins_dir}", file=sys.stderr)
        sys.exit(1)

    rc = check_consistency(plugins_dir, verbose=args.verbose, strict=args.strict)
    sys.exit(rc)


if __name__ == "__main__":
    main()
