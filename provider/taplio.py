from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from taplio_api import client as taplio_client


class TaplioProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            api = taplio_client.TaplioClient(credentials.get("api_key", ""))
            api.request("GET", "/posts/drafts", query={"limit": 1})
        except taplio_client.TaplioError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
