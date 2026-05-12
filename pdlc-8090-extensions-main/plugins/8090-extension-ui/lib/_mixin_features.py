from __future__ import annotations

from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


class FeaturesMixin(_MixinBase):
    """Feature node CRUD — the Refinery sidebar tree.

    A "feature" is a single tree node that has TWO paired documents:
    a requirements document and a blueprint document. Creating a
    feature creates both documents transparently; deleting the
    feature cascades to both. Renaming the feature renames the node
    but the response does NOT echo the paired document ids — call
    :meth:`get_requirements_tree` if you need them after a rename.

    Endpoints:
      POST   /v2/project/{pid}/requirements/feature-node/create
      PATCH  /v2/project/{pid}/requirements/feature-node/{node_id}/rename
      PATCH  /v2/project/{pid}/requirements/feature-node/{node_id}/move
      DELETE /v2/project/{pid}/requirements/feature-node/{node_id}
    """

    def create_feature(
        self,
        title: str,
        parent_id: str | None = None,
    ) -> ApiResponse:
        """Create a feature node and its two paired documents.

        Returns ``{id, title, project_id, parent_id, position,
        requirements_document_id, blueprint_document_id}``. The
        ``id`` is the **feature node** id (tree node), distinct from
        the two document ids that are auto-created underneath it.

        Args:
            title: Human-readable title for the feature.
            parent_id: Parent node UUID, or ``None`` for a top-level
                feature.

        Note:
            Server assigns ``position`` (appended at the end). Use
            :meth:`move_feature` to reorder afterwards.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}/requirements/feature-node/create"
        )
        body: dict = {"title": title, "parent_id": parent_id}
        return self._request("POST", url, body)

    def rename_feature(self, node_id: str, title: str) -> ApiResponse:
        """Rename a feature node.

        Cascades to the linked requirements document title and the
        paired blueprint document title (server-side). The *node_id*
        is the feature node UUID from the requirements tree — NOT
        the ``requirements_document_id`` or
        ``blueprint_document_id``.

        Note:
            The 200 response echoes the node, but
            ``requirements_document_id`` and
            ``blueprint_document_id`` are returned as ``null``.
            Re-query the tree if you need the document ids after a
            rename.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/feature-node/{node_id}/rename"
        )
        return self._request("PATCH", url, {"title": title})

    def move_feature(
        self,
        node_id: str,
        *,
        parent_id: str | None = None,
        position: int | None = None,
    ) -> ApiResponse:
        """Move and/or reorder a feature node.

        ``PATCH /v2/project/{pid}/requirements/feature-node/{node_id}/move``.

        Both fields are optional in transit, but at least one must
        be supplied — an empty body is accepted by the server and is
        a no-op (returns the node unchanged), which is rarely the
        intent.

        Args:
            node_id: Feature node UUID to move.
            parent_id: New parent node UUID. Pass ``None`` to leave
                parentage unchanged. The server has no documented way
                to "clear" a parent (move to top-level) via this
                endpoint; pass an explicit top-level parent if you
                need that behavior.
            position: 0-indexed position among siblings under
                *parent_id*.

        Note:
            The body shape was discovered via 422-probe rather than
            a UI capture; if a future server release rejects the
            ``{parent_id, position}`` shape, re-capture from the
            sidebar drag-and-drop traffic and update this method.
        """
        if parent_id is None and position is None:
            raise ValueError(
                "move_feature requires at least one of parent_id or position"
            )
        body: dict = {}
        if parent_id is not None:
            body["parent_id"] = parent_id
        if position is not None:
            body["position"] = position
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/feature-node/{node_id}/move"
        )
        return self._request("PATCH", url, body)

    def delete_feature(self, node_id: str) -> ApiResponse:
        """Delete a feature node — cascades to both paired documents.

        ``DELETE /v2/project/{pid}/requirements/feature-node/{node_id}``.

        Returns ``{success: True, message: "Feature node {id} ...
        successfully deleted"}``. Server confirms cascade by removing
        both the paired requirements document and the paired
        blueprint document.

        Note:
            This is destructive and irreversible — there is no
            soft-delete or trash. The deletion of the feature node
            is the only call needed; manually deleting the paired
            documents first or after will return 404.
        """
        url = (
            f"{API_BASE}/v2/project/{self._project_id}"
            f"/requirements/feature-node/{node_id}"
        )
        return self._request("DELETE", url)
