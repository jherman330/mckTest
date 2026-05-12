#!/usr/bin/env python3
"""Prompt-surface token budget reporting for plugin source trees."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import context_manifest


DEFAULT_FILE_BUDGETS = {
    "skill": 8_000,
    "rule": 8_000,
    "command": 8_000,
    "droid": 8_000,
    "agent": 8_000,
    "AGENTS.md": 12_000,
    "reference": 16_000,
}
DEFAULT_EAGER_PLUGIN_BUDGET = 32_000


@dataclass(frozen=True)
class PromptBudgetConfig:
    """Warning thresholds for prompt-surface files."""

    file_budgets: dict[str, int] = field(
        default_factory=lambda: DEFAULT_FILE_BUDGETS.copy()
    )
    eager_plugin_budget: int = DEFAULT_EAGER_PLUGIN_BUDGET

    def budget_for(self, kind: str) -> int:
        return self.file_budgets.get(kind, DEFAULT_FILE_BUDGETS.get(kind, 8_000))


@dataclass(frozen=True)
class PromptFileRecord:
    """Budget data for one prompt-bearing file."""

    plugin: str
    kind: str
    path: Path
    relative_path: Path
    byte_count: int
    line_count: int
    character_count: int
    estimated_tokens: int
    budget_tokens: int
    status: str


@dataclass(frozen=True)
class PluginBudgetRecord:
    """Aggregate eager/reference token data for one plugin."""

    plugin: str
    file_count: int
    eager_tokens: int
    reference_tokens: int
    byte_count: int
    line_count: int
    budget_tokens: int
    status: str


@dataclass(frozen=True)
class ContextBundleBudgetRecord:
    """Budget data for one declared active-context bundle."""

    plugin: str
    bundle: str
    entrypoint: str
    required: list[str]
    conditional: list[str]
    required_tokens: int
    conditional_tokens: int
    estimated_tokens: int
    budget_tokens: int
    status: str


@dataclass(frozen=True)
class ContextLoadHygieneWarning:
    """A potentially over-broad context loading instruction."""

    plugin: str
    path: Path
    relative_path: Path
    line: int
    pattern: str
    match: str
    message: str


@dataclass(frozen=True)
class PromptBudgetReport:
    """Complete prompt budget scan result."""

    file_records: list[PromptFileRecord]
    plugin_records: dict[str, PluginBudgetRecord]
    bundle_records: list[ContextBundleBudgetRecord]
    hygiene_warnings: list[ContextLoadHygieneWarning]
    warning_count: int
    error_count: int = 0


@dataclass(frozen=True)
class _PluginRoot:
    name: str
    path: Path


def _estimate_tokens(character_count: int) -> int:
    return math.ceil(character_count / 4)


def _line_count(text: str) -> int:
    if not text:
        return 0
    return text.count("\n") + (0 if text.endswith("\n") else 1)


def _decode_prompt_text(path: Path) -> tuple[bytes, str] | None:
    raw = path.read_bytes()
    if b"\x00" in raw:
        return None

    try:
        return raw, raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _plugin_roots(plugins_dir: Path) -> list[_PluginRoot]:
    if not plugins_dir.exists():
        return []

    roots: list[_PluginRoot] = []
    for child in sorted(plugins_dir.iterdir()):
        if not child.is_dir():
            continue
        if child.name == "3rd-party":
            roots.extend(
                _PluginRoot(third_party.name, third_party)
                for third_party in sorted(child.iterdir())
                if third_party.is_dir()
            )
        else:
            roots.append(_PluginRoot(child.name, child))
    return roots


def _candidate_prompt_paths(plugin_root: Path) -> list[tuple[str, Path]]:
    candidates: list[tuple[str, Path]] = []

    agents_file = plugin_root / "AGENTS.md"
    if agents_file.is_file():
        candidates.append(("AGENTS.md", agents_file))

    for skill in sorted((plugin_root / "skills").glob("*/SKILL.md")):
        candidates.append(("skill", skill))
    for rule in sorted(
        path
        for path in (plugin_root / "rules").glob("*.md")
        if path.name != "README.md"
    ):
        candidates.append(("rule", rule))
    for droid in sorted((plugin_root / "droids").glob("*.md")):
        candidates.append(("droid", droid))
    for agent in sorted(
        path
        for path in (plugin_root / "agents").glob("*/*.md")
        if path.name != "README.md"
    ):
        candidates.append(("agent", agent))
    for command in sorted(
        path
        for path in (plugin_root / "commands").glob("*.md")
        if path.name != "README.md"
    ):
        candidates.append(("command", command))
    for reference in sorted((plugin_root / "references").glob("**/*.md")):
        candidates.append(("reference", reference))

    return candidates


def collect_prompt_files(
    plugins_dir: Path | str,
    *,
    config: PromptBudgetConfig | None = None,
) -> list[PromptFileRecord]:
    """Collect budget records for installable prompt-surface files."""

    cfg = config or PromptBudgetConfig()
    root_dir = Path(plugins_dir)
    records: list[PromptFileRecord] = []

    for plugin in _plugin_roots(root_dir):
        seen: set[Path] = set()
        for kind, path in _candidate_prompt_paths(plugin.path):
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)

            decoded = _decode_prompt_text(path)
            if decoded is None:
                continue
            raw, text = decoded
            estimated_tokens = _estimate_tokens(len(text))
            budget_tokens = cfg.budget_for(kind)
            records.append(
                PromptFileRecord(
                    plugin=plugin.name,
                    kind=kind,
                    path=path,
                    relative_path=path.relative_to(plugin.path),
                    byte_count=len(raw),
                    line_count=_line_count(text),
                    character_count=len(text),
                    estimated_tokens=estimated_tokens,
                    budget_tokens=budget_tokens,
                    status="WARN" if estimated_tokens > budget_tokens else "OK",
                )
            )

    return records


_HYGIENE_PATTERNS = (
    (
        "wildcard-reference",
        re.compile(r"(?P<match>(?:\.\./)?_references/[^\s`]*\*)"),
        "Reference exact files instead of wildcard paths.",
    ),
    (
        "read-all",
        re.compile(r"\bread\s+all\b", re.IGNORECASE),
        "Load only the specific files needed for the current task.",
    ),
    (
        "load-all",
        re.compile(r"\bload\s+all\b", re.IGNORECASE),
        "Load only the specific files needed for the current task.",
    ),
)


def collect_hygiene_warnings(
    plugins_dir: Path | str,
) -> list[ContextLoadHygieneWarning]:
    """Find skill instructions that encourage broad context loading."""

    root_dir = Path(plugins_dir)
    warnings: list[ContextLoadHygieneWarning] = []

    for plugin in _plugin_roots(root_dir):
        for skill in sorted((plugin.path / "skills").glob("*/SKILL.md")):
            decoded = _decode_prompt_text(skill)
            if decoded is None:
                continue
            _raw, text = decoded
            for line_number, line in enumerate(text.splitlines(), start=1):
                for pattern_name, regex, message in _HYGIENE_PATTERNS:
                    match = regex.search(line)
                    if match is None:
                        continue
                    warnings.append(
                        ContextLoadHygieneWarning(
                            plugin=plugin.name,
                            path=skill,
                            relative_path=skill.relative_to(plugin.path),
                            line=line_number,
                            pattern=pattern_name,
                            match=match.groupdict().get("match", match.group(0)),
                            message=message,
                        )
                    )

    return warnings


def _path_tokens(path: Path) -> int:
    decoded = _decode_prompt_text(path)
    if decoded is None:
        return 0
    _raw, text = decoded
    return _estimate_tokens(len(text))


def collect_context_bundle_records(
    plugins_dir: Path | str,
) -> list[ContextBundleBudgetRecord]:
    """Collect token budgets for manifest-declared active-context bundles."""

    records: list[ContextBundleBudgetRecord] = []
    for bundle in context_manifest.collect_context_bundles(plugins_dir):
        required_paths = [bundle.entrypoint, *bundle.required]
        required_tokens = sum(
            _path_tokens(bundle.plugin_root / relative_path)
            for relative_path in required_paths
            if relative_path
        )
        conditional_tokens = sum(
            _path_tokens(bundle.plugin_root / relative_path)
            for relative_path in bundle.conditional
        )
        estimated_tokens = required_tokens + conditional_tokens
        records.append(
            ContextBundleBudgetRecord(
                plugin=bundle.plugin,
                bundle=bundle.bundle,
                entrypoint=bundle.entrypoint,
                required=bundle.required,
                conditional=bundle.conditional,
                required_tokens=required_tokens,
                conditional_tokens=conditional_tokens,
                estimated_tokens=estimated_tokens,
                budget_tokens=bundle.budget_tokens,
                status=(
                    "WARN"
                    if bundle.budget_tokens and estimated_tokens > bundle.budget_tokens
                    else "OK"
                ),
            )
        )
    return records


def scan_prompt_budgets(
    plugins_dir: Path | str,
    *,
    config: PromptBudgetConfig | None = None,
) -> PromptBudgetReport:
    """Scan prompt files and aggregate warning-only budget status."""

    cfg = config or PromptBudgetConfig()
    file_records = collect_prompt_files(plugins_dir, config=cfg)
    hygiene_warnings = collect_hygiene_warnings(plugins_dir)
    bundle_records = collect_context_bundle_records(plugins_dir)
    plugin_records: dict[str, PluginBudgetRecord] = {}

    for plugin_name in sorted({record.plugin for record in file_records}):
        plugin_files = [
            record for record in file_records if record.plugin == plugin_name
        ]
        eager_tokens = sum(
            record.estimated_tokens
            for record in plugin_files
            if record.kind != "reference"
        )
        reference_tokens = sum(
            record.estimated_tokens
            for record in plugin_files
            if record.kind == "reference"
        )
        eager_byte_count = sum(
            record.byte_count for record in plugin_files if record.kind != "reference"
        )
        eager_line_count = sum(
            record.line_count for record in plugin_files if record.kind != "reference"
        )
        plugin_records[plugin_name] = PluginBudgetRecord(
            plugin=plugin_name,
            file_count=len(plugin_files),
            eager_tokens=eager_tokens,
            reference_tokens=reference_tokens,
            byte_count=eager_byte_count,
            line_count=eager_line_count,
            budget_tokens=cfg.eager_plugin_budget,
            status="WARN" if eager_tokens > cfg.eager_plugin_budget else "OK",
        )

    warning_count = sum(1 for record in file_records if record.status == "WARN")
    warning_count += sum(
        1 for record in plugin_records.values() if record.status == "WARN"
    )
    warning_count += sum(1 for record in bundle_records if record.status == "WARN")
    warning_count += len(hygiene_warnings)

    return PromptBudgetReport(
        file_records=file_records,
        plugin_records=plugin_records,
        bundle_records=bundle_records,
        hygiene_warnings=hygiene_warnings,
        warning_count=warning_count,
    )


def format_prompt_budget_report(report: PromptBudgetReport) -> str:
    """Format a compact, human-readable prompt budget report."""

    lines = ["Prompt Budget Report:"]
    warning_records = [
        record for record in report.file_records if record.status == "WARN"
    ]

    if warning_records:
        for record in sorted(
            warning_records,
            key=lambda item: (
                -item.estimated_tokens,
                item.plugin,
                str(item.relative_path),
            ),
        ):
            display_path = f"{record.plugin}/{record.relative_path.as_posix()}"
            lines.append(
                "  [WARN] "
                f"plugin={record.plugin} "
                f"kind={record.kind} "
                f"path={display_path} "
                f"estimated_tokens={record.estimated_tokens} "
                f"budget_tokens={record.budget_tokens} "
                f"bytes={record.byte_count} "
                f"lines={record.line_count} "
                f"status={record.status}"
            )
    else:
        lines.append("  [OK] All individual prompt files are within warning budgets")

    for warning in sorted(
        report.hygiene_warnings,
        key=lambda item: (
            item.plugin,
            str(item.relative_path),
            item.line,
            item.pattern,
        ),
    ):
        display_path = f"{warning.plugin}/{warning.relative_path.as_posix()}"
        lines.append(
            "  [WARN] "
            f"plugin={warning.plugin} "
            "kind=context-load-hygiene "
            f"path={display_path} "
            f"line={warning.line} "
            f"pattern={warning.pattern} "
            f"match={warning.match!r} "
            f"message={warning.message!r} "
            "status=WARN"
        )

    for plugin in sorted(report.plugin_records.values(), key=lambda item: item.plugin):
        if plugin.status != "WARN":
            continue
        lines.append(
            "  [WARN] "
            f"plugin={plugin.plugin} "
            "kind=eager-plugin-surface "
            f"path={plugin.plugin} "
            f"estimated_tokens={plugin.eager_tokens} "
            f"budget_tokens={plugin.budget_tokens} "
            f"bytes={plugin.byte_count} "
            f"lines={plugin.line_count} "
            f"status={plugin.status} "
            f"file_count={plugin.file_count} "
            f"reference_tokens={plugin.reference_tokens}"
        )

    for bundle in sorted(
        report.bundle_records,
        key=lambda item: (-item.estimated_tokens, item.plugin, item.bundle),
    ):
        if bundle.status != "WARN":
            continue
        lines.append(
            "  [WARN] "
            f"plugin={bundle.plugin} "
            "kind=context-bundle "
            f"bundle={bundle.bundle} "
            f"estimated_tokens={bundle.estimated_tokens} "
            f"budget_tokens={bundle.budget_tokens} "
            f"required_tokens={bundle.required_tokens} "
            f"conditional_tokens={bundle.conditional_tokens} "
            "status=WARN"
        )

    lines.append("")
    lines.append(
        "Prompt Budget Summary: "
        f"{len(report.file_records)} prompt files, "
        f"{report.warning_count} warnings, "
        f"{report.error_count} blocking errors"
    )
    lines.append(
        "  Note: tokens are estimated as ceil(characters / 4); references are lazy-loaded."
    )
    return "\n".join(lines)


def _file_record_to_dict(record: PromptFileRecord) -> dict[str, object]:
    return {
        "plugin": record.plugin,
        "kind": record.kind,
        "path": f"{record.plugin}/{record.relative_path.as_posix()}",
        "byte_count": record.byte_count,
        "line_count": record.line_count,
        "character_count": record.character_count,
        "estimated_tokens": record.estimated_tokens,
        "budget_tokens": record.budget_tokens,
        "status": record.status,
    }


def _plugin_record_to_dict(record: PluginBudgetRecord) -> dict[str, object]:
    return {
        "plugin": record.plugin,
        "file_count": record.file_count,
        "eager_tokens": record.eager_tokens,
        "reference_tokens": record.reference_tokens,
        "byte_count": record.byte_count,
        "line_count": record.line_count,
        "budget_tokens": record.budget_tokens,
        "status": record.status,
    }


def _hygiene_warning_to_dict(warning: ContextLoadHygieneWarning) -> dict[str, object]:
    return {
        "plugin": warning.plugin,
        "path": f"{warning.plugin}/{warning.relative_path.as_posix()}",
        "line": warning.line,
        "pattern": warning.pattern,
        "match": warning.match,
        "message": warning.message,
    }


def _bundle_record_to_dict(record: ContextBundleBudgetRecord) -> dict[str, object]:
    return {
        "plugin": record.plugin,
        "bundle": record.bundle,
        "entrypoint": record.entrypoint,
        "required": record.required,
        "conditional": record.conditional,
        "required_tokens": record.required_tokens,
        "conditional_tokens": record.conditional_tokens,
        "estimated_tokens": record.estimated_tokens,
        "budget_tokens": record.budget_tokens,
        "status": record.status,
    }


def format_prompt_budget_json(report: PromptBudgetReport) -> str:
    """Format prompt budget data as stable JSON for automation."""

    data = {
        "summary": {
            "prompt_files": len(report.file_records),
            "warnings": report.warning_count,
            "blocking_errors": report.error_count,
        },
        "files": [
            _file_record_to_dict(record)
            for record in sorted(
                report.file_records,
                key=lambda item: (item.plugin, str(item.relative_path)),
            )
        ],
        "plugins": [
            _plugin_record_to_dict(record)
            for record in sorted(
                report.plugin_records.values(), key=lambda item: item.plugin
            )
        ],
        "bundles": [
            _bundle_record_to_dict(record)
            for record in sorted(
                report.bundle_records,
                key=lambda item: (item.plugin, item.bundle),
            )
        ],
        "hygiene_warnings": [
            _hygiene_warning_to_dict(warning)
            for warning in sorted(
                report.hygiene_warnings,
                key=lambda item: (
                    item.plugin,
                    str(item.relative_path),
                    item.line,
                    item.pattern,
                ),
            )
        ],
    }
    return json.dumps(data, indent=2, sort_keys=True)


def _config_from_args(args: object) -> PromptBudgetConfig:
    file_budgets = DEFAULT_FILE_BUDGETS.copy()
    if args.max_skill_tokens is not None:
        file_budgets["skill"] = args.max_skill_tokens
    if args.max_reference_tokens is not None:
        file_budgets["reference"] = args.max_reference_tokens
    return PromptBudgetConfig(
        file_budgets=file_budgets,
        eager_plugin_budget=args.max_eager_plugin_tokens,
    )


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Report prompt-surface token budgets.")
    parser.add_argument(
        "--plugins-dir",
        default="plugins",
        help="Plugin source directory to scan.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of human-readable text.",
    )
    parser.add_argument(
        "--fail-on-warn",
        action="store_true",
        help="Exit non-zero when warnings are present.",
    )
    parser.add_argument(
        "--max-eager-plugin-tokens",
        type=int,
        default=DEFAULT_EAGER_PLUGIN_BUDGET,
        help="Warning budget for non-reference prompt-surface tokens per plugin.",
    )
    parser.add_argument(
        "--max-skill-tokens",
        type=int,
        help="Warning budget for individual skill files.",
    )
    parser.add_argument(
        "--max-reference-tokens",
        type=int,
        help="Warning budget for individual reference files.",
    )
    args = parser.parse_args(argv)

    report = scan_prompt_budgets(Path(args.plugins_dir), config=_config_from_args(args))
    if args.json:
        print(format_prompt_budget_json(report))
    else:
        print(format_prompt_budget_report(report))
    if args.fail_on_warn and report.warning_count:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
