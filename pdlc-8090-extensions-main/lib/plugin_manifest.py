#!/usr/bin/env python3
"""Plugin manifest manager for tracking file-copy installations.

When a harness doesn't reliably support symlinks (e.g. Cursor), installed
components are real file copies.  This module maintains a JSON manifest
that records provenance so that uninstall, verify, and status operations
can identify which files belong to which plugin.

Manifest location: <target_dir>/.plugin-manifest.json

CLI usage (called from plugins-install.sh):
    python3 lib/plugin_manifest.py add          <manifest> <plugin> <source_dir> <type> <name> <is_dir>
    python3 lib/plugin_manifest.py remove       <manifest> <plugin>
    python3 lib/plugin_manifest.py remove-entry <manifest> <plugin> <type> <name>
    python3 lib/plugin_manifest.py is-installed <manifest> <plugin>
    python3 lib/plugin_manifest.py list         <manifest>
    python3 lib/plugin_manifest.py owner        <manifest> <type> <name>
    python3 lib/plugin_manifest.py owned-names  <manifest> <plugin> <type>
    python3 lib/plugin_manifest.py check-source <manifest> <plugin> <prefix>
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path

from json_io import load_json, save_json

MANIFEST_FILENAME = ".plugin-manifest.json"

_MANIFEST_DEFAULT: dict = {"version": 1, "plugins": {}}


def add_component(
    manifest_path: str,
    plugin_name: str,
    source_dir: str,
    component_type: str,
    component_name: str,
    is_dir: str,
) -> None:
    """Register a copied component in the manifest."""
    add_components(
        manifest_path,
        plugin_name,
        source_dir,
        [(component_type, component_name, is_dir)],
    )


def add_components(
    manifest_path: str,
    plugin_name: str,
    source_dir: str,
    components: list[tuple[str, str, str]],
) -> None:
    """Add multiple components in a single read-write cycle.

    Each element of *components* is a ``(component_type, component_name,
    is_dir)`` tuple following the same conventions as :func:`add_component`.
    """
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    plugins = data.setdefault("plugins", {})
    plugin = plugins.setdefault(
        plugin_name, {"source_dir": source_dir, "components": []}
    )
    plugin["source_dir"] = source_dir
    for component_type, component_name, is_dir in components:
        is_dir_bool = is_dir.lower() == "true"
        plugin["components"] = [
            c
            for c in plugin["components"]
            if not (c["type"] == component_type and c["name"] == component_name)
        ]
        plugin["components"].append(
            {
                "type": component_type,
                "name": component_name,
                "is_dir": is_dir_bool,
            }
        )
    save_json(p, data)


def remove_plugin(manifest_path: str, plugin_name: str) -> None:
    """Remove a plugin from the manifest, printing its components as JSON lines."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    plugins = data.get("plugins", {})
    removed = plugins.pop(plugin_name, None)
    if removed:
        if not plugins:
            p.unlink(missing_ok=True)
        else:
            save_json(p, data)
    for comp in (removed or {}).get("components", []):
        print(json.dumps(comp))


def is_installed(manifest_path: str, plugin_name: str) -> bool:
    """Return True if plugin is in manifest, False otherwise."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    return plugin_name in data.get("plugins", {})


def list_plugins(manifest_path: str) -> None:
    """Print the full plugins dict as JSON."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    print(json.dumps(data.get("plugins", {})))


def check_component_owner(
    manifest_path: str, component_type: str, component_name: str
) -> str | None:
    """Return the plugin name that owns a component, or None if not found."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    for pname, pdata in data.get("plugins", {}).items():
        for c in pdata.get("components", []):
            if c["type"] == component_type and c["name"] == component_name:
                return pname
    return None


def list_owned_names(manifest_path: str, plugin_name: str, component_type: str) -> None:
    """Print component names owned by a plugin for a given type, one per line.

    Used by plugins-install.sh to batch-load ownership info in a single
    Python invocation instead of forking once per directory entry.
    """
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    pdata = data.get("plugins", {}).get(plugin_name)
    if not pdata:
        return
    for c in pdata.get("components", []):
        if c.get("type") == component_type:
            name = c.get("name")
            if name:
                print(name)


def remove_entry(
    manifest_path: str,
    plugin_name: str,
    component_type: str,
    component_name: str,
) -> None:
    """Remove a single component entry from a plugin's manifest."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    pdata = data.get("plugins", {}).get(plugin_name)
    if not pdata:
        return
    pdata["components"] = [
        c
        for c in pdata.get("components", [])
        if not (c["type"] == component_type and c["name"] == component_name)
    ]
    if not pdata["components"]:
        data["plugins"].pop(plugin_name, None)
        if not data["plugins"]:
            p.unlink(missing_ok=True)
            return
    save_json(p, data)


def check_plugin_source(
    manifest_path: str, plugin_name: str, plugins_prefix: str
) -> bool:
    """Return True if the plugin's source_dir starts with the given prefix."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    pdata = data.get("plugins", {}).get(plugin_name)
    if pdata and pdata.get("source_dir", "").startswith(
        plugins_prefix.rstrip("/") + "/"
    ):
        return True
    return False


def main() -> None:
    if len(sys.argv) < 2:
        print(
            "Usage: plugin_manifest.py <command> [args...]",
            file=sys.stderr,
        )
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    commands: dict[str, tuple[Callable, int]] = {
        "add": (add_component, 6),
        "remove": (remove_plugin, 2),
        "remove-entry": (remove_entry, 4),
        "is-installed": (is_installed, 2),
        "list": (list_plugins, 1),
        "owner": (check_component_owner, 3),
        "owned-names": (list_owned_names, 3),
        "check-source": (check_plugin_source, 3),
    }

    if cmd not in commands:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)

    func, expected_args = commands[cmd]
    if len(args) < expected_args:
        print(
            f"Error: '{cmd}' expects {expected_args} arguments, got {len(args)}",
            file=sys.stderr,
        )
        sys.exit(1)

    result = func(*args[:expected_args])

    if cmd == "is-installed":
        sys.exit(0 if result else 1)
    elif cmd == "owner":
        if result is not None:
            print(result)
        else:
            sys.exit(1)
    elif cmd == "check-source":
        sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
