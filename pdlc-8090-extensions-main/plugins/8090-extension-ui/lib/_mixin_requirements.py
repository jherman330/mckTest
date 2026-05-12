from __future__ import annotations

import json
import urllib.parse
from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE
from prosemirror import markdown_to_prosemirror_doc

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


class RequirementsMixin(_MixinBase):
    def get_requirement(self, document_id: str) -> ApiResponse:
        """Read a requirement document.

        The response's top-level ``id`` field is the ``version_id``
        needed for :meth:`save_requirement`. This is NOT the
        ``version_id`` field in the response (if one exists).
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/document?{urllib.parse.urlencode({'requirements_document_id': document_id})}"
        )
        return self._request("GET", url)

    def get_requirement_version_id(self, document_id: str) -> str | None:
        """Fetch the version_id needed for :meth:`save_requirement`.

        The 8090 API has a naming mismatch: what ``save_requirement``
        calls ``version_id`` is the top-level ``id`` field from the
        GET response (there is no field literally called ``version_id``
        in that response).

        Returns:
            The version id string, or ``None`` if the GET request fails.
        """
        resp = self.get_requirement(document_id)
        if not resp.ok:
            return None
        return resp.json()["id"]

    def save_requirement(
        self,
        document_id: str,
        version_id: str | None = None,
        markdown: str = "",
        *,
        verify: bool = False,
        force_new_version: bool = False,
    ) -> ApiResponse:
        """Save a requirement document.

        Args:
            document_id: The requirements document UUID.
            version_id: The ``id`` field from :meth:`get_requirement`
                response (NOT the ``version_id`` field). If ``None``,
                it is auto-fetched via :meth:`get_requirement_version_id`.
            markdown: Full markdown content (replaces entire document).
            verify: If ``True``, read back the document after saving and
                attach a ``_verify_warning`` key if the stored content
                does not match the first 200 characters of *markdown*.
            force_new_version: If ``True``, the server creates a new
                version snapshot (``version_number`` increments and a
                fresh ``version_id`` is returned). If ``False``
                (default), the save is in-place under the same
                ``version_id``. The "Create Version" button in the UI
                and the restore-version flow both pass ``True``.

        Note:
            ``content_prosemirror`` must be a JSON **string**
            (double-serialized), not a JSON object. This method
            handles the serialization automatically.

            The server-side ``/document/save`` endpoint **silently
            ignores** ``save_source`` and ``agent_name`` body fields —
            attribution always comes from the JWT subject
            (``actor_type='user'``). There is no mechanism here to
            mark a save as agent-driven; if agent attribution is
            needed, use the work-order operations envelope instead.
        """
        if version_id is None:
            version_id = self.get_requirement_version_id(document_id)
            if version_id is None:
                return self._make_response(
                    502,
                    json.dumps(
                        {
                            "error": f"Failed to auto-fetch version_id for requirement {document_id}"
                        }
                    ),
                    recovery_hint=(
                        "Could not resolve version_id — the GET requirement "
                        "request failed. Pass version_id explicitly or check "
                        "that the document exists."
                    ),
                )
        url = f"{API_BASE}/v2/project/{self._project_id}/requirements/document/save"
        if force_new_version:
            url = f"{url}?force_new_version=true"
        doc = markdown_to_prosemirror_doc(markdown)
        prosemirror_str = json.dumps(doc)
        body = {
            "version_id": version_id,
            "requirements_document_id": document_id,
            "content_markdown": markdown,
            "content_prosemirror": prosemirror_str,
        }
        resp = self._request("POST", url, body)

        if verify and resp.ok:
            resp = self._verify_write_readback(
                resp,
                document_id,
                self.get_requirement,
                "content_markdown",
                markdown,
                entity_label="requirement",
            )
        return resp

    def list_requirements_tree(self) -> ApiResponse:
        """List the requirements document tree."""
        url = f"{API_BASE}/v2/project/{self._project_id}/requirements/document/tree"
        return self._request("GET", url)

    def get_requirement_version_body(
        self,
        document_id: str,
        version_number: int,
    ) -> ApiResponse:
        """Read a historical requirement version's full body.

        Args:
            document_id: Requirements document UUID.
            version_number: Integer version number (1-based).

        Returns:
            Same shape as :meth:`get_requirement` (id, version_number,
            content_markdown, content_prosemirror, ...) — but for the
            requested historical version rather than current.

        Note:
            This is the first half of the restore-version flow. To
            restore, fetch the historical body with this method, then
            call ``save_requirement(..., force_new_version=True)`` with
            the fetched markdown and the current latest ``version_id``.
            See :meth:`restore_requirement_version`.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/document?{urllib.parse.urlencode({'requirements_document_id': document_id, 'version': version_number})}"
        )
        return self._request("GET", url)

    def restore_requirement_version(
        self,
        document_id: str,
        version_number: int,
    ) -> ApiResponse:
        """Restore a requirement document to a historical version.

        Implemented as a two-step client orchestration because the
        server has no dedicated ``/restore`` endpoint:

        1. GET the historical version body via
           :meth:`get_requirement_version_body`.
        2. POST :meth:`save_requirement` with the fetched markdown and
           ``force_new_version=True`` against the current latest
           ``version_id`` (auto-fetched).

        The result is a new ``version_number`` whose body matches the
        requested historical version.

        Args:
            document_id: Requirements document UUID.
            version_number: Integer version number to restore.

        Returns:
            The :meth:`save_requirement` response on success, or a 502
            with a recovery hint if the historical fetch fails.
        """
        body_resp = self.get_requirement_version_body(document_id, version_number)
        if not body_resp.ok:
            return self._make_response(
                502,
                json.dumps(
                    {
                        "error": (
                            f"Failed to fetch version {version_number} body "
                            f"for requirement {document_id}"
                        )
                    }
                ),
                recovery_hint=(
                    "restore_requirement_version: the GET ?version=N call "
                    "failed. Verify the version exists via list_requirement_versions."
                ),
            )
        historical = body_resp.json()
        return self.save_requirement(
            document_id=document_id,
            markdown=historical["content_markdown"],
            force_new_version=True,
        )

    def create_named_requirement_version(
        self,
        document_id: str,
        markdown: str,
        version_name: str,
    ) -> ApiResponse:
        """Create a new named version snapshot for a requirement.

        Two-step orchestration: ``save_requirement(..., force_new_version=True)``
        followed by :meth:`rename_requirement_version` against the new
        version_number. The new version's content matches *markdown*.

        Args:
            document_id: Requirements document UUID.
            markdown: Full markdown content for the new version.
            version_name: Non-empty human-readable name (the server
                rejects empty strings with 422).

        Returns:
            The :meth:`rename_requirement_version` response on success,
            or the upstream save error if the snapshot creation fails.
        """
        if not version_name:
            raise ValueError(
                "version_name must be a non-empty string — the server "
                "rejects empty/null names with 422."
            )
        save_resp = self.save_requirement(
            document_id=document_id,
            markdown=markdown,
            force_new_version=True,
        )
        if not save_resp.ok:
            return save_resp
        new_version = save_resp.json()
        version_number = new_version.get("version_number")
        if version_number is None:
            list_resp = self.list_requirement_versions(document_id)
            if not list_resp.ok:
                return list_resp
            versions = list_resp.json().get("versions", [])
            if not versions:
                return self._make_response(
                    502,
                    json.dumps(
                        {
                            "error": (
                                "create_named_requirement_version: save "
                                "succeeded but could not resolve the new "
                                "version_number for renaming."
                            )
                        }
                    ),
                )
            version_number = max(v["version_number"] for v in versions)
        return self.rename_requirement_version(
            document_id, version_number, version_name
        )

    def get_refinery_versions(self) -> ApiResponse:
        """Get refinery version information for the project."""
        url = f"{API_BASE}/refinery/versions?{urllib.parse.urlencode({'project_id': self._project_id})}"
        return self._request("GET", url)

    def list_requirement_versions(self, document_id: str) -> ApiResponse:
        """List version history for a requirements document.

        Returns ``{versions: [{id, version_number, created_at,
        attribution, version_name}]}``.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/document/{document_id}/versions"
        )
        return self._request("GET", url)

    def rename_requirement_version(
        self,
        document_id: str,
        version_number: int,
        version_name: str,
    ) -> ApiResponse:
        """Rename a requirements document version snapshot.

        Args:
            document_id: Requirements document UUID.
            version_number: Integer version number (not UUID).
            version_name: New human-readable name for this version.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/document/{document_id}/versions/{version_number}"
        )
        return self._request("PATCH", url, {"version_name": version_name})
