#!/usr/bin/env python3
"""Tests for the api_staleness_check script."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch


_SCRIPTS_DIR = str(Path(__file__).resolve().parent.parent.parent / "scripts")
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from api_staleness_check import (
    check_staleness,
    extract_latest_version,
    parse_release_dates,
    read_state,
    write_state,
)

SAMPLE_CHANGELOG = """\
# Changelog

## Version 0.29.0
Release date: March 16, 2026
* Major update to planner module.

## Version 0.28.0
Release date: March 9, 2026
* Simultaneous editing support.

## Version 0.27.0
Release date: March 2026
* Rich mentions in comments.

## Version 0.26.0
Release date: February 24th, 2026
* Suggestions upgrade.
"""

LAGGING_CHANGELOG = """\
# Changelog

## Version 0.34.0
Release date: May 1, 2026
* Latest public release note.
"""


class TestParseReleaseDates:
    def test_parses_full_dates(self):
        dates = parse_release_dates(SAMPLE_CHANGELOG)
        assert datetime(2026, 3, 16, tzinfo=timezone.utc) in dates
        assert datetime(2026, 3, 9, tzinfo=timezone.utc) in dates

    def test_parses_ordinal_suffix(self):
        dates = parse_release_dates(SAMPLE_CHANGELOG)
        assert datetime(2026, 2, 24, tzinfo=timezone.utc) in dates

    def test_parses_month_only(self):
        dates = parse_release_dates(SAMPLE_CHANGELOG)
        assert datetime(2026, 3, 1, tzinfo=timezone.utc) in dates

    def test_sorted_descending(self):
        dates = parse_release_dates(SAMPLE_CHANGELOG)
        assert dates == sorted(dates, reverse=True)

    def test_empty_content(self):
        assert parse_release_dates("") == []

    def test_no_dates(self):
        assert parse_release_dates("## Version 1.0.0\nSome notes.") == []


class TestExtractLatestVersion:
    def test_finds_version(self):
        assert extract_latest_version(SAMPLE_CHANGELOG) == "0.29.0"

    def test_missing_version(self):
        assert extract_latest_version("no version here") == "unknown"


class TestReadWriteState:
    def test_roundtrip(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        ts = datetime(2026, 3, 15, 12, 0, 0, tzinfo=timezone.utc)
        written = write_state(state_file, ts, "0.29.0")

        loaded = read_state(state_file)
        assert loaded is not None
        assert loaded["verified_at"] == ts.isoformat()
        assert loaded["changelog_version_at_verification"] == "0.29.0"
        assert loaded == written

    def test_missing_file(self, tmp_path: Path):
        assert read_state(tmp_path / "nope.json") is None

    def test_corrupt_json(self, tmp_path: Path):
        bad = tmp_path / "bad.json"
        bad.write_text("{not valid json", encoding="utf-8")
        assert read_state(bad) is None

    def test_missing_verified_at_key(self, tmp_path: Path):
        incomplete = tmp_path / "incomplete.json"
        incomplete.write_text(json.dumps({"other": "data"}), encoding="utf-8")
        assert read_state(incomplete) is None


class TestCheckStaleness:
    def _mock_fetch(self, content: str | None):
        return patch("api_staleness_check.fetch_changelog", return_value=content)

    def test_creates_state_file_when_missing(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        with self._mock_fetch(SAMPLE_CHANGELOG):
            rc = check_staleness(state_path=state_file)

        assert rc == 0
        assert state_file.exists()
        state = json.loads(state_file.read_text())
        assert "verified_at" in state
        assert state["changelog_version_at_verification"] == "0.29.0"

    def test_fresh_when_no_new_releases(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        future = datetime(2099, 1, 1, tzinfo=timezone.utc)
        write_state(state_file, future, "0.29.0")

        with self._mock_fetch(SAMPLE_CHANGELOG):
            rc = check_staleness(state_path=state_file)
        assert rc == 0

    def test_stale_when_new_releases_exist(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        old = datetime(2025, 1, 1, tzinfo=timezone.utc)
        write_state(state_file, old, "0.10.0", api_version="0.35.2")

        with self._mock_fetch(SAMPLE_CHANGELOG):
            rc = check_staleness(state_path=state_file)
        assert rc == 1

    def test_stale_when_api_version_advances_but_release_notes_lag(
        self, tmp_path: Path
    ):
        state_file = tmp_path / ".api-verified-at.json"
        verified_after_latest_release_note = datetime(
            2026, 5, 8, tzinfo=timezone.utc
        )
        state_file.write_text(
            json.dumps(
                {
                    "verified_at": verified_after_latest_release_note.isoformat(),
                    "api_version_at_verification": "0.35.2",
                    "changelog_version_at_verification": "0.34.0",
                }
            ),
            encoding="utf-8",
        )

        with self._mock_fetch(LAGGING_CHANGELOG):
            with patch("api_staleness_check.CURRENT_API_VERSION", "0.35.3"):
                rc = check_staleness(state_path=state_file)

        assert rc == 1

    def test_assumes_fresh_on_network_failure(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        old = datetime(2025, 1, 1, tzinfo=timezone.utc)
        write_state(state_file, old, "0.10.0")

        with self._mock_fetch(None):
            rc = check_staleness(state_path=state_file)
        assert rc == 0

    def test_assumes_fresh_when_no_dates_parsed(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        old = datetime(2025, 1, 1, tzinfo=timezone.utc)
        write_state(state_file, old, "0.10.0")

        with self._mock_fetch("## Version 1.0.0\nNo dates here."):
            rc = check_staleness(state_path=state_file)
        assert rc == 0

    def test_creates_state_when_fetch_fails(self, tmp_path: Path):
        state_file = tmp_path / ".api-verified-at.json"
        with self._mock_fetch(None):
            rc = check_staleness(state_path=state_file)

        assert rc == 0
        assert state_file.exists()
        state = json.loads(state_file.read_text())
        assert state["changelog_version_at_verification"] == "unknown"

    def test_stale_output_shows_update_options(self, tmp_path: Path, capsys):
        state_file = tmp_path / ".api-verified-at.json"
        old = datetime(2025, 1, 1, tzinfo=timezone.utc)
        write_state(state_file, old, "0.10.0", api_version="0.35.2")

        with self._mock_fetch(SAMPLE_CHANGELOG):
            check_staleness(state_path=state_file)

        output = capsys.readouterr().out
        assert "API VERSION UPDATE AVAILABLE" in output
        assert "CONTINUE" in output
        assert "UPDATE" in output
        assert "git pull" in output
        assert "Do NOT commit" in output

    def test_stale_output_shows_api_versions(self, tmp_path: Path, capsys):
        state_file = tmp_path / ".api-verified-at.json"
        old = datetime(2026, 3, 10, tzinfo=timezone.utc)
        write_state(state_file, old, "0.28.0", api_version="0.35.2")

        with self._mock_fetch(SAMPLE_CHANGELOG):
            check_staleness(state_path=state_file)

        output = capsys.readouterr().out
        assert "Verified API:" in output
        assert "v0.35.2" in output
        assert "Current API:" in output
        assert "v0.35.3" in output


class TestProbeEndpoints:
    """OPTIONS probes against critical endpoints."""

    def _mock_response(self, allow_header: str):
        from unittest.mock import MagicMock

        resp = MagicMock()
        resp.headers = {"Allow": allow_header}
        ctx = MagicMock()
        ctx.__enter__.return_value = resp
        ctx.__exit__.return_value = False
        return ctx

    def test_all_endpoints_match_returns_0(self):
        from api_staleness_check import probe_endpoints

        def fake_urlopen(req, timeout, context):
            method_to_allow = {
                "/v2/project/p/blueprints/document/00000000-0000-0000-0000-000000000000": "GET, OPTIONS",
                "/v2/project/p/blueprints/document/save": "POST, OPTIONS",
                "/v2/project/p/requirements/document/save": "POST, OPTIONS",
            }
            for path, allow in method_to_allow.items():
                if req.full_url.endswith(path):
                    return self._mock_response(allow)
            return self._mock_response("")

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            rc = probe_endpoints("https://api.example.com", "p", "tok")
        assert rc == 0

    def test_method_mismatch_returns_2(self):
        from api_staleness_check import probe_endpoints

        def fake_urlopen(req, timeout, context):
            return self._mock_response("PATCH, OPTIONS")

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            rc = probe_endpoints("https://api.example.com", "p", "tok")
        assert rc == 2

    def test_all_network_failures_returns_3(self, capsys):
        """When zero probes complete, distinguish from a passing check."""
        import urllib.error

        from api_staleness_check import probe_endpoints

        with patch(
            "urllib.request.urlopen",
            side_effect=urllib.error.URLError("connection refused"),
        ):
            rc = probe_endpoints("https://api.example.com", "p", "tok")
        assert rc == 3
        output = capsys.readouterr().out
        assert "PROBE INCONCLUSIVE" in output

    def test_partial_network_failure_still_passes_when_probed_endpoints_match(
        self, capsys
    ):
        """If some probes succeed and match, rc=0 with a NOTE about partial coverage."""
        import urllib.error

        from api_staleness_check import probe_endpoints

        call_count = {"n": 0}

        def fake_urlopen(req, timeout, context):
            call_count["n"] += 1
            if call_count["n"] == 1:
                raise urllib.error.URLError("flaky")
            if "/blueprints/document/save" in req.full_url:
                return self._mock_response("POST, OPTIONS")
            if "/requirements/document/save" in req.full_url:
                return self._mock_response("POST, OPTIONS")
            return self._mock_response("GET, OPTIONS")

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            rc = probe_endpoints("https://api.example.com", "p", "tok")
        assert rc == 0
        output = capsys.readouterr().out
        assert "endpoints probed successfully" in output
