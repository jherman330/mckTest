"""Tests for collation module."""

import pytest

from collation import (
    CHILDREN_SEPARATOR,
    collate_feature,
    collate_from_paths,
    _split_at_first_h2,
    _extract_h1_title,
    _demote_headings,
)


@pytest.fixture
def docs_tree(tmp_path):
    """Create parent + child documents for testing collation."""
    root = tmp_path / "docs"
    (root / "requirements" / "auth").mkdir(parents=True)

    (root / "requirements" / "auth.md").write_text(
        "# Session Auth Management\n\n"
        "Overview of the auth system.\n\n"
        "## Terminology\n\n"
        "- **Session**: A time-bounded auth context.\n"
    )
    (root / "requirements" / "auth" / "login.md").write_text(
        "# Session Bootstrap\n\n"
        "Bootstrap establishes the session.\n\n"
        "## Requirements\n\n"
        "- REQ-001: Must authenticate via Cognito.\n"
    )
    (root / "requirements" / "auth" / "logout.md").write_text(
        "# Credential Management\n\n"
        "Credentials are stored securely.\n\n"
        "## Rotation Policy\n\n"
        "Rotate every 90 days.\n"
    )
    return root


class TestSplitAtFirstH2:
    def test_splits_correctly(self):
        content = "# Title\n\nIntro.\n\n## Section\n\nBody."
        preamble, remainder = _split_at_first_h2(content)
        assert "# Title" in preamble
        assert "Intro." in preamble
        assert remainder.startswith("## Section")

    def test_no_h2(self):
        content = "# Title\n\nJust a preamble."
        preamble, remainder = _split_at_first_h2(content)
        assert preamble == content.rstrip()
        assert remainder == ""


class TestDemoteHeadings:
    def test_demotes_h1_to_h2(self):
        result = _demote_headings("# Title\n\n## Sub\n\n### Deep")
        assert result.startswith("## Title")
        assert "### Sub" in result
        assert "#### Deep" in result

    def test_preserves_non_headings(self):
        content = "No headings here.\n\nJust text."
        assert _demote_headings(content) == content


class TestExtractH1Title:
    def test_extracts(self):
        assert _extract_h1_title("# My Title\n\nBody") == "My Title"

    def test_no_h1(self):
        assert _extract_h1_title("No heading") == ""


class TestCollateFeature:
    def test_basic_collation(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children = [
            docs_tree / "requirements" / "auth" / "login.md",
            docs_tree / "requirements" / "auth" / "logout.md",
        ]
        result = collate_feature(parent, children)

        assert result is not None
        assert "Session Auth Management" in result.composed_content
        assert "## Session Bootstrap" in result.composed_content
        assert "## Credential Management" in result.composed_content
        assert "### Requirements" in result.composed_content  # demoted from H2
        assert len(result.source_files) == 3
        assert len(result.section_map) == 2
        assert "login" in result.section_map
        assert result.content_hash

    def test_no_children_returns_none(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        assert collate_feature(parent, []) is None

    def test_parent_preamble_preserved(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children = [docs_tree / "requirements" / "auth" / "login.md"]
        result = collate_feature(parent, children)

        assert "Overview of the auth system." in result.composed_content

    def test_parent_h2_sections_preserved(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children = [docs_tree / "requirements" / "auth" / "login.md"]
        result = collate_feature(parent, children)

        assert "## Terminology" in result.composed_content

    def test_separator_is_html_comment(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children = [docs_tree / "requirements" / "auth" / "login.md"]
        result = collate_feature(parent, children)
        assert CHILDREN_SEPARATOR in result.composed_content

    def test_child_ordering_matches_input(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children = [
            docs_tree / "requirements" / "auth" / "logout.md",
            docs_tree / "requirements" / "auth" / "login.md",
        ]
        result = collate_feature(parent, children)
        cred_pos = result.composed_content.index("## Credential Management")
        session_pos = result.composed_content.index("## Session Bootstrap")
        assert cred_pos < session_pos


class TestCollateFromPaths:
    def test_discovers_children(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children_dir = docs_tree / "requirements" / "auth"
        result = collate_from_paths(parent, children_dir)

        assert result is not None
        assert len(result.source_files) == 3

    def test_no_directory_returns_none(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        result = collate_from_paths(parent, docs_tree / "requirements" / "nonexistent")
        assert result is None
