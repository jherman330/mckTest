"""Tests for sync_helpers — hashing, normalization, fuzzy matching, caching, feature maps."""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest

from sync_helpers import (
    build_feature_maps,
    content_hash,
    fuzzy_match,
    load_hash_cache,
    load_mapping,
    normalize_content,
    save_hash_cache,
    save_mapping,
)


# ── normalize_content ──


class TestNormalizeContent:
    def test_empty_string(self):
        assert normalize_content("") == ""

    def test_strips_trailing_whitespace_per_line(self):
        result = normalize_content("hello   \nworld  ")
        assert result == "hello\nworld"

    def test_normalizes_crlf_to_lf(self):
        result = normalize_content("line1\r\nline2\r\n")
        assert "\r" not in result
        assert result == "line1\nline2"

    def test_collapses_excessive_blank_lines(self):
        result = normalize_content("a\n\n\n\n\nb")
        assert result == "a\n\nb"

    def test_strips_leading_and_trailing(self):
        result = normalize_content("\n\n  hello  \n\n")
        assert result == "hello"


# ── content_hash ──


class TestContentHash:
    def test_deterministic_for_same_content(self):
        h1 = content_hash("hello world")
        h2 = content_hash("hello world")
        assert h1 == h2

    def test_different_for_different_content(self):
        h1 = content_hash("hello")
        h2 = content_hash("world")
        assert h1 != h2

    def test_normalizes_before_hashing(self):
        h1 = content_hash("hello  \n\n\n\nworld")
        h2 = content_hash("hello\n\nworld")
        assert h1 == h2

    def test_returns_16_char_hex(self):
        h = content_hash("test")
        assert len(h) == 16
        assert all(c in "0123456789abcdef" for c in h)

    def test_empty_string(self):
        h = content_hash("")
        assert len(h) == 16


# ── fuzzy_match ──


class TestFuzzyMatch:
    def test_exact_match(self):
        candidates = {"plugin installer": {"doc_id": "d1"}}
        result = fuzzy_match("plugin-installer", candidates)
        assert result == "plugin installer"

    def test_close_match(self):
        candidates = {"sync pipeline": {"id": "1"}}
        result = fuzzy_match("sync-pipeline", candidates)
        assert result == "sync pipeline"

    def test_no_match_below_threshold(self):
        candidates = {"completely different": {"id": "1"}}
        result = fuzzy_match("xyz-abc", candidates)
        assert result is None

    def test_partial_word_overlap_does_not_false_positive(self):
        candidates = {"configuration dashboard": {"id": "1"}}
        result = fuzzy_match("tax-configuration", candidates)
        assert result is None

    def test_best_match_selected(self):
        candidates = {
            "plugin installer": {"id": "1"},
            "plugin manager": {"id": "2"},
        }
        result = fuzzy_match("plugin-installer", candidates)
        assert result == "plugin installer"

    def test_prefix_match_boosted(self):
        candidates = {
            "sync helpers overview": {"id": "1"},
            "sync helpers": {"id": "2"},
        }
        result = fuzzy_match("sync-helpers", candidates)
        assert result is not None

    def test_empty_slug(self):
        candidates = {"something": {"id": "1"}}
        result = fuzzy_match("", candidates)
        assert result is None or isinstance(result, str)

    def test_empty_candidates(self):
        result = fuzzy_match("anything", {})
        assert result is None

    def test_alias_cicd_matches_ci_cd(self):
        candidates = {"ci cd": {"id": "1"}}
        result = fuzzy_match("cicd", candidates)
        assert result == "ci cd"

    def test_alias_ci_cd_matches_cicd(self):
        candidates = {"cicd pipeline": {"id": "1"}}
        result = fuzzy_match("ci-cd-pipeline", candidates)
        assert result is not None

    def test_local_path_tiebreak_prefers_child(self):
        """With local_path, prefer candidate matching path hierarchy."""
        candidates = {
            "loan application": {"id": "parent"},
            "application form": {"id": "child"},
        }
        result = fuzzy_match(
            "application-form",
            candidates,
            local_path="docs/blueprints/loan-application/application-form.md",
        )
        assert result == "application form"

    def test_alias_multi_acronym_slug(self):
        """Slug with two acronyms (cicd-api) matches title with both expanded."""
        candidates = {"ci cd api pipeline": {"id": "1"}}
        result = fuzzy_match("cicd-api-pipeline", candidates)
        assert result == "ci cd api pipeline"

    def test_alias_does_not_split_inside_words(self):
        """``api`` inside ``rapid`` must NOT be expanded — word boundary only.

        Regression guard: substring-replace would rewrite ``rapid`` into
        ``r a p i d``, occasionally letting that garbled variant
        false-positive against an unrelated candidate. The word-boundary
        regex closes that hole.
        """
        from sync_helpers import _expand_slug

        variants = _expand_slug("rapid prototyping")
        # The only variant should be the input itself
        assert variants == ["rapid prototyping"]

    def test_alias_expands_at_word_boundary(self):
        """The legitimate case: ``api`` as a standalone token IS expanded."""
        from sync_helpers import _expand_slug

        variants = _expand_slug("api gateway")
        assert "api gateway" in variants
        assert "a p i gateway" in variants

    def test_alias_does_not_split_capi_into_garbage(self):
        """``capi`` (a substring containing ``api``) is left intact."""
        from sync_helpers import _expand_slug

        variants = _expand_slug("capi sdk")
        # No expansion: ``api`` is not at a word boundary inside ``capi``
        assert variants == ["capi sdk"]


# ── save_hash_cache / load_hash_cache ──


class TestHashCacheRoundTrip:
    def test_round_trip(self, tmp_path):
        cache_file = tmp_path / ".sync-hashes.json"
        hashes = {
            "docs/req.md": {
                "local_hash": "abc123",
                "remote_hash": "abc123",
                "status": "in_sync",
            }
        }

        save_hash_cache(hashes, work_dir=tmp_path, hash_cache_file=cache_file)
        loaded = load_hash_cache(hash_cache_file=cache_file)

        assert loaded == hashes

    def test_load_missing_file_returns_empty(self, tmp_path):
        loaded = load_hash_cache(hash_cache_file=tmp_path / "nonexistent.json")
        assert loaded == {}

    def test_load_corrupted_file_returns_empty(self, tmp_path):
        bad_file = tmp_path / "bad.json"
        bad_file.write_text("not json{{{")

        loaded = load_hash_cache(hash_cache_file=bad_file)
        assert loaded == {}

    def test_saved_file_has_version_and_timestamp(self, tmp_path):
        cache_file = tmp_path / "cache.json"
        save_hash_cache({}, work_dir=tmp_path, hash_cache_file=cache_file)

        data = json.loads(cache_file.read_text())
        assert data["version"] == 1
        assert "updated_at" in data

    def test_creates_work_dir_if_missing(self, tmp_path):
        work_dir = tmp_path / "nested" / "dir"
        cache_file = work_dir / "cache.json"

        save_hash_cache({"a": "b"}, work_dir=work_dir, hash_cache_file=cache_file)

        assert cache_file.exists()

    def test_no_orphaned_tmp_on_write_failure(self, tmp_path):
        cache_file = tmp_path / "cache.json"
        tmp_file = cache_file.with_suffix(".tmp")
        with patch.object(
            type(tmp_file), "write_text", side_effect=OSError("disk full")
        ):
            with pytest.raises(OSError, match="disk full"):
                save_hash_cache(
                    {"a": "b"}, work_dir=tmp_path, hash_cache_file=cache_file
                )
        assert not tmp_file.exists()
        assert not cache_file.exists()


# ── save_mapping / load_mapping ──


class TestMappingPersistence:
    def test_round_trip(self, tmp_path):
        path = tmp_path / "mappings.json"
        mappings = {
            "docs/req.md": {"type": "requirement", "doc_id": "d1"},
        }

        save_mapping(path, mappings, "proj-1")
        loaded = load_mapping(path)

        assert loaded == mappings

    def test_load_missing_returns_empty(self, tmp_path):
        loaded = load_mapping(tmp_path / "nope.json")
        assert loaded == {}

    def test_load_corrupted_returns_empty(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text("{{invalid")

        loaded = load_mapping(bad)
        assert loaded == {}

    def test_save_creates_parent_dirs(self, tmp_path):
        path = tmp_path / "a" / "b" / "map.json"
        save_mapping(path, {"k": "v"}, "proj-1")

        assert path.exists()
        data = json.loads(path.read_text())
        assert data["project_id"] == "proj-1"
        assert data["version"] == 1


# ── build_feature_maps ──


class TestBuildFeatureMaps:
    def test_overview_map_keyed_by_lowercase_title(self):
        tree = {
            "overview_documents": [
                {
                    "id": "node-1",
                    "title": "Product Overview",
                    "requirements_document_id": "doc-1",
                }
            ],
            "feature_requirements": [],
        }
        bp = {
            "feature_blueprints": [],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
        }

        overview_map, _, _, _ = build_feature_maps(tree, bp)

        assert "product overview" in overview_map
        assert overview_map["product overview"]["doc_id"] == "doc-1"

    def test_feature_req_map(self):
        tree = {
            "overview_documents": [],
            "feature_requirements": [
                {
                    "id": "feat-1",
                    "title": "Auth Flow",
                    "requirements_document_id": "doc-auth",
                }
            ],
        }
        bp = {
            "feature_blueprints": [],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
        }

        _, feat_map, _, _ = build_feature_maps(tree, bp)

        assert "auth flow" in feat_map
        assert feat_map["auth flow"]["feature_id"] == "feat-1"

    def test_feature_blueprints_indexed(self):
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "feature_blueprints": [
                {
                    "id": "node-1",
                    "title": "Auth System",
                    "blueprint_document_id": "bp-doc-1",
                    "feature_id": "feat-1",
                    "children": [],
                },
                {
                    "id": "node-2",
                    "title": "User Management",
                    "blueprint_document_id": "bp-doc-2",
                    "feature_id": "feat-2",
                    "children": [],
                },
            ],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
        }

        _, _, bp_map, feat_to_bp = build_feature_maps(tree, bp)

        assert "auth system" in bp_map
        assert bp_map["auth system"]["blueprint_document_id"] == "bp-doc-1"
        assert "user management" in bp_map
        assert bp_map["user management"]["blueprint_document_id"] == "bp-doc-2"
        assert feat_to_bp["feat-1"] == "bp-doc-1"
        assert feat_to_bp["feat-2"] == "bp-doc-2"

    def test_foundation_blueprints_indexed(self):
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "feature_blueprints": [],
            "foundation_blueprints": [
                {
                    "id": "node-f1",
                    "title": "Infrastructure",
                    "blueprint_document_id": "bp-infra",
                    "children": [],
                },
                {
                    "id": "node-f2",
                    "title": "CI/CD",
                    "blueprint_document_id": "bp-cicd",
                    "children": [],
                },
            ],
            "system_diagram_blueprints": [],
        }

        _, _, bp_map, _ = build_feature_maps(tree, bp)

        assert "infrastructure" in bp_map
        assert bp_map["infrastructure"]["blueprint_document_id"] == "bp-infra"
        assert "ci/cd" in bp_map
        assert bp_map["ci/cd"]["blueprint_document_id"] == "bp-cicd"

    def test_nested_children_recursed(self):
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "feature_blueprints": [
                {
                    "id": "node-1",
                    "title": "Loan Application",
                    "blueprint_document_id": "bp-loan",
                    "feature_id": "feat-loan",
                    "children": [
                        {
                            "id": "node-1a",
                            "title": "Application Form",
                            "blueprint_document_id": "bp-form",
                            "feature_id": "feat-form",
                            "children": [
                                {
                                    "id": "node-1a1",
                                    "title": "Validation Rules",
                                    "blueprint_document_id": "bp-valid",
                                    "feature_id": "feat-valid",
                                    "children": [],
                                }
                            ],
                        }
                    ],
                }
            ],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
        }

        _, _, bp_map, _ = build_feature_maps(tree, bp)

        assert "loan application" in bp_map
        assert "application form" in bp_map
        assert "validation rules" in bp_map
        assert bp_map["validation rules"]["blueprint_document_id"] == "bp-valid"

    def test_system_diagram_blueprints_indexed(self):
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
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

        _, _, bp_map, _ = build_feature_maps(tree, bp)

        assert "architecture diagram" in bp_map
        assert bp_map["architecture diagram"]["blueprint_document_id"] == "bp-arch"

    def test_blueprint_document_id_stored(self):
        """Entries use blueprint_document_id, not node id or blueprint_id."""
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "feature_blueprints": [
                {
                    "id": "nav-node-id",
                    "title": "Test BP",
                    "blueprint_document_id": "actual-doc-id",
                    "children": [],
                }
            ],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
        }

        _, _, bp_map, _ = build_feature_maps(tree, bp)

        assert bp_map["test bp"]["blueprint_document_id"] == "actual-doc-id"
        assert bp_map["test bp"]["node_id"] == "nav-node-id"

    def test_backward_compat_feature_id_to_bp(self):
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "feature_blueprints": [
                {
                    "id": "n1",
                    "title": "Feature A",
                    "blueprint_document_id": "bp-a",
                    "feature_id": "feat-a",
                    "children": [],
                }
            ],
            "foundation_blueprints": [
                {
                    "id": "n2",
                    "title": "Foundation B",
                    "blueprint_document_id": "bp-b",
                    "children": [],
                }
            ],
            "system_diagram_blueprints": [],
        }

        _, _, _, feat_to_bp = build_feature_maps(tree, bp)

        assert feat_to_bp["feat-a"] == "bp-a"
        assert "bp-b" not in feat_to_bp.values()

    def test_empty_v031_response(self):
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "feature_blueprints": [],
            "foundation_blueprints": [],
            "system_diagram_blueprints": [],
        }

        ov, fr, bp_map, feat_to_bp = build_feature_maps(tree, bp)

        assert ov == {}
        assert fr == {}
        assert bp_map == {}
        assert feat_to_bp == {}

    def test_legacy_features_tree_fallback(self):
        """If new keys are absent/empty but features_tree exists, use it."""
        tree = {"overview_documents": [], "feature_requirements": []}
        bp = {
            "features_tree": [
                {
                    "feature_id": "feat-1",
                    "blueprint_document_id": "bp-1",
                    "title": "Legacy Feature",
                    "id": "node-1",
                    "children": [],
                }
            ]
        }

        _, _, bp_map, feat_to_bp = build_feature_maps(tree, bp)

        assert "legacy feature" in bp_map
        assert bp_map["legacy feature"]["blueprint_document_id"] == "bp-1"
        assert feat_to_bp["feat-1"] == "bp-1"


class TestWalkBlueprintNodesDepthLimit:
    """Defensive recursion guard for pathological API responses."""

    def test_deep_nesting_does_not_raise(self, caplog):
        """50-deep nested tree should not blow the stack.

        Tree built outside-in: the outermost wrapper is "Node 49" and
        the innermost is "Leaf". With ``_MAX_BLUEPRINT_TREE_DEPTH=32``,
        the recursion is truncated at depth 32 — the boundary node is
        ``Node 49 - 32 = Node 17``.
        """
        from sync_helpers import _MAX_BLUEPRINT_TREE_DEPTH, _walk_blueprint_nodes

        node = {
            "id": "leaf",
            "title": "Leaf",
            "blueprint_document_id": "bp-leaf",
            "children": [],
        }
        for i in range(50):
            node = {
                "id": f"n-{i}",
                "title": f"Node {i}",
                "blueprint_document_id": f"bp-{i}",
                "children": [node],
            }

        accumulator: dict[str, dict] = {}
        with caplog.at_level("WARNING"):
            _walk_blueprint_nodes([node], accumulator)

        # Top-level nodes (within the depth limit) should be indexed
        assert "node 49" in accumulator
        # Deepest nodes should be skipped, with a warning emitted that
        # identifies the boundary node so a real cycle is debuggable.
        boundary_warnings = [
            r
            for r in caplog.records
            if f"depth exceeded {_MAX_BLUEPRINT_TREE_DEPTH}" in r.message
        ]
        assert boundary_warnings, "expected at least one depth-boundary warning"
        boundary_msg = boundary_warnings[0].getMessage()
        # The boundary node title and id must appear in the warning payload
        assert "Node 17" in boundary_msg
        assert "n-17" in boundary_msg

    def test_truncation_warning_per_sibling_branch(self, caplog):
        """Two sibling branches that both exceed depth log distinct warnings.

        Distinguishes a real cycle (many distinct node ids at the
        boundary) from a single deep chain (one warning).
        """
        from sync_helpers import _MAX_BLUEPRINT_TREE_DEPTH, _walk_blueprint_nodes

        def _chain(prefix: str, depth: int) -> dict:
            node = {
                "id": f"{prefix}-leaf",
                "title": f"{prefix} Leaf",
                "blueprint_document_id": f"bp-{prefix}-leaf",
                "children": [],
            }
            for i in range(depth):
                node = {
                    "id": f"{prefix}-n-{i}",
                    "title": f"{prefix} Node {i}",
                    "blueprint_document_id": f"bp-{prefix}-{i}",
                    "children": [node],
                }
            return node

        # Two siblings, each deep enough to trip the guard
        sibling_a = _chain("A", _MAX_BLUEPRINT_TREE_DEPTH + 5)
        sibling_b = _chain("B", _MAX_BLUEPRINT_TREE_DEPTH + 5)
        root = {
            "id": "root",
            "title": "Root",
            "blueprint_document_id": "bp-root",
            "children": [sibling_a, sibling_b],
        }

        accumulator: dict[str, dict] = {}
        with caplog.at_level("WARNING"):
            _walk_blueprint_nodes([root], accumulator)

        warnings = [
            r.getMessage()
            for r in caplog.records
            if f"depth exceeded {_MAX_BLUEPRINT_TREE_DEPTH}" in r.message
        ]
        # One warning per truncated branch — proves the per-node check
        # fires independently for each sibling rather than once per call
        assert len(warnings) == 2
        joined = "\n".join(warnings)
        assert "A-n-" in joined
        assert "B-n-" in joined

    def test_within_limit_walks_fully(self):
        """A 5-deep tree should be fully indexed with no warnings."""
        from sync_helpers import _walk_blueprint_nodes

        node = {
            "id": "leaf",
            "title": "Leaf",
            "blueprint_document_id": "bp-leaf",
            "children": [],
        }
        for i in range(5):
            node = {
                "id": f"n-{i}",
                "title": f"Node {i}",
                "blueprint_document_id": f"bp-{i}",
                "children": [node],
            }

        accumulator: dict[str, dict] = {}
        _walk_blueprint_nodes([node], accumulator)
        assert "leaf" in accumulator
        assert len(accumulator) == 6

    def test_boundary_node_is_indexed_before_truncation(self, caplog):
        """The node at depth == limit is still indexed; only its children are skipped.

        Dropping a real, valid blueprint silently because it sits at
        the limit causes data loss with no recovery short of bumping
        the constant. The contract is: bound recursion, not data.

        Tree shape (depth-indexed from the outside in):
          depth 0       : Boundary Outer
          depth 1..31   : Boundary i
          depth 32      : Boundary Edge      ← indexed; recursion stops here
          depth 33      : Lost Below Limit   ← NOT indexed
        """
        from sync_helpers import _MAX_BLUEPRINT_TREE_DEPTH, _walk_blueprint_nodes

        # Innermost child — sits one level beyond the boundary
        deepest = {
            "id": "lost-below",
            "title": "Lost Below Limit",
            "blueprint_document_id": "bp-lost",
            "children": [],
        }
        # Boundary node (will land at _depth == _MAX)
        node = {
            "id": "boundary-edge",
            "title": "Boundary Edge",
            "blueprint_document_id": "bp-boundary",
            "children": [deepest],
        }
        # Wrap _MAX times so the boundary node lands at _depth==_MAX
        for i in range(_MAX_BLUEPRINT_TREE_DEPTH):
            node = {
                "id": f"n-{i}",
                "title": f"Boundary {i}",
                "blueprint_document_id": f"bp-{i}",
                "children": [node],
            }

        accumulator: dict[str, dict] = {}
        with caplog.at_level("WARNING"):
            _walk_blueprint_nodes([node], accumulator)

        # Boundary node IS preserved in the map (the whole point of fix #3)
        assert "boundary edge" in accumulator
        assert accumulator["boundary edge"]["blueprint_document_id"] == "bp-boundary"
        # Its child IS NOT indexed — recursion was truncated past the boundary
        assert "lost below limit" not in accumulator
        # Warning text reflects the new contract
        joined = "\n".join(r.getMessage() for r in caplog.records)
        assert "truncating recursion into children" in joined
        assert "boundary-edge" in joined
