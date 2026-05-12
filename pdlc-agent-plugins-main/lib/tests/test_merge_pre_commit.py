"""Tests for lib/merge_pre_commit.py — pre-commit config merge utilities."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import merge_pre_commit  # noqa: E402

yaml = pytest.importorskip("yaml")

merge = merge_pre_commit.merge


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

BASELINE_SOURCE = {
    "repos": [
        {
            "repo": "https://github.com/pre-commit/pre-commit-hooks",
            "rev": "v6.0.0",
            "hooks": [
                {"id": "trailing-whitespace"},
                {"id": "end-of-file-fixer"},
                {"id": "check-yaml", "args": ["--allow-multiple-documents"]},
                {"id": "check-json"},
                {"id": "check-added-large-files", "args": ["--maxkb=200"]},
            ],
        },
        {
            "repo": "https://github.com/gitleaks/gitleaks",
            "rev": "v8.24.3",
            "hooks": [{"id": "gitleaks"}],
        },
    ]
}


# ---------------------------------------------------------------------------
# merge — greenfield (empty target)
# ---------------------------------------------------------------------------


class TestMergeGreenfield:
    def test_all_hooks_added_to_empty_target(self):
        target: dict = {"repos": []}
        merged, added, skipped = merge(BASELINE_SOURCE, target)
        assert added == 6
        assert skipped == 0
        assert len(merged["repos"]) == 2

    def test_target_without_repos_key(self):
        target: dict = {}
        merged, added, skipped = merge(BASELINE_SOURCE, target)
        assert added == 6
        assert "repos" in merged


# ---------------------------------------------------------------------------
# merge — full overlap (all hooks already present)
# ---------------------------------------------------------------------------


class TestMergeFullOverlap:
    def test_all_skipped_when_identical(self):
        import copy

        target = copy.deepcopy(BASELINE_SOURCE)
        merged, added, skipped = merge(BASELINE_SOURCE, target)
        assert added == 0
        assert skipped == 6

    def test_file_unchanged_on_full_overlap(self):
        import copy

        target = copy.deepcopy(BASELINE_SOURCE)
        original_repos = copy.deepcopy(target["repos"])
        merge(BASELINE_SOURCE, target)
        assert target["repos"] == original_repos


# ---------------------------------------------------------------------------
# merge — partial overlap
# ---------------------------------------------------------------------------


class TestMergePartialOverlap:
    def test_adds_missing_hooks_only(self):
        target = {
            "repos": [
                {
                    "repo": "https://github.com/pre-commit/pre-commit-hooks",
                    "rev": "v6.0.0",
                    "hooks": [
                        {"id": "trailing-whitespace"},
                        {"id": "check-yaml"},
                    ],
                },
            ]
        }
        merged, added, skipped = merge(BASELINE_SOURCE, target)
        assert skipped == 2
        assert added == 4

        pch_block = merged["repos"][0]
        pch_ids = {h["id"] for h in pch_block["hooks"]}
        assert "end-of-file-fixer" in pch_ids
        assert "check-json" in pch_ids
        assert "check-added-large-files" in pch_ids

        assert any(r["repo"].endswith("gitleaks") for r in merged["repos"])

    def test_missing_repo_appended_as_new_block(self):
        target = {
            "repos": [
                {
                    "repo": "https://github.com/pre-commit/pre-commit-hooks",
                    "rev": "v6.0.0",
                    "hooks": [
                        {"id": "trailing-whitespace"},
                        {"id": "end-of-file-fixer"},
                        {"id": "check-yaml", "args": ["--allow-multiple-documents"]},
                        {"id": "check-json"},
                        {"id": "check-added-large-files", "args": ["--maxkb=200"]},
                    ],
                },
            ]
        }
        merged, added, skipped = merge(BASELINE_SOURCE, target)
        assert added == 1
        assert skipped == 5
        gitleaks_block = next(r for r in merged["repos"] if "gitleaks" in r["repo"])
        assert gitleaks_block["rev"] == "v8.24.3"


# ---------------------------------------------------------------------------
# merge — rev conflict (same repo, different rev)
# ---------------------------------------------------------------------------


class TestMergeRevConflict:
    def test_preserves_target_rev(self):
        target = {
            "repos": [
                {
                    "repo": "https://github.com/pre-commit/pre-commit-hooks",
                    "rev": "v5.0.0",
                    "hooks": [{"id": "trailing-whitespace"}],
                },
            ]
        }
        merged, added, skipped = merge(BASELINE_SOURCE, target)
        pch_block = merged["repos"][0]
        assert pch_block["rev"] == "v5.0.0"
        assert added == 5
        assert skipped == 1


# ---------------------------------------------------------------------------
# merge — local repo entries
# ---------------------------------------------------------------------------


class TestMergeLocalRepo:
    def test_local_hooks_matched_by_id(self):
        source = {
            "repos": [
                {
                    "repo": "local",
                    "hooks": [
                        {
                            "id": "pyright",
                            "name": "pyright",
                            "entry": "pyright",
                            "language": "system",
                        },
                    ],
                },
            ]
        }
        target = {
            "repos": [
                {
                    "repo": "local",
                    "hooks": [
                        {
                            "id": "pyright",
                            "name": "pyright",
                            "entry": "pyright",
                            "language": "system",
                        },
                    ],
                },
            ]
        }
        merged, added, skipped = merge(source, target)
        assert added == 0
        assert skipped == 1

    def test_local_hooks_added_when_missing(self):
        source = {
            "repos": [
                {
                    "repo": "local",
                    "hooks": [
                        {
                            "id": "shellcheck",
                            "name": "shellcheck",
                            "entry": "shellcheck -x",
                            "language": "system",
                        },
                    ],
                },
            ]
        }
        target = {"repos": []}
        merged, added, skipped = merge(source, target)
        assert added == 1
        assert merged["repos"][0]["repo"] == "local"


# ---------------------------------------------------------------------------
# merge — does not mutate source
# ---------------------------------------------------------------------------


class TestMergeImmutability:
    def test_source_unchanged(self):
        import copy

        source = copy.deepcopy(BASELINE_SOURCE)
        target: dict = {}
        merge(source, target)
        assert source == BASELINE_SOURCE


# ---------------------------------------------------------------------------
# main — end-to-end through CLI
# ---------------------------------------------------------------------------


class TestMain:
    def test_merge_writes_merged_file(self, tmp_path, monkeypatch):
        source = tmp_path / "source.yaml"
        target = tmp_path / "target.yaml"
        source.write_text(yaml.dump(BASELINE_SOURCE))
        target.write_text(yaml.dump({"repos": []}))

        monkeypatch.setattr(
            sys, "argv", ["merge_pre_commit.py", str(source), str(target)]
        )
        merge_pre_commit.main()

        result = yaml.safe_load(target.read_text())
        assert len(result["repos"]) == 2

    def test_no_write_when_nothing_added(self, tmp_path, monkeypatch):
        import copy

        source = tmp_path / "source.yaml"
        target = tmp_path / "target.yaml"
        source.write_text(yaml.dump(BASELINE_SOURCE))
        target_data = copy.deepcopy(BASELINE_SOURCE)
        target_text = yaml.dump(target_data)
        target.write_text(target_text)
        mtime_before = target.stat().st_mtime

        monkeypatch.setattr(
            sys, "argv", ["merge_pre_commit.py", str(source), str(target)]
        )
        merge_pre_commit.main()

        assert target.stat().st_mtime == mtime_before

    def test_malformed_target_skips_gracefully(self, tmp_path, monkeypatch, capsys):
        source = tmp_path / "source.yaml"
        target = tmp_path / "target.yaml"
        source.write_text(yaml.dump(BASELINE_SOURCE))
        target.write_text("not: a: valid: yaml: list\n  broken")

        monkeypatch.setattr(
            sys, "argv", ["merge_pre_commit.py", str(source), str(target)]
        )
        with pytest.raises(SystemExit, match="0"):
            merge_pre_commit.main()

        stderr = capsys.readouterr().err
        assert "warning" in stderr.lower() or "failed" in stderr.lower()

    def test_target_is_list_not_mapping(self, tmp_path, monkeypatch, capsys):
        source = tmp_path / "source.yaml"
        target = tmp_path / "target.yaml"
        source.write_text(yaml.dump(BASELINE_SOURCE))
        target.write_text("- item1\n- item2\n")

        monkeypatch.setattr(
            sys, "argv", ["merge_pre_commit.py", str(source), str(target)]
        )
        with pytest.raises(SystemExit, match="0"):
            merge_pre_commit.main()

        stderr = capsys.readouterr().err
        assert "not a yaml mapping" in stderr.lower()

    def test_missing_source_exits_with_error(self, tmp_path, monkeypatch):
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "merge_pre_commit.py",
                str(tmp_path / "nope.yaml"),
                str(tmp_path / "t.yaml"),
            ],
        )
        with pytest.raises(SystemExit, match="1"):
            merge_pre_commit.main()

    def test_usage_error_on_wrong_argc(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["merge_pre_commit.py"])
        with pytest.raises(SystemExit, match="1"):
            merge_pre_commit.main()


# ---------------------------------------------------------------------------
# _build_hook_index
# ---------------------------------------------------------------------------


class TestBuildHookIndex:
    def test_indexes_all_hooks(self):
        index = merge_pre_commit._build_hook_index(BASELINE_SOURCE)
        assert (
            "https://github.com/pre-commit/pre-commit-hooks",
            "trailing-whitespace",
        ) in index
        assert ("https://github.com/gitleaks/gitleaks", "gitleaks") in index
        assert len(index) == 6

    def test_empty_config(self):
        index = merge_pre_commit._build_hook_index({})
        assert len(index) == 0

    def test_skips_entries_without_id(self):
        config = {
            "repos": [
                {
                    "repo": "https://example.com",
                    "rev": "v1",
                    "hooks": [{"name": "no-id"}],
                }
            ]
        }
        index = merge_pre_commit._build_hook_index(config)
        assert len(index) == 0
