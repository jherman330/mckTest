"""Tests for lib/update_check.py — daily update-check logic."""

import os
import subprocess
import sys
import time


sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import update_check  # noqa: E402


# ---------------------------------------------------------------------------
# should_check
# ---------------------------------------------------------------------------


class TestShouldCheck:
    def test_returns_false_when_disabled_by_env(self, monkeypatch):
        monkeypatch.setenv("PDLC_UPDATE_CHECK", "off")
        assert update_check.should_check() is False

    def test_returns_true_when_file_missing(self, tmp_path, monkeypatch):
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(tmp_path / "missing"))
        assert update_check.should_check() is True

    def test_returns_false_when_recently_checked(self, tmp_path, monkeypatch):
        ts_file = tmp_path / "ts"
        ts_file.write_text(str(int(time.time())))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        assert update_check.should_check() is False

    def test_returns_true_when_stale(self, tmp_path, monkeypatch):
        ts_file = tmp_path / "ts"
        ts_file.write_text("0")
        old_time = time.time() - 90000  # 25 hours ago
        os.utime(ts_file, (old_time, old_time))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        assert update_check.should_check() is True

    def test_returns_true_when_exactly_at_interval(self, tmp_path, monkeypatch):
        ts_file = tmp_path / "ts"
        ts_file.write_text("0")
        boundary_time = time.time() - update_check.CHECK_INTERVAL
        os.utime(ts_file, (boundary_time, boundary_time))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        assert update_check.should_check() is True

    def test_returns_false_just_before_interval(self, tmp_path, monkeypatch):
        ts_file = tmp_path / "ts"
        ts_file.write_text("0")
        recent_time = time.time() - (update_check.CHECK_INTERVAL - 60)
        os.utime(ts_file, (recent_time, recent_time))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        assert update_check.should_check() is False


# ---------------------------------------------------------------------------
# record_check
# ---------------------------------------------------------------------------


class TestRecordCheck:
    def test_creates_directory_and_file(self, tmp_path, monkeypatch):
        pdlc_dir = tmp_path / "pdlc"
        ts_file = pdlc_dir / "ts"
        monkeypatch.setattr(update_check, "PDLC_DIR", str(pdlc_dir))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        update_check.record_check()
        assert ts_file.exists()
        content = ts_file.read_text().strip()
        assert abs(int(content) - int(time.time())) < 5

    def test_overwrites_existing(self, tmp_path, monkeypatch):
        pdlc_dir = tmp_path / "pdlc"
        pdlc_dir.mkdir()
        ts_file = pdlc_dir / "ts"
        ts_file.write_text("old")
        monkeypatch.setattr(update_check, "PDLC_DIR", str(pdlc_dir))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        update_check.record_check()
        assert ts_file.read_text().strip() != "old"

    def test_directory_permissions(self, tmp_path, monkeypatch):
        pdlc_dir = tmp_path / "pdlc"
        ts_file = pdlc_dir / "ts"
        monkeypatch.setattr(update_check, "PDLC_DIR", str(pdlc_dir))
        monkeypatch.setattr(update_check, "TIMESTAMP_FILE", str(ts_file))
        update_check.record_check()
        mode = oct(pdlc_dir.stat().st_mode & 0o777)
        assert mode == "0o700"


# ---------------------------------------------------------------------------
# find_plugins_repo
# ---------------------------------------------------------------------------


class TestFindPluginsRepo:
    def _make_fake_repo(self, base):
        repo = base / "repo"
        repo.mkdir(parents=True)
        (repo / ".git").mkdir()
        (repo / "plugins-update-check.sh").touch()
        return repo

    def test_finds_via_breadcrumb(self, tmp_path, monkeypatch):
        fake_repo = self._make_fake_repo(tmp_path)
        breadcrumb = tmp_path / "breadcrumb"
        breadcrumb.write_text(str(fake_repo))
        monkeypatch.setattr(update_check, "REPO_BREADCRUMB", str(breadcrumb))
        result = update_check.find_plugins_repo()
        assert result == str(fake_repo)

    def test_returns_none_when_breadcrumb_missing(self, tmp_path, monkeypatch):
        monkeypatch.setattr(update_check, "REPO_BREADCRUMB", str(tmp_path / "nope"))
        assert update_check.find_plugins_repo() is None

    def test_returns_none_when_breadcrumb_points_to_invalid(
        self, tmp_path, monkeypatch
    ):
        breadcrumb = tmp_path / "breadcrumb"
        breadcrumb.write_text("/nonexistent/path")
        monkeypatch.setattr(update_check, "REPO_BREADCRUMB", str(breadcrumb))
        assert update_check.find_plugins_repo() is None

    def test_finds_via_script_path(self, tmp_path, monkeypatch):
        fake_repo = self._make_fake_repo(tmp_path)
        hooks_dir = fake_repo / "plugins" / "test" / "hooks" / "factory" / "hooks"
        hooks_dir.mkdir(parents=True)
        script = hooks_dir / "pdlc-update-check.py"
        script.write_text("# test")
        monkeypatch.setattr(update_check, "REPO_BREADCRUMB", str(tmp_path / "nope"))
        result = update_check.find_plugins_repo(script_path=str(script))
        assert result == str(fake_repo)

    def test_script_path_takes_precedence_over_breadcrumb(self, tmp_path, monkeypatch):
        repo_a = self._make_fake_repo(tmp_path / "a")
        repo_b = self._make_fake_repo(tmp_path / "b")

        hooks_dir = repo_a / "plugins" / "test" / "hooks" / "factory" / "hooks"
        hooks_dir.mkdir(parents=True)
        script = hooks_dir / "pdlc-update-check.py"
        script.write_text("# test")

        breadcrumb = tmp_path / "breadcrumb"
        breadcrumb.write_text(str(repo_b))
        monkeypatch.setattr(update_check, "REPO_BREADCRUMB", str(breadcrumb))

        result = update_check.find_plugins_repo(script_path=str(script))
        assert result == str(repo_a)

    def test_falls_back_to_breadcrumb_when_script_path_fails(
        self, tmp_path, monkeypatch
    ):
        fake_repo = self._make_fake_repo(tmp_path)
        breadcrumb = tmp_path / "breadcrumb"
        breadcrumb.write_text(str(fake_repo))
        monkeypatch.setattr(update_check, "REPO_BREADCRUMB", str(breadcrumb))

        orphan_script = tmp_path / "orphan.py"
        orphan_script.write_text("# test")

        result = update_check.find_plugins_repo(script_path=str(orphan_script))
        assert result == str(fake_repo)


# ---------------------------------------------------------------------------
# check_for_updates
# ---------------------------------------------------------------------------


class TestCheckForUpdates:
    def test_returns_none_on_fetch_nonzero_exit(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="fetch failed")

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_on_fetch_timeout(self, monkeypatch):
        def fake_run(*args, **kwargs):
            raise subprocess.TimeoutExpired(cmd="git", timeout=10)

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_on_fetch_os_error(self, monkeypatch):
        def fake_run(*args, **kwargs):
            raise OSError("no network")

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_when_up_to_date(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            result.stdout = "abc123\n"
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_when_behind_zero(self, monkeypatch):
        """Local is ahead of origin/main — different SHAs but 0 behind."""
        call_count = [0]

        def fake_run(cmd, **kwargs):
            call_count[0] += 1
            result = subprocess.CompletedProcess(cmd, 0)
            if "fetch" in cmd:
                return result
            if "rev-parse" in cmd:
                ref = cmd[-1]
                result.stdout = "aaa\n" if ref == "HEAD" else "bbb\n"
                return result
            if "rev-list" in cmd:
                result.stdout = "0\n"
                return result
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_info_when_behind(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            result.stdout = ""
            if "fetch" in cmd:
                return result
            if "rev-parse" in cmd:
                ref = cmd[-1]
                result.stdout = "aaa\n" if ref == "HEAD" else "bbb\n"
                return result
            if "rev-list" in cmd:
                result.stdout = "3\n"
                return result
            if "log" in cmd:
                result.stdout = "abc Fix bug\ndef Add feature\nghi Update docs\n"
                return result
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        info = update_check.check_for_updates("/fake")
        assert info is not None
        assert info["behind_count"] == 3
        assert "Fix bug" in info["changes"]
        assert "Add feature" in info["changes"]

    def test_returns_info_with_empty_changes_on_log_error(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            result.stdout = ""
            if "fetch" in cmd:
                return result
            if "rev-parse" in cmd:
                ref = cmd[-1]
                result.stdout = "aaa\n" if ref == "HEAD" else "bbb\n"
                return result
            if "rev-list" in cmd:
                result.stdout = "2\n"
                return result
            if "log" in cmd:
                raise subprocess.TimeoutExpired(cmd="git log", timeout=5)
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        info = update_check.check_for_updates("/fake")
        assert info is not None
        assert info["behind_count"] == 2
        assert info["changes"] == ""

    def test_returns_none_on_rev_parse_timeout(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            if "fetch" in cmd:
                return result
            raise subprocess.TimeoutExpired(cmd="git rev-parse", timeout=5)

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_on_rev_parse_nonzero_exit(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            result.stdout = ""
            if "fetch" in cmd:
                return result
            if "rev-parse" in cmd:
                return subprocess.CompletedProcess(
                    cmd, 128, stdout="", stderr="bad ref"
                )
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_on_rev_list_nonzero_exit(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            result.stdout = ""
            if "fetch" in cmd:
                return result
            if "rev-parse" in cmd:
                ref = cmd[-1]
                result.stdout = "aaa\n" if ref == "HEAD" else "bbb\n"
                return result
            if "rev-list" in cmd:
                return subprocess.CompletedProcess(
                    cmd, 128, stdout="", stderr="bad range"
                )
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None

    def test_returns_none_on_rev_list_value_error(self, monkeypatch):
        def fake_run(cmd, **kwargs):
            result = subprocess.CompletedProcess(cmd, 0)
            result.stdout = ""
            if "fetch" in cmd:
                return result
            if "rev-parse" in cmd:
                ref = cmd[-1]
                result.stdout = "aaa\n" if ref == "HEAD" else "bbb\n"
                return result
            if "rev-list" in cmd:
                result.stdout = "not-a-number\n"
                return result
            return result

        monkeypatch.setattr(subprocess, "run", fake_run)
        assert update_check.check_for_updates("/fake") is None


# ---------------------------------------------------------------------------
# format_update_message
# ---------------------------------------------------------------------------


class TestFormatUpdateMessage:
    def test_includes_count_and_changes(self):
        info = {
            "behind_count": 3,
            "changes": "abc Fix bug\ndef Add feature",
        }
        msg = update_check.format_update_message(info, "/path/to/repo")
        assert "3 commit(s)" in msg
        assert "Fix bug" in msg
        assert "Add feature" in msg
        assert "plugins-update-check.sh" in msg
        assert "/path/to/repo" in msg

    def test_handles_no_changes(self):
        info = {"behind_count": 1, "changes": ""}
        msg = update_check.format_update_message(info, "/path/to/repo")
        assert "1 commit(s)" in msg
        assert "plugins-update-check.sh" in msg
        assert "Recent upstream changes" not in msg

    def test_truncates_to_five_changes(self):
        lines = "\n".join(f"sha{i} Change {i}" for i in range(10))
        info = {"behind_count": 10, "changes": lines}
        msg = update_check.format_update_message(info, "/repo")
        assert "Change 4" in msg
        assert "Change 5" not in msg

    def test_includes_repo_path_in_run_command(self):
        info = {"behind_count": 1, "changes": "abc Fix"}
        msg = update_check.format_update_message(info, "/home/user/pdlc-agent-plugins")
        assert "cd /home/user/pdlc-agent-plugins" in msg
