#!/usr/bin/env python3
"""Plugin status scanner — discovers installed and available plugins
across all harness layers (Droid, Cursor, Copilot, Claude).

Detects plugins installed via symlinks (Droid, Copilot) and file copies
(Cursor) tracked by .plugin-manifest.json.

Called by plugins-status.sh. Can also be invoked directly:
    python3 lib/plugins_status.py --plugins-dir <dir> --factory-home <dir> \
        --cursor-home <dir> --claude-home <dir> --repo-root <dir> \
        [--show-installed] [--show-available] [--json] [--verbose]
"""

from __future__ import annotations

import json
import pathlib
import sys
from dataclasses import dataclass, field

from json_io import load_json
from plugin_manifest import MANIFEST_FILENAME


def _read_manifest(base_path: pathlib.Path) -> dict[str, dict]:
    """Read a .plugin-manifest.json and return the plugins dict."""
    data = load_json(base_path / MANIFEST_FILENAME)
    if not isinstance(data, dict):
        return {}
    plugins = data.get("plugins", {})
    if not isinstance(plugins, dict):
        return {}
    return plugins


def _manifest_to_components(
    plugin_data: dict,
) -> list[str]:
    """Convert manifest component entries to display strings."""
    result: list[str] = []
    for c in plugin_data.get("components", []):
        ctype = c.get("type", "unknown")
        cname = c.get("name", "?")
        result.append(f"{ctype}: {cname} (copy)")
    return result


def _plugin_name_from_rel(rel: pathlib.PurePath) -> str:
    """Derive the plugin name from a path relative to the plugins directory.

    Third-party plugins live under ``3rd-party/<name>/...``, so the plugin
    name is the second path component.  Built-in plugins use the first
    component directly.
    """
    parts = rel.parts
    if parts[0] == "3rd-party" and len(parts) > 1:
        return parts[1]
    return parts[0]


def _extract_hook_plugins(filepath: pathlib.Path) -> set[str]:
    """Return set of plugin names found via __plugin tags in a JSON config."""
    result: set[str] = set()
    try:
        data = load_json(filepath)
        items: list[dict] = []
        if isinstance(data, dict):
            hooks_val = data.get("hooks", data)
            if isinstance(hooks_val, list):
                items = hooks_val
            elif isinstance(hooks_val, dict):
                for v in hooks_val.values():
                    if isinstance(v, list):
                        items.extend(v)
                    elif isinstance(v, dict):
                        items.append(v)
        for item in items:
            if isinstance(item, dict) and "__plugin" in item:
                result.add(item["__plugin"])
    except Exception as exc:
        print(f"  Warning: Failed to parse {filepath}: {exc}", file=sys.stderr)
    return result


def _detect_components(plugin_path: pathlib.Path) -> list[str]:
    """Detect which component types a plugin provides."""
    comp_types = []
    if any((plugin_path / "skills").glob("*/")):
        comp_types.append("skills")
    if any((plugin_path / "commands").glob("*.md")):
        comp_types.append("commands")
    if any((plugin_path / "droids").glob("*.md")):
        comp_types.append("droids")
    if any((plugin_path / "rules").glob("*.md")):
        comp_types.append("rules")
    if any((plugin_path / "agents").glob("*/*")):
        comp_types.append("agents")
    if (plugin_path / "hooks").is_dir():
        comp_types.append("hooks")
    return comp_types


def _build_layers(
    factory_home: pathlib.Path,
    cursor_home: pathlib.Path,
    repo_root: pathlib.Path,
    claude_home: pathlib.Path | None = None,
) -> list[tuple[str, pathlib.Path, dict[str, str]]]:
    """Build the layer scan list (user-level + project-level)."""
    layers: list[tuple[str, pathlib.Path, dict[str, str]]] = [
        (
            f"User-level (Droid - {factory_home})",
            factory_home,
            {
                "skills": "skills",
                "commands": "commands",
                "droids": "droids",
                "rules": "rules",
                "hooks": "hooks",
            },
        ),
        (
            f"User-level (Cursor - {cursor_home})",
            cursor_home,
            {
                "skills": "skills",
                "commands": "commands",
                "agents": "agents",
                "rules": "rules",
            },
        ),
    ]

    if claude_home is not None:
        layers.append(
            (
                f"User-level (Claude - {claude_home})",
                claude_home,
                {
                    "skills": "skills",
                    "commands": "commands",
                    "agents": "agents",
                    "hooks": "hooks",
                },
            )
        )

    for harness, dirname in [
        ("Droid", ".factory"),
        ("Cursor", ".cursor"),
        ("Claude", ".claude"),
    ]:
        proj_dir = repo_root / dirname
        comp_map: dict[str, str] = {"skills": "skills", "commands": "commands"}
        if harness == "Droid":
            comp_map["droids"] = "droids"
        else:
            comp_map["agents"] = "agents"
        comp_map["rules"] = "rules"
        comp_map["hooks"] = "hooks"
        layers.append((f"Project-level ({harness} - {proj_dir})", proj_dir, comp_map))

    copilot_dir = repo_root / ".github" / "copilot"
    layers.append(
        (
            f"Project-level (Copilot - {copilot_dir})",
            copilot_dir,
            {"skills": "skills", "agents": "agents", "rules": "rules"},
        )
    )
    return layers


@dataclass
class ScanResult:
    """Collected plugin status data from all harness layers."""

    layer_results: list[tuple[str, dict[str, list[str]]]] = field(default_factory=list)
    available: list[tuple[str, str, list[str]]] = field(default_factory=list)
    not_installed: list[tuple[str, str, list[str]]] = field(default_factory=list)


def _collect_plugin_data(
    plugins_dir: pathlib.Path,
    factory_home: pathlib.Path,
    cursor_home: pathlib.Path,
    repo_root: pathlib.Path,
    *,
    claude_home: pathlib.Path | None = None,
    detect_components: bool = False,
    json_output: bool = False,
) -> ScanResult:
    """Scan all harness layers and collect plugin status data."""
    plugins_dir_resolved = plugins_dir.resolve()
    layers = _build_layers(factory_home, cursor_home, repo_root, claude_home)

    all_installed: set[str] = set()
    layer_results: list[tuple[str, dict[str, list[str]]]] = []

    for layer_label, base_path, comp_map in layers:
        found: dict[str, list[str]] = {}

        # Manifest tracks copy-installed plugins (Cursor)
        manifest_plugins = _read_manifest(base_path)
        for m_plugin, m_data in manifest_plugins.items():
            if m_plugin not in found:
                found[m_plugin] = []
            found[m_plugin].extend(_manifest_to_components(m_data))

        for comp_type, subdir in comp_map.items():
            target_dir = base_path / subdir
            if not target_dir.exists():
                continue
            for entry in sorted(target_dir.iterdir()):
                if entry.is_symlink() and not entry.exists():
                    broken_target = str(entry.readlink())
                    if not json_output:
                        print(
                            f"  Warning: Broken symlink: {entry} -> {broken_target}",
                            file=sys.stderr,
                        )
                    continue
                if entry.is_symlink():
                    resolved = entry.resolve()
                    if resolved.is_relative_to(plugins_dir_resolved):
                        rel = resolved.relative_to(plugins_dir_resolved)
                        plugin_name = _plugin_name_from_rel(rel)
                        if plugin_name not in found:
                            found[plugin_name] = []
                        found[plugin_name].append(f"{comp_type}: {entry.name}")

        hook_candidates = [
            base_path / "hooks.json",
            base_path / "hooks" / "hooks.json",
            base_path / "settings.json",
        ]
        for hc in hook_candidates:
            if hc.exists() and not hc.is_symlink():
                for p in _extract_hook_plugins(hc):
                    if p not in found:
                        found[p] = []
                    found[p].append(f"hooks: {hc.name} (merged)")

        # Copilot hooks live in .github/hooks/ (separate from .github/copilot/)
        if "Copilot" in layer_label:
            copilot_hooks_path = base_path.parent / "hooks"
            copilot_hook_candidates = [
                copilot_hooks_path / "hooks.json",
            ]
            for hc in copilot_hook_candidates:
                if hc.exists() and not hc.is_symlink():
                    for p in _extract_hook_plugins(hc):
                        if p not in found:
                            found[p] = []
                        found[p].append(f"hooks: {hc.name} (merged, .github/hooks/)")
            if copilot_hooks_path.exists():
                for entry in sorted(copilot_hooks_path.iterdir()):
                    if entry.is_symlink():
                        resolved = entry.resolve()
                        if resolved.is_relative_to(plugins_dir_resolved):
                            rel = resolved.relative_to(plugins_dir_resolved)
                            plugin_name = _plugin_name_from_rel(rel)
                            if plugin_name not in found:
                                found[plugin_name] = []
                            found[plugin_name].append(
                                f"hooks: {entry.name} (.github/hooks/)"
                            )

        all_installed.update(found.keys())
        if found:
            layer_results.append((layer_label, found))

    available: list[tuple[str, str, list[str]]] = []
    if plugins_dir.exists():
        for p in sorted(plugins_dir.iterdir()):
            if not p.is_dir() or p.name.startswith("."):
                continue
            readme = p / "README.md"
            desc = "No description available"
            if readme.exists():
                try:
                    for line in readme.read_text(encoding="utf-8").splitlines():
                        stripped = line.strip()
                        if (
                            stripped
                            and not stripped.startswith("#")
                            and not stripped.startswith("---")
                        ):
                            desc = stripped[:120]
                            break
                except Exception:
                    pass
            comp_types = _detect_components(p) if detect_components else []
            available.append((p.name, desc, comp_types))

    not_installed = [(n, d, c) for n, d, c in available if n not in all_installed]

    return ScanResult(
        layer_results=layer_results,
        available=available,
        not_installed=not_installed,
    )


def scan(
    plugins_dir: pathlib.Path,
    factory_home: pathlib.Path,
    cursor_home: pathlib.Path,
    repo_root: pathlib.Path,
    *,
    claude_home: pathlib.Path | None = None,
    show_installed: bool = True,
    show_available: bool = True,
    json_output: bool = False,
    verbose: bool = False,
) -> None:
    """Run the full plugin status scan and print results."""
    result = _collect_plugin_data(
        plugins_dir,
        factory_home,
        cursor_home,
        repo_root,
        claude_home=claude_home,
        detect_components=verbose or json_output,
        json_output=json_output,
    )

    if json_output:
        out: dict = {}
        if show_installed:
            out["installed"] = {
                layer: dict(found_items) for layer, found_items in result.layer_results
            }
        if show_available:
            out["not_installed"] = [
                {"name": n, "description": d, "components": c}
                for n, d, c in result.not_installed
            ]
            out["all_available"] = [
                {"name": n, "description": d, "components": c}
                for n, d, c in result.available
            ]
        print(json.dumps(out, indent=2))
    else:
        if show_installed:
            print("Installed Plugins:")
            print("=" * 60)
            if result.layer_results:
                for layer_label, found_items in result.layer_results:
                    print(f"\n  {layer_label}:")
                    for plugin, components in sorted(found_items.items()):
                        print(f"    {plugin}")
                        for c in components:
                            print(f"      {c}")
            else:
                print("\n  (none)")

        if show_installed and show_available:
            print()

        if show_available:
            print("Not Installed:")
            print("=" * 60)
            if result.not_installed:
                for name, desc, comp_types in result.not_installed:
                    if verbose and comp_types:
                        print(f"  {name} ({', '.join(comp_types)}) -- {desc}")
                    else:
                        print(f"  {name} -- {desc}")
            else:
                print("  (all plugins are installed)")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Plugin status scanner")
    parser.add_argument(
        "--plugins-dir",
        required=True,
        type=pathlib.Path,
        help="Path to plugins directory",
    )
    parser.add_argument(
        "--factory-home",
        required=True,
        type=pathlib.Path,
        help="Factory home directory",
    )
    parser.add_argument(
        "--cursor-home", required=True, type=pathlib.Path, help="Cursor home directory"
    )
    parser.add_argument(
        "--claude-home",
        type=pathlib.Path,
        default=None,
        help="Claude Code home directory",
    )
    parser.add_argument(
        "--repo-root", required=True, type=pathlib.Path, help="Repository root path"
    )
    parser.add_argument(
        "--show-installed",
        action="store_true",
        default=False,
        help="Show installed plugins",
    )
    parser.add_argument(
        "--show-available",
        action="store_true",
        default=False,
        help="Show available plugins",
    )
    parser.add_argument(
        "--json", action="store_true", default=False, help="JSON output"
    )
    parser.add_argument(
        "--verbose", action="store_true", default=False, help="Verbose output"
    )
    parser.add_argument("legacy_args", nargs="*", help=argparse.SUPPRESS)

    args = parser.parse_args()

    if args.legacy_args and len(args.legacy_args) >= 8:
        scan(
            plugins_dir=pathlib.Path(args.legacy_args[0]),
            factory_home=pathlib.Path(args.legacy_args[1]),
            cursor_home=pathlib.Path(args.legacy_args[2]),
            repo_root=pathlib.Path(args.legacy_args[6]),
            claude_home=args.claude_home,
            show_installed=args.legacy_args[3].lower() == "true",
            show_available=args.legacy_args[4].lower() == "true",
            json_output=args.legacy_args[5].lower() == "true",
            verbose=args.legacy_args[7].lower() == "true",
        )
    else:
        show_installed = args.show_installed
        show_available = args.show_available
        if not show_installed and not show_available:
            show_installed = True
            show_available = True
        scan(
            plugins_dir=args.plugins_dir,
            factory_home=args.factory_home,
            cursor_home=args.cursor_home,
            repo_root=args.repo_root,
            claude_home=args.claude_home,
            show_installed=show_installed,
            show_available=show_available,
            json_output=args.json,
            verbose=args.verbose,
        )


if __name__ == "__main__":
    main()
