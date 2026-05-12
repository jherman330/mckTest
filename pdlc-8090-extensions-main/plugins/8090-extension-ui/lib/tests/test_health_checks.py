"""Tests for health-check functions (WI-4, WI-5, WI-11).

Imports health-check logic from health_checker and helpers from sync_helpers
to avoid drift from local re-implementations.
"""

import json

from health_checker import (
    _check_content_coherence,
    _check_duplicate_files,
    _check_placeholder_parents,
    _check_stale_mappings,
    run_health,
)
from sync_helpers import load_mapping, prune_stale_mappings


# ===================================================================
# Tests
# ===================================================================


class TestCheckPlaceholderParents:
    def test_detects_placeholder(self, tmp_path):
        docs = tmp_path / "pdlc-8090-extensions" / "blueprints"
        docs.mkdir(parents=True)
        (docs / "placeholder.md").write_text("# Placeholder\n\n## Overview\n\nTBD\n")

        findings = _check_placeholder_parents(tmp_path)
        assert len(findings) == 1
        assert findings[0].check == "placeholder_parent"

    def test_skips_full_blueprint(self, tmp_path):
        docs = tmp_path / "pdlc-8090-extensions" / "blueprints"
        docs.mkdir(parents=True)
        content = (
            "# Full Blueprint\n\n"
            "## Overview\nDetailed overview text.\n\n"
            "## Solution Design\nArchitecture details.\n\n"
            "## Data Model\nSchema definitions.\n\n"
            "## API\nEndpoint specs.\n\n" + "\n".join([f"Line {i}" for i in range(30)])
        )
        (docs / "full.md").write_text(content)

        findings = _check_placeholder_parents(tmp_path)
        assert len(findings) == 0

    def test_plugin_blueprint_dirs(self, tmp_path):
        docs = tmp_path / "pdlc-8090-extensions" / "plugins" / "my-plugin" / "blueprints"
        docs.mkdir(parents=True)
        (docs / "stub.md").write_text("# Stub\n\n## Overview\n\n")

        findings = _check_placeholder_parents(tmp_path)
        assert len(findings) == 1


class TestCheckDuplicateFiles:
    def test_detects_duplicates(self, tmp_path):
        d = tmp_path / "blueprints"
        d.mkdir()
        content = "# Same Content\n\nIdentical body.\n"
        (d / "original.md").write_text(content)
        (d / "duplicate.md").write_text(content)

        findings = _check_duplicate_files(sorted(tmp_path.rglob("*.md")))
        assert len(findings) == 1
        assert findings[0].check == "duplicate_file"

    def test_no_false_positives(self, tmp_path):
        d = tmp_path / "blueprints"
        d.mkdir()
        (d / "a.md").write_text("# File A\n")
        (d / "b.md").write_text("# File B\n")

        findings = _check_duplicate_files(sorted(tmp_path.rglob("*.md")))
        assert len(findings) == 0


class TestCheckStaleMappings:
    def test_detects_stale_entries(self, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        existing_file = tmp_path / "exists.md"
        existing_file.write_text("# Exists\n")

        mappings = {
            str(existing_file): {"type": "requirement", "title": "Exists"},
            str(tmp_path / "gone.md"): {"type": "blueprint", "title": "Gone"},
        }
        mapping_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": "test",
                    "mappings": mappings,
                }
            )
        )

        findings, stale = _check_stale_mappings(load_mapping(mapping_path))
        assert len(findings) == 1
        assert len(stale) == 1
        assert "gone.md" in stale[0]

    def test_no_stale_when_all_exist(self, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        f = tmp_path / "exists.md"
        f.write_text("# OK\n")

        mappings = {str(f): {"type": "requirement", "title": "OK"}}
        mapping_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": "test",
                    "mappings": mappings,
                }
            )
        )

        findings, stale = _check_stale_mappings(load_mapping(mapping_path))
        assert len(findings) == 0
        assert len(stale) == 0


class TestCheckContentCoherence:
    def test_detects_mismatch(self, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        f = tmp_path / "auth-service.md"
        f.write_text("# Cognito Authentication Module\n\nCompletely different topic.\n")

        mappings = {
            str(f): {"type": "requirement", "title": "Search Schema Validation"},
        }
        mapping_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": "test",
                    "mappings": mappings,
                }
            )
        )

        findings = _check_content_coherence(tmp_path, load_mapping(mapping_path))
        assert len(findings) == 1
        assert findings[0].check == "content_mismatch"

    def test_accepts_matching_content(self, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        f = tmp_path / "auth-service.md"
        f.write_text("# Auth Service\n\nAuthentication implementation.\n")

        mappings = {
            str(f): {"type": "requirement", "title": "Auth Service"},
        }
        mapping_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": "test",
                    "mappings": mappings,
                }
            )
        )

        findings = _check_content_coherence(tmp_path, load_mapping(mapping_path))
        assert len(findings) == 0


class TestPruneStaleMappings:
    def test_removes_stale_entries(self, tmp_path):
        existing = tmp_path / "exists.md"
        existing.write_text("# OK\n")

        mappings = {
            str(existing): {"type": "requirement"},
            str(tmp_path / "gone.md"): {"type": "blueprint"},
            str(tmp_path / "also-gone.md"): {"type": "blueprint"},
        }

        pruned = prune_stale_mappings(mappings)
        assert len(pruned) == 2
        assert str(existing) in mappings
        assert str(tmp_path / "gone.md") not in mappings

    def test_empty_mappings(self):
        mappings = {}
        pruned = prune_stale_mappings(mappings)
        assert len(pruned) == 0


class TestRunHealth:
    def test_integration(self, tmp_path):
        docs = tmp_path / "pdlc-8090-extensions" / "blueprints"
        docs.mkdir(parents=True)
        (docs / "placeholder.md").write_text("# P\n\n## Overview\n\nTBD\n")

        mapping_path = tmp_path / ".sync-mapping.json"
        mapping_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": "test",
                    "mappings": {},
                }
            )
        )

        report = run_health(tmp_path, mapping_path)
        assert report.timestamp
        assert len(report.findings) >= 1
        checks = {f.check for f in report.findings}
        assert "placeholder_parent" in checks

    def test_fix_removes_stale(self, tmp_path):
        mapping_path = tmp_path / ".sync-mapping.json"
        mappings = {
            str(tmp_path / "gone.md"): {"type": "blueprint", "title": "Gone"},
        }
        mapping_path.write_text(
            json.dumps(
                {
                    "version": 1,
                    "project_id": "test",
                    "mappings": mappings,
                }
            )
        )

        report = run_health(tmp_path, mapping_path, fix=True)
        assert len(report.fixed) == 1

        reloaded = load_mapping(mapping_path)
        assert str(tmp_path / "gone.md") not in reloaded
