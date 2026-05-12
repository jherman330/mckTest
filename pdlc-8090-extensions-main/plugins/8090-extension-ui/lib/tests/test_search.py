"""Tests for search module."""

import json
from unittest.mock import MagicMock


from api_client_8090 import ApiResponse, SoftwareFactoryClient
from search import (
    search_artifacts,
    search_blueprints,
    search_requirements,
    search_with_context,
    search_work_orders,
)


# ── search_with_context ──────────────────────────────────────────────


class TestSearchWithContext:
    def test_single_match_with_context(self):
        text = "alpha\nbeta\ngamma\ndelta\nepsilon"
        results = search_with_context(text, "gamma")
        assert len(results) == 1
        assert results[0]["line_number"] == 3
        assert results[0]["match_text"] == "gamma"
        assert results[0]["context_before"] == ["alpha", "beta"]
        assert results[0]["context_after"] == ["delta", "epsilon"]

    def test_multiple_matches(self):
        text = "foo bar\nbaz\nfoo baz\nqux\nfoo qux"
        results = search_with_context(text, "foo", context_lines=0)
        assert len(results) == 3
        assert [r["line_number"] for r in results] == [1, 3, 5]

    def test_no_matches(self):
        text = "alpha\nbeta\ngamma"
        results = search_with_context(text, "missing")
        assert results == []

    def test_invalid_regex(self):
        import pytest

        with pytest.raises(ValueError, match="Invalid regex"):
            search_with_context("some text", "[invalid")

    def test_oversized_pattern_rejected(self):
        import pytest

        long_pattern = "a" * 501
        with pytest.raises(ValueError, match="too long"):
            search_with_context("some text", long_pattern)

    def test_context_at_start_of_text(self):
        text = "match\nsecond\nthird\nfourth"
        results = search_with_context(text, "match", context_lines=3)
        assert len(results) == 1
        assert results[0]["context_before"] == []
        assert len(results[0]["context_after"]) == 3

    def test_context_at_end_of_text(self):
        text = "first\nsecond\nthird\nmatch"
        results = search_with_context(text, "match", context_lines=3)
        assert len(results) == 1
        assert len(results[0]["context_before"]) == 3
        assert results[0]["context_after"] == []

    def test_context_lines_zero(self):
        text = "one\ntwo\nthree\nfour"
        results = search_with_context(text, "two", context_lines=0)
        assert len(results) == 1
        assert results[0]["context_before"] == []
        assert results[0]["context_after"] == []

    def test_case_insensitive(self):
        text = "Hello World\ngoodbye"
        results = search_with_context(text, "hello")
        assert len(results) == 1
        assert results[0]["match_text"] == "Hello World"


# ── search_blueprints ────────────────────────────────────────────────


class TestSearchBlueprints:
    def _make_client(self):
        return MagicMock(spec=SoftwareFactoryClient)

    def test_finds_matches_in_blueprint_content(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "features_tree": [
                    {"blueprint_id": "bp-1", "title": "Feature A", "children": []},
                ],
                "foundations": [],
                "system_diagrams": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        bp_body = json.dumps({"markdown_text": "line1\nfind me\nline3"})
        client.get_blueprint.return_value = ApiResponse(200, bp_body)

        results = search_blueprints(client, "find me")
        assert len(results) == 1
        assert results[0]["blueprint_id"] == "bp-1"
        assert results[0]["title"] == "Feature A"
        assert len(results[0]["matches"]) == 1

    def test_empty_blueprint_list(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "features_tree": [],
                "foundations": [],
                "system_diagrams": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)

        results = search_blueprints(client, "anything")
        assert results == []

    def test_invalid_regex_returns_empty_list(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "features_tree": [
                    {"blueprint_id": "bp-1", "title": "F", "children": []},
                ],
                "foundations": [],
                "system_diagrams": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        bp_body = json.dumps({"markdown_text": "some content"})
        client.get_blueprint.return_value = ApiResponse(200, bp_body)

        results = search_blueprints(client, "[invalid")
        assert results == []

    def test_handles_blueprint_read_failure(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "features_tree": [
                    {"blueprint_id": "bp-1", "title": "F", "children": []},
                ],
                "foundations": [],
                "system_diagrams": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(500, "error")

        results = search_blueprints(client, "test")
        assert results == []

    def test_extracts_ids_from_nested_features_tree(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "features_tree": [
                    {
                        "blueprint_id": "bp-parent",
                        "title": "Parent",
                        "children": [
                            {
                                "blueprint_id": "bp-child",
                                "title": "Child",
                                "children": [],
                            },
                        ],
                    },
                ],
                "foundations": [{"blueprint_id": "bp-found", "title": "Foundation"}],
                "system_diagrams": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)

        def mock_get_bp(bp_id):
            return ApiResponse(
                200, json.dumps({"markdown_text": f"content for {bp_id}"})
            )

        client.get_blueprint.side_effect = mock_get_bp

        results = search_blueprints(client, "content")
        assert len(results) == 3
        ids = [r["blueprint_id"] for r in results]
        assert "bp-parent" in ids
        assert "bp-child" in ids
        assert "bp-found" in ids

    def test_extracts_ids_from_category_items_tree(self):
        """v0.35.3 blueprint tree nests documents under categories[].items."""
        client = self._make_client()
        nav_body = json.dumps(
            {
                "categories": [
                    {
                        "category_id": "cat-1",
                        "name": "Foundation",
                        "items": [
                            {
                                "title": "Infra",
                                "blueprint_document_id": "bp-infra",
                                "children": [],
                            }
                        ],
                    }
                ]
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(
            200, json.dumps({"content_markdown": "line 1\nneedle\nline 3"})
        )

        results = search_blueprints(client, "needle")

        assert len(results) == 1
        assert results[0]["blueprint_id"] == "bp-infra"
        assert results[0]["title"] == "Infra"


class TestSearchBlueprintsV031:
    """v0.31.0 tree shape: feature_blueprints / foundation_blueprints / system_diagram_blueprints."""

    def _make_client(self):
        return MagicMock(spec=SoftwareFactoryClient)

    def test_extracts_v031_feature_blueprints(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "feature_blueprints": [
                    {
                        "id": "node-1",
                        "title": "Auth System",
                        "blueprint_document_id": "bp-auth",
                        "children": [],
                    }
                ],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(
            200, json.dumps({"content_markdown": "find me here"})
        )

        results = search_blueprints(client, "find me")
        assert len(results) == 1
        assert results[0]["blueprint_id"] == "bp-auth"
        assert results[0]["title"] == "Auth System"

    def test_extracts_v031_foundation_blueprints(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [
                    {
                        "id": "node-f1",
                        "title": "Infrastructure",
                        "blueprint_document_id": "bp-infra",
                        "children": [],
                    }
                ],
                "system_diagram_blueprints": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(
            200, json.dumps({"content_markdown": "infra notes"})
        )

        results = search_blueprints(client, "infra")
        assert len(results) == 1
        assert results[0]["blueprint_id"] == "bp-infra"

    def test_extracts_v031_system_diagram_blueprints(self):
        client = self._make_client()
        nav_body = json.dumps(
            {
                "feature_blueprints": [],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [
                    {
                        "id": "node-sd1",
                        "title": "Architecture Diagram",
                        "blueprint_document_id": "bp-arch",
                        "children": [],
                    }
                ],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(
            200, json.dumps({"content_markdown": "graph TD\nA --> B"})
        )

        results = search_blueprints(client, "graph")
        assert len(results) == 1
        assert results[0]["blueprint_id"] == "bp-arch"

    def test_dedupes_when_both_shapes_present(self):
        """Same blueprint under both new and legacy keys should appear once."""
        client = self._make_client()
        nav_body = json.dumps(
            {
                "feature_blueprints": [
                    {
                        "id": "node-1",
                        "title": "Shared BP",
                        "blueprint_document_id": "bp-shared",
                        "children": [],
                    }
                ],
                "features_tree": [
                    {
                        "blueprint_id": "bp-shared",
                        "title": "Shared BP",
                        "children": [],
                    }
                ],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(
            200, json.dumps({"content_markdown": "match"})
        )

        results = search_blueprints(client, "match")
        assert len(results) == 1
        assert client.get_blueprint.call_count == 1

    def test_reads_content_markdown_field(self):
        """v0.31.0 GET responses use content_markdown, not markdown_text."""
        client = self._make_client()
        nav_body = json.dumps(
            {
                "feature_blueprints": [
                    {
                        "id": "node-1",
                        "title": "BP",
                        "blueprint_document_id": "bp-1",
                        "children": [],
                    }
                ],
                "foundation_blueprints": [],
                "system_diagram_blueprints": [],
            }
        )
        client.list_blueprints.return_value = ApiResponse(200, nav_body)
        client.get_blueprint.return_value = ApiResponse(
            200, json.dumps({"content_markdown": "v0.31.0 body"})
        )

        results = search_blueprints(client, "v0.31.0")
        assert len(results) == 1


# ── search_requirements ──────────────────────────────────────────────


class TestSearchRequirements:
    def _make_client(self):
        return MagicMock(spec=SoftwareFactoryClient)

    def test_finds_matches_in_requirement_content(self):
        client = self._make_client()
        tree_body = json.dumps(
            [
                {
                    "requirements_document_id": "doc-1",
                    "title": "Req A",
                    "document_type": "feature",
                    "children": [],
                },
            ]
        )
        client.list_requirements_tree.return_value = ApiResponse(200, tree_body)
        doc_body = json.dumps({"content_markdown": "intro\nsearch target\nend"})
        client.get_requirement.return_value = ApiResponse(200, doc_body)

        results = search_requirements(client, "search target")
        assert len(results) == 1
        assert results[0]["document_id"] == "doc-1"
        assert results[0]["document_type"] == "feature"

    def test_invalid_regex_returns_empty_list(self):
        client = self._make_client()
        tree_body = json.dumps(
            [
                {
                    "requirements_document_id": "doc-1",
                    "title": "Req A",
                    "document_type": "feature",
                    "children": [],
                },
            ]
        )
        client.list_requirements_tree.return_value = ApiResponse(200, tree_body)
        doc_body = json.dumps({"content_markdown": "some content"})
        client.get_requirement.return_value = ApiResponse(200, doc_body)

        results = search_requirements(client, "[invalid")
        assert results == []

    def test_document_type_filter(self):
        client = self._make_client()
        tree_body = json.dumps(
            [
                {
                    "requirements_document_id": "doc-1",
                    "title": "Feat",
                    "document_type": "feature",
                    "children": [],
                },
                {
                    "requirements_document_id": "doc-2",
                    "title": "Over",
                    "document_type": "overview",
                    "children": [],
                },
            ]
        )
        client.list_requirements_tree.return_value = ApiResponse(200, tree_body)
        doc_body = json.dumps({"content_markdown": "match this"})
        client.get_requirement.return_value = ApiResponse(200, doc_body)

        results = search_requirements(client, "match", document_type="overview")
        assert len(results) == 1
        assert results[0]["document_id"] == "doc-2"

    def test_empty_tree(self):
        client = self._make_client()
        client.list_requirements_tree.return_value = ApiResponse(200, "[]")

        results = search_requirements(client, "anything")
        assert results == []

    def test_extracts_ids_from_nested_children(self):
        client = self._make_client()
        tree_body = json.dumps(
            [
                {
                    "requirements_document_id": "doc-parent",
                    "title": "Parent",
                    "document_type": "feature",
                    "children": [
                        {
                            "requirements_document_id": "doc-child",
                            "title": "Child",
                            "document_type": "feature",
                            "children": [],
                        },
                    ],
                },
            ]
        )
        client.list_requirements_tree.return_value = ApiResponse(200, tree_body)

        def mock_get_req(doc_id):
            return ApiResponse(
                200, json.dumps({"content_markdown": f"text in {doc_id}"})
            )

        client.get_requirement.side_effect = mock_get_req

        results = search_requirements(client, "text in")
        assert len(results) == 2
        ids = [r["document_id"] for r in results]
        assert "doc-parent" in ids
        assert "doc-child" in ids


# ── search_work_orders ───────────────────────────────────────────────


class TestSearchWorkOrders:
    def _make_client(self):
        return MagicMock(spec=SoftwareFactoryClient)

    def _grouped_response(self, items):
        body = json.dumps(
            {
                "groups": [
                    {
                        "group_key": "phase-1",
                        "group_label": "Phase 1",
                        "items": items,
                        "total_count": len(items),
                        "has_more": False,
                        "offset": 0,
                    },
                ],
                "total_count": len(items),
                "group_by": "phase",
            }
        )
        return ApiResponse(200, body)

    def test_finds_matching_titles(self):
        client = self._make_client()
        items = [
            {"id": "wo-1", "title": "Add search feature"},
            {"id": "wo-2", "title": "Fix login bug"},
            {"id": "wo-3", "title": "Improve search performance"},
        ]
        client.list_work_orders_grouped.return_value = self._grouped_response(items)

        results = search_work_orders(client, "search")
        assert len(results) == 2
        ids = [r["id"] for r in results]
        assert "wo-1" in ids
        assert "wo-3" in ids

    def test_case_insensitive(self):
        client = self._make_client()
        items = [{"id": "wo-1", "title": "Build API Client"}]
        client.list_work_orders_grouped.return_value = self._grouped_response(items)

        results = search_work_orders(client, "api client")
        assert len(results) == 1

    def test_no_matches(self):
        client = self._make_client()
        items = [{"id": "wo-1", "title": "Something unrelated"}]
        client.list_work_orders_grouped.return_value = self._grouped_response(items)

        results = search_work_orders(client, "nonexistent")
        assert results == []


# ── search_artifacts ─────────────────────────────────────────────────


class TestSearchArtifacts:
    def _make_client(self):
        return MagicMock(spec=SoftwareFactoryClient)

    def test_downloads_and_searches_text_artifacts(self):
        client = self._make_client()
        artifacts = [
            {
                "id": "art-1",
                "name": "notes.txt",
                "supported_by_agent": True,
                "text_content": "x",
            },
        ]
        client.list_artifacts.return_value = ApiResponse(200, json.dumps(artifacts))
        client.download_artifact.return_value = ApiResponse(
            200, "line1\nfind this\nline3"
        )

        results = search_artifacts(client, "find this")
        assert len(results) == 1
        assert results[0]["artifact_id"] == "art-1"
        assert results[0]["name"] == "notes.txt"

    def test_downloads_artifacts_from_results_response_shape(self):
        """v0.35.3 list_artifacts returns {"results": [...]}, not items."""
        client = self._make_client()
        artifact = {
            "id": "art-1",
            "name": "notes.txt",
            "supported_by_agent": True,
            "text_content": "x",
        }
        client.list_artifacts.return_value = ApiResponse(
            200, json.dumps({"results": [artifact]})
        )
        client.download_artifact.return_value = ApiResponse(
            200, "line1\nfind this\nline3"
        )

        results = search_artifacts(client, "find this")

        assert len(results) == 1
        assert results[0]["artifact_id"] == "art-1"
        assert results[0]["name"] == "notes.txt"

    def test_skips_non_text_artifacts(self):
        client = self._make_client()
        artifacts = [
            {
                "id": "art-1",
                "name": "image.png",
                "supported_by_agent": False,
                "text_content": None,
            },
            {
                "id": "art-2",
                "name": "doc.md",
                "supported_by_agent": True,
                "text_content": "y",
            },
        ]
        client.list_artifacts.return_value = ApiResponse(200, json.dumps(artifacts))
        client.download_artifact.return_value = ApiResponse(200, "searchable content")

        results = search_artifacts(client, "searchable")
        assert len(results) == 1
        assert results[0]["artifact_id"] == "art-2"
        client.download_artifact.assert_called_once_with("art-2")

    def test_invalid_regex_returns_empty_list(self):
        client = self._make_client()
        artifacts = [
            {
                "id": "art-1",
                "name": "notes.txt",
                "supported_by_agent": True,
                "text_content": "x",
            },
        ]
        client.list_artifacts.return_value = ApiResponse(200, json.dumps(artifacts))
        client.download_artifact.return_value = ApiResponse(200, "some content")

        results = search_artifacts(client, "[invalid")
        assert results == []

    def test_handles_download_failure(self):
        client = self._make_client()
        artifacts = [
            {
                "id": "art-1",
                "name": "data.csv",
                "supported_by_agent": True,
                "text_content": "x",
            },
        ]
        client.list_artifacts.return_value = ApiResponse(200, json.dumps(artifacts))
        client.download_artifact.return_value = ApiResponse(500, "error")

        results = search_artifacts(client, "anything")
        assert results == []
