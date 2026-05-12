#!/usr/bin/env python3
"""Tests for preflight module."""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from preflight import (
    ProbeResult,
    ProbeStatus,
    _capability_summary,
    _default_git_probe,
    format_table,
    run_preflight,
)


@pytest.fixture
def all_green_probe_callables():
    """Return probe callables where all dependencies are GREEN."""
    return {
        "rest_client": lambda: ProbeResult(
            "REST Client", ProbeStatus.GREEN, "Token valid"
        ),
        "playwright": lambda: ProbeResult("Playwright", ProbeStatus.GREEN, "Available"),
        "git": lambda: ProbeResult("Git", ProbeStatus.GREEN, "v2.50.1"),
    }


class TestPreflight:
    def test_all_green(self, all_green_probe_callables):
        result = run_preflight(all_green_probe_callables)
        assert result.pull_ready is True
        assert result.push_ready is True
        assert result.push_degraded is False

    def test_rest_client_red(self, all_green_probe_callables):
        probes = dict(all_green_probe_callables)
        probes["rest_client"] = lambda: ProbeResult(
            "REST Client", ProbeStatus.RED, "No token"
        )

        result = run_preflight(probes)
        assert result.pull_ready is False
        assert result.push_ready is False

    def test_git_red(self, all_green_probe_callables):
        probes = dict(all_green_probe_callables)
        probes["git"] = lambda: ProbeResult("Git", ProbeStatus.RED, "Not found")

        result = run_preflight(probes)
        assert result.pull_ready is True
        assert result.push_ready is False

    def test_playwright_yellow(self, all_green_probe_callables):
        probes = dict(all_green_probe_callables)
        probes["playwright"] = lambda: ProbeResult(
            "Playwright",
            ProbeStatus.YELLOW,
            "Unavailable (manual token extraction)",
        )

        result = run_preflight(probes)
        assert result.push_ready is True
        assert result.push_degraded is True

    def test_default_probes_have_builtins(self):
        """Built-in defaults exist for rest_client and git.
        Only playwright should fall back to RED/not configured."""
        result = run_preflight()
        assert len(result.probes) == 3
        playwright = next(p for p in result.probes if p.name == "Playwright")
        assert playwright.status == ProbeStatus.RED
        assert playwright.detail == "not configured"

    def test_format_table_all_green(self, all_green_probe_callables):
        result = run_preflight(all_green_probe_callables)
        table = format_table(result)

        assert "GREEN" in table
        assert "Pull: READY" in table
        assert "Push: READY" in table

    def test_format_table_blocked(self, all_green_probe_callables):
        probes = dict(all_green_probe_callables)
        probes["rest_client"] = lambda: ProbeResult(
            "REST Client", ProbeStatus.RED, "No token"
        )

        result = run_preflight(probes)
        table = format_table(result)

        assert "BLOCKED" in table
        assert "Pull: BLOCKED" in table
        assert "Push: BLOCKED" in table

    def test_custom_probe_callable(self):
        def custom_git_probe():
            return ProbeResult("Git", ProbeStatus.GREEN, "v2.50.1-custom")

        result = run_preflight({"git": custom_git_probe})
        git_probe = next(probe for probe in result.probes if probe.name == "Git")

        assert git_probe.status == ProbeStatus.GREEN
        assert git_probe.detail == "v2.50.1-custom"

    def test_rest_client_appears_first(self, all_green_probe_callables):
        result = run_preflight(all_green_probe_callables)
        assert result.probes[0].name == "REST Client"


class TestDefaultGitProbe:
    @patch("preflight.subprocess.run")
    def test_inside_work_tree(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0)
        result = _default_git_probe()
        assert result.status == ProbeStatus.GREEN

    @patch("preflight.subprocess.run")
    def test_not_a_repo(self, mock_run):
        mock_run.return_value = MagicMock(returncode=128)
        result = _default_git_probe()
        assert result.status == ProbeStatus.RED
        assert "not inside" in result.detail

    @patch("preflight.subprocess.run", side_effect=FileNotFoundError)
    def test_git_not_found(self, mock_run):
        result = _default_git_probe()
        assert result.status == ProbeStatus.RED
        assert "not found" in result.detail

    @patch("preflight.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 5))
    def test_git_timeout(self, mock_run):
        result = _default_git_probe()
        assert result.status == ProbeStatus.YELLOW
        assert "timed out" in result.detail


# == Capability Summary ====================================================


class TestCapabilitySummary:
    def test_returns_nonempty_lines(self):
        lines = _capability_summary()
        assert len(lines) > 0
        assert any("Write Capabilities" in line for line in lines)

    def test_includes_write_methods(self):
        lines = _capability_summary()
        text = "\n".join(lines)
        assert "save_requirement" in text
        assert "save_blueprint" in text
        assert "upload_artifact" in text

    def test_format_table_includes_capabilities(self, all_green_probe_callables):
        result = run_preflight(all_green_probe_callables)
        table = format_table(result)
        assert "Write Capabilities" in table
        assert "save_requirement" in table

    def test_import_failure_returns_empty(self):
        with patch.dict("sys.modules", {"api_client_8090": None}):
            lines = _capability_summary()
            assert lines == []
