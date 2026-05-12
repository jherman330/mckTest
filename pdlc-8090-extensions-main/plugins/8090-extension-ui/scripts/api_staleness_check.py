#!/usr/bin/env python3
"""API staleness check for the 8090 Software Factory plugin.

Compares the plugin's current API-tracking version against the API version
recorded when the contract was last verified via Playwright reverse
engineering.  The public changelog is fetched only for context because the
release notes can lag the actual API version.

If the verification file does not exist it is created with the current
time, establishing a baseline for future checks.

Usage:
    python3 scripts/api_staleness_check.py
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from _shared import ensure_lib_on_path

ensure_lib_on_path()
from ssl_context import SSL_CONTEXT  # noqa: E402

CHANGELOG_URL = "https://www.8090.ai/docs/resources/changelog"

_PLUGIN_DIR = Path(__file__).resolve().parent.parent
STATE_FILE = _PLUGIN_DIR / ".api-verified-at.json"
PYPROJECT_FILE = _PLUGIN_DIR / "pyproject.toml"

_RELEASE_DATE_RE = re.compile(
    r"Release\s+date:\s*(\w+)\s+(\d{1,2})\w{0,2},?\s+(\d{4})", re.IGNORECASE
)
_RELEASE_DATE_MONTH_ONLY_RE = re.compile(
    r"Release\s+date:\s*(\w+)\s+(\d{4})", re.IGNORECASE
)
_VERSION_RE = re.compile(r"Version\s+(\d+\.\d+\.\d+)", re.IGNORECASE)

_MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}


def read_project_version(path: Path = PYPROJECT_FILE) -> str:
    """Return the plugin/API version from pyproject.toml, or 'unknown'."""
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return "unknown"
    version = data.get("project", {}).get("version")
    return version if isinstance(version, str) and version else "unknown"


CURRENT_API_VERSION = read_project_version()


def parse_version(version: str) -> tuple[int, int, int] | None:
    """Parse a semver-ish 8090 API version into a comparable tuple."""
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version.strip())
    if not match:
        return None
    return (
        int(match.group(1)),
        int(match.group(2)),
        int(match.group(3)),
    )


def is_newer_version(candidate: str, baseline: str) -> bool:
    """Return True when candidate is a known version newer than baseline."""
    candidate_version = parse_version(candidate)
    baseline_version = parse_version(baseline)
    return bool(
        candidate_version is not None
        and baseline_version is not None
        and candidate_version > baseline_version
    )


def parse_release_dates(content: str) -> list[datetime]:
    """Extract release dates from changelog content.

    Handles both ``Month Day, Year`` and ``Month Year`` formats.
    All returned datetimes are UTC.
    """
    dates: list[datetime] = []
    for match in _RELEASE_DATE_RE.finditer(content):
        month_name, day_str, year_str = match.groups()
        month = _MONTHS.get(month_name.lower())
        if month is None:
            continue
        dates.append(datetime(int(year_str), month, int(day_str), tzinfo=timezone.utc))
    for match in _RELEASE_DATE_MONTH_ONLY_RE.finditer(content):
        month_name, year_str = match.groups()
        month = _MONTHS.get(month_name.lower())
        if month is None:
            continue
        candidate = datetime(int(year_str), month, 1, tzinfo=timezone.utc)
        if candidate not in dates:
            dates.append(candidate)

    dates.sort(reverse=True)
    return dates


def read_state(path: Path) -> dict | None:
    """Load the verification state file.  Returns None when missing/corrupt."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return None
    if "verified_at" not in data:
        return None
    return data


def write_state(
    path: Path,
    verified_at: datetime,
    changelog_version: str,
    api_version: str = CURRENT_API_VERSION,
) -> dict:
    """Write a new verification state file and return its contents."""
    payload = {
        "verified_at": verified_at.isoformat(),
        "api_version_at_verification": api_version,
        "changelog_version_at_verification": changelog_version,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def fetch_changelog(url: str = CHANGELOG_URL, timeout: int = 15) -> str | None:
    """Fetch changelog content.  Returns None on any network failure."""
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "pdlc-staleness-check/1.0"}
        )
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CONTEXT) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError, TimeoutError):
        return None


def extract_latest_version(content: str) -> str:
    """Return the first version string found in the changelog, or 'unknown'."""
    match = _VERSION_RE.search(content)
    return match.group(1) if match else "unknown"


def check_staleness(
    state_path: Path = STATE_FILE,
    changelog_url: str = CHANGELOG_URL,
) -> int:
    """Run the staleness check.  Returns 0 (fresh) or 1 (stale)."""
    state = read_state(state_path)

    if state is None:
        content = fetch_changelog(changelog_url)
        version = extract_latest_version(content) if content else "unknown"
        now = datetime.now(timezone.utc)
        write_state(state_path, now, version)
        print(
            f"No verification record found. Created {state_path.name} "
            f"with timestamp {now.isoformat()}."
        )
        print(
            "Baseline established — run this check again after the next API version change."
        )
        return 0

    verified_at_str = state["verified_at"]
    try:
        verified_at = datetime.fromisoformat(verified_at_str)
    except ValueError:
        print(
            f"ERROR: Could not parse verified_at timestamp: {verified_at_str}",
            file=sys.stderr,
        )
        return 1

    if verified_at.tzinfo is None:
        verified_at = verified_at.replace(tzinfo=timezone.utc)

    content = fetch_changelog(changelog_url)
    if content is None:
        print("Could not fetch changelog (network error). Assuming API is not stale.")
        return 0

    latest_version = extract_latest_version(content)
    verified_api_version = state.get(
        "api_version_at_verification",
        state.get("changelog_version_at_verification", "unknown"),
    )

    if not is_newer_version(CURRENT_API_VERSION, verified_api_version):
        release_dates = parse_release_dates(content)
        latest_release = release_dates[0] if release_dates else None
        release_context = (
            f"Latest changelog release: {latest_release.strftime('%Y-%m-%d')} "
            f"(v{latest_version})"
            if latest_release
            else f"Latest changelog version: v{latest_version}"
        )
        print(
            f"API contract is FRESH. Last verified: {verified_at_str} | "
            f"Verified API: v{verified_api_version} | "
            f"Current API: v{CURRENT_API_VERSION} | "
            f"{release_context}"
        )
        return 0

    print("=" * 70)
    print("  API VERSION UPDATE AVAILABLE")
    print("=" * 70)
    print()
    print(f"  Verified API:         v{verified_api_version} ({verified_at_str})")
    print(f"  Current API:          v{CURRENT_API_VERSION}")
    print(f"  Latest release notes: v{latest_version}")
    print()
    print("  A newer 8090 API version exists.  You can:")
    print()
    print("    1. CONTINUE — use the current plugin version as-is.")
    print("       The existing API contract is likely still compatible.")
    print()
    print("    2. UPDATE  — pull the latest plugin repo code:")
    print()
    print("         cd <plugin-repo> && git pull")
    print()
    print("       If no update is available yet, contact the plugin")
    print("       maintainer to verify the new API version.")
    print()
    print("  To reset the staleness baseline (accept current version):")
    print(f"    rm {state_path}")
    print("  Do NOT commit this deletion.")
    print("=" * 70)
    return 1


CRITICAL_ENDPOINTS = [
    ("GET", "/v2/project/{pid}/blueprints/document/{bid}"),
    ("POST", "/v2/project/{pid}/blueprints/document/save"),
    ("POST", "/v2/project/{pid}/requirements/document/save"),
]

EXPECTED_METHODS: dict[str, set[str]] = {
    "/v2/project/{pid}/blueprints/document/{bid}": {"GET"},
    "/v2/project/{pid}/blueprints/document/save": {"POST"},
    "/v2/project/{pid}/requirements/document/save": {"POST"},
}


def probe_endpoints(
    api_base: str,
    project_id: str,
    token: str,
) -> int:
    """Run OPTIONS probes against critical endpoints.

    Returns:
        0 — all probes succeeded and matched expectations.
        2 — at least one probe completed with a method mismatch.
        3 — no probes completed successfully (network/transport failure).
            Distinguishes "API is reachable and behaving" from "we can't
            tell because we couldn't reach the API". CI should treat
            rc=3 as inconclusive, not as a passing check.

    Uses ``urllib.request`` directly instead of ``api_client_8090``
    because this is a lightweight diagnostic that must work even when
    the client module is misconfigured or the API contract has changed.
    Keeping it standalone avoids circular dependencies with the very
    module whose assumptions we are validating.
    """
    import urllib.request

    mismatches = []
    probed_count = 0
    total_count = len(CRITICAL_ENDPOINTS)
    for expected_method, path_template in CRITICAL_ENDPOINTS:
        path = path_template.replace("{pid}", project_id).replace(
            "{bid}", "00000000-0000-0000-0000-000000000000"
        )
        url = f"{api_base}{path}"
        try:
            req = urllib.request.Request(
                url,
                method="OPTIONS",
                headers={
                    "Authorization": f"Bearer {token}",
                    "User-Agent": "pdlc-staleness-probe/1.0",
                },
            )
            with urllib.request.urlopen(req, timeout=10, context=SSL_CONTEXT) as resp:
                allow = resp.headers.get("Allow", "")
                allowed_methods = {m.strip().upper() for m in allow.split(",")}
            probed_count += 1
        except urllib.error.HTTPError as e:
            allow = e.headers.get("Allow", "") if e.headers else ""
            allowed_methods = {m.strip().upper() for m in allow.split(",") if m.strip()}
            probed_count += 1
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            print(f"  WARN: Could not probe {path} ({type(exc).__name__})")
            continue

        expected = EXPECTED_METHODS.get(path_template, set())
        if expected and not expected.issubset(allowed_methods) and allowed_methods:
            mismatches.append(
                f"  {path_template}: expected {expected_method} in Allow, got {allow!r}"
            )

    if mismatches:
        print("=" * 70)
        print("  ENDPOINT METHOD MISMATCH DETECTED")
        print("=" * 70)
        for m in mismatches:
            print(m)
        print()
        print("  The API server does not allow methods that this plugin expects.")
        print("  Update the plugin or verify the API version.")
        print("=" * 70)
        return 2

    if probed_count == 0:
        print("=" * 70)
        print("  PROBE INCONCLUSIVE — could not reach API")
        print("=" * 70)
        print(
            f"  0 of {total_count} endpoints responded. "
            "Check network/auth before treating this as a passing check."
        )
        print("=" * 70)
        return 3

    if probed_count < total_count:
        print(f"  NOTE: {probed_count}/{total_count} endpoints probed successfully.")
    return 0


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="8090 API staleness check")
    parser.add_argument(
        "--probe",
        action="store_true",
        help="Run OPTIONS probes against critical endpoints (requires token + project)",
    )
    parser.add_argument("--api-base", default=None, help="API base URL override")
    parser.add_argument("--project-id", default=None)
    parser.add_argument("--token", default=None)
    args = parser.parse_args(argv)

    rc = check_staleness()
    if rc != 0:
        return rc

    if args.probe:
        api_base = args.api_base
        if not api_base:
            try:
                ensure_lib_on_path()
                from api_client_8090 import API_BASE  # noqa: F811

                api_base = API_BASE
            except ImportError:
                print("ERROR: Cannot determine API base URL.", file=sys.stderr)
                return 1
        project_id = args.project_id or ""
        token = args.token or ""
        if not project_id or not token:
            print(
                "WARN: --probe requires --project-id and --token. Skipping probes.",
                file=sys.stderr,
            )
            return 0
        return probe_endpoints(api_base, project_id, token)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
