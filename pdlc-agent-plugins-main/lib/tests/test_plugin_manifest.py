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
read_prereqs_field = plugin_manifest.read_prereqs_field
sort_plugins_by_prereqs = plugin_manifest.sort_plugins_by_prereqs
list_owned_names = plugin_manifest.list_owned_names
list_components = plugin_manifest.list_components
check_staleness = plugin_manifest.check_staleness
find_orphans = plugin_manifest.find_orphans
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
# list_components (read-only, for dry-run uninstall catchall)
# ---------------------------------------------------------------------------


class TestListComponents:
    def test_lists_all_components(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "agent", "a1.md", "false")
        list_components(m, "p1")
        lines = [
            json.loads(line)
            for line in capsys.readouterr().out.strip().splitlines()
            if line.strip()
        ]
        assert len(lines) == 2
        assert {c["name"] for c in lines} == {"s1", "a1.md"}

    def test_does_not_modify_manifest(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        before = json.loads(open(m).read())
        list_components(m, "p1")
        after = json.loads(open(m).read())
        assert before == after

    def test_unknown_plugin_prints_nothing(self, tmp_path, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        list_components(m, "nope")
        assert capsys.readouterr().out == ""

    def test_missing_manifest_prints_nothing(self, tmp_path, capsys):
        list_components(str(tmp_path / "missing.json"), "p1")
        assert capsys.readouterr().out == ""

    def test_cli_dispatch(self, tmp_path, monkeypatch, capsys):
        m = str(tmp_path / "m.json")
        add_component(m, "p1", "/src/p1", "skill", "s1", "true")
        add_component(m, "p1", "/src/p1", "hook script", "check.py", "false")
        monkeypatch.setattr(
            sys,
            "argv",
            ["plugin_manifest.py", "list-components", m, "p1"],
        )
        main()
        lines = [
            json.loads(line)
            for line in capsys.readouterr().out.strip().splitlines()
            if line.strip()
        ]
        assert len(lines) == 2
        names = {c["name"] for c in lines}
        assert names == {"s1", "check.py"}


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


# ---------------------------------------------------------------------------
# read_prereqs_field — prereqs.json parsing for depends_on / recommends
# ---------------------------------------------------------------------------


class TestReadPrereqsField:
    def _write(self, tmp_path, payload):
        p = tmp_path / "prereqs.json"
        p.write_text(json.dumps(payload))
        return str(p)

    def test_reads_depends_on(self, tmp_path):
        p = self._write(tmp_path, {"depends_on": ["a", "b"], "dependencies": {}})
        assert read_prereqs_field(p, "depends_on") == ["a", "b"]

    def test_reads_recommends(self, tmp_path):
        p = self._write(tmp_path, {"recommends": ["c"], "dependencies": {}})
        assert read_prereqs_field(p, "recommends") == ["c"]

    def test_missing_file_returns_empty(self, tmp_path):
        assert read_prereqs_field(str(tmp_path / "nope.json"), "depends_on") == []

    def test_missing_field_returns_empty(self, tmp_path):
        p = self._write(tmp_path, {"depends_on": ["x"]})
        assert read_prereqs_field(p, "recommends") == []

    def test_non_list_value_returns_empty(self, tmp_path):
        p = self._write(tmp_path, {"recommends": "not-a-list"})
        assert read_prereqs_field(p, "recommends") == []

    def test_filters_non_string_entries(self, tmp_path):
        p = self._write(tmp_path, {"depends_on": ["a", 42, None, "", "b"]})
        assert read_prereqs_field(p, "depends_on") == ["a", "b"]

    def test_invalid_json_returns_empty(self, tmp_path):
        p = tmp_path / "prereqs.json"
        p.write_text("{not valid json")
        assert read_prereqs_field(str(p), "depends_on") == []

    def test_non_utf8_file_returns_empty(self, tmp_path):
        p = tmp_path / "prereqs.json"
        p.write_bytes(b"\xff\xfe\x00")
        assert read_prereqs_field(str(p), "depends_on") == []

    def test_unknown_field_raises(self, tmp_path):
        p = self._write(tmp_path, {"depends_on": []})
        with pytest.raises(ValueError, match="Unknown prereqs relationship"):
            read_prereqs_field(p, "nope")

    def test_unknown_top_level_prereqs_key_raises(self, tmp_path):
        p = self._write(tmp_path, {"depend_on": ["alpha"], "dependencies": {}})
        with pytest.raises(ValueError, match="Unknown prereqs top-level"):
            read_prereqs_field(p, "depends_on")

    def test_cli_prereqs_prints_one_per_line(self, tmp_path, monkeypatch, capsys):
        p = self._write(tmp_path, {"recommends": ["alpha", "beta"]})
        monkeypatch.setattr(
            sys,
            "argv",
            ["plugin_manifest.py", "prereqs", p, "recommends"],
        )
        main()
        out = capsys.readouterr().out.strip().splitlines()
        assert out == ["alpha", "beta"]

    def test_cli_prereqs_empty_for_missing_field(self, tmp_path, monkeypatch, capsys):
        p = self._write(tmp_path, {"depends_on": ["x"]})
        monkeypatch.setattr(
            sys,
            "argv",
            ["plugin_manifest.py", "prereqs", p, "recommends"],
        )
        main()
        assert capsys.readouterr().out == ""


# ---------------------------------------------------------------------------
# sort_plugins_by_prereqs — dependency/recommendation install ordering
# ---------------------------------------------------------------------------


class TestSortPluginsByPrereqs:
    def _plugin(self, plugins_dir, name, payload=None):
        plugin_dir = plugins_dir / name
        plugin_dir.mkdir()
        if payload is not None:
            (plugin_dir / "prereqs.json").write_text(json.dumps(payload))

    def test_orders_hard_dependencies_first(self, tmp_path):
        self._plugin(tmp_path, "alpha", {"depends_on": ["beta"]})
        self._plugin(tmp_path, "beta", {})

        assert sort_plugins_by_prereqs(str(tmp_path), ["alpha", "beta"]) == [
            "beta",
            "alpha",
        ]

    def test_orders_soft_recommendations_when_acyclic(self, tmp_path):
        self._plugin(tmp_path, "alpha", {"recommends": ["beta"]})
        self._plugin(tmp_path, "beta", {})

        assert sort_plugins_by_prereqs(str(tmp_path), ["alpha", "beta"]) == [
            "beta",
            "alpha",
        ]

    def test_breaks_soft_edge_that_would_violate_hard_order(self, tmp_path):
        self._plugin(tmp_path, "alpha", {"recommends": ["beta"]})
        self._plugin(tmp_path, "beta", {"depends_on": ["alpha"]})

        assert sort_plugins_by_prereqs(str(tmp_path), ["alpha", "beta"]) == [
            "alpha",
            "beta",
        ]

    def test_hard_cycle_raises(self, tmp_path):
        self._plugin(tmp_path, "alpha", {"depends_on": ["beta"]})
        self._plugin(tmp_path, "beta", {"depends_on": ["alpha"]})

        with pytest.raises(ValueError, match="circular dependency"):
            sort_plugins_by_prereqs(str(tmp_path), ["alpha", "beta"])


# ---------------------------------------------------------------------------
# Repo-level invariant: declared dependencies are real plugins
# ---------------------------------------------------------------------------


class TestRepoPrereqsIntegrity:
    """Guards against typos in depends_on / recommends across the repo."""

    @pytest.fixture
    def plugins_dir(self):
        return os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "plugins")
        )

    def _all_plugin_names(self, plugins_dir):
        return {
            name
            for name in os.listdir(plugins_dir)
            if os.path.isdir(os.path.join(plugins_dir, name))
            and not name.startswith(".")
            and name != "3rd-party"
        }

    def test_every_declared_plugin_exists(self, plugins_dir):
        known = self._all_plugin_names(plugins_dir)
        for name in known:
            prereqs = os.path.join(plugins_dir, name, "prereqs.json")
            if not os.path.exists(prereqs):
                continue
            for field in ("depends_on", "recommends"):
                for dep in read_prereqs_field(prereqs, field):
                    assert dep in known, (
                        f"Plugin {name!r} declares {field} -> {dep!r} "
                        f"but no such plugin exists in {plugins_dir}"
                    )


# ---------------------------------------------------------------------------
# find_orphans
# ---------------------------------------------------------------------------


class TestFindOrphans:
    def _write_manifest(self, path, plugins_data):
        data = {"version": 1, "plugins": plugins_data}
        path.write_text(json.dumps(data))

    def test_reports_missing_skill(self, tmp_path, capsys):
        manifest = tmp_path / ".plugin-manifest.json"
        self._write_manifest(
            manifest,
            {
                "test-plugin": {
                    "source_dir": "/src",
                    "components": [
                        {"type": "skill", "name": "my-skill", "is_dir": True}
                    ],
                }
            },
        )
        find_orphans(str(manifest), str(tmp_path))
        output = capsys.readouterr().out
        assert "test-plugin\tskill\tmy-skill" in output

    def test_no_orphans_when_files_exist(self, tmp_path, capsys):
        manifest = tmp_path / ".plugin-manifest.json"
        (tmp_path / "skills" / "my-skill").mkdir(parents=True)
        self._write_manifest(
            manifest,
            {
                "test-plugin": {
                    "source_dir": "/src",
                    "components": [
                        {"type": "skill", "name": "my-skill", "is_dir": True}
                    ],
                }
            },
        )
        find_orphans(str(manifest), str(tmp_path))
        output = capsys.readouterr().out
        assert output == ""

    def test_reports_multiple_orphans(self, tmp_path, capsys):
        manifest = tmp_path / ".plugin-manifest.json"
        (tmp_path / "skills" / "alive").mkdir(parents=True)
        self._write_manifest(
            manifest,
            {
                "p1": {
                    "source_dir": "/src",
                    "components": [
                        {"type": "skill", "name": "alive", "is_dir": True},
                        {"type": "skill", "name": "gone", "is_dir": True},
                    ],
                },
                "p2": {
                    "source_dir": "/src",
                    "components": [
                        {"type": "command", "name": "missing-cmd.md", "is_dir": False}
                    ],
                },
            },
        )
        find_orphans(str(manifest), str(tmp_path))
        output = capsys.readouterr().out
        assert "p1\tskill\tgone" in output
        assert "p2\tcommand\tmissing-cmd.md" in output
        assert "alive" not in output

    def test_handles_hook_script_orphans(self, tmp_path, capsys):
        manifest = tmp_path / ".plugin-manifest.json"
        self._write_manifest(
            manifest,
            {
                "p1": {
                    "source_dir": "/src",
                    "components": [
                        {"type": "hook script", "name": "check.py", "is_dir": False}
                    ],
                }
            },
        )
        find_orphans(str(manifest), str(tmp_path))
        output = capsys.readouterr().out
        assert "p1\thook script\tcheck.py" in output

    def test_empty_manifest(self, tmp_path, capsys):
        manifest = tmp_path / ".plugin-manifest.json"
        self._write_manifest(manifest, {})
        find_orphans(str(manifest), str(tmp_path))
        output = capsys.readouterr().out
        assert output == ""


# ---------------------------------------------------------------------------
# check_staleness
# ---------------------------------------------------------------------------


class TestCheckStaleness:
    def _write_manifest(self, path, plugins_data):
        data = {"version": 1, "plugins": plugins_data}
        path.write_text(json.dumps(data))

    def test_reports_stale_skill_directory(self, tmp_path):
        source = tmp_path / "repo" / "plugins" / "alpha"
        installed = tmp_path / "cursor"
        (source / "skills" / "alpha-skill").mkdir(parents=True)
        (source / "skills" / "alpha-skill" / "SKILL.md").write_text("new\n")
        (installed / "skills" / "alpha-skill").mkdir(parents=True)
        (installed / "skills" / "alpha-skill" / "SKILL.md").write_text("old\n")
        manifest = installed / ".plugin-manifest.json"
        self._write_manifest(
            manifest,
            {
                "alpha": {
                    "source_dir": str(source),
                    "components": [
                        {"type": "skill", "name": "alpha-skill", "is_dir": True}
                    ],
                }
            },
        )

        issues = check_staleness(str(manifest), "alpha", str(installed))

        assert issues[0]["status"] == "stale"
        assert issues[0]["type"] == "skill"
        assert issues[0]["name"] == "alpha-skill"

    def test_reports_missing_source_before_missing_installed(self, tmp_path):
        installed = tmp_path / "cursor"
        installed.mkdir()
        manifest = installed / ".plugin-manifest.json"
        self._write_manifest(
            manifest,
            {
                "alpha": {
                    "source_dir": str(tmp_path / "repo" / "plugins" / "alpha"),
                    "components": [
                        {"type": "skill", "name": "alpha-skill", "is_dir": True}
                    ],
                }
            },
        )

        issues = check_staleness(str(manifest), "alpha", str(installed))

        assert issues[0]["status"] == "missing_source"
