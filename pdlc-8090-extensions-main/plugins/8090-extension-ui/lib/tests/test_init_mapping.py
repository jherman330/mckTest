#!/usr/bin/env python3
"""Tests for the cmd_init_mapping function in pdlc-sync.py.

cmd_init_mapping is now in the default flow (auto-bootstrap when mapping
file is missing), so it deserves coverage parity with cmd_sync.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest


import os

_PLUGIN_DIR = Path(__file__).resolve().parent.parent.parent
_SCRIPTS_DIR = str(_PLUGIN_DIR / "scripts")
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

# pdlc-sync.py runs _find_plugin_dir() at import time
os.environ.setdefault("FACTORY_PLUGIN_PATH", str(_PLUGIN_DIR))

from importlib import import_module

_mod = import_module("pdlc-sync")
cmd_init_mapping = _mod.cmd_init_mapping


def _ok(body: dict):
    r = MagicMock()
    r.ok = True
    r.status = 200
    r.json.return_value = body
    return r


@pytest.fixture
def docs_tree(tmp_path: Path) -> Path:
    """Build a minimal docs tree with one overview and one blueprint.

    scan_local() matches against paths relative to docs_root with a
    leading slash (e.g. "/requirements/product-overview/"), so files must
    sit under a project subdirectory.
    """
    root = tmp_path / "docs" / "pdlc"
    project = root / "my-project"
    overview = project / "requirements" / "product-overview" / "product-overview.md"
    overview.parent.mkdir(parents=True)
    overview.write_text("# Overview\n\nContent.")
    bp = project / "blueprints" / "plugin-installer.md"
    bp.parent.mkdir(parents=True)
    bp.write_text("# Plugin Installer\n\nDesign.")
    return root


@pytest.fixture
def fake_client():
    client = MagicMock()
    client.list_requirements_tree.return_value = _ok(
        {
            "overview_documents": [
                {
                    "id": "node-ov",
                    "title": "Product Overview",
                    "requirements_document_id": "doc-ov",
                }
            ],
            "feature_requirements": [],
        }
    )
    client.list_blueprints.return_value = _ok(
        {
            "feature_blueprints": [
                {
                    "id": "node-bp",
                    "title": "Plugin Installer",
                    "blueprint_document_id": "bp-1",
                    "feature_id": "feat-1",
                    "children": [],
                }
            ],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
            "system_diagrams": [],
        }
    )
    client.get_requirement.return_value = _ok({"id": "doc-ov"})
    client.get_blueprint.return_value = _ok({"id": "bp-1"})
    return client


class TestCmdInitMapping:
    def test_writes_mapping_file_with_resolved_entries(
        self, docs_tree, fake_client, tmp_path
    ):
        mapping_path = tmp_path / ".sync-mapping.json"
        args = SimpleNamespace(force=False, skip_verify=True)

        cmd_init_mapping(args, fake_client, docs_tree, mapping_path, "proj-1")

        assert mapping_path.exists()
        data = json.loads(mapping_path.read_text())
        # Mapping file shape: {project_id, mappings, ...}
        mappings = data.get("mappings", data)
        # Two files should resolve (overview + blueprint)
        resolved_paths = list(mappings.keys())
        assert any("product-overview.md" in p for p in resolved_paths)
        assert any("plugin-installer.md" in p for p in resolved_paths)

    def test_refuses_to_overwrite_without_force(self, docs_tree, fake_client, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        mapping_path.write_text("{}")
        args = SimpleNamespace(force=False, skip_verify=True)

        with pytest.raises(SystemExit) as exc:
            cmd_init_mapping(args, fake_client, docs_tree, mapping_path, "proj-1")
        assert exc.value.code == 1

    def test_force_overwrites_existing(self, docs_tree, fake_client, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        mapping_path.write_text('{"stale": "data"}')
        args = SimpleNamespace(force=True, skip_verify=True)

        cmd_init_mapping(args, fake_client, docs_tree, mapping_path, "proj-1")

        data = json.loads(mapping_path.read_text())
        assert "stale" not in data

    def test_verify_drops_unreachable_ids(self, docs_tree, fake_client, tmp_path):
        """When --skip-verify is False, IDs that fail GET are dropped."""
        bad = MagicMock()
        bad.ok = False
        bad.status = 404
        fake_client.get_blueprint.return_value = bad

        mapping_path = tmp_path / ".sync-mapping.json"
        args = SimpleNamespace(force=False, skip_verify=False)

        cmd_init_mapping(args, fake_client, docs_tree, mapping_path, "proj-1")

        data = json.loads(mapping_path.read_text())
        mappings = data.get("mappings", data)
        assert not any("plugin-installer.md" in p for p in mappings)

    def test_verify_skips_unsupported_type_with_warning(
        self, docs_tree, fake_client, tmp_path, capsys, monkeypatch
    ):
        """Mapping entries with an unrecognized type warn and survive.

        A future entry type (e.g. ``system_diagram``, ``work_order``)
        should not silently route to ``get_blueprint`` and appear broken.
        Instead the entry is left in the mapping with a stderr warning
        so the user can fix the type or upgrade the plugin.
        """
        # Inject a mapping with an unknown type via resolve_mappings
        unknown_path = "docs/pdlc/some/future-thing.md"
        injected_mappings = {
            unknown_path: {
                "type": "system_diagram",  # not in _VERIFY_FETCHERS
                "blueprint_id": "sd-future",
                "title": "Future Thing",
            },
        }

        def _fake_resolve(inv, client, mapping_path, project_id):
            mapping_path.write_text(
                json.dumps({"project_id": project_id, "mappings": injected_mappings})
            )
            return injected_mappings, {}, {}, {}, {}

        monkeypatch.setattr(_mod, "resolve_mappings", _fake_resolve)

        mapping_path = tmp_path / ".sync-mapping.json"
        args = SimpleNamespace(force=False, skip_verify=False)

        cmd_init_mapping(args, fake_client, docs_tree, mapping_path, "proj-1")

        # Entry must survive — warn-and-skip, not drop
        data = json.loads(mapping_path.read_text())
        mappings = data.get("mappings", data)
        assert unknown_path in mappings

        # Stderr surfaces the type so the user can act on it
        err = capsys.readouterr().err
        assert "future-thing.md" in err
        assert "unsupported entry type" in err
        assert "system_diagram" in err

        # Critically, we did NOT call get_blueprint with the bogus id
        for call in fake_client.get_blueprint.call_args_list:
            assert call.args[0] != "sd-future"

    def test_skip_verify_true_makes_no_get_calls(
        self, docs_tree, fake_client, tmp_path
    ):
        """With skip_verify=True, no per-ID GET is issued.

        Guards the auto-bootstrap path's contract: when pdlc-sync auto-
        invokes init-mapping (mapping file missing), it passes
        skip_verify=True precisely to avoid the serial GET storm. If
        someone later inverts the flag check, this test fires.
        """
        mapping_path = tmp_path / ".sync-mapping.json"
        args = SimpleNamespace(force=False, skip_verify=True)

        cmd_init_mapping(args, fake_client, docs_tree, mapping_path, "proj-1")

        # The tree-fetching calls happen via resolve_mappings — those
        # are unavoidable. The per-ID verify GETs are what we care about.
        fake_client.get_blueprint.assert_not_called()
        fake_client.get_requirement.assert_not_called()

    def test_verify_progress_emitted_at_chunks(
        self, docs_tree, tmp_path, capsys, monkeypatch
    ):
        """Progress line prints every 25 verified items and at completion.

        Without progress feedback, a 500-file verify loop is
        indistinguishable from a hang.
        """
        # Inject 27 mappings so we hit one progress milestone (25) plus
        # the final-tally line (27)
        injected = {
            f"docs/pdlc/file-{i:02d}.md": {
                "type": "blueprint",
                "blueprint_id": f"bp-{i}",
                "title": f"BP {i}",
            }
            for i in range(27)
        }

        def _fake_resolve(inv, client, mapping_path, project_id):
            mapping_path.write_text(
                json.dumps({"project_id": project_id, "mappings": injected})
            )
            return injected, {}, {}, {}, {}

        monkeypatch.setattr(_mod, "resolve_mappings", _fake_resolve)

        client = MagicMock()
        client.get_blueprint.return_value = _ok({"id": "x"})

        mapping_path = tmp_path / ".sync-mapping.json"
        args = SimpleNamespace(force=False, skip_verify=False)
        cmd_init_mapping(args, client, docs_tree, mapping_path, "proj-1")

        err = capsys.readouterr().err
        assert "Verified 25/27" in err
        assert "Verified 27/27" in err

    def test_unresolved_sysdiag_gets_suggestion(self, tmp_path, capsys):
        """Unresolved system diagram files surface remote-title suggestions.

        Regression test for the deferred fix: cmd_init_mapping now uses
        the sysdiag_map returned by resolve_mappings (rather than rebuilding
        from already-mapped entries), so suggestions are available even
        when no system diagram has been mapped yet.
        """
        root = tmp_path / "docs" / "pdlc"
        project = root / "my-project"
        # Slug "archtopo" scores below the resolution threshold (0.65)
        # but above the suggestion threshold (0.45) against the remote
        # title "Service Topology", landing it in the suggestion band.
        sd = project / "artifacts" / "system-diagrams" / "archtopo.md"
        sd.parent.mkdir(parents=True)
        sd.write_text("# Diagram")

        client = MagicMock()
        client.list_requirements_tree.return_value = _ok(
            {"overview_documents": [], "feature_requirements": []}
        )
        client.list_blueprints.return_value = _ok(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
                "system_diagrams": [
                    {
                        "title": "Service Topology",
                        "blueprint_document_id": "bp-arch",
                    }
                ],
            }
        )

        mapping_path = tmp_path / ".sync-mapping.json"
        args = SimpleNamespace(force=False, skip_verify=True)
        cmd_init_mapping(args, client, root, mapping_path, "proj-1")

        err = capsys.readouterr().err
        assert "archtopo.md" in err
        # Suggestion line should reference the remote sysdiag title.
        # Pre-fix this would fail because resolve_mappings did not return
        # sysdiag_map and cmd_init_mapping rebuilt it from already-mapped
        # entries (empty in this case).
        assert "service topology" in err.lower()
