from __future__ import annotations

import json
import logging
import urllib.parse
from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE
from prosemirror import markdown_to_prosemirror_doc

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse

logger = logging.getLogger(__name__)


class BlueprintsMixin(_MixinBase):
    def get_blueprint_version_id(self, blueprint_document_id: str) -> str | None:
        """Fetch the version_id needed for :meth:`save_blueprint`.

        The 8090 API has a naming mismatch: what ``save_blueprint``
        calls ``version_id`` is the top-level ``id`` field from the
        GET response (same trap as requirements).

        Returns:
            The version id string, or ``None`` if the GET request fails.
        """
        resp = self.get_blueprint(blueprint_document_id)
        if not resp.ok:
            return None
        return resp.json()["id"]

    def save_blueprint(
        self,
        blueprint_document_id: str,
        markdown: str,
        *,
        version_id: str | None = None,
        verify: bool = False,
        force_new_version: bool = False,
    ) -> "ApiResponse":
        """Save blueprint content via POST.

        Mirrors the :meth:`save_requirement` pattern: auto-fetches
        ``version_id`` from the GET response when not supplied, and
        sends ``content_prosemirror`` as a JSON string.

        **Call-count optimization:** when ``version_id`` is None, the
        auto-fetch GET also yields the current server-side
        ``content_markdown``. If that already matches *markdown* AND
        ``force_new_version`` is ``False``, the write is a no-op — the
        POST and the post-write readback GET are both skipped, and the
        original GET response is returned. Worst case (changed
        content + verify): GET → POST → GET readback = 3 calls. Best
        case (unchanged content): 1 call.

        ``force_new_version=True`` disables the no-op short-circuit
        because the caller's intent is to materialize a new version
        snapshot regardless of content.

        The no-op short-circuit uses raw equality on
        ``content_markdown``. A false negative (we POST anyway when
        the API would have normalized to identical content) is benign;
        a false positive (we skip when content actually differs) would
        silently lose writes, so equality is intentionally strict.

        Args:
            blueprint_document_id: The blueprint document UUID (not
                the sidebar navigation node ID).
            markdown: Full markdown content (replaces entire document).
            version_id: The ``id`` field from :meth:`get_blueprint`
                response. If ``None``, auto-fetched via a GET that is
                also reused for no-op detection.
            verify: If ``True``, read back the document after saving and
                attach a ``_verify_warning`` key if the stored content
                does not match.
            force_new_version: If ``True``, the server creates a new
                version snapshot (``version_number`` increments). If
                ``False`` (default), the save is in-place under the
                same ``version_id``. The "Create Version" button in
                the UI and the restore-version flow both pass ``True``.

        Note:
            The server-side ``/document/save`` endpoint **silently
            ignores** ``save_source`` and ``agent_name`` body fields —
            attribution always comes from the JWT subject
            (``actor_type='user'``). There is no mechanism here to
            mark a save as agent-driven; if agent attribution is
            needed, use the work-order operations envelope instead.
        """
        if version_id is None:
            get_resp = self.get_blueprint(blueprint_document_id)
            if not get_resp.ok:
                return self._make_response(
                    502,
                    json.dumps(
                        {
                            "error": (
                                "Failed to auto-fetch version_id for "
                                f"blueprint {blueprint_document_id}"
                            )
                        }
                    ),
                    recovery_hint=(
                        "Could not resolve version_id — the GET blueprint "
                        "request failed. Pass version_id explicitly or check "
                        "that the document exists."
                    ),
                )
            fetched = get_resp.json()
            version_id = fetched["id"]
            if (
                not force_new_version
                and fetched.get("content_markdown") == markdown
            ):
                logger.debug(
                    "save_blueprint: no-op short-circuit for %s (content unchanged)",
                    blueprint_document_id,
                )
                return self._make_response(
                    200,
                    json.dumps(
                        {
                            **fetched,
                            "_no_op": True,
                        }
                    ),
                )
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/document/save"
        if force_new_version:
            url = f"{url}?force_new_version=true"
        doc = markdown_to_prosemirror_doc(markdown)
        prosemirror_str = json.dumps(doc)
        body = {
            "version_id": version_id,
            "blueprint_document_id": blueprint_document_id,
            "content_markdown": markdown,
            "content_prosemirror": prosemirror_str,
        }
        resp = self._request("POST", url, body)

        if verify and resp.ok:
            resp = self._verify_write_readback(
                resp,
                blueprint_document_id,
                self.get_blueprint,
                "content_markdown",
                markdown,
                entity_label="blueprint",
            )
        return resp

    def get_blueprint(self, blueprint_id: str) -> ApiResponse:
        """Read a blueprint's content."""
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/document/{blueprint_id}"
        )
        return self._request("GET", url)

    def list_blueprints(self) -> ApiResponse:
        """List blueprint navigation tree."""
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/document/tree"
        return self._request("GET", url)

    # ------------------------------------------------------------------
    # Blueprint node CRUD (Foundry sidebar)
    # ------------------------------------------------------------------
    #
    # Distinct from "feature node" CRUD (which lives in FeaturesMixin
    # and creates a paired requirements+blueprint document). A
    # blueprint_node belongs to a category (Foundation, System
    # Diagram, custom, …) and creates exactly ONE document
    # (blueprint_document_id) — there is no paired requirements doc.

    def create_blueprint_node(
        self,
        title: str,
        category_id: str,
        parent_id: str | None = None,
    ) -> ApiResponse:
        """Create a category-scoped blueprint node.

        ``POST /v2/project/{pid}/blueprints/blueprint-node/create``
        with body ``{title, category_id, parent_id?}``.

        Args:
            title: Human-readable title.
            category_id: UUID of the parent category, from
                :meth:`list_blueprint_categories` /
                :meth:`list_blueprints`. REQUIRED — empty body
                returns 422.
            parent_id: Optional sibling parent for nested blueprints
                (most categories use flat lists, so leave as None).

        Returns:
            ``{id, title, project_id, parent_id, position,
            category_id, category_name, blueprint_document_id}``.
            Note: only the *one* document id (no paired requirements
            doc).
        """
        if not title or not title.strip():
            raise ValueError("title is required")
        if not category_id or not category_id.strip():
            raise ValueError("category_id is required")
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/blueprint-node/create"
        )
        body = {
            "title": title,
            "category_id": category_id,
            "parent_id": parent_id,
        }
        return self._request("POST", url, body)

    def rename_blueprint_node(
        self, node_id: str, title: str
    ) -> ApiResponse:
        """Rename a blueprint node.

        ``PATCH /v2/project/{pid}/blueprints/blueprint-node/{node_id}/rename``.
        The 200 response echoes the node with
        ``blueprint_document_id`` returned as ``null`` — re-query
        the tree if you need the document id after a rename.
        """
        if not title or not title.strip():
            raise ValueError("title is required")
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/blueprint-node/{node_id}/rename"
        )
        return self._request("PATCH", url, {"title": title})

    def delete_blueprint_node(self, node_id: str) -> ApiResponse:
        """Delete a blueprint node and its underlying document.

        ``DELETE /v2/project/{pid}/blueprints/blueprint-node/{node_id}``.
        Returns ``{success: True, message: "Blueprint node {id} ...
        successfully deleted"}``. Destructive and irreversible.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/blueprint-node/{node_id}"
        )
        return self._request("DELETE", url)

    def list_blueprint_categories(self) -> ApiResponse:
        """List blueprint categories (without item details).

        Convenience wrapper that calls :meth:`list_blueprints` and
        extracts the ``categories`` array, dropping the per-category
        ``items`` lists. Each entry preserves ``category_id``,
        ``name``, ``order``, ``blueprint_class``, and the long
        ``agent_instructions`` text (which agents authoring
        blueprints in that category depend on).

        Returns an ``ApiResponse`` whose body is the JSON-serialized
        list ``[{category_id, name, order, blueprint_class,
        agent_instructions}, ...]``.

        Note:
            Use :meth:`get_blueprint_configuration` instead if you
            need the writable configuration surface (with
            ``default_content``, ``module_configuration_id`` etc.).
            ``list_blueprint_categories`` reads from the document
            tree which is the source of truth for the agent-facing
            instructions on each category.
        """
        resp = self.list_blueprints()
        if not resp.ok:
            return resp
        try:
            tree = resp.json()
        except (json.JSONDecodeError, ValueError):
            return self._make_response(
                resp.status,
                resp.body,
                recovery_hint=(
                    "list_blueprint_categories: response was not JSON. "
                    "Call list_blueprints() directly to inspect."
                ),
            )
        categories = tree.get("categories", [])
        slim = [
            {
                "category_id": c.get("category_id"),
                "name": c.get("name"),
                "order": c.get("order"),
                "blueprint_class": c.get("blueprint_class"),
                "agent_instructions": c.get("agent_instructions"),
            }
            for c in categories
        ]
        return self._make_response(
            resp.status,
            json.dumps(slim),
            headers=resp.headers,
        )

    def create_system_diagram(
        self,
        title: str,
        diagram_skeleton: str,
        agent_instructions: str = "",
    ) -> ApiResponse:
        """Create a system diagram in the Foundry module.

        Args:
            title: Display name in the Foundry sidebar.
            diagram_skeleton: Initial Mermaid diagram content wrapped
                in a fenced code block.
            agent_instructions: Prompt text guiding the Foundry Agent
                for future edits.

        Returns:
            Response with ``blueprint_id`` and ``title``.

        Note:
            Endpoint verified live on v0.35.3 (2026-05-08 probe,
            ``.agents/work/20260508_1612-foundry-old-probe.json``):
            ``POST`` returns 422 with ``body.title required`` for an
            empty body, confirming the route exists. The OpenAPI
            spec lists this under ``/foundry/...`` (no ``-old``) but
            that prefix returns 404 — the spec row is stale/aspirational.
            The ``/foundry-old/`` path is the live one.
        """
        url = (
            f"{API_BASE}/foundry-old/projects/{self._project_id}/blueprintsv2/diagrams"
        )
        body = {
            "title": title,
            "diagram_skeleton": diagram_skeleton,
            "agent_instructions": agent_instructions,
        }
        return self._request("POST", url, body)

    def list_system_diagrams(self) -> ApiResponse:
        """List system diagrams only (filtered from navigator tree).

        Calls the navigator endpoint and extracts the
        ``system_diagrams`` array. Returns an ``ApiResponse`` whose
        body is the JSON-serialized list of system diagram entries.
        """
        resp = self.list_blueprints()
        if not resp.ok:
            return resp
        data = resp.json()
        diagrams = data.get("system_diagrams", [])
        return self._make_response(status=200, body=json.dumps(diagrams))

    def get_blueprint_sync_status(self) -> ApiResponse:
        """Check which blueprints need syncing."""
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/document/needs-sync"
        return self._request("GET", url)

    def get_blueprint_init_status(self) -> ApiResponse:
        """Check blueprint initialization status for the project."""
        url = f"{API_BASE}/v2/project/{self._project_id}/blueprints/blueprintv2_init/status"
        return self._request("GET", url)

    def list_blueprint_versions(self, blueprint_id: str) -> ApiResponse:
        """List version history for a blueprint document.

        Returns ``{versions: [{id, version_number, created_at,
        attribution, version_name}]}``.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/document/{blueprint_id}/versions"
        )
        return self._request("GET", url)

    def rename_blueprint_version(
        self,
        blueprint_id: str,
        version_number: int,
        version_name: str,
    ) -> ApiResponse:
        """Rename a blueprint version snapshot.

        Args:
            blueprint_id: Blueprint document UUID.
            version_number: Integer version number (not UUID).
            version_name: New human-readable name for this version.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/document/{blueprint_id}/versions/{version_number}"
        )
        return self._request("PATCH", url, {"version_name": version_name})

    def get_blueprint_version_body(
        self,
        blueprint_id: str,
        version_number: int,
    ) -> "ApiResponse":
        """Read a historical blueprint version's full body.

        Args:
            blueprint_id: Blueprint document UUID.
            version_number: Integer version number (1-based).

        Returns:
            Same shape as :meth:`get_blueprint` — but for the requested
            historical version rather than current.

        Note:
            Blueprints use ``?version=N`` on the GET path-param URL
            (the dedicated ``/versions/{N}`` GET endpoint returns 405).
            See :meth:`restore_blueprint_version` for the full restore
            flow.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/blueprints/document/{blueprint_id}"
            f"?{urllib.parse.urlencode({'version': version_number})}"
        )
        return self._request("GET", url)

    def restore_blueprint_version(
        self,
        blueprint_id: str,
        version_number: int,
    ) -> "ApiResponse":
        """Restore a blueprint document to a historical version.

        Implemented as a two-step client orchestration because the
        server has no dedicated ``/restore`` endpoint:

        1. GET the historical version body via
           :meth:`get_blueprint_version_body`.
        2. POST :meth:`save_blueprint` with the fetched markdown and
           ``force_new_version=True`` against the current latest
           ``version_id`` (auto-fetched).

        Args:
            blueprint_id: Blueprint document UUID.
            version_number: Integer version number to restore.

        Returns:
            The :meth:`save_blueprint` response on success, or a 502
            with a recovery hint if the historical fetch fails.
        """
        body_resp = self.get_blueprint_version_body(blueprint_id, version_number)
        if not body_resp.ok:
            return self._make_response(
                502,
                json.dumps(
                    {
                        "error": (
                            f"Failed to fetch version {version_number} body "
                            f"for blueprint {blueprint_id}"
                        )
                    }
                ),
                recovery_hint=(
                    "restore_blueprint_version: the GET ?version=N call "
                    "failed. Verify the version exists via list_blueprint_versions."
                ),
            )
        historical = body_resp.json()
        return self.save_blueprint(
            blueprint_document_id=blueprint_id,
            markdown=historical["content_markdown"],
            force_new_version=True,
        )

    def create_named_blueprint_version(
        self,
        blueprint_id: str,
        markdown: str,
        version_name: str,
    ) -> "ApiResponse":
        """Create a new named version snapshot for a blueprint.

        Two-step orchestration: ``save_blueprint(..., force_new_version=True)``
        followed by :meth:`rename_blueprint_version` against the new
        ``version_number``.

        Args:
            blueprint_id: Blueprint document UUID.
            markdown: Full markdown content for the new version.
            version_name: Non-empty human-readable name (the server
                rejects empty/null names with 422).

        Returns:
            The :meth:`rename_blueprint_version` response on success,
            or the upstream error if the snapshot creation fails.
        """
        if not version_name:
            raise ValueError(
                "version_name must be a non-empty string — the server "
                "rejects empty/null names with 422."
            )
        save_resp = self.save_blueprint(
            blueprint_document_id=blueprint_id,
            markdown=markdown,
            force_new_version=True,
        )
        if not save_resp.ok:
            return save_resp
        new_version = save_resp.json()
        version_number = new_version.get("version_number")
        if version_number is None:
            list_resp = self.list_blueprint_versions(blueprint_id)
            if not list_resp.ok:
                return list_resp
            versions = list_resp.json().get("versions", [])
            if not versions:
                return self._make_response(
                    502,
                    json.dumps(
                        {
                            "error": (
                                "create_named_blueprint_version: save "
                                "succeeded but could not resolve the new "
                                "version_number for renaming."
                            )
                        }
                    ),
                )
            version_number = max(v["version_number"] for v in versions)
        return self.rename_blueprint_version(
            blueprint_id, version_number, version_name
        )
