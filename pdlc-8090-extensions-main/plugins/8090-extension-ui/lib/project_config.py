"""Project configuration for 8090 Software Factory.

URL parsing for 8090 project URLs.
Project identity is conversation-scoped (ephemeral) — there is no
persistent registry or "active project" concept.
"""

from __future__ import annotations

import re
from urllib.parse import urlparse

VALID_8090_HOSTS = frozenset(
    {
        "app.8090.ai",
        "factory.8090.ai",
        "www.8090.ai",
    }
)

_8090_MODULE_SEGMENTS = frozenset(
    {
        "planner",
        "refinery",
        "blueprints",
        "validator",
        "overview",
        "artifacts",
        "settings",
    }
)

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

# Additional path segments that appear after a UUID in project URLs
# (e.g. blueprints/{blueprint_uuid}).
_UUID_TRAIL_SEGMENTS = _8090_MODULE_SEGMENTS | {"common"}


def parse_8090_url(url: str) -> dict[str, str]:
    """Extract project info from an 8090 URL.

    Accepts:
      - ``https://app.8090.ai/{org}/{project}``
      - ``https://app.8090.ai/{org}/{project}/planner``
      - ``https://factory.8090.ai/project/{uuid}/common``
      - ``https://factory.8090.ai/project/{uuid}/planner``

    Returns:
        Dict with ``org``, ``project``, ``url`` (normalized), and
        ``project_id`` keys.  For UUID-style URLs ``org`` and ``project``
        are empty strings and ``project_id`` contains the UUID.
        For org/slug-style URLs ``project_id`` is an empty string.

    Raises:
        ValueError: If the URL does not match an expected 8090 pattern.
    """
    parsed = urlparse(url.strip())
    host = parsed.hostname or ""

    if host not in VALID_8090_HOSTS:
        raise ValueError(
            f"Not a recognized 8090 URL (host '{host}'). "
            f"Expected one of: {', '.join(sorted(VALID_8090_HOSTS))}"
        )

    segments = [s for s in parsed.path.strip("/").split("/") if s]

    # UUID-style: /project/{uuid}/...
    if (
        len(segments) >= 2
        and segments[0].lower() == "project"
        and _UUID_RE.match(segments[1])
    ):
        project_id = segments[1]
        normalized = f"https://factory.8090.ai/project/{project_id}"
        return {
            "org": "",
            "project": "",
            "project_id": project_id,
            "url": normalized,
        }

    # Org/slug-style: /{org}/{project}/...
    # Strip known trailing module segments, but only from position 2+
    while len(segments) > 2 and segments[-1].lower() in _8090_MODULE_SEGMENTS:
        segments.pop()

    if len(segments) < 2:
        raise ValueError(
            f"Cannot extract org/project from URL path '/{'/'.join(segments)}'. "
            "Expected format: https://app.8090.ai/{org}/{project}/..."
        )

    org = segments[0]
    project = segments[1]
    normalized = f"https://app.8090.ai/{org}/{project}"

    return {"org": org, "project": project, "project_id": "", "url": normalized}
