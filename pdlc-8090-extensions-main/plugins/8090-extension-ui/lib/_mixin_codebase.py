"""Codebase repository CRUD — connect/inspect/reindex the GitHub repo
attached to a project.

The plugin previously had no client coverage of this surface. Live UI
v0.35.3 uses ``/common/codebase/...`` endpoints with ``project_id`` as
a query parameter (and also in POST/PUT bodies). All write verbs that
mutate the repository connection are PUT (PATCH/POST on the same
resource path return 405), so this mixin sticks to PUT for updates.

PR linkage at ``/v2/project/{pid}/work-orders/{wo_id}/github-linkage/prs``
is read-only — see :class:`WorkOrdersMixin` for the read accessor and
:meth:`link_pull_request`/:meth:`unlink_pull_request` for the explicit
``NotImplementedError`` shims that point at the GitHub-webhook flow.
"""

from __future__ import annotations

import urllib.parse
from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


_REPO_NAME_RE = "owner/repo"


def _validate_repo_name(name: str) -> None:
    """Validate that *name* is a non-empty ``owner/repo`` slug.

    Centralized so :meth:`CodebaseMixin.connect_repository` and
    :meth:`CodebaseMixin.update_repository` enforce the exact same
    contract — the server returns the same HTTP 422 for either entry
    point, but the original update path only checked for ``"/"`` and
    let through values like ``"/repo"`` or ``"owner/"`` that the
    server then rejected with a less actionable message.
    """
    if not isinstance(name, str) or not name:
        raise ValueError(
            f"Repository name must be in format {_REPO_NAME_RE!r}, "
            f"got {name!r}"
        )
    if "/" not in name:
        raise ValueError(
            f"Repository name must be in format {_REPO_NAME_RE!r}, "
            f"got {name!r}"
        )
    owner, repo = name.split("/", 1)
    if not owner or not repo or "/" in repo:
        raise ValueError(
            f"Repository name must be in format {_REPO_NAME_RE!r}, "
            f"got {name!r}"
        )


class CodebaseMixin(_MixinBase):
    """Codebase repository connection management.

    Endpoints (all under ``/common/codebase/...``, all
    ``project_id``-scoped via query string):

      GET  /repository                  — get connected repo
      POST /repository                  — connect a new repo
      PUT  /repository/{repo_id}        — update connected repo (full PUT)
      POST /repository/{repo_id}/reindex — force re-index
      GET  /setup-state                 — get current setup-state machine value
    """

    def get_repository(self) -> ApiResponse:
        """Get the GitHub repository connected to this project.

        ``GET /common/codebase/repository?project_id={pid}`` returns
        ``{id, project_id, name (owner/repo), url
        (https://github.com/...), branch (default branch tracked),
        current_task (Celery task object — recent indexing task with
        kwargs/state)}``.
        """
        qs = urllib.parse.urlencode({"project_id": self._project_id})
        url = f"{API_BASE}/common/codebase/repository?{qs}"
        return self._request("GET", url)

    def get_setup_state(self) -> ApiResponse:
        """Get the codebase setup-state machine value.

        ``GET /common/codebase/setup-state?project_id={pid}`` returns
        ``{setup_state, repository}`` — the state plus the same repo
        object as :meth:`get_repository`. Use this single call when
        you need both the state and the identity (it saves a GET).

        Observed ``setup_state`` values: ``repository_connected``.
        Other states exist (``no_repository``, indexing-in-progress
        states) but were not exercised at capture time.
        """
        qs = urllib.parse.urlencode({"project_id": self._project_id})
        url = f"{API_BASE}/common/codebase/setup-state?{qs}"
        return self._request("GET", url)

    def connect_repository(self, name: str) -> ApiResponse:
        """Connect a GitHub repository to this project.

        ``POST /common/codebase/repository?project_id={pid}`` with
        body ``{name, project_id}``.

        Args:
            name: Repository slug in ``owner/repo`` format. The
                server enforces this format and rejects with HTTP
                422 ``Repository name must be in format owner/repo``
                for malformed values; the plugin pre-validates and
                raises :class:`ValueError` before issuing the call.

        Note:
            The ``project_id`` is required in BOTH the query string
            and the body — the server reads it from the body. The
            query duplicate matches the live UI's behavior and is
            kept for parity.
        """
        _validate_repo_name(name)
        qs = urllib.parse.urlencode({"project_id": self._project_id})
        url = f"{API_BASE}/common/codebase/repository?{qs}"
        body = {"name": name, "project_id": self._project_id}
        return self._request("POST", url, body)

    def update_repository(
        self,
        repo_id: str,
        *,
        name: str | None = None,
        branch: str | None = None,
    ) -> ApiResponse:
        """Update the connected repository (merge-style PUT).

        ``PUT /common/codebase/repository/{repo_id}?project_id={pid}``.

        IMPORTANT: This endpoint uses **PUT**, not PATCH (server
        returns 405 on PATCH/POST/DELETE for this resource path).
        Server is **merge-style** PUT (verified 2026-05-08 against
        v0.35.3): unspecified fields are preserved, only the keys
        present in the request body are updated. Probe capture:
        ``.agents/work/20260508_1518-repo-put-probe.json``.

        The plugin enforces a closed allow-list (``name`` and
        ``branch`` only) — extra kwargs raise :class:`TypeError`.
        The previous ``**fields`` pass-through was removed in the
        v0.35.3 alignment pass after the probe confirmed the schema
        is closed enough to enforce.

        Args:
            repo_id: UUID of the repository connection.
            name: New ``owner/repo`` slug (validated format).
            branch: New tracked branch.

        Raises:
            ValueError: When neither ``name`` nor ``branch`` is
                provided.
            ValueError: When ``name`` does not match ``owner/repo``.

        Note:
            If renaming to a slug that already has an org-level
            connection, the server may transparently re-bind the
            project to the existing connection rather than creating
            a duplicate. The response body's ``message`` field reads
            ``"Switched to existing repository"`` in that case
            (vs. ``null`` for normal updates). Inspect the response
            ``message`` field if rename-vs-rebind disambiguation
            matters to the caller.
        """
        body: dict = {}
        if name is not None:
            _validate_repo_name(name)
            body["name"] = name
        if branch is not None:
            body["branch"] = branch
        if not body:
            raise ValueError(
                "update_repository requires at least one of "
                "name= or branch="
            )
        qs = urllib.parse.urlencode({"project_id": self._project_id})
        url = f"{API_BASE}/common/codebase/repository/{repo_id}?{qs}"
        return self._request("PUT", url, body)

    def reindex_repository(self, repo_id: str) -> ApiResponse:
        """Force a re-index of the repository.

        ``POST /common/codebase/repository/{repo_id}/reindex?project_id={pid}``
        returns 200 with task acceptance. The triggered async
        indexing task becomes visible in ``current_task`` on the
        next :meth:`get_repository` call.

        Note:
            Mock this in tests; do not invoke as part of API
            discovery. It triggers a real backend job.
        """
        qs = urllib.parse.urlencode({"project_id": self._project_id})
        url = (
            f"{API_BASE}/common/codebase/repository/{repo_id}/reindex?{qs}"
        )
        return self._request("POST", url, {})
