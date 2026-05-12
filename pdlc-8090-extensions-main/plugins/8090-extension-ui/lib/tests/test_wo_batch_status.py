"""Tests for wo_batch_status.py dry-run mode (WI-3)."""

import json
import subprocess
import sys
from pathlib import Path


SCRIPT = str(
    Path(__file__).resolve().parent.parent.parent / "scripts" / "wo_batch_status.py"
)
SCRIPTS_DIR = str(Path(__file__).resolve().parent.parent.parent / "scripts")


class TestDryRun:
    def test_dry_run_single_wo(self, tmp_path):
        result = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                "00000000-0000-0000-0000-000000000000",
                "11111111-1111-1111-1111-111111111111",
                "--status",
                "completed",
                "--comment",
                "All done",
                "--dry-run",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=SCRIPTS_DIR,
        )
        assert result.returncode == 0
        assert "DRY:" in result.stdout
        assert "status -> completed" in result.stdout
        assert "comment: All done" in result.stdout
        assert "0 API calls made" in result.stdout

    def test_dry_run_batch(self, tmp_path):
        batch = [
            {"wo_id": "aaaa-bbbb", "status": "in_progress"},
            {"wo_id": "cccc-dddd", "status": "completed", "comment": "Done"},
        ]
        batch_file = tmp_path / "batch.json"
        batch_file.write_text(json.dumps(batch))

        result = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                "00000000-0000-0000-0000-000000000000",
                "--batch",
                str(batch_file),
                "--dry-run",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=SCRIPTS_DIR,
        )
        assert result.returncode == 0
        assert "2 changes previewed" in result.stdout
        assert "aaaa-bbb" in result.stdout
        assert "cccc-ddd" in result.stdout

    def test_dry_run_truncates_long_comment(self, tmp_path):
        batch = [
            {"wo_id": "eeee-ffff", "status": "completed", "comment": "x" * 100},
        ]
        batch_file = tmp_path / "batch.json"
        batch_file.write_text(json.dumps(batch))

        result = subprocess.run(
            [
                sys.executable,
                SCRIPT,
                "00000000-0000-0000-0000-000000000000",
                "--batch",
                str(batch_file),
                "--dry-run",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=SCRIPTS_DIR,
        )
        assert result.returncode == 0
        assert "..." in result.stdout
