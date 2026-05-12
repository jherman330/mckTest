from __future__ import annotations

import urllib.parse
from typing import TYPE_CHECKING

from _mixin_protocol import _MixinBase
from api_client_8090 import API_BASE

if TYPE_CHECKING:
    from api_client_8090 import ApiResponse


class ApiKeysMixin(_MixinBase):
    def list_api_keys(self) -> ApiResponse:
        """List external API keys for the current project."""
        url = f"{API_BASE}/common/external-api-keys?{urllib.parse.urlencode({'project_id': self._project_id})}"
        return self._request("GET", url)

    def create_api_key(self, name: str) -> ApiResponse:
        """Create an external API key for the current project.

        The ``key`` field in the response is returned **unmasked** only
        in the create response.  It must be stored immediately and
        never logged.
        """
        url = f"{API_BASE}/common/external-api-keys"
        body = {"name": name, "project_id": self._project_id}
        return self._request("POST", url, body)

    def delete_api_key(self, key_id: str) -> ApiResponse:
        """Delete an external API key by ID."""
        url = (
            f"{API_BASE}/common/external-api-keys/{key_id}"
            f"?{urllib.parse.urlencode({'project_id': self._project_id})}"
        )
        return self._request("DELETE", url)
