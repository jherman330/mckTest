"""Tests for shared artifact sync helpers."""

from __future__ import annotations

from pathlib import Path

from sync_artifacts import artifact_folder_segments, is_supported_artifact_file


def test_supported_artifact_file_accepts_pdf_and_images(tmp_path):
    for name in ("design.pdf", "screen.png", "photo.jpg", "scan.jpeg", "flow.webp"):
        artifact = tmp_path / name
        artifact.write_bytes(b"binary")

        assert is_supported_artifact_file(artifact)


def test_supported_artifact_file_rejects_hidden_dirs_and_unknown_suffix(tmp_path):
    hidden = tmp_path / ".DS_Store"
    hidden.write_bytes(b"noise")
    archive = tmp_path / "payload.zip"
    archive.write_bytes(b"zip")

    assert not is_supported_artifact_file(hidden)
    assert not is_supported_artifact_file(archive)
    assert not is_supported_artifact_file(tmp_path)


def test_artifact_folder_segments_for_project_artifacts():
    path = Path("docs/pdlc/artifacts/fdd/images/screen.png")

    assert artifact_folder_segments(path) == ["fdd", "images"]


def test_artifact_folder_segments_for_plugin_artifacts():
    path = Path("docs/pdlc/plugins/8090-extension-ui/artifacts/api/contracts/spec.pdf")

    assert artifact_folder_segments(path) == ["8090-extension-ui", "api", "contracts"]
