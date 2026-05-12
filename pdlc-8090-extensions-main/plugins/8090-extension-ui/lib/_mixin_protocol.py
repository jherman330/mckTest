"""Shared TYPE_CHECKING stubs for API client mixins.

Every mixin needs to reference methods and attributes that live on
_SoftwareFactoryBase (or SoftwareFactoryClient via MRO).  Rather than
duplicating the same ``if TYPE_CHECKING`` stub block in every mixin
module, mixins inherit from this protocol class which carries all the
shared type annotations in one place.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


class _MixinBase:
    """TYPE_CHECKING-only stubs shared by all API client mixins.

    At runtime this is an empty class — the real implementations
    come from ``_SoftwareFactoryBase`` via the MRO.
    """

    if TYPE_CHECKING:

        def _request(
            self,
            method: str,
            url: str,
            body: dict | None = None,
            *,
            max_retries: int = 1,
            timeout: int = 30,
        ) -> "ApiResponse": ...

        def _request_validator(
            self,
            method: str,
            url: str,
            body: dict | None = None,
            *,
            max_retries: int = 1,
        ) -> "ApiResponse": ...

        @staticmethod
        def _make_response(
            status: int,
            body: str,
            headers: dict[str, str] | None = None,
            recovery_hint: str | None = None,
        ) -> "ApiResponse": ...

        def _verify_write_readback(
            self,
            resp: "ApiResponse",
            entity_id: str,
            readback_fn,
            content_field: str,
            pushed_content: str,
            entity_label: str = "entity",
        ) -> "ApiResponse": ...

    _project_id: str
    _token: str
    _org_id: str
    _validator_app_key: str
