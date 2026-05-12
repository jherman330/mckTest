"""Tests for drift_detector — mapping resolution, content drift detection."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from sync_inventory import LocalInventory


# ── API response helpers ──


def _ok_response(body: dict | None = None, status: int = 200):
    r = MagicMock()
    r.ok = True
    r.status = status
    r.json.return_value = body or {}
    return r


def _err_response(status: int = 500):
    r = MagicMock()
    r.ok = False
    r.status = status
    r.json.return_value = {}
    return r


# ── Fixtures ──


TREE_DATA = {
    "overview_documents": [
        {
            "id": "node-ov-1",
            "title": "Product Overview",
            "requirements_document_id": "doc-ov-1",
        }
    ],
    "feature_requirements": [
        {
            "id": "feat-1",
            "title": "Plugin Installer",
            "requirements_document_id": "doc-feat-1",
        }
    ],
}

BP_DATA = {
    "feature_blueprints": [
        {
            "id": "node-bp-1",
            "title": "Plugin Installer",
            "blueprint_document_id": "bp-1",
            "feature_id": "feat-1",
            "children": [],
        },
    ],
    "foundation_blueprints": [],
    "system_diagram_blueprints": [],
    "system_diagrams": [
        {"title": "Architecture Diagram", "blueprint_id": "bp-sd-1"},
    ],
}


def _create_file(base: Path, rel: str, content: str = "# Doc\n") -> Path:
    f = base / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content)
    return f


@pytest.fixture()
def docs_tree(tmp_path):
    """Build a realistic docs/pdlc tree and return (docs_root, files dict)."""
    root = tmp_path / "docs" / "pdlc"
    overview = _create_file(
        root,
        "requirements/product-overview/product-overview.md",
        "# Product Overview\n\nDetails here.",
    )
    req = _create_file(
        root,
        "requirements/plugin-installer.md",
        "# Plugin Installer\n\nReqs.",
    )
    bp = _create_file(
        root,
        "blueprints/plugin-installer.md",
        "# Plugin Installer Blueprint\n\nDesign.",
    )
    return root, {"overview": overview, "req": req, "bp": bp}


@pytest.fixture()
def inv_with_files(docs_tree):
    root, files = docs_tree
    return LocalInventory(
        overview_docs=[files["overview"]],
        project_feature_reqs=[files["req"]],
        project_feature_bps=[files["bp"]],
    )


# ── resolve_mappings ──


class TestResolveMappings:
    @patch("drift_detector.save_mapping")
    @patch("drift_detector.prune_stale_mappings")
    @patch("drift_detector.load_mapping", return_value={})
    def test_returns_five_maps_on_success(
        self, mock_load, mock_prune, mock_save, inv_with_files, tmp_path
    ):
        from drift_detector import resolve_mappings

        client = MagicMock()
        client.list_requirements_tree.return_value = _ok_response(TREE_DATA)
        client.list_blueprints.return_value = _ok_response(BP_DATA)

        mappings, overview_map, feat_map, bp_map, sysdiag_map = resolve_mappings(
            inv_with_files, client, tmp_path / "map.json", "proj-1"
        )

        assert "product overview" in overview_map
        assert "plugin installer" in feat_map
        assert "plugin installer" in bp_map
        assert bp_map["plugin installer"]["blueprint_document_id"] == "bp-1"
        assert "architecture diagram" in sysdiag_map
        mock_save.assert_called_once()

    @patch("drift_detector.load_mapping", return_value={})
    def test_tree_error_raises(self, mock_load, inv_with_files, tmp_path):
        from drift_detector import resolve_mappings

        client = MagicMock()
        client.list_requirements_tree.return_value = _err_response(503)

        with pytest.raises(RuntimeError, match="requirements tree"):
            resolve_mappings(inv_with_files, client, tmp_path / "m.json", "proj-1")

    @patch("drift_detector.load_mapping", return_value={})
    def test_blueprints_error_raises(self, mock_load, inv_with_files, tmp_path):
        from drift_detector import resolve_mappings

        client = MagicMock()
        client.list_requirements_tree.return_value = _ok_response(TREE_DATA)
        client.list_blueprints.return_value = _err_response(500)

        with pytest.raises(RuntimeError, match="blueprints"):
            resolve_mappings(inv_with_files, client, tmp_path / "m.json", "proj-1")

    @patch("drift_detector.save_mapping")
    @patch("drift_detector.prune_stale_mappings")
    @patch("drift_detector.load_mapping", return_value={})
    def test_local_path_tiebreak_resolves_parent_child_collision(
        self, mock_load, mock_prune, mock_save, tmp_path
    ):
        """Parent + child blueprints with similar names resolve via path.

        Regression guard for fix #4: previously ``resolve_mappings``
        called ``fuzzy_match`` without ``local_path``, so a slug like
        ``application-form.md`` living under ``blueprints/loan-application/``
        could resolve to whichever near-tie won by sequence ratio rather
        than the one the directory hierarchy actually points at.
        """
        from drift_detector import resolve_mappings

        bp_file = tmp_path / "blueprints" / "loan-application" / "application-form.md"
        bp_file.parent.mkdir(parents=True)
        bp_file.write_text("# Application Form")
        inv = LocalInventory(project_feature_bps=[bp_file])

        client = MagicMock()
        client.list_requirements_tree.return_value = _ok_response(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _ok_response(
            {
                # Two near-tie candidates — without local_path the wrong
                # one can win on sequence ratio alone.
                "feature_blueprints": [
                    {
                        "id": "n1",
                        "title": "Loan Application",
                        "blueprint_document_id": "bp-parent",
                        "feature_id": "feat-parent",
                        "children": [],
                    },
                    {
                        "id": "n2",
                        "title": "Application Form",
                        "blueprint_document_id": "bp-child",
                        "feature_id": "feat-child",
                        "children": [],
                    },
                ],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
            }
        )

        mappings, _, _, _, _ = resolve_mappings(
            inv, client, tmp_path / "m.json", "proj-1"
        )

        assert str(bp_file) in mappings
        # The child wins — its title appears in the file's parent dir
        assert mappings[str(bp_file)]["blueprint_id"] == "bp-child"

    @patch("drift_detector.save_mapping")
    @patch("drift_detector.prune_stale_mappings")
    @patch("drift_detector.load_mapping", return_value={})
    def test_resolves_existing_artifacts_from_remote_folder_tree(
        self, mock_load, mock_prune, mock_save, tmp_path
    ):
        from drift_detector import resolve_mappings

        artifact = (
            tmp_path
            / "docs"
            / "pdlc"
            / "artifacts"
            / "discovery"
            / "probe-report.md"
        )
        artifact.parent.mkdir(parents=True)
        artifact.write_text("# Probe")
        inv = LocalInventory(plugin_refs=[artifact])

        client = MagicMock()
        client.list_requirements_tree.return_value = _ok_response(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _ok_response(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
                "system_diagrams": [],
            }
        )
        client.list_artifacts.side_effect = [
            _ok_response(
                {
                    "results": [
                        {
                            "id": "root-folder",
                            "name": "PDLC References",
                            "artifact_type": "folder",
                        }
                    ]
                }
            ),
            _ok_response(
                {
                    "results": [
                        {
                            "id": "discovery-folder",
                            "name": "discovery",
                            "artifact_type": "folder",
                        }
                    ]
                }
            ),
            _ok_response(
                {
                    "results": [
                        {
                            "id": "artifact-1",
                            "name": "probe-report.md",
                            "artifact_type": "file",
                        }
                    ]
                }
            ),
        ]

        mappings, *_ = resolve_mappings(inv, client, tmp_path / "m.json", "proj-1")

        assert mappings[str(artifact)] == {
            "type": "artifact",
            "title": "probe-report.md",
            "artifact_id": "artifact-1",
            "folder_segments": ["discovery"],
        }

    @patch("drift_detector.save_mapping")
    @patch("drift_detector.prune_stale_mappings")
    @patch("drift_detector.load_mapping", return_value={})
    def test_resolves_existing_binary_artifacts_as_files_and_plugin_path(
        self, mock_load, mock_prune, mock_save, tmp_path
    ):
        from drift_detector import resolve_mappings

        artifact = (
            tmp_path
            / "docs"
            / "pdlc"
            / "plugins"
            / "8090-extension-ui"
            / "artifacts"
            / "images"
            / "screen.png"
        )
        artifact.parent.mkdir(parents=True)
        artifact.write_bytes(b"\x89PNG")
        inv = LocalInventory(plugin_refs=[artifact])

        client = MagicMock()
        client.list_requirements_tree.return_value = _ok_response(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _ok_response(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
                "system_diagrams": [],
            }
        )
        client.list_artifacts.side_effect = [
            _ok_response(
                {
                    "results": [
                        {
                            "id": "root-folder",
                            "name": "PDLC References",
                            "artifact_type": "folder",
                        }
                    ]
                }
            ),
            _ok_response(
                {
                    "results": [
                        {
                            "id": "plugin-folder",
                            "name": "8090-extension-ui",
                            "artifact_type": "folder",
                        }
                    ]
                }
            ),
            _ok_response(
                {
                    "results": [
                        {
                            "id": "images-folder",
                            "name": "images",
                            "artifact_type": "folder",
                        }
                    ]
                }
            ),
            _ok_response(
                {
                    "results": [
                        {
                            "id": "folder-collision",
                            "name": "screen.png",
                            "artifact_type": "folder",
                        },
                        {
                            "id": "artifact-1",
                            "name": "screen.png",
                            "artifact_type": "file",
                        },
                    ]
                }
            ),
        ]

        mappings, *_ = resolve_mappings(inv, client, tmp_path / "m.json", "proj-1")

        assert mappings[str(artifact)] == {
            "type": "artifact",
            "title": "screen.png",
            "artifact_id": "artifact-1",
            "folder_segments": ["8090-extension-ui", "images"],
        }


# ── detect_drift ──


def _build_inventory(
    tmp_path, *, overview_content="# Overview", req_content=None, bp_content=None
):
    """Build a LocalInventory with files under a proper tree.

    The overview's .parent.parent must be the common ancestor of all files so
    that ``detect_drift``'s ``relative_to(docs_root)`` succeeds for every item.
    """
    root = tmp_path
    overview = _create_file(
        root, "product-overview/product-overview.md", overview_content
    )
    inv = LocalInventory(overview_docs=[overview])

    files = {"overview": overview}
    if req_content is not None:
        req = _create_file(root, "requirements/my-feature.md", req_content)
        inv.project_feature_reqs = [req]
        files["req"] = req
    if bp_content is not None:
        bp = _create_file(root, "blueprints/my-feature.md", bp_content)
        inv.project_feature_bps = [bp]
        files["bp"] = bp

    return inv, files


class TestDetectDrift:
    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_matching_content_marked_in_sync(
        self, mock_load_cache, mock_save_cache, tmp_path
    ):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# Same Content")

        mappings = {
            str(files["req"]): {
                "type": "requirement",
                "doc_id": "doc-1",
                "title": "My Req",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_requirement.return_value = _ok_response(
            {"content_markdown": "# Same Content"}
        )

        plan = detect_drift(inv, mappings, client, use_cache=False)

        in_sync_reqs = [i for i in plan.in_sync if i.title == "My Req"]
        assert len(in_sync_reqs) == 1
        drifted_reqs = [d for d in plan.drifted if d.title == "My Req"]
        assert len(drifted_reqs) == 0

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_divergent_content_marked_drifted(
        self, mock_load_cache, mock_save_cache, tmp_path
    ):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# Updated locally")

        mappings = {
            str(files["req"]): {
                "type": "requirement",
                "doc_id": "doc-1",
                "title": "Drifted Req",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_requirement.return_value = _ok_response(
            {"content_markdown": "# Old remote version"}
        )

        plan = detect_drift(inv, mappings, client, use_cache=False)

        drifted = [d for d in plan.drifted if d.title == "Drifted Req"]
        assert len(drifted) == 1
        assert drifted[0].status == "local_drift"

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_api_error_recorded(self, mock_load_cache, mock_save_cache, tmp_path):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# Content")

        mappings = {
            str(files["req"]): {
                "type": "requirement",
                "doc_id": "doc-1",
                "title": "Err",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_requirement.return_value = _err_response(404)

        plan = detect_drift(inv, mappings, client, use_cache=False)

        err_entries = [e for e in plan.errors if e["title"] == "Err"]
        assert len(err_entries) == 1
        assert "404" in err_entries[0]["error"]

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_unmapped_files_skipped(self, mock_load_cache, mock_save_cache, tmp_path):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# Content")

        mappings: dict = {}

        client = MagicMock()
        client.project_id = "proj-1"

        plan = detect_drift(inv, mappings, client, use_cache=False)

        assert len([d for d in plan.drifted if d.title != "product-overview"]) == 0
        client.get_requirement.assert_not_called()

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache")
    def test_cache_hit_skips_api_call(self, mock_load_cache, mock_save_cache, tmp_path):
        from drift_detector import detect_drift
        from sync_helpers import content_hash

        inv, files = _build_inventory(tmp_path, req_content="# Cached Content")
        local_h = content_hash("# Cached Content")

        mock_load_cache.return_value = {
            str(files["req"]): {"local_hash": local_h, "status": "in_sync"}
        }

        mappings = {
            str(files["req"]): {
                "type": "requirement",
                "doc_id": "doc-1",
                "title": "Cached",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"

        plan = detect_drift(inv, mappings, client, use_cache=True)

        cached = [i for i in plan.in_sync if i.title == "Cached"]
        assert len(cached) == 1
        client.get_requirement.assert_not_called()

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_blueprint_drift_uses_markdown_text(
        self, mock_load_cache, mock_save_cache, tmp_path
    ):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, bp_content="# Blueprint V2")

        mappings = {
            str(files["bp"]): {
                "type": "blueprint",
                "blueprint_id": "bp-1",
                "title": "BP",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_blueprint.return_value = _ok_response(
            {"markdown_text": "# Blueprint V1"}
        )

        plan = detect_drift(inv, mappings, client, use_cache=False)

        drifted = [d for d in plan.drifted if d.title == "BP"]
        assert len(drifted) == 1

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_force_push_on_405(self, mock_load_cache, mock_save_cache, tmp_path):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# Content")

        mappings = {
            str(files["req"]): {"type": "requirement", "doc_id": "doc-1", "title": "FP"}
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_requirement.return_value = _err_response(405)

        plan = detect_drift(inv, mappings, client, use_cache=False, force_push=True)

        fp_items = [d for d in plan.drifted if d.title == "FP"]
        assert len(fp_items) == 1
        assert fp_items[0].extra.get("force_push_reason") == "GET returned 405"

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_new_features_detected_for_unmapped_files(
        self, mock_load_cache, mock_save_cache, tmp_path
    ):
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# New")

        mappings: dict = {}

        client = MagicMock()
        client.project_id = "proj-1"

        plan = detect_drift(inv, mappings, client, use_cache=False)

        nf_titles = [nf["title"] for nf in plan.new_features]
        assert any("My Feature" in t for t in nf_titles) or any(
            "my-feature" in nf.get("slug", "") for nf in plan.new_features
        )

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_mapped_requirement_prevents_duplicate_new_feature(
        self, mock_load_cache, mock_save_cache, tmp_path
    ):
        from drift_detector import detect_drift

        inv, files = _build_inventory(
            tmp_path, req_content="# Existing", bp_content="# Existing Blueprint"
        )
        mappings = {
            str(files["req"]): {
                "type": "requirement",
                "doc_id": "doc-1",
                "title": "My Feature",
                "feature_id": "feat-1",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_requirement.return_value = _ok_response(
            {"content_markdown": "# Existing"}
        )

        plan = detect_drift(inv, mappings, client, use_cache=False)

        assert all(nf["slug"] != "my-feature" for nf in plan.new_features)

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_blueprints_outside_requirements_no_crash(
        self, mock_load_cache, mock_save_cache, tmp_path
    ):
        """Blueprint files in a sibling dir to requirements should not crash."""
        from drift_detector import detect_drift

        root = tmp_path / "docs" / "pdlc" / "project"
        overview = _create_file(
            root,
            "requirements/product-overview/product-overview.md",
            "# Overview",
        )
        bp = _create_file(
            root,
            "blueprints/features/my-blueprint.md",
            "# Blueprint",
        )
        inv = LocalInventory(
            overview_docs=[overview],
            project_feature_bps=[bp],
        )
        mappings = {
            str(bp): {
                "type": "blueprint",
                "blueprint_id": "bp-1",
                "title": "My Blueprint",
            }
        }

        client = MagicMock()
        client.project_id = "proj-1"
        client.get_blueprint.return_value = _ok_response(
            {"content_markdown": "# Blueprint"}
        )

        plan = detect_drift(inv, mappings, client, docs_root=root, use_cache=False)
        assert len(plan.errors) == 0

    @patch("drift_detector.save_hash_cache")
    @patch("drift_detector.load_hash_cache", return_value={})
    def test_docs_root_kwarg_used(self, mock_load_cache, mock_save_cache, tmp_path):
        """Explicit docs_root is respected over inferred value."""
        from drift_detector import detect_drift

        inv, files = _build_inventory(tmp_path, req_content="# Content")
        mappings: dict = {}

        client = MagicMock()
        client.project_id = "proj-1"

        plan = detect_drift(inv, mappings, client, docs_root=tmp_path, use_cache=False)
        assert plan is not None


class TestInferDocsRoot:
    """Sanity-check fallback for pathologically shallow common ancestors."""

    def test_rejects_shallow_common_without_marker(self, tmp_path):
        """If common ancestor has no pdlc/docs segment AND <4 parts, fall back."""
        from drift_detector import _infer_docs_root

        inv = LocalInventory(
            overview_docs=[Path("/Users/a.md")],
            project_feature_reqs=[Path("/Users/b.md")],
        )
        result = _infer_docs_root(inv)
        assert result == Path("docs/pdlc")

    def test_accepts_deep_common(self, tmp_path):
        """Deep common ancestor (>=4 parts) is accepted even without marker."""
        from drift_detector import _infer_docs_root

        f1 = tmp_path / "a" / "b" / "c" / "d" / "x.md"
        f2 = tmp_path / "a" / "b" / "c" / "d" / "y.md"
        f1.parent.mkdir(parents=True)
        f1.write_text("x")
        f2.write_text("y")

        inv = LocalInventory(overview_docs=[f1], project_feature_reqs=[f2])
        result = _infer_docs_root(inv)
        assert result == (tmp_path / "a" / "b" / "c" / "d").resolve()

    def test_accepts_path_with_pdlc_marker(self, tmp_path):
        """Common ancestor containing 'pdlc' is accepted regardless of depth."""
        from drift_detector import _infer_docs_root

        root = tmp_path / "pdlc"
        f1 = root / "x.md"
        f2 = root / "y.md"
        root.mkdir()
        f1.write_text("x")
        f2.write_text("y")

        inv = LocalInventory(overview_docs=[f1], project_feature_reqs=[f2])
        result = _infer_docs_root(inv)
        assert result == root.resolve()

    def test_empty_inventory_returns_default(self):
        from drift_detector import _infer_docs_root

        inv = LocalInventory()
        assert _infer_docs_root(inv) == Path("docs/pdlc")
