#!/usr/bin/env python3
"""Session bootstrap for the 8090 Software Factory skill.

Composes project_config, Cognito auth, and preflight into a single
initialization gate.  Run once per conversation before any REST
operation.

CLI usage::

    python3 lib/boot.py <url_or_uuid> [--auto-refresh]

Prints JSON to stdout.  Exit code 0 when ready, 1 otherwise.
"""

from __future__ import annotations

import json
import logging
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from preflight import PreflightResult, format_table, run_preflight
from project_config import parse_8090_url

logger = logging.getLogger(__name__)

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


@dataclass
class BootResult:
    """Aggregated result of the session bootstrap sequence.

    Attributes:
        project_id: The 8090 project UUID.
        project_url: Normalized project URL (empty for bare UUIDs).
        auth_status: ``"resolved"``, ``"expired"``, ``"not_found"``,
            or ``"error"``.
        auth_error: Human-readable message when auth_status is not
            ``"resolved"``.
        org_id: Organization UUID (enrichment, not a gate).
        preflight: Aggregated preflight probe results.
    """

    project_id: str
    project_url: str
    auth_status: str
    auth_error: str | None
    org_id: str
    preflight: PreflightResult | None

    @property
    def ready(self) -> bool:
        """True only when Cognito auth is resolved AND REST client preflight is GREEN."""
        return (
            self.auth_status == "resolved"
            and self.preflight is not None
            and self.preflight.pull_ready
        )


def _extract_project_id(url_or_uuid: str) -> tuple[str, str]:
    """Return ``(project_id, project_url)`` from a URL or bare UUID.

    Raises ``ValueError`` on invalid input.
    """
    stripped = url_or_uuid.strip()

    if _UUID_RE.match(stripped):
        return stripped, ""

    result = parse_8090_url(stripped)
    project_id = result.get("project_id", "")
    if not project_id:
        raise ValueError(
            f"URL parsed but no project UUID found: {stripped}. "
            "Org/slug-style URLs require a UUID."
        )
    return project_id, result.get("url", "")


def _resolve_cognito_token() -> str:
    """Resolve a Cognito token from ``pass``.

    Returns the token string.

    Raises:
        LookupError: If no Cognito token is found in ``pass``.
    """
    from pass_secrets import PassProvider
    from secret_provider import SecretNotFoundError

    provider = PassProvider(prefix="pdlc/8090")
    try:
        return provider.get("cognito_token")
    except SecretNotFoundError:
        raise LookupError(
            "No Cognito token found in pass. Run: "
            "plugins/8090-extension-ui/scripts/auth.py login"
        )


def _check_token_expiry(token: str, project_id: str) -> None:
    """Reject expired Cognito tokens at the gate.

    Raises:
        ValueError: If the token is expired.
    """
    from api_client_8090 import SoftwareFactoryClient

    client = SoftwareFactoryClient(token, project_id)
    if client.token_is_expired:
        raise ValueError(
            "Cognito token is expired. Run: "
            "plugins/8090-extension-ui/scripts/auth.py refresh"
        )


def _attempt_auto_refresh() -> bool:
    """Run ``auth.py refresh`` as a subprocess.

    Returns True if the refresh succeeded (exit code 0), False otherwise.
    Does NOT attempt ``auth.py login`` — that may require interactive input.
    """
    auth_script = Path(__file__).resolve().parent.parent / "scripts" / "auth.py"
    if not auth_script.exists():
        logger.warning("auth.py not found at %s", auth_script)
        return False
    try:
        result = subprocess.run(
            [sys.executable, str(auth_script), "refresh"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            logger.info("Token auto-refreshed successfully")
            return True
        logger.warning(
            "auth.py refresh failed (exit %d): %s", result.returncode, result.stderr
        )
        return False
    except (subprocess.TimeoutExpired, OSError) as exc:
        logger.warning("auth.py refresh error: %s", exc)
        return False


def _resolve_org_id(project_id: str, token: str = "") -> str:
    """Best-effort discovery of the organization_id for collab sync.

    Uses a Cognito token from ``pass`` to call ``GET /common/projects``.
    Returns empty string on any failure — org_id is enrichment, not a gate.
    """
    try:
        from api_client_8090 import SoftwareFactoryClient

        if not token:
            from pass_secrets import PassProvider
            from secret_provider import SecretNotFoundError

            provider = PassProvider(prefix="pdlc/8090")
            try:
                token = provider.get("cognito_token")
            except SecretNotFoundError:
                return ""

        client = SoftwareFactoryClient(token, project_id)
        if client.token_is_expired:
            return ""

        resp = client.get_project()
        if resp.ok:
            return resp.json().get("organization_id", "")
    except Exception as exc:
        logger.warning("org_id discovery failed: %s", exc)
    return ""


def boot(url_or_uuid: str, *, auto_refresh: bool = False) -> BootResult:
    """Run the full session bootstrap sequence.

    Args:
        url_or_uuid: An 8090 project URL or bare UUID.
        auto_refresh: When True and the token is expired, automatically
            run ``auth.py refresh`` before reporting failure.  Does not
            attempt ``auth.py login`` (missing tokens still require
            user intervention).

    Never raises -- all errors are captured into the returned
    :class:`BootResult` so the caller always gets a structured
    response.
    """
    project_id = ""
    project_url = ""
    auth_status = "error"
    auth_error: str | None = None
    org_id = ""
    preflight_result: PreflightResult | None = None

    try:
        project_id, project_url = _extract_project_id(url_or_uuid)
    except ValueError as exc:
        return BootResult(
            project_id="",
            project_url="",
            auth_status="error",
            auth_error=str(exc),
            org_id="",
            preflight=None,
        )

    try:
        token = _resolve_cognito_token()
        _check_token_expiry(token, project_id)
        auth_status = "resolved"
        auth_error = None
    except LookupError as exc:
        auth_status = "not_found"
        auth_error = str(exc)
    except ValueError as exc:
        if auto_refresh and _attempt_auto_refresh():
            try:
                token = _resolve_cognito_token()
                _check_token_expiry(token, project_id)
                auth_status = "resolved"
                auth_error = None
            except (LookupError, ValueError, Exception) as retry_exc:
                auth_status = "expired"
                auth_error = (
                    f"Auto-refresh succeeded but token still invalid: {retry_exc}"
                )
        else:
            auth_status = "expired"
            auth_error = str(exc)
    except Exception as exc:
        auth_status = "error"
        auth_error = f"Auth resolution failed: {exc}"

    if auth_status == "resolved" and project_id:
        org_id = _resolve_org_id(project_id, token)

    if auth_status == "resolved":
        try:
            preflight_result = run_preflight()
        except Exception as exc:
            logger.warning("Preflight failed: %s", exc)

    return BootResult(
        project_id=project_id,
        project_url=project_url,
        auth_status=auth_status,
        auth_error=auth_error,
        org_id=org_id,
        preflight=preflight_result,
    )


def _result_to_json(result: BootResult) -> dict:
    """Serialize a BootResult to a JSON-compatible dict."""
    data: dict = {
        "project_id": result.project_id,
        "project_url": result.project_url,
        "auth_status": result.auth_status,
        "auth_error": result.auth_error,
        "org_id": result.org_id,
        "ready": result.ready,
    }
    if result.preflight is not None:
        data["preflight_table"] = format_table(result.preflight)
        data["pull_ready"] = result.preflight.pull_ready
        data["push_ready"] = result.preflight.push_ready
    else:
        data["preflight_table"] = ""
        data["pull_ready"] = False
        data["push_ready"] = False
    return data


def main() -> None:
    """CLI entry point: ``python3 boot.py <url_or_uuid> [--auto-refresh]``."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}

    if not args:
        print(
            json.dumps(
                {"error": "Usage: python3 boot.py <url_or_uuid> [--auto-refresh]"}
            ),
            file=sys.stderr,
        )
        sys.exit(2)

    result = boot(args[0], auto_refresh="--auto-refresh" in flags)
    print(json.dumps(_result_to_json(result), indent=2))
    sys.exit(0 if result.ready else 1)


if __name__ == "__main__":
    main()
