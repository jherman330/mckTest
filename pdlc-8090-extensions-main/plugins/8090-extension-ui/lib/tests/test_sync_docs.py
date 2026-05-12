#!/usr/bin/env python3
"""Tests for the sync_docs manifest parsing and reconciliation logic.

The script lives in scripts/ but its core functions are tested here
by importing after adjusting sys.path.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock


# Add scripts/ to path so we can import sync_docs
_SCRIPTS_DIR = str(Path(__file__).resolve().parent.parent.parent / "scripts")
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from sync_docs import (
    ManifestFeature,
    ParsedManifest,
    _estimate_sync_duration_seconds,
    parse_manifest,
    reconcile,
)
from api_client_8090 import ApiResponse


def _write_manifest(tmp_path: Path, features: list[dict] | None = None) -> Path:
    """Create a manifest and supporting docs in tmp_path."""
    docs_dir = tmp_path / "docs"
    refinery = docs_dir / "requirements"
    blueprints = docs_dir / "blueprints"
    refs = docs_dir / "references"
    refinery.mkdir(parents=True)
    blueprints.mkdir(parents=True)
    refs.mkdir(parents=True)

    (refinery / "session-bootstrap.md").write_text(
        "# Session Bootstrap\n\n## Overview\n\n## Requirements\n\nREQ-SB-001: Boot requirement"
    )
    (blueprints / "session-bootstrap.md").write_text(
        "# Session Bootstrap\n\n## Solution Design\n\nArchitecture"
    )
    (refs / "test-ref.md").write_text("# Test Reference\n\nContent")

    if features is None:
        features = [
            {
                "title": "Session Bootstrap",
                "requirement": "requirements/session-bootstrap.md",
                "blueprint": "blueprints/session-bootstrap.md",
            },
        ]

    manifest = {
        "$schema": "sync-manifest-v1",
        "docs_root": "docs",
        "features": features,
        "artifacts": {
            "folder": "PDLC References",
            "source": "references/",
            "glob": "*.md",
        },
        "exclude": ["inputs/"],
    }
    manifest_path = tmp_path / "sync-manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return manifest_path


class TestManifestParsing:
    def test_valid_manifest(self, tmp_path):
        path = _write_manifest(tmp_path)
        result = parse_manifest(path)
        assert len(result.errors) == 0
        assert len(result.features) == 1
        assert result.features[0].title == "Session Bootstrap"
        assert result.features[0].requirement_content != ""
        assert result.features[0].blueprint_content != ""
        assert len(result.features[0].requirement_hash) == 64
        assert len(result.artifact_files) == 1

    def test_missing_manifest(self, tmp_path):
        result = parse_manifest(tmp_path / "nonexistent.json")
        assert len(result.errors) == 1
        assert "not found" in result.errors[0]

    def test_missing_referenced_file(self, tmp_path):
        path = _write_manifest(
            tmp_path,
            features=[
                {
                    "title": "Missing",
                    "requirement": "requirements/nonexistent.md",
                    "blueprint": None,
                }
            ],
        )
        result = parse_manifest(path)
        assert any("Missing requirement" in e for e in result.errors)

    def test_null_blueprint_allowed(self, tmp_path):
        path = _write_manifest(
            tmp_path,
            features=[
                {
                    "title": "No Blueprint",
                    "requirement": "requirements/session-bootstrap.md",
                    "blueprint": None,
                }
            ],
        )
        result = parse_manifest(path)
        assert len(result.errors) == 0
        assert result.features[0].blueprint_content == ""

    def test_null_requirement_allowed(self, tmp_path):
        path = _write_manifest(
            tmp_path,
            features=[
                {
                    "title": "Blueprint Only",
                    "requirement": None,
                    "blueprint": "blueprints/session-bootstrap.md",
                }
            ],
        )
        result = parse_manifest(path)
        assert len(result.errors) == 0
        assert result.features[0].requirement_content == ""

    def test_artifact_glob(self, tmp_path):
        path = _write_manifest(tmp_path)
        result = parse_manifest(path)
        assert result.artifact_folder == "PDLC References"
        assert len(result.artifact_files) >= 1
        assert all(f.suffix == ".md" for f in result.artifact_files)

    def test_artifact_glob_includes_supported_binary_files(self, tmp_path):
        path = _write_manifest(tmp_path)
        manifest_data = json.loads(path.read_text(encoding="utf-8"))
        manifest_data["artifacts"]["glob"] = "*"
        path.write_text(json.dumps(manifest_data), encoding="utf-8")
        refs = tmp_path / "docs" / "references"
        (refs / "wireframe.png").write_bytes(b"\x89PNG")
        (refs / "design.pdf").write_bytes(b"%PDF")
        (refs / "archive.zip").write_bytes(b"zip")

        result = parse_manifest(path)

        assert [f.name for f in result.artifact_files] == [
            "design.pdf",
            "test-ref.md",
            "wireframe.png",
        ]

    def test_v2_children_collated_without_top_level_duplicates(self, tmp_path):
        docs_dir = tmp_path / "docs"
        requirements_dir = docs_dir / "requirements" / "parent"
        blueprints_dir = docs_dir / "blueprints" / "parent"
        requirements_dir.mkdir(parents=True)
        blueprints_dir.mkdir(parents=True)

        parent_req = docs_dir / "requirements" / "parent.md"
        parent_bp = docs_dir / "blueprints" / "parent.md"
        child_req = requirements_dir / "child.md"
        child_bp = blueprints_dir / "child.md"

        parent_req.write_text("# Parent\n\n## Overview\n\nParent requirement.")
        parent_bp.write_text("# Parent\n\n## Feature Summary\n\nParent blueprint.")
        child_req.write_text("# Child\n\n## Requirements\n\nREQ-CHILD-001: Child requirement.")
        child_bp.write_text("# Child\n\n## System Contracts\n\nChild blueprint.")

        manifest_path = tmp_path / "sync-manifest.json"
        manifest_path.write_text(
            json.dumps(
                {
                    "$schema": "sync-manifest-v2",
                    "docs_root": "docs",
                    "features": [
                        {
                            "title": "Parent",
                            "requirement": "requirements/parent.md",
                            "blueprint": "blueprints/parent.md",
                            "children": [
                                {
                                    "title": "Child",
                                    "requirement": "requirements/parent/child.md",
                                    "blueprint": "blueprints/parent/child.md",
                                }
                            ],
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

        result = parse_manifest(manifest_path)

        assert result.errors == []
        assert [feature.title for feature in result.features] == ["Parent"]
        assert "## Child" in result.features[0].requirement_content
        assert "REQ-CHILD-001" in result.features[0].requirement_content
        assert "## Child" in result.features[0].blueprint_content
        assert "Child blueprint." in result.features[0].blueprint_content


class TestReconcile:
    def test_all_new(self, tmp_path):
        path = _write_manifest(tmp_path)
        manifest = parse_manifest(path)

        client = MagicMock()
        client.list_requirements_tree.return_value = ApiResponse(200, "[]")
        client.list_blueprints.return_value = ApiResponse(200, "{}")

        plan = reconcile(manifest, client)

        assert all(item.action == "CREATE" for item in plan.items)
        assert len(plan.creates) == 3  # 1 req + 1 bp + 1 artifact
        art = next(i for i in plan.items if i.entity_type == "artifact")
        assert art.title == "test-ref.md"
        assert art.source_path is not None
        assert art.artifact_folder == "PDLC References"

    def test_binary_artifact_reconcile_hashes_bytes_without_decoding(self, tmp_path):
        path = _write_manifest(tmp_path)
        manifest_data = json.loads(path.read_text(encoding="utf-8"))
        manifest_data["artifacts"]["glob"] = "*"
        path.write_text(json.dumps(manifest_data), encoding="utf-8")
        binary = tmp_path / "docs" / "references" / "diagram.png"
        binary.write_bytes(b"\x89PNG\r\n\xff")
        manifest = parse_manifest(path)

        client = MagicMock()
        client.list_requirements_tree.return_value = ApiResponse(200, "[]")
        client.list_blueprints.return_value = ApiResponse(200, "{}")

        plan = reconcile(manifest, client)

        art = next(i for i in plan.items if i.title == "diagram.png")
        assert art.content == ""
        assert art.source_path == binary
        assert len(art.content_hash) == 64

    def test_all_existing(self, tmp_path):
        path = _write_manifest(tmp_path)
        manifest = parse_manifest(path)

        req_tree = json.dumps(
            [
                {
                    "title": "Session Bootstrap",
                    "requirements_document_id": "req-123",
                    "children": [],
                }
            ]
        )
        bp_tree = json.dumps(
            {
                "features_tree": [
                    {
                        "title": "Session Bootstrap",
                        "blueprint_id": "bp-123",
                    }
                ],
            }
        )

        client = MagicMock()
        client.list_requirements_tree.return_value = ApiResponse(200, req_tree)
        client.list_blueprints.return_value = ApiResponse(200, bp_tree)

        plan = reconcile(manifest, client)

        assert {i.action for i in plan.items if i.entity_type != "artifact"} == {
            "UPDATE"
        }
        assert all(
            i.action == "CREATE" for i in plan.items if i.entity_type == "artifact"
        )
        req = next(i for i in plan.items if i.entity_type == "requirement")
        bp = next(i for i in plan.items if i.entity_type == "blueprint")
        assert req.entity_id == "req-123"
        assert bp.entity_id == "bp-123"

    def test_mixed_create_update(self, tmp_path):
        docs_dir = tmp_path / "docs" / "requirements"
        blueprints_dir = tmp_path / "docs" / "blueprints"
        docs_dir.mkdir(parents=True)
        blueprints_dir.mkdir(parents=True)
        (docs_dir / "existing.md").write_text("# Existing")
        (docs_dir / "new-feature.md").write_text("# New Feature")

        manifest_data = {
            "$schema": "sync-manifest-v1",
            "docs_root": "docs",
            "features": [
                {
                    "title": "Existing",
                    "requirement": "requirements/existing.md",
                    "blueprint": None,
                },
                {
                    "title": "New Feature",
                    "requirement": "requirements/new-feature.md",
                    "blueprint": None,
                },
            ],
        }
        manifest_path = tmp_path / "manifest.json"
        manifest_path.write_text(json.dumps(manifest_data))
        manifest = parse_manifest(manifest_path)

        req_tree = json.dumps(
            [
                {
                    "title": "Existing",
                    "requirements_document_id": "req-existing",
                    "children": [],
                }
            ]
        )

        client = MagicMock()
        client.list_requirements_tree.return_value = ApiResponse(200, req_tree)
        client.list_blueprints.return_value = ApiResponse(200, "{}")

        plan = reconcile(manifest, client)

        actions = {item.title: item.action for item in plan.items}
        assert actions["Existing"] == "UPDATE"
        assert actions["New Feature"] == "CREATE"

    def test_update_marked_skip_when_upstream_hash_matches(self, tmp_path):
        path = _write_manifest(tmp_path)
        manifest = parse_manifest(path)

        req_body = manifest.features[0].requirement_content
        bp_body = manifest.features[0].blueprint_content

        req_tree = json.dumps(
            [
                {
                    "title": "Session Bootstrap",
                    "requirements_document_id": "req-123",
                    "children": [],
                }
            ]
        )
        bp_tree = json.dumps(
            {
                "features_tree": [
                    {
                        "title": "Session Bootstrap",
                        "blueprint_id": "bp-123",
                    }
                ],
            }
        )

        client = MagicMock()
        client.list_requirements_tree.return_value = ApiResponse(200, req_tree)
        client.list_blueprints.return_value = ApiResponse(200, bp_tree)
        client.get_requirement.return_value = ApiResponse(
            200,
            json.dumps({"content_markdown": req_body}),
        )
        client.get_blueprint.return_value = ApiResponse(
            200,
            json.dumps({"content_markdown": bp_body}),
        )

        plan = reconcile(manifest, client)

        req = next(i for i in plan.items if i.entity_type == "requirement")
        bp = next(i for i in plan.items if i.entity_type == "blueprint")
        assert req.action == "SKIP_IDENTICAL"
        assert bp.action == "SKIP_IDENTICAL"
        client.get_requirement.assert_called_once_with("req-123")
        client.get_blueprint.assert_called_once_with("bp-123")


class TestEstimateSyncDuration:
    def test_dry_run_is_reconcile_only(self):
        m = ParsedManifest(
            features=[
                ManifestFeature(
                    title="A",
                    requirement_path=None,
                    requirement_content="x",
                ),
            ],
        )
        assert _estimate_sync_duration_seconds(m, dry_run=True, interactive=False) == 50

    def test_full_push_non_interactive(self):
        m = ParsedManifest(
            features=[
                ManifestFeature(
                    title="A",
                    requirement_path=None,
                    requirement_content="r",
                    blueprint_path=None,
                    blueprint_content="b",
                ),
            ],
            artifact_files=[Path("/tmp/x.md")],
        )
        # reconcile 50 + 2 doc * 40 + 1 art * 35 = 165
        assert (
            _estimate_sync_duration_seconds(m, dry_run=False, interactive=False) == 165
        )

    def test_interactive_adds_capped_slack(self):
        m = ParsedManifest(
            features=[
                ManifestFeature(
                    title="A",
                    requirement_path=None,
                    requirement_content="r",
                ),
            ],
        )
        # 50 + 40 + min(90, 3600) = 180
        assert (
            _estimate_sync_duration_seconds(m, dry_run=False, interactive=True) == 180
        )
