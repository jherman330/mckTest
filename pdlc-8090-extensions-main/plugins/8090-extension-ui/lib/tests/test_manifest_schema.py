"""Tests for manifest_schema module."""

import json
import pytest

from manifest_schema import (
    load_manifest,
    migrate_v1_to_v2,
    save_manifest,
    validate_manifest,
)


@pytest.fixture
def docs_tree(tmp_path):
    """Create a realistic docs tree with parent-child nesting."""
    root = tmp_path / "docs"
    for d in ("requirements", "blueprints", "requirements/auth", "blueprints/auth"):
        (root / d).mkdir(parents=True)
    (root / "requirements/auth.md").write_text("# Auth Parent")
    (root / "requirements/auth/login.md").write_text("# Login")
    (root / "requirements/auth/logout.md").write_text("# Logout")
    (root / "requirements/flat-feature.md").write_text("# Flat Feature")
    (root / "blueprints/auth.md").write_text("# Auth BP Parent")
    (root / "blueprints/auth/login.md").write_text("# Login BP")
    (root / "blueprints/auth/logout.md").write_text("# Logout BP")
    (root / "blueprints/flat-feature.md").write_text("# Flat Feature BP")
    return root


@pytest.fixture
def v1_manifest(tmp_path, docs_tree):
    """Create a v1 manifest with flat paths."""
    manifest = {
        "$schema": "sync-manifest-v1",
        "name": "test-plugin",
        "docs_root": str(docs_tree),
        "features": [
            {
                "title": "Auth",
                "requirement": "requirements/auth.md",
                "blueprint": "blueprints/auth.md",
            },
            {
                "title": "Flat Feature",
                "requirement": "requirements/flat-feature.md",
                "blueprint": "blueprints/flat-feature.md",
            },
        ],
        "exclude": ["inputs/"],
    }
    path = tmp_path / "sync-manifest.json"
    path.write_text(json.dumps(manifest, indent=2))
    return path


@pytest.fixture
def v2_manifest(tmp_path, docs_tree):
    """Create a v2 manifest with children."""
    manifest = {
        "$schema": "sync-manifest-v2",
        "name": "test-plugin",
        "docs_root": str(docs_tree),
        "features": [
            {
                "title": "Auth",
                "requirement": "requirements/auth.md",
                "blueprint": "blueprints/auth.md",
                "children": [
                    {
                        "title": "Login",
                        "requirement": "requirements/auth/login.md",
                        "blueprint": "blueprints/auth/login.md",
                    },
                    {
                        "title": "Logout",
                        "requirement": "requirements/auth/logout.md",
                        "blueprint": "blueprints/auth/logout.md",
                    },
                ],
            },
            {
                "title": "Flat Feature",
                "requirement": "requirements/flat-feature.md",
                "blueprint": "blueprints/flat-feature.md",
            },
        ],
        "exclude": ["inputs/"],
    }
    path = tmp_path / "sync-manifest.json"
    path.write_text(json.dumps(manifest, indent=2))
    return path


class TestLoadManifest:
    def test_loads_v1(self, v1_manifest):
        m = load_manifest(v1_manifest)
        assert m.schema_version == "sync-manifest-v1"
        assert len(m.features) == 2
        assert m.features[0].title == "Auth"
        assert m.features[0].children == []

    def test_loads_v2_with_children(self, v2_manifest):
        m = load_manifest(v2_manifest)
        assert m.schema_version == "sync-manifest-v2"
        assert m.features[0].is_parent
        assert len(m.features[0].children) == 2
        assert m.features[0].children[0].title == "Login"

    def test_flat_features_includes_children(self, v2_manifest):
        m = load_manifest(v2_manifest)
        flat = m.all_features_flat()
        assert len(flat) == 4  # Auth + Login + Logout + Flat Feature
        assert flat[0].title == "Auth"
        assert flat[1].title == "Login"

    def test_parent_features(self, v2_manifest):
        m = load_manifest(v2_manifest)
        parents = m.parent_features
        assert len(parents) == 1
        assert parents[0].title == "Auth"


class TestValidateManifest:
    def test_valid_manifest(self, v2_manifest):
        m = load_manifest(v2_manifest)
        errors = validate_manifest(m)
        assert errors == []

    def test_missing_file(self, tmp_path, docs_tree):
        manifest = {
            "$schema": "sync-manifest-v1",
            "docs_root": str(docs_tree),
            "features": [{"title": "Ghost", "requirement": "requirements/ghost.md"}],
        }
        path = tmp_path / "m.json"
        path.write_text(json.dumps(manifest))
        m = load_manifest(path)
        errors = validate_manifest(m)
        assert any("Missing requirement" in e for e in errors)

    def test_duplicate_titles(self, tmp_path, docs_tree):
        manifest = {
            "$schema": "sync-manifest-v1",
            "docs_root": str(docs_tree),
            "features": [
                {"title": "Auth", "requirement": "requirements/auth.md"},
                {"title": "Auth", "requirement": "requirements/flat-feature.md"},
            ],
        }
        path = tmp_path / "m.json"
        path.write_text(json.dumps(manifest))
        m = load_manifest(path)
        errors = validate_manifest(m)
        assert any("Duplicate" in e for e in errors)


class TestMigrateV1ToV2:
    def test_discovers_children(self, v1_manifest):
        m = migrate_v1_to_v2(v1_manifest)
        assert m.schema_version == "sync-manifest-v2"
        auth = m.features[0]
        assert auth.is_parent
        assert len(auth.children) == 2
        child_titles = {c.title for c in auth.children}
        assert "Login" in child_titles or any(
            "login" in c.title.lower() for c in auth.children
        )

    def test_flat_features_unchanged(self, v1_manifest):
        m = migrate_v1_to_v2(v1_manifest)
        flat = [f for f in m.features if not f.is_parent]
        assert len(flat) == 1
        assert flat[0].title == "Flat Feature"

    def test_children_have_blueprint_paths(self, v1_manifest):
        m = migrate_v1_to_v2(v1_manifest)
        auth = m.features[0]
        for child in auth.children:
            assert child.blueprint is not None

    def test_consumed_children_removed_as_standalone(self, tmp_path, docs_tree):
        """Features whose paths were consumed as children must not appear as standalone."""
        manifest = {
            "$schema": "sync-manifest-v1",
            "docs_root": str(docs_tree),
            "features": [
                {
                    "title": "Auth",
                    "requirement": "requirements/auth.md",
                    "blueprint": "blueprints/auth.md",
                },
                {
                    "title": "Login",
                    "requirement": "requirements/auth/login.md",
                    "blueprint": "blueprints/auth/login.md",
                },
                {
                    "title": "Flat Feature",
                    "requirement": "requirements/flat-feature.md",
                    "blueprint": "blueprints/flat-feature.md",
                },
            ],
        }
        path = tmp_path / "m.json"
        path.write_text(json.dumps(manifest))
        m = migrate_v1_to_v2(path)
        top_titles = [f.title for f in m.features]
        assert "Login" not in top_titles
        assert "Auth" in top_titles
        assert "Flat Feature" in top_titles


class TestSaveManifest:
    def test_round_trip(self, v2_manifest, tmp_path):
        m = load_manifest(v2_manifest)
        out_path = tmp_path / "out.json"
        save_manifest(m, out_path)
        reloaded = json.loads(out_path.read_text())
        assert reloaded["$schema"] == "sync-manifest-v2"
        assert len(reloaded["features"]) == 2
        assert "children" in reloaded["features"][0]
        assert len(reloaded["features"][0]["children"]) == 2

    def test_docs_root_preserves_relative_path(self, tmp_path, docs_tree):
        """save_manifest must write the original relative docs_root, not an absolute path."""
        manifest = {
            "$schema": "sync-manifest-v2",
            "docs_root": str(docs_tree),
            "features": [],
        }
        path = tmp_path / "m.json"
        path.write_text(json.dumps(manifest))
        m = load_manifest(path)
        m.docs_root_raw = str(docs_tree)
        out_path = tmp_path / "out.json"
        save_manifest(m, out_path)
        reloaded = json.loads(out_path.read_text())
        assert reloaded["docs_root"] == str(docs_tree)

    def test_docs_root_round_trip_relative(self, tmp_path, docs_tree):
        """Load a manifest with relative docs_root, save it, verify the relative path survives."""
        manifest = {
            "$schema": "sync-manifest-v1",
            "name": "test",
            "docs_root": str(docs_tree.relative_to(tmp_path)),
            "features": [],
        }
        path = tmp_path / "sync-manifest.json"
        path.write_text(json.dumps(manifest))
        m = load_manifest(path)
        assert m.docs_root_raw == str(docs_tree.relative_to(tmp_path))
        out_path = tmp_path / "out.json"
        save_manifest(m, out_path)
        reloaded = json.loads(out_path.read_text())
        assert reloaded["docs_root"] == str(docs_tree.relative_to(tmp_path))
