"""Tests for code_analyzer — plugin code scanning, coverage analysis, vendored filtering."""

from __future__ import annotations

from pathlib import Path

import pytest

from code_analyzer import (
    BINARY_SUFFIXES,
    VENDORED_DIRS,
    _find_doc_for_module,
    _scan_plugin_code,
    run_analysis,
)


def _create_file(base: Path, rel: str, content: str = "# line\n") -> Path:
    f = base / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content)
    return f


# ── _scan_plugin_code ──


class TestScanPluginCode:
    def test_finds_python_files_in_lib(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/module_a.py", "x = 1\ny = 2\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "module_a"
        assert modules[0].plugin == "my-plugin"
        assert modules[0].lines == 2

    def test_finds_files_in_scripts(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "scripts/run.py", "print('hi')\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "run"

    def test_skips_vendored_directories(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        for vdir in ["node_modules", ".venv", "__pycache__", ".git"]:
            _create_file(plugin, f"lib/{vdir}/vendored.py", "vendored\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "real"

    def test_skips_binary_suffixes(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        for ext in [".pyc", ".so", ".png", ".whl"]:
            _create_file(plugin, f"lib/junk{ext}", "bin")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "real"

    def test_skips_infrastructure_stems(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        _create_file(plugin, "lib/__init__.py", "")
        _create_file(plugin, "lib/conftest.py", "")
        _create_file(plugin, "lib/config.py", "")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "real"

    def test_skips_infrastructure_names(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        _create_file(plugin, "lib/package.json", "{}")
        _create_file(plugin, "lib/requirements.txt", "pytest\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1

    def test_skips_test_files(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        _create_file(plugin, "lib/tests/test_real.py", "test\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "real"

    def test_skips_dotfiles(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        _create_file(plugin, "lib/.hidden.py", "hidden\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1

    def test_skips_cpython_objects(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/real.py", "code\n")
        _create_file(plugin, "lib/module.cpython-312.py", "compiled\n")

        modules = _scan_plugin_code(plugin)

        assert len(modules) == 1
        assert modules[0].name == "real"

    def test_empty_plugin_dir(self, tmp_path):
        plugin = tmp_path / "empty-plugin"
        plugin.mkdir()

        modules = _scan_plugin_code(plugin)

        assert modules == []

    def test_multiple_code_dirs(self, tmp_path):
        plugin = tmp_path / "my-plugin"
        _create_file(plugin, "lib/a.py", "a\n")
        _create_file(plugin, "scripts/b.py", "b\n")
        _create_file(plugin, "hooks/c.sh", "#!/bin/bash\n")

        modules = _scan_plugin_code(plugin)

        names = {m.name for m in modules}
        assert names == {"a", "b", "c"}


# ── _find_doc_for_module ──


class TestFindDocForModule:
    def test_exact_match(self, tmp_path):
        docs = tmp_path / "docs"
        _create_file(docs, "requirements/my-module.md")

        result = _find_doc_for_module("my-module", docs, "requirements")

        assert result is not None
        assert result.name == "my-module.md"

    def test_underscore_to_hyphen(self, tmp_path):
        docs = tmp_path / "docs"
        _create_file(docs, "requirements/my-module.md")

        result = _find_doc_for_module("my_module", docs, "requirements")

        assert result is not None

    def test_no_match(self, tmp_path):
        docs = tmp_path / "docs"
        (docs / "requirements").mkdir(parents=True)

        result = _find_doc_for_module("nonexistent", docs, "requirements")

        assert result is None

    def test_case_insensitive_scan(self, tmp_path):
        docs = tmp_path / "docs"
        _create_file(docs, "blueprints/My-Module.md")

        result = _find_doc_for_module("my-module", docs, "blueprints")

        assert result is not None


# ── run_analysis ──


class TestRunAnalysis:
    def test_end_to_end_with_mock_structure(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        plugin = plugins_dir / "test-plugin"
        _create_file(plugin, "lib/core.py", "def run():\n    pass\n")
        _create_file(plugin, "lib/helpers.py", "def help():\n    pass\n")

        docs_root = tmp_path / "docs" / "pdlc"
        _create_file(
            docs_root,
            "plugins/test-plugin/requirements/core.md",
            "# Core Requirements\n",
        )
        _create_file(
            docs_root,
            "plugins/test-plugin/blueprints/core.md",
            "# Core Blueprint\n",
        )

        report = run_analysis(docs_root, plugins_dir=plugins_dir)

        assert "test-plugin" in report.plugins
        assert len(report.coverage) >= 2

        core_entry = next(c for c in report.coverage if c.module == "core")
        assert core_entry.status == "covered"
        assert core_entry.has_requirement is True
        assert core_entry.has_blueprint is True

        helpers_entry = next(c for c in report.coverage if c.module == "helpers")
        assert helpers_entry.status == "no_docs"

    def test_missing_plugins_dir_raises(self, tmp_path):
        docs_root = tmp_path / "docs"
        docs_root.mkdir()

        with pytest.raises(FileNotFoundError, match="plugins/"):
            run_analysis(docs_root, plugins_dir=tmp_path / "nonexistent")

    def test_partial_coverage_detected(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        plugin = plugins_dir / "partial-plugin"
        _create_file(plugin, "lib/modA.py", "x = 1\n")

        docs_root = tmp_path / "docs" / "pdlc"
        _create_file(
            docs_root,
            "plugins/partial-plugin/requirements/moda.md",
            "# Req\n",
        )

        report = run_analysis(docs_root, plugins_dir=plugins_dir)

        entry = next(c for c in report.coverage if c.module == "moda")
        assert entry.status == "partial"
        assert entry.has_requirement is True
        assert entry.has_blueprint is False

    def test_orphan_docs_detected(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        plugin = plugins_dir / "orphan-plugin"
        _create_file(plugin, "lib/real.py", "code\n")

        docs_root = tmp_path / "docs" / "pdlc"
        _create_file(
            docs_root,
            "plugins/orphan-plugin/requirements/orphaned-doc.md",
            "# Orphan\n",
        )

        report = run_analysis(docs_root, plugins_dir=plugins_dir)

        assert len(report.orphan_docs) >= 1
        orphan_slugs = [od["slug"] for od in report.orphan_docs]
        assert "orphaned-doc" in orphan_slugs

    def test_hidden_plugin_dirs_skipped(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        _create_file(plugins_dir / ".hidden-plugin", "lib/a.py", "x\n")
        _create_file(plugins_dir / "visible-plugin", "lib/b.py", "y\n")

        docs_root = tmp_path / "docs" / "pdlc"
        docs_root.mkdir(parents=True)

        report = run_analysis(docs_root, plugins_dir=plugins_dir)

        assert "visible-plugin" in report.plugins
        assert ".hidden-plugin" not in report.plugins

    def test_summary_math(self, tmp_path):
        plugins_dir = tmp_path / "plugins"
        plugin = plugins_dir / "math-plugin"
        _create_file(plugin, "lib/a.py", "code\n")
        _create_file(plugin, "lib/b.py", "code\n")
        _create_file(plugin, "lib/c.py", "code\n")

        docs_root = tmp_path / "docs" / "pdlc"
        _create_file(docs_root, "plugins/math-plugin/requirements/a.md")
        _create_file(docs_root, "plugins/math-plugin/blueprints/a.md")

        report = run_analysis(docs_root, plugins_dir=plugins_dir)

        plugin_entries = [c for c in report.coverage if c.plugin == "math-plugin"]
        total = len(plugin_entries)
        covered = sum(1 for c in plugin_entries if c.status == "covered")
        assert total >= 3
        assert covered >= 1
        assert report.summary["total_modules"] >= total

    def test_plugins_dir_default_resolution(self, tmp_path, monkeypatch):
        """Verify plugins_dir=None resolves relative to code_analyzer.py."""
        import code_analyzer

        original_file = code_analyzer.__file__
        fake_lib = tmp_path / "plugins" / "test" / "lib"
        fake_lib.mkdir(parents=True)

        plugins_expected = tmp_path / "plugins"
        _create_file(plugins_expected / "demo", "lib/x.py", "code\n")

        docs = tmp_path / "docs" / "pdlc"
        docs.mkdir(parents=True)

        monkeypatch.setattr(
            code_analyzer, "__file__", str(fake_lib / "code_analyzer.py")
        )
        try:
            report = run_analysis(docs, plugins_dir=None)
            assert "demo" in report.plugins
        finally:
            code_analyzer.__file__ = original_file


# ── VENDORED_DIRS completeness check ──


class TestFilterSets:
    def test_vendored_dirs_contains_key_entries(self):
        for d in ["node_modules", ".venv", "__pycache__", ".git", "dist", "build"]:
            assert d in VENDORED_DIRS

    def test_binary_suffixes_contains_key_entries(self):
        for s in [".pyc", ".so", ".png", ".zip"]:
            assert s in BINARY_SUFFIXES
