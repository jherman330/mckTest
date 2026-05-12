#!/usr/bin/env python3
"""Preflight dependency checks for the 8090 Software Factory skill."""

from __future__ import annotations

import logging
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ProbeStatus(str, Enum):
    """Status value for a single dependency probe."""

    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


@dataclass
class ProbeResult:
    """Result of a single dependency probe.

    Args:
        name: Human-readable dependency name.
        status: Probe status (GREEN, YELLOW, RED).
        detail: Diagnostic detail shown to the user.
    """

    name: str
    status: ProbeStatus
    detail: str


@dataclass
class PreflightResult:
    """Aggregated preflight outcome for all dependency probes.

    Args:
        probes: Ordered probe results for REST Client, Playwright, and Git.
    """

    probes: list[ProbeResult]

    def _status_for(self, dependency: str) -> ProbeStatus:
        aliases = {
            "rest_client": {"rest_client", "rest client", "cognito"},
            "playwright": {"playwright"},
            "git": {"git", "git cli"},
        }
        accepted_names = aliases.get(dependency, set())
        for probe in self.probes:
            if probe.name.strip().lower() in accepted_names:
                return probe.status
        return ProbeStatus.RED

    @property
    def pull_ready(self) -> bool:
        """Whether pull is ready (REST client is GREEN)."""
        return self._status_for("rest_client") == ProbeStatus.GREEN

    @property
    def push_ready(self) -> bool:
        """Whether push is ready (data access + Git are GREEN)."""
        return self.pull_ready and self._status_for("git") == ProbeStatus.GREEN

    @property
    def push_degraded(self) -> bool:
        """Whether push is ready but Playwright is not GREEN."""
        return self.push_ready and self._status_for("playwright") != ProbeStatus.GREEN


def _default_probe(name: str) -> ProbeResult:
    """Return the default RED probe result for an unconfigured dependency."""
    return ProbeResult(name=name, status=ProbeStatus.RED, detail="not configured")


def _default_rest_client_probe() -> ProbeResult:
    """Check if a Cognito token is available for REST client operations."""
    try:
        from secret_provider import SecretNotFoundError

        try:
            from pass_secrets import PassProvider

            provider = PassProvider(prefix="pdlc/8090")
            token = provider.get("cognito_token")
        except (SecretNotFoundError, FileNotFoundError, OSError):
            return ProbeResult(
                name="REST Client",
                status=ProbeStatus.YELLOW,
                detail="No Cognito token in pass (run auth.py login)",
            )

        from api_client_8090 import SoftwareFactoryClient

        client = SoftwareFactoryClient(token)
        if client.token_is_expired:
            return ProbeResult(
                name="REST Client",
                status=ProbeStatus.YELLOW,
                detail="Cognito token expired (run auth.py refresh)",
            )

        return ProbeResult(
            name="REST Client",
            status=ProbeStatus.GREEN,
            detail="Cognito token available",
        )
    except Exception as exc:
        return ProbeResult(
            name="REST Client",
            status=ProbeStatus.YELLOW,
            detail=f"check failed: {exc}",
        )


def _default_git_probe() -> ProbeResult:
    """Check if git is available and we're inside a work tree."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return ProbeResult(
                name="Git",
                status=ProbeStatus.GREEN,
                detail="inside git work tree",
            )
        return ProbeResult(
            name="Git",
            status=ProbeStatus.RED,
            detail="not inside a git repository",
        )
    except FileNotFoundError:
        return ProbeResult(
            name="Git",
            status=ProbeStatus.RED,
            detail="git binary not found",
        )
    except subprocess.TimeoutExpired:
        return ProbeResult(
            name="Git",
            status=ProbeStatus.YELLOW,
            detail="git command timed out",
        )
    except Exception as exc:
        return ProbeResult(
            name="Git",
            status=ProbeStatus.RED,
            detail=f"git check failed: {exc}",
        )


def run_preflight(
    probe_callables: dict[str, Callable[[], ProbeResult]] | None = None,
) -> PreflightResult:
    """Run dependency probes and return an aggregated preflight result.

    Args:
        probe_callables: Optional injectable probes keyed by
            ``rest_client``, ``playwright``, and ``git``.

    Returns:
        A ``PreflightResult`` containing all probe outputs.
    """

    probe_callables = probe_callables or {}
    probe_order = [
        ("rest_client", "REST Client"),
        ("playwright", "Playwright"),
        ("git", "Git"),
    ]

    builtin_defaults: dict[str, Callable[[], ProbeResult]] = {
        "rest_client": _default_rest_client_probe,
        "git": _default_git_probe,
    }

    results: list[ProbeResult] = []
    for key, default_name in probe_order:
        probe = probe_callables.get(key) or builtin_defaults.get(key)
        if probe is None:
            results.append(_default_probe(default_name))
            continue

        try:
            results.append(probe())
        except Exception as exc:  # pragma: no cover - defensive fallback
            fallback_status = (
                ProbeStatus.YELLOW if key == "playwright" else ProbeStatus.RED
            )
            results.append(
                ProbeResult(
                    name=default_name,
                    status=fallback_status,
                    detail=f"probe failed: {exc}",
                )
            )

    return PreflightResult(probes=results)


def format_table(result: PreflightResult) -> str:
    """Format a preflight result as a markdown status table.

    Args:
        result: The aggregated preflight result.

    Returns:
        A markdown table followed by pull/push readiness lines.
    """

    lines = [
        "| Dependency | Status | Detail |",
        "|------------|--------|--------|",
    ]
    for probe in result.probes:
        lines.append(f"| {probe.name} | {probe.status.value} | {probe.detail} |")

    pull_status = "READY" if result.pull_ready else "BLOCKED"
    if not result.push_ready:
        push_status = "BLOCKED"
    elif result.push_degraded:
        push_status = "DEGRADED"
    else:
        push_status = "READY"

    lines.extend(["", f"Pull: {pull_status}", f"Push: {push_status}"])

    cap_lines = _capability_summary()
    if cap_lines:
        lines.extend(["", ""] + cap_lines)

    return "\n".join(lines)


def _capability_summary() -> list[str]:
    """Build a Write Capabilities summary from the API client registry.

    Returns an empty list if the import fails (e.g., missing dep).
    """
    try:
        from api_client_8090 import SoftwareFactoryClient
    except ImportError:
        return []

    write_caps = [
        cap
        for cap in SoftwareFactoryClient.list_capabilities()
        if cap["operation"] == "write"
    ]
    if not write_caps:
        return []

    lines = [
        "Write Capabilities (REST client — api_client_8090.py):",
        "| Module | Method | Description |",
        "|--------|--------|-------------|",
    ]
    for cap in write_caps:
        lines.append(f"| {cap['module']} | {cap['method']}() | {cap['doc']} |")
    return lines
