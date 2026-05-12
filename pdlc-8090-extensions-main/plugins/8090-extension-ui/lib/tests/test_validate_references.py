#!/usr/bin/env python3
"""Tests for scripts/validate_references.py."""

import sys
from pathlib import Path

import pytest

# scripts/ is not a package -- add to path for direct import
_SCRIPTS_DIR = str(Path(__file__).resolve().parent.parent.parent / "scripts")
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from validate_references import (
    find_repo_root,
    is_file_reference,
    resolve_reference,
    validate_file,
)

REPO_ROOT = find_repo_root(Path(__file__))


@pytest.fixture
def fake_root(tmp_path: Path) -> Path:
    """Create a minimal repo-like structure for deterministic tests."""
    (tmp_path / "AGENTS.md").write_text("# Root AGENTS\n")
    (tmp_path / ".factory").mkdir()
    (tmp_path / ".factory" / "AGENTS.md").write_text("# Factory AGENTS\n")
    (tmp_path / ".agents" / "reference").mkdir(parents=True)
    (tmp_path / ".agents" / "reference" / "INDEX.md").write_text("# Index\n")
    (tmp_path / ".agents" / "work").mkdir(parents=True)
    return tmp_path


@pytest.fixture
def tmp_agents_md(tmp_path: Path) -> Path:
    return tmp_path / "AGENTS.md"


class TestIsFileReference:
    def test_md_file(self):
        assert is_file_reference("INDEX.md") is True

    def test_py_file(self):
        assert is_file_reference("script.py") is True

    def test_directory_ref(self):
        assert is_file_reference(".agents/work/") is True

    def test_template_with_braces(self):
        assert is_file_reference("{ts}-review-{subject}.md") is False

    def test_template_with_session(self):
        assert is_file_reference(".agents/work/[session]-improvements.md") is False

    def test_example_timestamp(self):
        assert is_file_reference("20260206-0930-review-k8s-inspector.md") is False

    def test_non_file_string(self):
        assert is_file_reference("some plain text") is False

    def test_json_extension(self):
        assert is_file_reference("config.json") is True


class TestResolveReference:
    def test_explicit_path_exists(self, fake_root: Path):
        result = resolve_reference(".factory/AGENTS.md", fake_root)
        assert result is not None
        assert result.exists()

    def test_implicit_search_dir(self, fake_root: Path):
        result = resolve_reference("INDEX.md", fake_root)
        assert result is not None
        assert result.exists()

    def test_nonexistent_file(self, fake_root: Path):
        result = resolve_reference("nonexistent-file.md", fake_root)
        assert result is None

    def test_directory_reference(self, fake_root: Path):
        result = resolve_reference(".agents/work/", fake_root)
        assert result is not None


class TestValidateFile:
    def test_detects_broken_ref(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text("See `nonexistent-file.md` for details\n")
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 1
        assert broken[0] == (1, "nonexistent-file.md")

    def test_skips_template_refs(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text(
            "Template `{ts}-review-{subject}.md` should be skipped\n"
        )
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 0

    def test_skips_optional_refs(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text("Optional `.agents/handoff.md` is ok\n")
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 0

    def test_resolves_implicit_search(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text("See `AGENTS.md` for rules\n")
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 0

    def test_resolves_explicit_path(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text("See `.agents/reference/INDEX.md` here\n")
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 0

    def test_resolves_directory(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text("Artifacts in `.agents/work/` dir\n")
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 0

    def test_deduplicates_refs(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text(
            "See `nonexistent.md` here\nAnd `nonexistent.md` again\n"
        )
        broken = validate_file(tmp_agents_md, fake_root)
        assert len(broken) == 1

    def test_reports_correct_line_number(self, tmp_agents_md: Path, fake_root: Path):
        tmp_agents_md.write_text("line 1\nline 2\n`ghost.md` on line 3\n")
        broken = validate_file(tmp_agents_md, fake_root)
        assert broken[0][0] == 3

    def test_real_agents_md_passes(self):
        """The actual AGENTS.md should have no broken refs."""
        agents_md = REPO_ROOT / "AGENTS.md"
        if not agents_md.exists():
            pytest.skip("No AGENTS.md in repo root")
        broken = validate_file(agents_md, REPO_ROOT)
        assert broken == [], f"Broken refs: {broken}"

    def test_skips_generic_skill_md_referent(
        self, tmp_agents_md: Path, fake_root: Path
    ):
        """``SKILL.md`` is a class-of-file noun, not a single canonical path.

        Many skills each ship a ``SKILL.md`` (one per skill directory),
        so a bare ``SKILL.md`` reference in narrative prose is referring
        to the convention, not a specific file. Treating it as a broken
        ref produces noise on every plugin doc that mentions skill
        authoring. Same logic applies to ``RULE.md``.
        """
        tmp_agents_md.write_text(
            "Each skill ships a `SKILL.md` and rules go in `RULE.md` files.\n"
        )
        broken = validate_file(tmp_agents_md, fake_root)
        assert broken == []
