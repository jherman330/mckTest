"""Blueprint health checks for PDLC documentation artifacts.

Detects placeholder parents, partial blueprints, duplicate files,
stale mappings, and content-title mismatches without requiring API access.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from sync_helpers import content_hash, load_mapping, save_mapping


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class HealthFinding:
    check: str
    severity: str  # "error" | "warning" | "info"
    path: str
    detail: str


@dataclass
class HealthReport:
    timestamp: str
    findings: list[HealthFinding] = field(default_factory=list)
    fixed: list[str] = field(default_factory=list)

    def by_check(self) -> dict[str, list[HealthFinding]]:
        result: dict[str, list[HealthFinding]] = {}
        for f in self.findings:
            result.setdefault(f.check, []).append(f)
        return result


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PLACEHOLDER_MAX_LINES = 20
PLACEHOLDER_ONLY_HEADING = re.compile(r"^##\s+Overview\s*$", re.MULTILINE)
MIN_BLUEPRINT_H2_COUNT = 3


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------


def _check_placeholder_parents(docs_root: Path) -> list[HealthFinding]:
    """Detect parent blueprints that are likely auto-generated placeholders."""
    findings: list[HealthFinding] = []
    bp_dirs = [
        docs_root / "pdlc-8090-extensions" / "blueprints",
    ]
    for plugin_dir in (
        (docs_root / "pdlc-8090-extensions" / "plugins").iterdir()
        if (docs_root / "pdlc-8090-extensions" / "plugins").is_dir()
        else []
    ):
        blueprints = plugin_dir / "blueprints"
        if blueprints.is_dir():
            bp_dirs.append(blueprints)

    for bp_dir in bp_dirs:
        if not bp_dir.is_dir():
            continue
        for f in bp_dir.iterdir():
            if f.suffix != ".md":
                continue
            try:
                content = f.read_text()
            except Exception:
                continue
            lines = content.strip().splitlines()
            if len(lines) <= PLACEHOLDER_MAX_LINES and PLACEHOLDER_ONLY_HEADING.search(
                content
            ):
                h2_count = sum(1 for ln in lines if ln.startswith("## "))
                if h2_count <= 1:
                    findings.append(
                        HealthFinding(
                            check="placeholder_parent",
                            severity="warning",
                            path=str(f),
                            detail=f"{len(lines)} lines, only Overview heading",
                        )
                    )
    return findings


def _check_partial_blueprints(
    md_files: list[Path], docs_root: Path
) -> list[HealthFinding]:
    """Find blueprints with fewer than the expected number of sections."""
    findings: list[HealthFinding] = []
    for f in md_files:
        rel = str(f.relative_to(docs_root))
        if "/blueprints/" not in rel:
            continue
        try:
            content = f.read_text()
        except Exception:
            continue
        h2_count = sum(1 for ln in content.splitlines() if ln.startswith("## "))
        lines = len(content.strip().splitlines())
        if lines > PLACEHOLDER_MAX_LINES and h2_count < MIN_BLUEPRINT_H2_COUNT:
            findings.append(
                HealthFinding(
                    check="partial_blueprint",
                    severity="info",
                    path=str(f),
                    detail=f"{h2_count} H2 sections (expected >= {MIN_BLUEPRINT_H2_COUNT}), {lines} lines",
                )
            )
    return findings


def _check_duplicate_files(md_files: list[Path]) -> list[HealthFinding]:
    """Detect files with identical content via SHA-256."""
    findings: list[HealthFinding] = []
    hashes: dict[str, list[str]] = {}
    for f in md_files:
        try:
            h = content_hash(f.read_text())
        except Exception:
            continue
        hashes.setdefault(h, []).append(str(f))
    for h, paths in hashes.items():
        if len(paths) > 1:
            for p in paths[1:]:
                findings.append(
                    HealthFinding(
                        check="duplicate_file",
                        severity="warning",
                        path=p,
                        detail=f"Identical content as {paths[0]}",
                    )
                )
    return findings


def _check_stale_mappings(mappings: dict) -> tuple[list[HealthFinding], list[str]]:
    """Find mapping entries pointing to files that no longer exist."""
    findings: list[HealthFinding] = []
    stale_keys: list[str] = []
    for key in mappings:
        if not Path(key).exists():
            stale_keys.append(key)
            findings.append(
                HealthFinding(
                    check="stale_mapping",
                    severity="warning",
                    path=key,
                    detail=f"Mapped to {mappings[key].get('type', '?')} "
                    f"'{mappings[key].get('title', '?')}' but file is missing",
                )
            )
    return findings, stale_keys


def _check_content_coherence(
    docs_root: Path,
    mappings: dict,
) -> list[HealthFinding]:
    """Flag files whose H1 heading doesn't match their mapping title."""
    findings: list[HealthFinding] = []
    for key, mapping in mappings.items():
        fpath = Path(key)
        if not fpath.exists():
            continue
        try:
            content = fpath.read_text()
        except Exception:
            continue
        h1_match = re.match(r"^#\s+(.+)", content)
        if not h1_match:
            continue
        h1 = h1_match.group(1).strip().lower()
        title = mapping.get("title", "").lower()
        slug = fpath.stem.replace("-", " ").lower()

        h1_words = set(h1.split()) - {"", "and", "the", "for", "of", "a", "an"}
        title_words = set(title.split()) - {"", "and", "the", "for", "of", "a", "an"}
        slug_words = set(slug.split()) - {"", "and", "the", "for", "of", "a", "an"}

        overlap = h1_words & (title_words | slug_words)
        min_required = min(2, len(slug_words)) if slug_words else 1
        if overlap and len(overlap) >= min_required:
            continue
        findings.append(
            HealthFinding(
                check="content_mismatch",
                severity="warning",
                path=key,
                detail=f"H1 '{h1_match.group(1).strip()}' vs mapped title "
                f"'{mapping.get('title', '')}'",
            )
        )
    return findings


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def run_health(
    docs_root: Path,
    mapping_path: Path,
    fix: bool = False,
) -> HealthReport:
    """Run all health checks and optionally auto-fix safe issues."""
    report = HealthReport(
        timestamp=datetime.now(timezone.utc).isoformat(),
    )

    mappings = load_mapping(mapping_path)
    md_files = sorted(docs_root.rglob("*.md"))

    report.findings.extend(_check_placeholder_parents(docs_root))
    report.findings.extend(_check_partial_blueprints(md_files, docs_root))
    report.findings.extend(_check_duplicate_files(md_files))
    stale_findings, stale_keys = _check_stale_mappings(mappings)
    report.findings.extend(stale_findings)
    report.findings.extend(_check_content_coherence(docs_root, mappings))

    if fix and stale_keys:
        for k in stale_keys:
            if k in mappings:
                del mappings[k]
                report.fixed.append(f"Removed stale mapping: {Path(k).name}")
        pid = mappings.get("__project_id__", "unknown")
        save_mapping(mapping_path, mappings, pid)

    return report


def print_health(report: HealthReport, as_json: bool = False) -> None:
    if as_json:
        print(
            json.dumps(
                {
                    "timestamp": report.timestamp,
                    "findings": [vars(f) for f in report.findings],
                    "fixed": report.fixed,
                },
                indent=2,
            )
        )
        return

    by_check = report.by_check()
    print(f"\n{'=' * 52}")
    print("  FOUNDRY HEALTH REPORT")
    print(f"  Time: {report.timestamp}")
    print(f"{'=' * 52}")

    check_labels = {
        "placeholder_parent": "Placeholder parents",
        "partial_blueprint": "Partial blueprints",
        "duplicate_file": "Duplicate files",
        "stale_mapping": "Stale mappings",
        "content_mismatch": "Content mismatches",
    }
    for check_id, label in check_labels.items():
        count = len(by_check.get(check_id, []))
        print(f"  {label + ':':<24} {count:>3}")

    for check_id, label in check_labels.items():
        items = by_check.get(check_id, [])
        if not items:
            continue
        tag = check_id[:3].upper()
        print(f"\n  --- {label} ---")
        for f in items:
            name = Path(f.path).name
            print(f"  [{tag}] {name}: {f.detail}")

    if report.fixed:
        print(f"\n  --- Auto-Fixed ({len(report.fixed)}) ---")
        for msg in report.fixed:
            print(f"  [FIX] {msg}")

    print()
