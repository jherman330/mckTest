"""Tests for sync_inventory — local PDLC documentation scanning and classification."""

from __future__ import annotations

from pathlib import Path


from sync_inventory import LocalInventory, scan_local


def _create_file(base: Path, rel: str, content: str = "# Doc\n") -> Path:
    f = base / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content)
    return f


class TestScanLocal:
    def test_overview_docs_classified(self, tmp_path):
        _create_file(tmp_path, "proj/requirements/product-overview/overview.md")

        inv = scan_local(tmp_path)

        assert len(inv.overview_docs) == 1
        assert inv.overview_docs[0].name == "overview.md"

    def test_plugin_reqs_classified(self, tmp_path):
        _create_file(tmp_path, "proj/plugins/my-plugin/requirements/feature.md")

        inv = scan_local(tmp_path)

        assert len(inv.plugin_reqs) == 1
        assert inv.plugin_reqs[0].name == "feature.md"

    def test_plugin_bps_classified(self, tmp_path):
        _create_file(tmp_path, "proj/plugins/my-plugin/blueprints/feature.md")

        inv = scan_local(tmp_path)

        assert len(inv.plugin_bps) == 1

    def test_plugin_refs_classified(self, tmp_path):
        _create_file(tmp_path, "proj/plugins/my-plugin/artifacts/notes.md")

        inv = scan_local(tmp_path)

        assert len(inv.plugin_refs) == 1

    def test_project_artifacts_classified_as_refs(self, tmp_path):
        _create_file(tmp_path, "artifacts/discovery/readiness-note.md")

        inv = scan_local(tmp_path)

        assert len(inv.plugin_refs) == 1

    def test_system_diagrams_classified(self, tmp_path):
        _create_file(tmp_path, "proj/artifacts/system-diagrams/arch.md")

        inv = scan_local(tmp_path)

        assert len(inv.project_sys_diagrams) == 1

    def test_foundation_adrs_classified(self, tmp_path):
        _create_file(tmp_path, "proj/artifacts/foundation/adr-001.md")

        inv = scan_local(tmp_path)

        assert len(inv.project_adrs) == 1

    def test_project_feature_reqs_classified(self, tmp_path):
        _create_file(tmp_path, "proj/requirements/my-feature.md")

        inv = scan_local(tmp_path)

        assert len(inv.project_feature_reqs) == 1

    def test_top_level_project_feature_reqs_classified(self, tmp_path):
        _create_file(tmp_path, "requirements/features/my-feature.md")

        inv = scan_local(tmp_path)

        assert len(inv.project_feature_reqs) == 1

    def test_project_feature_bps_classified(self, tmp_path):
        _create_file(tmp_path, "proj/blueprints/my-feature.md")

        inv = scan_local(tmp_path)

        assert len(inv.project_feature_bps) == 1

    def test_top_level_project_feature_bps_classified(self, tmp_path):
        _create_file(tmp_path, "blueprints/features/my-feature.md")

        inv = scan_local(tmp_path)

        assert len(inv.project_feature_bps) == 1

    def test_top_level_overview_docs_classified(self, tmp_path):
        _create_file(tmp_path, "requirements/overview/business-problem.md")

        inv = scan_local(tmp_path)

        assert len(inv.overview_docs) == 1

    def test_unrecognized_file_goes_to_unmapped(self, tmp_path):
        _create_file(tmp_path, "random-notes.md")

        inv = scan_local(tmp_path)

        assert len(inv.unmapped) == 1

    def test_non_md_files_ignored(self, tmp_path):
        (tmp_path / "readme.txt").write_text("text")
        (tmp_path / "data.json").write_text("{}")

        inv = scan_local(tmp_path)

        assert len(inv.unmapped) == 0

    def test_pdf_and_images_under_artifacts_classified_as_refs(self, tmp_path):
        _create_file(tmp_path, "docs/pdlc/artifacts/fdd/design.pdf")
        _create_file(tmp_path, "docs/pdlc/artifacts/fdd/images/screen.png")
        _create_file(tmp_path, "docs/pdlc/plugins/foo/artifacts/images/photo.jpeg")

        inv = scan_local(tmp_path)

        assert [f.name for f in inv.plugin_refs] == [
            "design.pdf",
            "screen.png",
            "photo.jpeg",
        ]

    def test_non_markdown_outside_artifacts_ignored(self, tmp_path):
        _create_file(tmp_path, "docs/pdlc/requirements/embedded.png")
        _create_file(tmp_path, "docs/pdlc/blueprints/design.pdf")

        inv = scan_local(tmp_path)

        assert inv.plugin_refs == []
        assert inv.unmapped == []

    def test_unsupported_artifact_files_ignored(self, tmp_path):
        _create_file(tmp_path, "docs/pdlc/artifacts/fdd/archive.zip")

        inv = scan_local(tmp_path)

        assert inv.plugin_refs == []

    def test_empty_directory_returns_empty_inventory(self, tmp_path):
        inv = scan_local(tmp_path)

        assert inv == LocalInventory()

    def test_full_tree_classification(self, tmp_path):
        _create_file(tmp_path, "pdlc/requirements/product-overview/product.md")
        _create_file(tmp_path, "pdlc/requirements/installer.md")
        _create_file(tmp_path, "pdlc/blueprints/installer.md")
        _create_file(tmp_path, "pdlc/artifacts/system-diagrams/arch.md")
        _create_file(tmp_path, "pdlc/artifacts/foundation/adr-001.md")
        _create_file(tmp_path, "pdlc/plugins/foo/requirements/bar.md")
        _create_file(tmp_path, "pdlc/plugins/foo/blueprints/bar.md")
        _create_file(tmp_path, "pdlc/plugins/foo/artifacts/ref.md")
        _create_file(tmp_path, "pdlc/misc.md")

        inv = scan_local(tmp_path)

        assert len(inv.overview_docs) == 1
        assert len(inv.project_feature_reqs) == 1
        assert len(inv.project_feature_bps) == 1
        assert len(inv.project_sys_diagrams) == 1
        assert len(inv.project_adrs) == 1
        assert len(inv.plugin_reqs) == 1
        assert len(inv.plugin_bps) == 1
        assert len(inv.plugin_refs) == 1
        assert len(inv.unmapped) == 1

    def test_results_are_sorted(self, tmp_path):
        _create_file(tmp_path, "pdlc/requirements/z-feature.md")
        _create_file(tmp_path, "pdlc/requirements/a-feature.md")

        inv = scan_local(tmp_path)

        names = [f.name for f in inv.project_feature_reqs]
        assert names == sorted(names)
