#!/usr/bin/env python3
"""Validation helpers for plugin context manifests."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


MANIFEST_NAME = "context-manifest.json"
_RUNTIME_BUNDLE_FIELDS = ("entrypoint", "required", "conditional")


@dataclass(frozen=True)
class ContextManifestIssue:
    """One manifest validation issue."""

    plugin: str
    manifest_path: Path
    field: str
    path: str
    message: str


@dataclass(frozen=True)
class ContextManifestValidationResult:
    """Validation result for all discovered context manifests."""

    manifest_count: int
    issues: list[ContextManifestIssue]

    @property
    def issue_count(self) -> int:
        return len(self.issues)


@dataclass(frozen=True)
class ContextBundleDefinition:
    """One active-context bundle declared by a plugin manifest."""

    plugin: str
    plugin_root: Path
    bundle: str
    entrypoint: str
    required: list[str]
    conditional: list[str]
    budget_tokens: int


@dataclass(frozen=True)
class _PluginManifest:
    plugin: str
    plugin_root: Path
    manifest_path: Path
    data: dict[str, Any]


def _plugin_roots(plugins_dir: Path) -> list[Path]:
    if not plugins_dir.exists():
        return []

    roots: list[Path] = []
    for child in sorted(plugins_dir.iterdir()):
        if not child.is_dir():
            continue
        if child.name == "3rd-party":
            roots.extend(
                sorted(
                    third_party
                    for third_party in child.iterdir()
                    if third_party.is_dir()
                )
            )
        else:
            roots.append(child)
    return roots


def _load_manifests(
    plugins_dir: Path,
) -> tuple[list[_PluginManifest], list[ContextManifestIssue]]:
    manifests: list[_PluginManifest] = []
    issues: list[ContextManifestIssue] = []

    for plugin_root in _plugin_roots(plugins_dir):
        manifest_path = plugin_root / MANIFEST_NAME
        if not manifest_path.is_file():
            continue
        try:
            data = json.loads(manifest_path.read_text())
        except json.JSONDecodeError as exc:
            issues.append(
                ContextManifestIssue(
                    plugin=plugin_root.name,
                    manifest_path=manifest_path,
                    field="<json>",
                    path="",
                    message=f"Invalid JSON: {exc.msg}.",
                )
            )
            continue
        if not isinstance(data, dict):
            issues.append(
                ContextManifestIssue(
                    plugin=plugin_root.name,
                    manifest_path=manifest_path,
                    field="<root>",
                    path="",
                    message="Manifest root must be an object.",
                )
            )
            continue
        manifests.append(
            _PluginManifest(
                plugin=plugin_root.name,
                plugin_root=plugin_root,
                manifest_path=manifest_path,
                data=data,
            )
        )

    return manifests, issues


def _as_path_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, str)]
    return []


def _validate_path(
    manifest: _PluginManifest,
    *,
    field: str,
    relative_path: str,
    runtime_bundle_path: bool,
) -> ContextManifestIssue | None:
    path = manifest.plugin_root / relative_path
    if not path.exists():
        return ContextManifestIssue(
            plugin=manifest.plugin,
            manifest_path=manifest.manifest_path,
            field=field,
            path=relative_path,
            message="Path does not exist.",
        )
    if runtime_bundle_path and path.is_dir():
        return ContextManifestIssue(
            plugin=manifest.plugin,
            manifest_path=manifest.manifest_path,
            field=field,
            path=relative_path,
            message="Runtime bundle paths must point to files, not directories.",
        )
    return None


def _validate_manifest(manifest: _PluginManifest) -> list[ContextManifestIssue]:
    issues: list[ContextManifestIssue] = []

    declared_plugin = manifest.data.get("plugin")
    if declared_plugin != manifest.plugin:
        issues.append(
            ContextManifestIssue(
                plugin=manifest.plugin,
                manifest_path=manifest.manifest_path,
                field="plugin",
                path=str(declared_plugin or ""),
                message="Manifest plugin name must match directory name.",
            )
        )

    bundles = manifest.data.get("bundles", {})
    if isinstance(bundles, dict):
        for bundle_name, bundle in bundles.items():
            if not isinstance(bundle, dict):
                continue
            for field_name in _RUNTIME_BUNDLE_FIELDS:
                for relative_path in _as_path_list(bundle.get(field_name)):
                    issue = _validate_path(
                        manifest,
                        field=f"bundles.{bundle_name}.{field_name}",
                        relative_path=relative_path,
                        runtime_bundle_path=True,
                    )
                    if issue is not None:
                        issues.append(issue)

    for relative_path in _as_path_list(manifest.data.get("human_only")):
        issue = _validate_path(
            manifest,
            field="human_only",
            relative_path=relative_path,
            runtime_bundle_path=False,
        )
        if issue is not None:
            issues.append(issue)

    return issues


def validate_context_manifests(
    plugins_dir: Path | str,
) -> ContextManifestValidationResult:
    """Validate every plugin context manifest under a plugins directory."""

    manifests, issues = _load_manifests(Path(plugins_dir))
    for manifest in manifests:
        issues.extend(_validate_manifest(manifest))
    return ContextManifestValidationResult(
        manifest_count=len(manifests),
        issues=issues,
    )


def format_context_manifest_report(result: ContextManifestValidationResult) -> str:
    """Format context manifest validation for verification output."""

    lines = ["Context Manifest Report:"]
    if not result.issues:
        lines.append(f"  [OK] {result.manifest_count} context manifest(s) valid")
    else:
        for issue in sorted(
            result.issues,
            key=lambda item: (item.plugin, item.field, item.path, item.message),
        ):
            lines.append(
                "  [WARN] "
                f"plugin={issue.plugin} "
                f"field={issue.field} "
                f"path={issue.path!r} "
                f"message={issue.message!r}"
            )
    return "\n".join(lines)


def collect_context_bundles(plugins_dir: Path | str) -> list[ContextBundleDefinition]:
    """Collect active-context bundle definitions from plugin manifests."""

    manifests, _issues = _load_manifests(Path(plugins_dir))
    bundles: list[ContextBundleDefinition] = []
    for manifest in manifests:
        manifest_bundles = manifest.data.get("bundles", {})
        if not isinstance(manifest_bundles, dict):
            continue
        for bundle_name, bundle in manifest_bundles.items():
            if not isinstance(bundle, dict):
                continue
            entrypoint = bundle.get("entrypoint")
            if not isinstance(entrypoint, str):
                entrypoint = ""
            budget_tokens = bundle.get("budget_tokens", 0)
            if not isinstance(budget_tokens, int):
                budget_tokens = 0
            bundles.append(
                ContextBundleDefinition(
                    plugin=manifest.plugin,
                    plugin_root=manifest.plugin_root,
                    bundle=str(bundle_name),
                    entrypoint=entrypoint,
                    required=_as_path_list(bundle.get("required")),
                    conditional=_as_path_list(bundle.get("conditional")),
                    budget_tokens=budget_tokens,
                )
            )
    return bundles
