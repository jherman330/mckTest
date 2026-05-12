"""Tests for plugins/8090-extension-mcp/.../scripts/init-wo-execution.sh.

Exercises the script via subprocess against a temporary working directory.
Covers the contract described in plan
.agents/work/20260506_1332-leverage-software-factory-harness.md (WI-1c).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = (
    REPO_ROOT
    / "plugins"
    / "8090-extension-mcp"
    / "skills"
    / "pdlc-8090-execute"
    / "scripts"
    / "init-wo-execution.sh"
)
TEMPLATES_DIR = (
    REPO_ROOT
    / "plugins"
    / "8090-extension-mcp"
    / "skills"
    / "pdlc-8090-execute"
    / "templates"
)
EXPECTED_FILES = (
    "checklist.md",
    "context.md",
    "implementation-plan.md",
    "review-log.md",
)
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def _run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
    )


def test_script_is_present_and_executable() -> None:
    assert SCRIPT.exists(), f"Init script missing at {SCRIPT}"
    assert SCRIPT.stat().st_mode & 0o100, "Init script should be executable"


def test_templates_present() -> None:
    template_names = {
        "checklist-template.md",
        "context-template.md",
        "implementation-plan-template.md",
        "review-log-template.md",
    }
    found = {p.name for p in TEMPLATES_DIR.glob("*.md")}
    assert template_names.issubset(found), f"Missing templates: {template_names - found}"


class TestHappyPath:
    def test_creates_directory_with_all_four_files(self, tmp_path: Path) -> None:
        result = _run(
            ["--work-order-number", "42", "--work-order-title", "Sample WO"],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        wo_dir = tmp_path / ".agents" / "work" / "wo-execution" / "WO-42"
        assert wo_dir.is_dir()
        for name in EXPECTED_FILES:
            assert (wo_dir / name).is_file(), f"Missing {name}"

    def test_substitutions_applied_in_checklist(self, tmp_path: Path) -> None:
        _run(
            [
                "--work-order-number",
                "42",
                "--work-order-title",
                "Sample WO",
            ],
            cwd=tmp_path,
        )
        body = (
            tmp_path / ".agents/work/wo-execution/WO-42/checklist.md"
        ).read_text()
        assert "WO-42" in body
        assert "Sample WO" in body
        assert "__WORK_ORDER_NUMBER__" not in body
        assert "__WORK_ORDER_TITLE__" not in body
        assert "__INITIALIZED_AT__" not in body

    def test_initialized_at_is_iso_utc(self, tmp_path: Path) -> None:
        _run(
            ["--work-order-number", "1", "--work-order-title", "T"],
            cwd=tmp_path,
        )
        body = (tmp_path / ".agents/work/wo-execution/WO-1/context.md").read_text()
        match = re.search(r"Initialized At \(UTC\):\*\*\s+(\S+)", body)
        assert match, f"Did not find timestamp in context.md:\n{body}"
        assert ISO_UTC_RE.match(match.group(1)), match.group(1)

    def test_title_with_slash_is_escaped(self, tmp_path: Path) -> None:
        result = _run(
            [
                "--work-order-number",
                "7",
                "--work-order-title",
                "Refactor / cleanup",
            ],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        body = (
            tmp_path / ".agents/work/wo-execution/WO-7/checklist.md"
        ).read_text()
        assert "Refactor / cleanup" in body

    def test_title_with_ampersand_is_escaped(self, tmp_path: Path) -> None:
        result = _run(
            [
                "--work-order-number",
                "8",
                "--work-order-title",
                "Search & filter",
            ],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        body = (tmp_path / ".agents/work/wo-execution/WO-8/checklist.md").read_text()
        assert "Search & filter" in body

    def test_review_log_has_verdict_contract(self, tmp_path: Path) -> None:
        """The review-log template MUST document the parseable verdict format,
        because downstream gates (e.g. complete_work_order enforcement) grep it.
        """
        _run(
            ["--work-order-number", "1", "--work-order-title", "T"],
            cwd=tmp_path,
        )
        body = (tmp_path / ".agents/work/wo-execution/WO-1/review-log.md").read_text()
        assert "REVIEW AGENT APPROVED ✅" in body
        assert "REVIEW AGENT REQUESTED CHANGES ❌" in body


class TestResumeAndOverwrite:
    def test_existing_dir_without_files_succeeds(self, tmp_path: Path) -> None:
        target = tmp_path / ".agents/work/wo-execution/WO-9"
        target.mkdir(parents=True)
        result = _run(
            ["--work-order-number", "9", "--work-order-title", "T"],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        assert (target / "checklist.md").is_file()

    def test_existing_files_are_preserved_on_resume(self, tmp_path: Path) -> None:
        _run(
            ["--work-order-number", "10", "--work-order-title", "T"],
            cwd=tmp_path,
        )
        checklist = tmp_path / ".agents/work/wo-execution/WO-10/checklist.md"
        checklist.write_text("human notes\n")
        result = _run(
            ["--work-order-number", "10", "--work-order-title", "T"],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        assert "checklist.md (exists, preserved)" in result.stdout
        assert checklist.read_text() == "human notes\n"

    def test_partial_existing_files_are_preserved_and_missing_files_created(
        self, tmp_path: Path
    ) -> None:
        target = tmp_path / ".agents/work/wo-execution/WO-11"
        target.mkdir(parents=True)
        (target / "checklist.md").write_text("partial work\n")
        result = _run(
            ["--work-order-number", "11", "--work-order-title", "T"],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        assert "checklist.md (exists, preserved)" in result.stdout
        assert (target / "checklist.md").read_text() == "partial work\n"
        assert (target / "context.md").exists()


class TestArgumentValidation:
    def test_missing_number_fails(self, tmp_path: Path) -> None:
        result = _run(["--work-order-title", "T"], cwd=tmp_path)
        assert result.returncode != 0
        assert "required" in result.stderr.lower()

    def test_missing_title_fails(self, tmp_path: Path) -> None:
        result = _run(["--work-order-number", "1"], cwd=tmp_path)
        assert result.returncode != 0
        assert "required" in result.stderr.lower()

    def test_no_args_fails(self, tmp_path: Path) -> None:
        result = _run([], cwd=tmp_path)
        assert result.returncode != 0
        assert "required" in result.stderr.lower()

    def test_unknown_arg_fails(self, tmp_path: Path) -> None:
        result = _run(
            [
                "--work-order-number",
                "1",
                "--work-order-title",
                "T",
                "--bogus",
                "x",
            ],
            cwd=tmp_path,
        )
        assert result.returncode != 0
        assert "Unknown argument" in result.stderr

    def test_help_succeeds(self, tmp_path: Path) -> None:
        result = _run(["--help"], cwd=tmp_path)
        assert result.returncode == 0
        assert "Usage" in result.stdout


class TestCustomDirs:
    def test_custom_root_dir(self, tmp_path: Path) -> None:
        custom = tmp_path / "custom-root"
        result = _run(
            [
                "--work-order-number",
                "20",
                "--work-order-title",
                "T",
                "--root",
                str(custom),
            ],
            cwd=tmp_path,
        )
        assert result.returncode == 0, result.stderr
        assert (custom / "WO-20" / "checklist.md").is_file()
        assert not (tmp_path / ".agents/work/wo-execution/WO-20").exists()

    def test_missing_template_dir_fails(self, tmp_path: Path) -> None:
        result = _run(
            [
                "--work-order-number",
                "30",
                "--work-order-title",
                "T",
                "--templates-dir",
                str(tmp_path / "no-such-dir"),
            ],
            cwd=tmp_path,
        )
        assert result.returncode != 0
        assert "template not found" in result.stderr.lower()


@pytest.mark.parametrize(
    "wo_number",
    ["1", "42", "1000", "9999"],
)
def test_various_work_order_numbers(tmp_path: Path, wo_number: str) -> None:
    result = _run(
        ["--work-order-number", wo_number, "--work-order-title", f"WO {wo_number}"],
        cwd=tmp_path,
    )
    assert result.returncode == 0, result.stderr
    expected = tmp_path / f".agents/work/wo-execution/WO-{wo_number}"
    assert expected.is_dir()
