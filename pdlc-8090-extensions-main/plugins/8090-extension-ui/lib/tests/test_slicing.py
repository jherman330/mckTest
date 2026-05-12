"""Tests for slicing module."""

import pytest
from dataclasses import dataclass, field

from collation import CHILDREN_SEPARATOR, collate_feature
from slicing import (
    slice_document,
    slice_and_write,
    _split_into_sections,
    _promote_headings,
    _slug_from_title,
)


@dataclass
class FakeFeature:
    title: str
    requirement: str | None = None
    blueprint: str | None = None
    children: list["FakeFeature"] = field(default_factory=list)


@pytest.fixture
def composed_doc():
    """A document that was collated from parent + 2 children."""
    return (
        "# Auth System\n\n"
        "Overview of authentication.\n\n"
        "## Terminology\n\n"
        "Glossary items.\n\n"
        f"{CHILDREN_SEPARATOR}\n\n"
        "## Session Bootstrap\n\n"
        "Bootstrap details.\n\n"
        "### Requirements\n\n"
        "- REQ-001\n\n"
        "## Credential Management\n\n"
        "Credential details.\n\n"
        "### Rotation\n\n"
        "Rotate every 90 days.\n"
    )


@pytest.fixture
def doc_with_hr():
    """A document with a legitimate markdown horizontal rule (not a separator)."""
    return (
        "# Auth System\n\n"
        "Overview of authentication.\n\n"
        "---\n\n"
        "## Terminology\n\n"
        "Glossary items.\n\n"
        "## Session Bootstrap\n\n"
        "Bootstrap details.\n"
    )


@pytest.fixture
def manifest_feature():
    return FakeFeature(
        title="Auth System",
        requirement="requirements/auth.md",
        children=[
            FakeFeature(
                title="Session Bootstrap",
                requirement="requirements/auth/login.md",
            ),
            FakeFeature(
                title="Credential Management",
                requirement="requirements/auth/creds.md",
            ),
        ],
    )


class TestSplitIntoSections:
    def test_splits_preamble_and_sections(self):
        content = "# Title\n\nIntro\n\n## Sec1\n\nBody1\n\n## Sec2\n\nBody2"
        preamble, sections = _split_into_sections(content)
        assert "Title" in preamble
        assert len(sections) == 2
        assert sections[0][0] == "Sec1"
        assert sections[1][0] == "Sec2"


class TestPromoteHeadings:
    def test_promotes_h3_to_h2(self):
        result = _promote_headings("### Deep heading")
        assert result == "## Deep heading"

    def test_h2_becomes_h1(self):
        result = _promote_headings("## Sub heading")
        assert result == "# Sub heading"


class TestSlugFromTitle:
    def test_basic(self):
        assert _slug_from_title("Session Bootstrap") == "session-bootstrap"


class TestSliceDocument:
    def test_basic_slicing(self, composed_doc, manifest_feature, tmp_path):
        result = slice_document(
            composed_doc, manifest_feature, tmp_path, doc_type="requirement"
        )
        assert result.parent_path == tmp_path / "requirements/auth.md"
        assert "Auth System" in result.parent_content
        assert "Terminology" in result.parent_content
        assert len(result.children) == 2

    def test_child_headings_promoted(self, composed_doc, manifest_feature, tmp_path):
        result = slice_document(
            composed_doc, manifest_feature, tmp_path, doc_type="requirement"
        )
        login_content = result.children[0][1]
        assert "## Requirements" in login_content  # H3→H2

    def test_unmatched_sections(self, tmp_path):
        content = (
            f"# Doc\n\nIntro\n\n{CHILDREN_SEPARATOR}\n\n## Unknown Section\n\nBody"
        )
        feature = FakeFeature(title="Doc", requirement="requirements/doc.md", children=[])
        result = slice_document(content, feature, tmp_path, doc_type="requirement")  # type: ignore[arg-type]
        assert (
            "Unknown Section" in result.unmatched_sections
            or "Unknown Section" in result.parent_content
        )

    def test_parent_h2_not_leaked_to_children(
        self, composed_doc, manifest_feature, tmp_path
    ):
        """Parent H2 sections must stay in parent, not be matched as children."""
        result = slice_document(
            composed_doc, manifest_feature, tmp_path, doc_type="requirement"
        )
        for _, child_content in result.children:
            assert "Terminology" not in child_content
        assert "Terminology" in result.parent_content
        assert "---" not in result.parent_content

    def test_hr_not_treated_as_separator(self, doc_with_hr, tmp_path):
        """Markdown horizontal rules must not be mistaken for collation separators."""
        feature = FakeFeature(
            title="Auth System",
            requirement="requirements/auth.md",
            children=[
                FakeFeature(
                    title="Session Bootstrap", requirement="requirements/auth/login.md"
                ),
            ],
        )
        result = slice_document(
            doc_with_hr,
            feature,
            tmp_path,
            doc_type="requirement",  # type: ignore[arg-type]
        )
        assert len(result.children) == 0
        assert "Terminology" in result.parent_content
        assert "Session Bootstrap" in result.parent_content


class TestSliceAndWrite:
    def test_writes_files(self, composed_doc, manifest_feature, tmp_path):
        slice_and_write(
            composed_doc,
            manifest_feature,
            tmp_path,
            doc_type="requirement",
            overwrite=True,
        )
        assert (tmp_path / "requirements/auth.md").exists()
        assert (tmp_path / "requirements/auth/login.md").exists()
        assert (tmp_path / "requirements/auth/creds.md").exists()


class TestCollateSliceRoundTrip:
    """Collate files then slice the result — verify content fidelity."""

    @pytest.fixture
    def docs_tree(self, tmp_path):
        root = tmp_path / "docs"
        (root / "requirements" / "auth").mkdir(parents=True)
        (root / "requirements" / "auth.md").write_text(
            "# Auth System\n\n"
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
        (root / "requirements" / "auth" / "creds.md").write_text(
            "# Credential Management\n\n"
            "Credentials are stored securely.\n\n"
            "## Rotation Policy\n\n"
            "Rotate every 90 days.\n"
        )
        return root

    def test_round_trip_preserves_structure(self, docs_tree):
        parent = docs_tree / "requirements" / "auth.md"
        children = [
            docs_tree / "requirements" / "auth" / "login.md",
            docs_tree / "requirements" / "auth" / "creds.md",
        ]
        collated = collate_feature(parent, children)
        assert collated is not None

        feature = FakeFeature(
            title="Auth System",
            requirement="requirements/auth.md",
            children=[
                FakeFeature(
                    title="Session Bootstrap", requirement="requirements/auth/login.md"
                ),
                FakeFeature(
                    title="Credential Management", requirement="requirements/auth/creds.md"
                ),
            ],
        )
        result = slice_document(
            collated.composed_content,
            feature,
            docs_tree,
            doc_type="requirement",  # type: ignore[arg-type]
        )

        assert result.parent_path == docs_tree / "requirements/auth.md"
        assert len(result.children) == 2
        assert result.unmatched_sections == []

        assert "Auth System" in result.parent_content
        assert "Terminology" in result.parent_content
        assert CHILDREN_SEPARATOR not in result.parent_content
        assert "---" not in result.parent_content

        login_path, login_content = result.children[0]
        assert login_path == docs_tree / "requirements/auth/login.md"
        assert "# Session Bootstrap" in login_content
        assert "## Requirements" in login_content
        assert "REQ-001" in login_content

        creds_path, creds_content = result.children[1]
        assert creds_path == docs_tree / "requirements/auth/creds.md"
        assert "# Credential Management" in creds_content
        assert "## Rotation Policy" in creds_content
        assert "90 days" in creds_content

    def test_round_trip_no_parent_h2_leaked(self, docs_tree):
        """Parent's own H2 sections must not appear in any child output."""
        parent = docs_tree / "requirements" / "auth.md"
        children = [
            docs_tree / "requirements" / "auth" / "login.md",
            docs_tree / "requirements" / "auth" / "creds.md",
        ]
        collated = collate_feature(parent, children)
        feature = FakeFeature(
            title="Auth System",
            requirement="requirements/auth.md",
            children=[
                FakeFeature(
                    title="Session Bootstrap", requirement="requirements/auth/login.md"
                ),
                FakeFeature(
                    title="Credential Management", requirement="requirements/auth/creds.md"
                ),
            ],
        )
        result = slice_document(
            collated.composed_content,
            feature,
            docs_tree,
            doc_type="requirement",  # type: ignore[arg-type]
        )
        for _, child_content in result.children:
            assert "Terminology" not in child_content
            assert "time-bounded" not in child_content
