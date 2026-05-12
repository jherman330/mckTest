"""Manifest schema for PDLC doc sync — v1 (flat) and v2 (hierarchical).

v2 adds optional `children` to features and `$schema: sync-manifest-v2`.
v1 manifests are auto-promoted: features without `children` are treated as leaf nodes.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

_KNOWN_SCHEMAS = {"sync-manifest-v1", "sync-manifest-v2"}


@dataclass
class ManifestFeatureV2:
    """A feature with optional children for parent-child grouping."""

    title: str
    requirement: str | None = None
    blueprint: str | None = None
    children: list[ManifestFeatureV2] = field(default_factory=list)

    @property
    def is_parent(self) -> bool:
        return len(self.children) > 0

    def all_features_flat(self) -> list[ManifestFeatureV2]:
        """Return self + all children in a flat list (self first)."""
        result: list[ManifestFeatureV2] = [self]
        for child in self.children:
            result.extend(child.all_features_flat())
        return result


@dataclass
class SyncManifestV2:
    """Parsed and validated manifest."""

    schema_version: str  # "sync-manifest-v1" or "sync-manifest-v2"
    name: str = ""
    version: str = ""
    description: str = ""
    docs_root: Path = field(default_factory=Path)
    docs_root_raw: str = ""
    features: list[ManifestFeatureV2] = field(default_factory=list)
    artifact_folder: str = ""
    artifact_source: str = ""
    artifact_glob: str = "*.md"
    exclude: list[str] = field(default_factory=list)

    def all_features_flat(self) -> list[ManifestFeatureV2]:
        """All features as a flat list (parents before their children)."""
        result = []
        for f in self.features:
            result.extend(f.all_features_flat())
        return result

    @property
    def parent_features(self) -> list[ManifestFeatureV2]:
        return [f for f in self.features if f.is_parent]


def _parse_feature(raw: dict) -> ManifestFeatureV2:
    """Parse a single feature entry (v1 or v2)."""
    children = []
    for child_raw in raw.get("children", []):
        children.append(_parse_feature(child_raw))
    title = raw.get("title")
    if not title:
        raise ValueError(
            f"Manifest feature entry missing required 'title' field: {raw!r}"
        )
    return ManifestFeatureV2(
        title=title,
        requirement=raw.get("requirement"),
        blueprint=raw.get("blueprint"),
        children=children,
    )


def load_manifest(path: Path) -> SyncManifestV2:
    """Load a manifest file, auto-detecting v1 vs v2."""
    data = json.loads(path.read_text(encoding="utf-8"))
    schema = data.get("$schema", "sync-manifest-v1")
    if schema not in _KNOWN_SCHEMAS:
        raise ValueError(
            f"Unrecognized manifest schema: {schema!r}; "
            f"expected one of {sorted(_KNOWN_SCHEMAS)}"
        )
    docs_root_raw = data.get("docs_root", ".")
    docs_root = (path.parent / docs_root_raw).resolve()

    features = []
    for feat_raw in data.get("features", []):
        features.append(_parse_feature(feat_raw))

    artifacts_cfg = data.get("artifacts", {})
    return SyncManifestV2(
        schema_version=schema,
        name=data.get("name", ""),
        version=data.get("version", ""),
        description=data.get("description", ""),
        docs_root=docs_root,
        docs_root_raw=docs_root_raw,
        features=features,
        artifact_folder=artifacts_cfg.get("folder", "")
        or artifacts_cfg.get("path", ""),
        artifact_source=artifacts_cfg.get("source", ""),
        artifact_glob=artifacts_cfg.get("glob", "*.md"),
        exclude=data.get("exclude", []),
    )


def validate_manifest(manifest: SyncManifestV2) -> list[str]:
    """Validate a loaded manifest. Returns list of error strings."""
    errors = []
    if not manifest.docs_root.is_dir():
        errors.append(f"docs_root not found: {manifest.docs_root}")

    seen_titles: set[str] = set()
    for feat in manifest.all_features_flat():
        if feat.title in seen_titles:
            errors.append(f"Duplicate feature title: {feat.title}")
        seen_titles.add(feat.title)

        if feat.requirement:
            req_path = manifest.docs_root / feat.requirement
            if not req_path.exists():
                errors.append(f"Missing requirement for '{feat.title}': {req_path}")
        if feat.blueprint:
            bp_path = manifest.docs_root / feat.blueprint
            if not bp_path.exists():
                errors.append(f"Missing blueprint for '{feat.title}': {bp_path}")

    return errors


def migrate_v1_to_v2(manifest_path: Path) -> SyncManifestV2:
    """Load a v1 manifest and auto-discover parent-child from directory structure.

    Heuristic: if a feature's requirement path is `requirements/<slug>.md` AND
    a directory `requirements/<slug>/` exists with .md files, the feature becomes
    a parent with children discovered from that directory.
    """
    manifest = load_manifest(manifest_path)
    manifest.schema_version = "sync-manifest-v2"

    new_features: list[ManifestFeatureV2] = []
    consumed_paths: set[str] = set()

    for feat in manifest.features:
        if feat.requirement:
            req_stem = Path(feat.requirement).stem
            req_parent = Path(feat.requirement).parent
            child_dir = manifest.docs_root / req_parent / req_stem
            if child_dir.is_dir():
                children = []
                for child_md in sorted(child_dir.glob("*.md")):
                    child_rel_req = str(req_parent / req_stem / child_md.name)
                    child_rel_bp = None
                    if feat.blueprint:
                        bp_parent = Path(feat.blueprint).parent
                        bp_stem = Path(feat.blueprint).stem
                        candidate_bp = (
                            manifest.docs_root / bp_parent / bp_stem / child_md.name
                        )
                        if candidate_bp.exists():
                            child_rel_bp = str(bp_parent / bp_stem / child_md.name)
                    child_title = child_md.stem.replace("-", " ").title()
                    children.append(
                        ManifestFeatureV2(
                            title=child_title,
                            requirement=child_rel_req,
                            blueprint=child_rel_bp,
                        )
                    )
                    consumed_paths.add(child_rel_req)
                    if child_rel_bp:
                        consumed_paths.add(child_rel_bp)
                new_features.append(
                    ManifestFeatureV2(
                        title=feat.title,
                        requirement=feat.requirement,
                        blueprint=feat.blueprint,
                        children=children,
                    )
                )
            else:
                new_features.append(feat)
        else:
            new_features.append(feat)

    # Remove standalone features whose paths were consumed as children
    manifest.features = [
        f
        for f in new_features
        if not (f.requirement and f.requirement in consumed_paths)
        and not (f.blueprint and f.blueprint in consumed_paths)
    ]
    return manifest


def save_manifest(manifest: SyncManifestV2, path: Path) -> None:
    """Write a manifest to disk as JSON."""

    def _feat_to_dict(f: ManifestFeatureV2) -> dict:
        d: dict = {"title": f.title}
        if f.requirement:
            d["requirement"] = f.requirement
        if f.blueprint:
            d["blueprint"] = f.blueprint
        if f.children:
            d["children"] = [_feat_to_dict(c) for c in f.children]
        return d

    data: dict = {"$schema": manifest.schema_version}
    if manifest.name:
        data["name"] = manifest.name
    if manifest.version:
        data["version"] = manifest.version
    if manifest.description:
        data["description"] = manifest.description
    data["docs_root"] = manifest.docs_root_raw or str(manifest.docs_root)
    data["features"] = [_feat_to_dict(f) for f in manifest.features]
    if manifest.artifact_folder:
        data["artifacts"] = {
            "folder": manifest.artifact_folder,
            "source": manifest.artifact_source,
            "glob": manifest.artifact_glob,
        }
    if manifest.exclude:
        data["exclude"] = manifest.exclude

    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
