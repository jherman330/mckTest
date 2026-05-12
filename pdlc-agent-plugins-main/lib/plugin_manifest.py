#!/usr/bin/env python3
"""Plugin manifest manager for tracking file-copy installations.

When a harness doesn't reliably support symlinks (e.g. Cursor), installed
components are real file copies.  This module maintains a JSON manifest
that records provenance so that uninstall, verify, and status operations
can identify which files belong to which plugin.

Manifest location: <target_dir>/.plugin-manifest.json

This module also provides helpers for parsing a plugin's ``prereqs.json``
file, which declares two kinds of inter-plugin relationships:

* ``depends_on`` — hard dependencies. The installer blocks installation
  unless every listed plugin is already installed.
* ``recommends`` — soft recommendations. The installer emits an
  informational notice when a recommended plugin is missing but does not
  block installation. Use this when another plugin enhances the
  experience but is not required for correct behavior.

CLI usage (called from plugins-install.sh):
    python3 lib/plugin_manifest.py add           <manifest> <plugin> <source_dir> <type> <name> <is_dir>
    python3 lib/plugin_manifest.py remove        <manifest> <plugin>
    python3 lib/plugin_manifest.py remove-entry  <manifest> <plugin> <type> <name>
    python3 lib/plugin_manifest.py is-installed  <manifest> <plugin>
    python3 lib/plugin_manifest.py list          <manifest>
    python3 lib/plugin_manifest.py owner         <manifest> <type> <name>
    python3 lib/plugin_manifest.py owned-names   <manifest> <plugin> <type>
    python3 lib/plugin_manifest.py check-source  <manifest> <plugin> <prefix>
    python3 lib/plugin_manifest.py prereqs       <prereqs_json> depends_on|recommends
    python3 lib/plugin_manifest.py find-orphans  <manifest> <target_dir>
"""

from __future__ import annotations

import json
import sys
import hashlib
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


def list_components(manifest_path: str, plugin_name: str) -> None:
    """Print a plugin's component list as JSON lines without modifying the manifest."""
    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    pdata = data.get("plugins", {}).get(plugin_name)
    for comp in (pdata or {}).get("components", []):
        print(json.dumps(comp))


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


# ---------------------------------------------------------------------------
# prereqs.json parsing — inter-plugin relationship declarations
# ---------------------------------------------------------------------------

_PREREQS_RELATIONSHIP_KEYS = frozenset({"depends_on", "recommends"})
_PREREQS_TOP_LEVEL_KEYS = _PREREQS_RELATIONSHIP_KEYS | {"dependencies"}


def _load_prereqs_data(prereqs_path: str) -> dict:
    p = Path(prereqs_path)
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text())
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return {}
    if not isinstance(data, dict):
        return {}
    unknown_keys = sorted(set(data) - _PREREQS_TOP_LEVEL_KEYS)
    if unknown_keys:
        raise ValueError(
            "Unknown prereqs top-level field(s): "
            f"{', '.join(repr(k) for k in unknown_keys)}. "
            f"Expected only {sorted(_PREREQS_TOP_LEVEL_KEYS)}."
        )
    return data


def read_prereqs_field(prereqs_path: str, field: str) -> list[str]:
    """Return the list of plugin names declared under ``field`` in a prereqs file.

    Supports the ``depends_on`` (hard) and ``recommends`` (soft) relationship
    keys. Returns an empty list when the file or field is absent, when the
    file cannot be parsed, or when the declared value is not a list. If the
    declared value is a list, returns only its non-empty string entries.
    Unknown fields raise ``ValueError`` so typos surface at install time
    instead of being silently ignored.
    """
    if field not in _PREREQS_RELATIONSHIP_KEYS:
        raise ValueError(
            f"Unknown prereqs relationship field: {field!r}. "
            f"Expected one of {sorted(_PREREQS_RELATIONSHIP_KEYS)}."
        )
    data = _load_prereqs_data(prereqs_path)
    values = data.get(field, [])
    if not isinstance(values, list):
        return []
    return [v for v in values if isinstance(v, str) and v]


def find_orphans(manifest_path: str, target_dir: str) -> None:
    """Print manifest entries whose files no longer exist on disk.

    Output format: ``plugin_name\\tcomponent_type\\tcomponent_name`` per line.
    """
    _TYPE_TO_SUBDIR = {
        "skill": "skills",
        "command": "commands",
        "agent": "agents",
        "rule": "rules",
        "reference": "skills/_references",
        "hook script": "hooks",
        "hook config": "hooks",
    }

    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    target = Path(target_dir)

    for plugin_name, pdata in data.get("plugins", {}).items():
        for comp in pdata.get("components", []):
            ctype = comp.get("type", "")
            cname = comp.get("name", "")
            subdir = _TYPE_TO_SUBDIR.get(ctype)
            if not subdir or not cname:
                continue
            expected = target / subdir / cname
            if not expected.exists():
                print(f"{plugin_name}\t{ctype}\t{cname}")


def _installed_component_path(target_dir: Path, component: dict) -> Path | None:
    ctype = component.get("type", "")
    cname = component.get("name", "")
    if not cname:
        return None
    type_to_subdir = {
        "skill": "skills",
        "command": "commands",
        "agent": "agents",
        "rule": "rules",
        "reference": "skills/_references",
        "hook script": "hooks",
        "hook config": "hooks",
    }
    subdir = type_to_subdir.get(ctype)
    if not subdir:
        return None
    return target_dir / subdir / cname


def _source_component_candidates(source_dir: Path, component: dict) -> list[Path]:
    ctype = component.get("type", "")
    cname = component.get("name", "")
    if not cname:
        return []
    if ctype == "skill":
        return [source_dir / "skills" / cname]
    if ctype == "command":
        return [source_dir / "commands" / cname]
    if ctype == "rule":
        return [source_dir / "rules" / cname]
    if ctype == "reference":
        return [source_dir / "references"]
    if ctype == "agent":
        return [
            source_dir / "agents" / cname,
            source_dir / "agents" / "cursor" / cname,
            source_dir / "droids" / cname,
        ]
    if ctype in {"hook script", "hook config"}:
        return [
            source_dir / "hooks" / cname,
            source_dir / "hooks" / "cursor" / "hooks" / cname,
            source_dir / "hooks" / "factory" / "hooks" / cname,
            source_dir / "hooks" / "claude" / "hooks" / cname,
            source_dir / "hooks" / "copilot" / "hooks" / cname,
        ]
    return []


def _first_existing_path(candidates: list[Path]) -> Path | None:
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _digest_path(path: Path) -> str:
    digest = hashlib.sha256()
    if path.is_file():
        digest.update(b"file\0")
        digest.update(path.read_bytes())
        return digest.hexdigest()

    digest.update(b"dir\0")
    for child in sorted(item for item in path.rglob("*") if item.is_file()):
        digest.update(str(child.relative_to(path)).encode("utf-8"))
        digest.update(b"\0")
        digest.update(child.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def check_staleness(
    manifest_path: str, plugin_name: str, target_dir: str
) -> list[dict]:
    """Return stale/missing component records for one manifest plugin."""

    p = Path(manifest_path)
    data = load_json(p, default=_MANIFEST_DEFAULT)
    pdata = data.get("plugins", {}).get(plugin_name)
    if not pdata:
        return []

    source_dir = Path(pdata.get("source_dir", ""))
    target = Path(target_dir)
    issues: list[dict] = []
    for component in pdata.get("components", []):
        ctype = component.get("type", "")
        cname = component.get("name", "")
        installed_path = _installed_component_path(target, component)
        source_path = _first_existing_path(
            _source_component_candidates(source_dir, component)
        )

        base = {
            "plugin": plugin_name,
            "type": ctype,
            "name": cname,
            "source_path": str(source_path or ""),
            "installed_path": str(installed_path or ""),
        }
        if source_path is None:
            issues.append({**base, "status": "missing_source"})
            continue
        if installed_path is None or not installed_path.exists():
            issues.append(
                {
                    **base,
                    "status": "missing_installed",
                    "source_path": str(source_path),
                }
            )
            continue
        if _digest_path(source_path) != _digest_path(installed_path):
            issues.append(
                {
                    **base,
                    "status": "stale",
                    "source_path": str(source_path),
                    "installed_path": str(installed_path),
                }
            )
    return issues


def sort_plugins_by_prereqs(plugins_dir: str, names: list[str]) -> list[str]:
    """Return plugin names in install order, honoring hard deps before soft prefs."""
    hard_graph = {n: [] for n in names}
    soft_graph = {n: [] for n in names}
    for name in names:
        prereqs = Path(plugins_dir) / name / "prereqs.json"
        hard_graph[name] = [
            dep
            for dep in read_prereqs_field(str(prereqs), "depends_on")
            if dep in hard_graph
        ]
        soft_graph[name] = [
            dep
            for dep in read_prereqs_field(str(prereqs), "recommends")
            if dep in soft_graph
        ]

    visited_h: set[str] = set()
    in_stack_h: set[str] = set()

    def visit_hard(node: str) -> None:
        if node in in_stack_h:
            raise ValueError(f"circular dependency detected involving: {node}")
        if node in visited_h:
            return
        visited_h.add(node)
        in_stack_h.add(node)
        for dep in hard_graph.get(node, []):
            visit_hard(dep)
        in_stack_h.discard(node)

    for name in sorted(names):
        visit_hard(name)

    graph = {name: list(deps) for name, deps in hard_graph.items()}

    def reaches(start: str, target: str) -> bool:
        seen: set[str] = set()

        def walk(node: str) -> bool:
            if node == target:
                return True
            if node in seen:
                return False
            seen.add(node)
            return any(walk(dep) for dep in graph.get(node, []))

        return walk(start)

    for node in sorted(names):
        for dep in soft_graph.get(node, []):
            if dep not in graph[node] and not reaches(dep, node):
                graph[node].append(dep)

    visited: set[str] = set()
    order: list[str] = []

    def visit(node: str) -> None:
        if node in visited:
            return
        visited.add(node)
        for dep in graph.get(node, []):
            visit(dep)
        order.append(node)

    for name in sorted(names):
        visit(name)
    return order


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
        "list-components": (list_components, 2),
        "is-installed": (is_installed, 2),
        "list": (list_plugins, 1),
        "owner": (check_component_owner, 3),
        "owned-names": (list_owned_names, 3),
        "check-source": (check_plugin_source, 3),
        "check-staleness": (check_staleness, 3),
        "prereqs": (read_prereqs_field, 2),
        "find-orphans": (find_orphans, 2),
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
    elif cmd == "check-staleness":
        print(json.dumps(result or []))
        sys.exit(1 if result else 0)
    elif cmd == "prereqs":
        for name in result or []:
            print(name)


if __name__ == "__main__":
    main()
