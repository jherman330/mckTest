from __future__ import annotations

import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE
from ssl_context import SSL_CONTEXT

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


class ArtifactsMixin(_MixinBase):
    """Project artifacts CRUD — files & folders backed by S3.

    Endpoints (all under ``/common/artifacts``, ``project_id`` is a
    QUERY param, not a path component):

      GET    /common/artifacts                — list (with name/folder/page filters)
      POST   /common/artifacts                — create file or folder; returns
                                                 presigned S3 URL for files
      GET    /common/artifacts/{id}           — single artifact metadata
      POST   /common/artifacts/{id}/access-url — mint a fresh access URL
      GET    /common/artifacts/{id}/download   — 307 redirect to S3 GET
      DELETE /common/artifacts/{id}            — delete artifact

    Things the server does NOT support (returns 405 on PATCH/PUT):

      - rename
      - move (parent_folder_id change)

    Plugin must NOT push file bytes to the 8090 API. The upload flow
    is two-step: register the artifact, then PUT bytes directly to
    the S3 presigned URL returned by the register call.
    """

    def upload_artifact(
        self,
        source: str | Path | None = None,
        name: str | None = None,
        *,
        content_bytes: bytes | None = None,
        file_type: str | None = None,
        parent_folder_id: str | None = None,
        file_path: str | Path | None = None,
    ) -> ApiResponse:
        """Upload a file artifact via the two-step S3 presigned-URL flow.

        Two distinct call styles are supported:

        - **In-memory bytes** (preferred — keyword-only):
          ``upload_artifact(name="report.txt", content_bytes=b"...",
          file_type="text/plain")``. Pass ``name`` as a keyword to
          avoid the legacy positional ambiguity.
        - **Disk path** (legacy):
          ``upload_artifact(<Path>)`` or
          ``upload_artifact(<Path>, name="custom.json")``. The first
          positional is treated as the file path; ``name`` defaults
          to the filename when not overridden. Equivalent to
          ``upload_artifact(file_path=...)``.

        The method:

        1. POSTs to ``/common/artifacts`` to register metadata and
           obtain ``presigned_url`` (and optional
           ``processing_task_id``).
        2. Performs an HTTP PUT of the raw bytes directly to the S3
           presigned URL — the bytes never transit the 8090 API.

        Args:
            source: Filesystem path (Path or string) when called the
                legacy way. Use the keyword ``name=`` /
                ``content_bytes=`` form for in-memory uploads.
            name: Display name. Defaults to the basename of
                ``source``/``file_path`` when those are provided.
            content_bytes: Raw bytes to upload (in-memory style).
                Keyword-only.
            file_type: MIME type. Required when uploading bytes;
                guessed from ``name``/``source``/``file_path`` when
                omitted.
            parent_folder_id: Parent folder UUID, or ``None`` for
                project root.
            file_path: Explicit disk path (alias for ``source``;
                takes precedence when both are passed).

        Returns:
            On success, a synthesized 200 response whose body is
            ``{artifact_id, name, s3_status, processing_task_id}``.
            On the register POST failing, the upstream error
            response is returned untouched.

        Raises:
            ValueError: Conflicting or insufficient arguments
                (e.g. both ``content_bytes`` and a disk path, or
                neither, or no resolvable ``name``).
        """
        if file_path is None and source is not None:
            file_path = source
        if file_path is not None and content_bytes is not None:
            raise ValueError(
                "upload_artifact accepts either bytes (content_bytes) or "
                "a disk path (source/file_path), not both"
            )
        if file_path is not None:
            resolved_path = Path(file_path)
            if name is None:
                name = resolved_path.name
            content_bytes = resolved_path.read_bytes()
        if content_bytes is None:
            raise ValueError(
                "upload_artifact requires either content_bytes=<bytes> "
                "or a file path (source=/file_path=)"
            )
        if not name:
            raise ValueError(
                "upload_artifact requires a non-empty name (or a "
                "file_path with a basename)"
            )
        if file_type is None:
            import mimetypes

            file_type = (
                mimetypes.guess_type(str(name))[0]
                or "application/octet-stream"
            )

        size = len(content_bytes)
        url = (
            f"{API_BASE}/common/artifacts?"
            f"{urllib.parse.urlencode({'project_id': self._project_id})}"
        )
        body = {
            "name": name,
            "artifact_type": "file",
            "file_type": file_type,
            "size": size,
            "parent_folder_id": parent_folder_id,
            # api_base_url is REQUIRED — server uses it to construct the
            # S3 presigned URL callback to its own host.
            "api_base_url": API_BASE,
        }
        resp = self._request("POST", url, body)
        if not resp.ok:
            return resp

        data = resp.json()
        presigned_url = data.get("presigned_url")
        if not presigned_url:
            return self._make_response(
                500,
                json.dumps(
                    {
                        "error": (
                            "API response missing presigned_url — register "
                            "succeeded but no S3 target was issued. The "
                            "artifact metadata exists; bytes were not "
                            "uploaded."
                        ),
                        "artifact_id": data.get("artifact", {}).get("id"),
                    }
                ),
                recovery_hint=(
                    "Call mint_artifact_access_url(artifact_id) and "
                    "retry the S3 PUT manually, or delete the orphan "
                    "with the artifact id above."
                ),
            )
        _redacted = (
            urllib.parse.urlparse(presigned_url)
            ._replace(query="REDACTED")
            .geturl()
        )
        logger.debug("S3 PUT %s (%d bytes)", _redacted, size)
        s3_req = urllib.request.Request(
            presigned_url,
            data=content_bytes,
            method="PUT",
        )
        s3_req.add_header("Content-Type", file_type)
        try:
            with urllib.request.urlopen(
                s3_req, timeout=30, context=SSL_CONTEXT
            ) as s3_resp:
                return self._make_response(
                    200,
                    json.dumps(
                        {
                            "artifact_id": data["artifact"]["id"],
                            "name": name,
                            "s3_status": s3_resp.status,
                            "processing_task_id": data.get(
                                "processing_task_id"
                            ),
                        }
                    ),
                )
        except urllib.error.HTTPError as e:
            return self._make_response(e.code, e.read().decode("utf-8"))
        except (urllib.error.URLError, OSError) as e:
            return self._make_response(
                503,
                json.dumps(
                    {
                        "error": f"S3 upload failed: {type(e).__name__}: {e}",
                        "artifact_id": data.get("artifact", {}).get("id"),
                    }
                ),
                recovery_hint=(
                    "Register call succeeded; S3 PUT failed. Either retry "
                    "with mint_artifact_access_url + manual PUT, or delete "
                    "the orphan."
                ),
            )

    def upload_text_artifact(
        self,
        name: str,
        content: str,
        *,
        file_type: str = "text/plain",
        parent_folder_id: str | None = None,
    ) -> ApiResponse:
        """Upload an in-memory string as a file artifact.

        Convenience wrapper around :meth:`upload_artifact` that
        encodes *content* as UTF-8 bytes. ``file_type`` defaults to
        ``text/plain``; pass an explicit MIME type for other text
        formats (e.g. ``application/json``, ``text/markdown``).
        """
        if not isinstance(content, str):
            raise TypeError(
                "upload_text_artifact requires a str; for binary content "
                "use upload_artifact(content_bytes=...)"
            )
        return self.upload_artifact(
            name=name,
            content_bytes=content.encode("utf-8"),
            file_type=file_type,
            parent_folder_id=parent_folder_id,
        )

    def mint_artifact_access_url(self, artifact_id: str) -> ApiResponse:
        """Mint a fresh access URL for an artifact.

        ``POST /common/artifacts/{id}/access-url`` with body
        ``{api_base_url}``. Returns ``{access_url:
        "https://api.factory.../common/artifacts/{id}/download"}``.

        The returned URL points back to the API (not directly to S3);
        the API endpoint then 307-redirects to a presigned S3 GET.
        This is the link the live UI hands to chat agents and embeds.
        """
        url = f"{API_BASE}/common/artifacts/{artifact_id}/access-url"
        return self._request("POST", url, {"api_base_url": API_BASE})

    def rename_artifact(
        self,
        artifact_id: str,  # noqa: ARG002 — kept for backward-compat signature
        name: str,  # noqa: ARG002
    ) -> ApiResponse:
        """Renaming is not supported by the server.

        ``PATCH /common/artifacts/{id}`` returns 405 — the artifacts
        API has no rename or move endpoint. The live UI exposes no
        rename UX either. Re-create the artifact with the desired
        name and delete the old one if you need to ship a "rename"
        through the plugin.

        Raises:
            NotImplementedError: Always.
        """
        raise NotImplementedError(
            "rename_artifact: the 8090 API does not support renaming "
            "artifacts (PATCH/PUT on /common/artifacts/{id} return 405). "
            "Delete and re-create the artifact with the new name."
        )

    def move_artifact(
        self,
        artifact_id: str,  # noqa: ARG002
        parent_folder_id: str | None,  # noqa: ARG002
    ) -> ApiResponse:
        """Moving artifacts between folders is not supported.

        Same constraint as :meth:`rename_artifact`. ``parent_folder_id``
        is set at create time and cannot be mutated.

        Raises:
            NotImplementedError: Always.
        """
        raise NotImplementedError(
            "move_artifact: the 8090 API does not support moving "
            "artifacts between folders. parent_folder_id is fixed at "
            "create time. Re-create the artifact under the new folder."
        )

    def list_artifacts(
        self,
        *,
        name: str | None = None,
        parent_folder_id: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> ApiResponse:
        """List artifacts for the current project.

        Args:
            name: Optional partial-match name filter.
            parent_folder_id: Optional folder filter. Pass a folder UUID
                to list its direct children, or the literal string
                ``"null"`` to list root-level artifacts only. The server
                returns 400 on any value that is neither a valid UUID
                nor the literal ``"null"``.
            page: Page number (1-indexed).
            page_size: Results per page (max 100).
        """
        qs: dict[str, str | int] = {
            "project_id": self._project_id,
            "page": page,
            "page_size": page_size,
        }
        if name:
            qs["name"] = name
        if parent_folder_id is not None:
            qs["parent_folder_id"] = parent_folder_id
        url = f"{API_BASE}/common/artifacts?{urllib.parse.urlencode(qs)}"
        return self._request("GET", url)

    def get_artifact(self, artifact_id: str) -> ApiResponse:
        """Get artifact metadata by ID."""
        url = f"{API_BASE}/common/artifacts/{artifact_id}"
        return self._request("GET", url)

    def download_artifact(self, artifact_id: str) -> ApiResponse:
        """Download artifact content via presigned S3 URL.

        Follows the 307 redirect to S3. Returns raw content as the
        response body. For line-range slicing, use ``read_artifact_lines()``.
        """
        url = f"{API_BASE}/common/artifacts/{artifact_id}/download"
        return self._request("GET", url, timeout=60)

    def read_artifact_lines(
        self,
        artifact_id: str,
        start_line: int | None = None,
        end_line: int | None = None,
    ) -> ApiResponse:
        """Download artifact and return a specific line range.

        Lines are 1-indexed and inclusive.
        """
        if start_line is not None and start_line < 1:
            raise ValueError("start_line must be >= 1 (1-indexed)")
        resp = self.download_artifact(artifact_id)
        if not resp.ok:
            return resp
        if start_line is None and end_line is None:
            return resp
        lines = resp.body.splitlines()
        if start_line is not None and end_line is not None:
            selected = lines[start_line - 1 : end_line]
        elif start_line is not None:
            selected = lines[start_line - 1 :]
        else:
            selected = lines[:end_line]
        return self._make_response(
            resp.status, "\n".join(selected), headers=resp.headers
        )

    def create_artifact_folder(
        self,
        name: str,
        parent_folder_id: str | None = None,
    ) -> ApiResponse:
        """Create an artifact folder in the 8090 Artifacts module."""
        url = f"{API_BASE}/common/artifacts?{urllib.parse.urlencode({'project_id': self._project_id})}"
        body = {
            "name": name,
            "artifact_type": "folder",
            "file_type": None,
            "size": 0,
            "parent_folder_id": parent_folder_id,
            # The API uses api_base_url to construct S3 presigned URL callbacks
            "api_base_url": API_BASE,
        }
        return self._request("POST", url, body)
