"""Tests for lib/plugin_manifest.py — manifest CRUD for file-copy installs."""

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import plugin_manifest  # noqa: E402

add_component = plugin_manifest.add_component
add_components = plugin_manifest.add_components
remove_plugin = plugin_manifest.remove_plugin
remove_entry = plugin_manifest.remove_entry
is_installed = plugin_manifest.is_installed
list_plugins = plugin_manifest.list_plugins
check_component_owner = plugin_manifest.check_component_owner
check_plugin_source = plugin_manifest.check_plugin_source
list_owned_names = plugin_manifest.list_owned_names
main = plugin_manifest.main


# ---------------------------------------------------------------------------
# add_component
# ---------------------------------------------------------------------------


class TestAddComponent:
    def test_add_to_empty_manifest(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(
            m, "my-plugin", "/src/plugins/my-plugin", "skill", "my-skill", "true"
        )
        data = json.loads(open(m).read())
        assert "my-plugin" in data["plugins"]
        comp = data["plugins"]["my-plugin"]["components"][0]
        assert comp["type"] == "skill"
        assert comp["name"] == "my-skill"
        assert comp["is_dir"] is True

    def test_add_multiple_components(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "agent", "a1.md", "false")
        data = json.loads(open(m).read())
        assert len(data["plugins"]["p1"]["components"]) == 2

    def test_add_same_component_twice_is_idempotent(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        data = json.loads(open(m).read())
        assert len(data["plugins"]["p1"]["components"]) == 1

    def test_add_to_different_plugins(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p2", "/src/p2", "skill", "s2", "true")
        data = json.loads(open(m).read())
        assert "p1" in data["plugins"]
        assert "p2" in data["plugins"]

    def test_updates_source_dir_on_readd(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/old/path", "skill", "s1", "true")
        add_component(m, "p1", "/new/path", "skill", "s2", "true")
        data = json.loads(open(m).read())
        assert data["plugins"]["p1"]["source_dir"] == "/new/path"


# ---------------------------------------------------------------------------
# add_components (batch)
# ---------------------------------------------------------------------------


class TestAddComponents:
    def test_batch_matches_individual_adds(self, tmp_path):
        """Batch add produces the same manifest state as individual adds."""
        m_individual = str(tmp_path / "individual.json")
        add_component(m_individual, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m_individual, "p1", "/src/p1", "agent", "a1.md", "false")
        add_component(m_individual, "p1", "/src/p1", "command", "c1", "true")

        m_batch = str(tmp_path / "batch.json")
        add_components(
            m_batch,
            "p1",
            "/src/p1",
            [
                ("skill", "s1", "true"),
                ("agent", "a1.md", "false"),
                ("command", "c1", "true"),
            ],
        )

        individual_data = json.loads(open(m_individual).read())
        batch_data = json.loads(open(m_batch).read())
        assert batch_data == individual_data

    def test_single_write_cycle(self, tmp_path, monkeypatch):
        """Batch add calls save_json exactly once regardless of component count."""
        m = str(tmp_path / "m.json")
        save_calls = []
        original_save = plugin_manifest.save_json

        def tracking_save(path, data):
            save_calls.append(1)
            return original_save(path, data)

        monkeypatch.setattr(plugin_manifest, "save_json", tracking_save)
        add_components(
            m,
            "p1",
            "/src/p1",
            [
                ("skill", "s1", "true"),
                ("agent", "a1.md", "false"),
                ("command", "c1", "true"),
            ],
        )
        assert len(save_calls) == 1

    def test_batch_deduplicates(self, tmp_path):
        """Components with the same (type, name) are deduplicated in batch."""
        m = str(tmp_path / "m.json")
        add_components(
            m,
            "p1",
            "/src/p1",
            [
                ("skill", "s1", "true"),
                ("skill", "s1", "false"),
            ],
        )
        data = json.loads(open(m).read())
        comps = data["plugins"]["p1"]["components"]
        assert len(comps) == 1
        assert comps[0]["is_dir"] is False

    def test_batch_empty_list_still_creates_plugin(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_components(m, "p1", "/src/p1", [])
        data = json.loads(open(m).read())
        assert "p1" in data["plugins"]
        assert data["plugins"]["p1"]["components"] == []

    def test_batch_updates_source_dir(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/old/path", "skill", "s1", "true")
        add_components(
            m,
            "p1",
            "/new/path",
            [
                ("agent", "a1.md", "false"),
            ],
        )
        data = json.loads(open(m).read())
        assert data["plugins"]["p1"]["source_dir"] == "/new/path"
        assert len(data["plugins"]["p1"]["components"]) == 2


# ---------------------------------------------------------------------------
# remove_plugin
# ---------------------------------------------------------------------------


class TestRemovePlugin:
    def test_remove_existing_plugin(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "agent", "a1.md", "false")
        add_component(m, "p2", "/src/p2", "skill", "s2", "true")

        remove_plugin(m, "p1")

        data = json.loads(open(m).read())
        assert "p1" not in data["plugins"]
        assert "p2" in data["plugins"]

        out = capsys.readouterr().out
        lines = [line for line in out.strip().splitlines() if line.strip()]
        assert len(lines) == 2

    def test_remove_last_plugin_deletes_file(self, tmp_path):
        m_path = tmp_path / "m.json"
        m = str(m_path)
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        remove_plugin(m, "p1")
        assert not m_path.exists()

    def test_remove_nonexistent_plugin_is_noop(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        remove_plugin(m, "not-there")
        data = json.loads(open(m).read())
        assert "p1" in data["plugins"]
        assert capsys.readouterr().out.strip() == ""

    def test_remove_from_missing_manifest_is_noop(self, tmp_path, capsys):
        m = str(tmp_path / "nope.json")
        remove_plugin(m, "p1")
        assert capsys.readouterr().out.strip() == ""


# ---------------------------------------------------------------------------
# is_installed
# ---------------------------------------------------------------------------


class TestIsInstalled:
    def test_returns_true_when_installed(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        assert is_installed(m, "p1") is True

    def test_returns_false_when_not_installed(self, tmp_path):
        m = str(tmp_path / "m.json")
        assert is_installed(m, "p1") is False


# ---------------------------------------------------------------------------
# list_plugins
# ---------------------------------------------------------------------------


class TestListPlugins:
    def test_list_empty(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        list_plugins(m)
        assert json.loads(capsys.readouterr().out) == {}

    def test_list_populated(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p2", "/src/p2", "agent", "a1.md", "false")
        list_plugins(m)
        data = json.loads(capsys.readouterr().out)
        assert "p1" in data
        assert "p2" in data


# ---------------------------------------------------------------------------
# check_component_owner
# ---------------------------------------------------------------------------


class TestCheckComponentOwner:
    def test_finds_owner(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "my-skill", "true")
        assert check_component_owner(m, "skill", "my-skill") == "p1"

    def test_returns_none_when_not_found(self, tmp_path):
        m = str(tmp_path / "m.json")
        assert check_component_owner(m, "skill", "nope") is None

    def test_distinguishes_types(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "name", "true")
        add_component(m, "p2", "/src/p2", "agent", "name", "false")
        assert check_component_owner(m, "agent", "name") == "p2"


# ---------------------------------------------------------------------------
# list_owned_names
# ---------------------------------------------------------------------------


class TestListOwnedNames:
    def test_lists_names_for_plugin_and_type(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "skill", "s2", "true")
        add_component(m, "p1", "/src/p1", "agent", "a1.md", "false")
        add_component(m, "p2", "/src/p2", "skill", "s3", "true")

        list_owned_names(m, "p1", "skill")
        out = capsys.readouterr().out
        names = sorted(line for line in out.splitlines() if line)
        assert names == ["s1", "s2"]

    def test_filters_by_type(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "agent", "a1.md", "false")
        list_owned_names(m, "p1", "agent")
        out = capsys.readouterr().out
        assert out.strip().splitlines() == ["a1.md"]

    def test_unknown_plugin_prints_nothing(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        list_owned_names(m, "nope", "skill")
        assert capsys.readouterr().out == ""

    def test_missing_manifest_prints_nothing(self, tmp_path, capsys):
        list_owned_names(str(tmp_path / "missing.json"), "p1", "skill")
        assert capsys.readouterr().out == ""

    def test_cli_dispatch(self, tmp_path, monkeypatch, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "skill", "s2", "true")
        monkeypatch.setattr(
            sys,
            "argv",
            ["plugin_manifest.py", "owned-names", m, "p1", "skill"],
        )
        main()
        names = sorted(line for line in capsys.readouterr().out.splitlines() if line)
        assert names == ["s1", "s2"]


# ---------------------------------------------------------------------------
# check_plugin_source
# ---------------------------------------------------------------------------


class TestRemoveEntry:
    def test_removes_single_component(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "skill", "s2", "true")
        remove_entry(m, "p1", "skill", "s1")
        owner = check_component_owner(m, "skill", "s1")
        assert owner is None
        owner2 = check_component_owner(m, "skill", "s2")
        assert owner2 == "p1"

    def test_removes_last_component_removes_plugin(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        remove_entry(m, "p1", "skill", "s1")
        assert is_installed(m, "p1") is False

    def test_removes_last_plugin_deletes_file(self, tmp_path):
        m = tmp_path / "m.json"
        add_component(str(m), "p1", "/src/p1", "skill", "s1", "true")
        remove_entry(str(m), "p1", "skill", "s1")
        assert not m.exists()

    def test_noop_for_missing_plugin(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        remove_entry(m, "nope", "skill", "s1")
        assert is_installed(m, "p1") is True

    def test_noop_for_missing_component(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        remove_entry(m, "p1", "skill", "nope")
        assert check_component_owner(m, "skill", "s1") == "p1"


class TestCheckPluginSource:
    def test_matches_prefix(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/repo/plugins/p1", "skill", "s1", "true")
        assert check_plugin_source(m, "p1", "/repo/plugins/") is True

    def test_rejects_wrong_prefix(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/other/path/p1", "skill", "s1", "true")
        assert check_plugin_source(m, "p1", "/repo/plugins/") is False

    def test_returns_false_for_missing_plugin(self, tmp_path):
        m = str(tmp_path / "m.json")
        assert check_plugin_source(m, "nope", "/repo/plugins/") is False

    def test_rejects_partial_prefix_match(self, tmp_path):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/home/user/plugins-custom/foo", "skill", "s1", "true")
        assert check_plugin_source(m, "p1", "/home/user/plugins") is False


# ---------------------------------------------------------------------------
# main (CLI dispatch)
# ---------------------------------------------------------------------------


class TestMain:
    def test_add_and_list_via_cli(self, tmp_path, monkeypatch, capsys):
        m = str(tmp_path / "m.json")
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "plugin_manifest.py",
                "add",
                m,
                "test-plugin",
                "/src/test",
                "skill",
                "s1",
                "true",
            ],
        )
        main()

        monkeypatch.setattr(
            sys,
            "argv",
            ["plugin_manifest.py", "list", m],
        )
        main()
        data = json.loads(capsys.readouterr().out)
        assert "test-plugin" in data

    def test_unknown_command_exits_1(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["plugin_manifest.py", "bad-cmd"])
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 1

    def test_missing_args_exits_1(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["plugin_manifest.py", "add", "/path"])
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 1
